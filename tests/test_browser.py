#!/usr/bin/env python3
"""Hugo Cactus 单 Chromium 实例串行交互测试（Playwright）。

运行：
    /usr/bin/python3 tests/test_browser.py
（也可用默认 python3，只要已安装 playwright 包；浏览器路径默认 /usr/bin/chromium，可用 CHROMIUM_BIN 覆盖。）
所有站点产物写入 tempfile 临时目录，本地 ThreadingHTTPServer 于随机空闲端口提供静态服务，不访问外网。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

THEME_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_SITE = THEME_ROOT / "exampleSite"
PALETTES_DIR = THEME_ROOT / "assets" / "css" / "palettes"
CHROMIUM_BIN = os.environ.get("CHROMIUM_BIN", "/usr/bin/chromium")


def find_hugo() -> str:
    if os.environ.get("HUGO_BIN"):
        return os.environ["HUGO_BIN"]
    default_bin = Path("/root/Projects/ws-cactus-hugo/.tools/hugo/hugo")
    return str(default_bin) if default_bin.exists() else (shutil.which("hugo") or "hugo")


HUGO_BIN = find_hugo()


def hex_to_rgb(hex_str: str) -> str:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgb({r}, {g}, {b})"


def write_toml(data: dict, prefix: str = "") -> str:
    def val(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, int):
            return str(v)
        return json.dumps(v, ensure_ascii=False)

    out = []
    if prefix:
        out.append(f"[{prefix}]")
    for k, v in data.items():
        if not isinstance(v, dict):
            out.append(f"{k} = {val(v)}")
    for k, v in data.items():
        if isinstance(v, dict):
            out.append(write_toml(v, f"{prefix}.{k}" if prefix else k))
    return "\n".join(out) + "\n"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # 保持测试输出干净
        pass


class CactusBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory(prefix="cactus-browser-tests-")
        cls.tmp_root = Path(cls._tmp.name)
        cls.www = cls.tmp_root / "www"
        cls.www.mkdir()

        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        cls.port = s.getsockname()[1]
        s.close()
        cls.base = f"http://127.0.0.1:{cls.port}"

        def build(dest: Path, base_url: str, overrides: dict | None = None):
            dest.mkdir(parents=True, exist_ok=True)
            cfg_files = [str(EXAMPLE_SITE / "hugo.toml")]
            if overrides:
                ov = cls.tmp_root / f"ov-{dest.name}-{len(cfg_files)}.toml"
                ov.write_text(write_toml(overrides), encoding="utf-8")
                cfg_files.append(str(ov))
            subprocess.run([
                HUGO_BIN, "-s", str(EXAMPLE_SITE), "-d", str(dest),
                "--baseURL", base_url, "--themesDir", str(THEME_ROOT.parent),
                "--theme", THEME_ROOT.name, "--noBuildLock",
                "--config", ",".join(cfg_files),
            ], check=True, capture_output=True, text=True, timeout=120)

        build(cls.www, cls.base + "/")
        for scheme in ("light", "classic", "white"):
            sub = f"_palettes/{scheme}"
            build(cls.www / sub, f"{cls.base}/{sub}/", {"params": {"colorscheme": scheme}})
        rtl_sub = "_variants/rtl"
        build(cls.www / rtl_sub, f"{cls.base}/{rtl_sub}/", {"params": {"direction": "rtl"}})

        handler = lambda *a, **kw: QuietHandler(*a, directory=str(cls.www), **kw)
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", cls.port), handler)
        cls.http_thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.http_thread.start()

        cls._pw = sync_playwright().start()
        try:
            cls.browser = cls._pw.chromium.launch(
                executable_path=CHROMIUM_BIN,
                args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
            )
        except Exception:
            cls._pw.stop()
            cls.httpd.shutdown()
            cls.httpd.server_close()
            cls._tmp.cleanup()
            raise

    @classmethod
    def tearDownClass(cls) -> None:
        try:
            cls.browser.close()
        finally:
            cls._pw.stop()
            cls.httpd.shutdown()
            cls.httpd.server_close()
            cls.http_thread.join(timeout=5)
            cls._tmp.cleanup()

    def setUp(self) -> None:
        self.ctx = self.browser.new_context(viewport={"width": 1280, "height": 900}, locale="zh-CN")
        self.ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        self.page = self.ctx.new_page()
        self.page_errors: list[str] = []
        self.page.on("pageerror", lambda e: self.page_errors.append(str(e)))

    def tearDown(self) -> None:
        try:
            self.assertEqual(self.page_errors, [], f"浏览器运行产生未捕获异常: {self.page_errors}")
        finally:
            self.ctx.close()

    def goto(self, path: str, viewport: dict | None = None) -> None:
        if viewport is not None:
            self.page.set_viewport_size(viewport)
        self.page.goto(self.base + path, wait_until="networkidle")

    # 1. 四套配色背景色精确匹配 + Meslo LG 字体加载成功
    def test_01_four_palettes_bg_and_font(self) -> None:
        for scheme, url in (("dark", "/"), ("light", "/_palettes/light/"),
                            ("classic", "/_palettes/classic/"), ("white", "/_palettes/white/")):
            with self.subTest(scheme=scheme):
                self.goto(url)
                raw = (PALETTES_DIR / f"{scheme}.css").read_text(encoding="utf-8")
                bg_hex = re.search(r"--cactus-bg\s*:\s*([^;]+);", raw).group(1).strip()
                expected = hex_to_rgb(bg_hex)
                actual = self.page.evaluate("getComputedStyle(document.body).backgroundColor")
                self.assertEqual(actual, expected)
                self.assertTrue(self.page.evaluate("document.fonts.check('14px \"Meslo LG\"')"))

        # WO 明确的精确 RGB 锚点复核
        self.goto("/")
        self.assertEqual(self.page.evaluate("getComputedStyle(document.body).backgroundColor"), "rgb(29, 31, 33)")
        self.goto("/_palettes/white/")
        self.assertEqual(self.page.evaluate("getComputedStyle(document.body).backgroundColor"), "rgb(255, 255, 255)")

    # 2. 搜索出结果、关键词高亮、清空清空结果、无结果显示提示
    def test_02_search_results_and_clear(self) -> None:
        self.goto("/search/")
        self.page.click("#search-input")
        self.page.fill("#search-input", "Cactus")
        self.page.wait_for_selector("ul.search-result-list li", timeout=5000)
        self.assertGreater(self.page.locator("ul.search-result-list li").count(), 2)
        self.assertGreater(self.page.locator("em.search-keyword").count(), 2)

        self.page.fill("#search-input", "仙人掌")
        self.page.wait_for_function(
            "document.querySelectorAll('ul.search-result-list li').length >= 1"
        )
        self.assertIn("Cactus", self.page.locator("a.search-result-title").first.inner_text())

        self.page.fill("#search-input", "")
        self.page.wait_for_function("document.getElementById('search-result').children.length === 0")
        self.assertEqual(self.page.locator("ul.search-result-list").count(), 0)

        self.page.fill("#search-input", "no-such-xyz-keyword-99999")
        self.page.wait_for_function(
            "getComputedStyle(document.querySelector('.search-no-result')).display !== 'none'"
        )
        self.assertEqual(self.page.locator("ul.search-result-list li").count(), 0)

    # 3. 正则特殊字符与 XSS 载荷安全处理
    def test_03_search_special_chars_no_xss(self) -> None:
        self.goto("/search/")
        for bad_query in ("c++ (", "[a-z", "<img src=x onerror='window.__xss=1'>", '"><script>window.__xss=2</script>'):
            self.page.fill("#search-input", bad_query)
            self.page.wait_for_timeout(80)
            self.assertEqual(self.page.evaluate("window.__xss || 0"), 0)
            self.assertEqual(self.page.locator("#search-result script").count(), 0)
            self.assertEqual(self.page.locator("#search-result img").count(), 0)
        self.assertEqual(self.page_errors, [])

    # 4. 代码复制按钮：剪贴板内容不含行号，tooltip 切换后恢复
    def test_04_code_copy_clipboard(self) -> None:
        self.goto("/posts/chroma-server-side/")
        block = self.page.locator(".highlight").first
        btn = block.locator(".btn-copy")
        self.assertEqual(btn.count(), 1)
        initial_label = btn.get_attribute("aria-label")
        self.assertTrue(initial_label)

        block.hover()
        btn.click()
        clip = self.page.evaluate("navigator.clipboard.readText()")
        self.assertIn("package main", clip)
        self.assertIn("func greet(names []string)", clip)
        # 表格行号存在于 .lnt 中，但复制结果绝不能带行号前缀行
        self.assertFalse(re.search(r"^\d+\s*$", clip.splitlines()[0]), f"首行疑似行号: {clip.splitlines()[0]!r}")
        self.assertNotIn("1\n2\n3", clip)

        self.page.wait_for_function(
            f"(el) => el.getAttribute('aria-label') !== '{initial_label}'",
            arg=btn.element_handle(),
            timeout=2000,
        )
        self.page.wait_for_function(
            f"(el) => el.getAttribute('aria-label') === '{initial_label}'",
            arg=btn.element_handle(),
            timeout=3000,
        )

    # 5. 桌面端（1500px）菜单默认展开、悬停提示与分享面板切换
    def test_05_desktop_menu_tooltips_share(self) -> None:
        self.goto("/posts/long-showcase/", viewport={"width": 1500, "height": 950})
        self.assertTrue(self.page.locator("#header-post #menu").is_visible())
        self.assertIn("active", (self.page.locator("#menu-icon").get_attribute("class") or "").split())

        share_trigger = self.page.locator('#header-post #actions a[data-tip="i-share"]')
        share_trigger.hover()
        self.assertTrue(self.page.locator("#header-post #i-share").is_visible())
        self.page.mouse.move(10, 400)
        self.page.wait_for_function("getComputedStyle(document.getElementById('i-share')).display === 'none'")

        share_btn = self.page.locator("#header-post a[data-share-toggle]")
        self.assertFalse(self.page.locator("#header-post #share").is_visible())
        share_btn.click()
        self.assertTrue(self.page.locator("#header-post #share").is_visible())
        self.assertEqual(self.page.locator("#header-post #share li").count(), 11)
        share_btn.click()
        self.assertFalse(self.page.locator("#header-post #share").is_visible())

    # 6. 平板（1024px 与 800px）菜单初始隐藏与点击展开
    def test_06_tablet_menu_toggle(self) -> None:
        # 1024px 下原版 CSS 展示 #menu-icon（#menu-icon-tablet 仅在 <900px 显示）
        self.goto("/posts/long-showcase/", viewport={"width": 1024, "height": 900})
        self.assertFalse(self.page.locator("#header-post #menu").is_visible())
        self.assertTrue(self.page.locator("#menu-icon").is_visible())
        self.page.click("#menu-icon")
        self.assertTrue(self.page.locator("#header-post #menu").is_visible())

        # <900px 下平板图标 #menu-icon-tablet 可见并控制同一菜单
        self.goto("/posts/long-showcase/", viewport={"width": 800, "height": 900})
        self.assertFalse(self.page.locator("#header-post #menu").is_visible())
        self.assertTrue(self.page.locator("#menu-icon-tablet").is_visible())
        self.page.click("#menu-icon-tablet")
        self.assertTrue(self.page.locator("#header-post #menu").is_visible())

        # 也验证 1024px 下 #menu-icon-tablet 的事件监听器本身已正确绑定
        self.goto("/posts/long-showcase/", viewport={"width": 1024, "height": 900})
        self.page.dispatch_event("#menu-icon-tablet", "click")
        self.assertTrue(self.page.locator("#header-post #menu").is_visible())

    # 7. 移动端（375px）顶部汉堡展开 .responsive 导航
    def test_07_mobile_header_burger(self) -> None:
        self.goto("/", viewport={"width": 375, "height": 812})
        ul = self.page.locator("#header > #nav > ul")
        self.assertNotIn("responsive", (ul.get_attribute("class") or "").split())
        self.page.click("#header > #nav > ul > .icon")
        self.assertIn("responsive", (ul.get_attribute("class") or "").split())
        self.assertTrue(self.page.locator('#header > #nav > ul > li:not(.icon) a').first.is_visible())

    # 8. 移动端底栏向下滚隐藏、向上滚显示、目录/分享/菜单面板切换
    def test_08_mobile_footer_scroll_panels(self) -> None:
        self.goto("/posts/long-showcase/", viewport={"width": 375, "height": 812})
        self.assertTrue(self.page.locator("#footer-post").is_visible())

        self.page.evaluate("window.scrollTo(0, 900)")
        self.page.wait_for_function("getComputedStyle(document.getElementById('footer-post')).display === 'none'")

        self.page.evaluate("window.scrollTo(0, 300)")
        self.page.wait_for_function("getComputedStyle(document.getElementById('footer-post')).display !== 'none'")
        self.assertTrue(self.page.locator("#actions-footer > #top").is_visible())

        self.page.click("#actions-footer > a#toc")
        self.assertTrue(self.page.locator("#toc-footer").is_visible())
        self.assertTrue(self.page.locator("#toc-footer a").count() > 0)

        self.page.click("#actions-footer > a#share")
        self.assertTrue(self.page.locator("#share-footer").is_visible())
        self.assertFalse(self.page.locator("#toc-footer").is_visible())

        self.page.click("#actions-footer > a#menu")
        self.assertTrue(self.page.locator("#nav-footer").is_visible())
        self.assertFalse(self.page.locator("#share-footer").is_visible())

    # 9. 回顶按钮平滑滚回顶部
    def test_09_back_to_top(self) -> None:
        self.goto("/posts/long-showcase/", viewport={"width": 1500, "height": 900})
        self.page.evaluate("window.scrollTo(0, 1500)")
        self.assertGreater(self.page.evaluate("window.scrollY"), 100)
        self.page.click('#header-post #actions a[data-scroll-top]')
        self.page.wait_for_function("window.scrollY < 5", timeout=5000)

    # 10. 照片画廊等高行布局
    def test_10_gallery_equal_height_rows(self) -> None:
        self.goto("/posts/gallery-mountain-trip/", viewport={"width": 1280, "height": 900})
        self.page.wait_for_function(
            "Array.from(document.querySelectorAll('.gallery-item img')).every(i => i.complete && i.naturalWidth > 0)"
        )
        self.page.wait_for_timeout(250)
        rows = self.page.evaluate('''() => {
            const items = Array.from(document.querySelectorAll('.gallery-item'));
            const groups = {};
            for (const el of items) {
                const top = Math.round(el.getBoundingClientRect().top);
                (groups[top] = groups[top] || []).push(Math.round(el.getBoundingClientRect().height));
            }
            return Object.values(groups);
        }''')
        self.assertEqual(sum(len(r) for r in rows), 6)
        multi = [r for r in rows if len(r) > 1]
        self.assertTrue(multi, "画廊应至少形成一行多图")
        for heights in multi:
            self.assertLessEqual(max(heights) - min(heights), 2, f"同一行图片高度不一致: {heights}")

    # 11. 375px 与 1280px 首页/归档/文章/搜索页无横向溢出
    def test_11_no_horizontal_overflow(self) -> None:
        for vw in (375, 1280):
            for path in ("/", "/archives/", "/posts/long-showcase/", "/search/"):
                with self.subTest(vw=vw, path=path):
                    self.goto(path, viewport={"width": vw, "height": 850})
                    dims = self.page.evaluate("({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
                    self.assertLessEqual(dims["sw"], dims["iw"], f"{vw}px 下 {path} 横向溢出: {dims}")

    # 12. TOC 锚点跳转与英文站点搜索
    def test_12_toc_anchor_and_english(self) -> None:
        self.goto("/posts/long-showcase/", viewport={"width": 1500, "height": 900})
        first_link = self.page.locator("#toc a.toc-link").first
        href = first_link.get_attribute("href")
        self.assertTrue(href.startswith("#"))
        first_link.click()
        self.page.wait_for_function("window.location.hash.length > 1")
        self.assertTrue(self.page.evaluate("!!document.getElementById(decodeURIComponent(window.location.hash.slice(1))) || !!document.querySelector(window.location.hash)"))

        self.goto("/en/search/", viewport={"width": 1280, "height": 850})
        ph = self.page.locator("#search-input").get_attribute("placeholder")
        self.assertEqual(ph, "Search...")
        self.page.fill("#search-input", "Cactus")
        self.page.wait_for_selector("ul.search-result-list li", timeout=5000)
        self.assertIn("Cactus", self.page.locator("a.search-result-title").first.inner_text())

    # 13. RTL 页面浏览器方向与 Vazir 字体族
    def test_13_rtl_browser_styles(self) -> None:
        self.goto("/_variants/rtl/")
        direction = self.page.evaluate("getComputedStyle(document.body).direction")
        self.assertEqual(direction, "rtl")
        cls = self.page.locator("body").get_attribute("class")
        self.assertIn("rtl", cls.split())
        family = self.page.evaluate("getComputedStyle(document.body).fontFamily")
        self.assertIn("Vazir", family)

    # 14. 默认配置零外部网络请求（无 CDN / 字体 / 图标字体请求）
    def test_14_zero_external_requests(self) -> None:
        external = []
        self.page.on("request", lambda req: external.append(req.url)
                     if not req.url.startswith(self.base) and not req.url.startswith("data:") and not req.url.startswith("blob:")
                     else None)
        for path in ("/", "/posts/long-showcase/", "/posts/gallery-mountain-trip/", "/search/"):
            self.goto(path)
        self.assertEqual(external, [], f"默认配置产生了外部网络请求: {external}")

    # 15. Chroma 行号竖排逐行对齐：x 一致、y 严格递增、宽度 <100px、与代码行逐行同高，且无横向滚动
    def test_15_chroma_line_numbers_vertical_aligned(self) -> None:
        for path in ("/posts/chroma-server-side/", "/posts/markdown-syntax-showcase/"):
            with self.subTest(path=path):
                self.goto(path, viewport={"width": 1280, "height": 900})
                data = self.page.evaluate("""() => {
                    const block = document.querySelector('.highlight:has(.lntable)');
                    const lnts = Array.from(block.querySelectorAll('.lnt')).slice(0, 5);
                    const lines = Array.from(block.querySelectorAll('td.lntd:last-child .line')).slice(0, 5);
                    const rect = (el) => { const r = el.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width}; };
                    return {
                        lnts: lnts.map(rect),
                        lines: lines.map(rect),
                        lntDisplay: getComputedStyle(lnts[0]).display,
                        sw: document.documentElement.scrollWidth,
                        iw: window.innerWidth,
                    };
                }""")
                self.assertGreaterEqual(len(data["lnts"]), 5)
                xs = [round(r["x"], 1) for r in data["lnts"]]
                ys = [r["y"] for r in data["lnts"]]
                self.assertEqual(len(set(xs)), 1, f"行号 x 坐标不一致（未竖排）: {data['lnts']}")
                for i in range(1, len(ys)):
                    self.assertGreater(ys[i], ys[i - 1] + 5, f"行号 y 未严格递增: {ys}")
                for r in data["lnts"]:
                    self.assertLess(r["w"], 100, f"行号宽度过大: {r}")
                # 与右侧代码行逐行垂直对齐（容差 2px，覆盖字体基线差）
                self.assertEqual(len(data["lines"]), 5)
                for lnt, line in zip(data["lnts"], data["lines"]):
                    self.assertAlmostEqual(lnt["y"], line["y"], delta=2.0)
                self.assertLessEqual(data["sw"], data["iw"], f"{path} 出现页面横向滚动: {data}")

                # 375px 移动端同样不应出现整页横向溢出（代码块内部自行横向滚动）
                self.goto(path, viewport={"width": 375, "height": 812})
                dims = self.page.evaluate("({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
                self.assertLessEqual(dims["sw"], dims["iw"], f"375px 下 {path} 横向溢出: {dims}")

    # 16. 全语法示例页：六级标题、表格、任务列表、脚注、引用、多语言高亮、图片与交互锚点
    def test_16_markdown_syntax_showcase_elements(self) -> None:
        self.goto("/posts/markdown-syntax-showcase/", viewport={"width": 1280, "height": 900})
        content = self.page.locator("article .content.e-content")
        for tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.assertGreaterEqual(content.locator(tag).count(), 1, f"缺少正文标题 <{tag}>")
        self.assertGreaterEqual(content.locator("table:not(.lntable)").count(), 1)
        self.assertGreaterEqual(content.locator('input[type="checkbox"]').count(), 2)
        self.assertGreaterEqual(content.locator('a.footnote-ref').count(), 2)
        self.assertGreaterEqual(content.locator("blockquote").count(), 1)
        self.assertGreaterEqual(content.locator("blockquote blockquote").count(), 1)
        self.assertGreaterEqual(content.locator("details summary").count(), 1)
        self.assertGreaterEqual(content.locator("abbr").count(), 1)
        self.assertGreaterEqual(content.locator("kbd").count(), 2)
        self.assertGreaterEqual(content.locator("del").count(), 1)
        self.assertGreaterEqual(content.locator(".footnotes li").count(), 2)

        # 至少 Go / Python / JavaScript / Bash / JSON 五种语言高亮块 + 复制按钮
        self.assertGreaterEqual(content.locator(".highlight").count(), 6)
        langs = content.locator(".highlight code[data-lang]").evaluate_all(
            "els => els.map(e => e.getAttribute('data-lang'))"
        )
        for lang in ("go", "python", "javascript", "bash", "json"):
            self.assertIn(lang, langs)
        self.assertGreaterEqual(content.locator(".highlight .btn-copy").count(), 5)

        # TOC 目录渲染并可点击跳转
        toc_links = self.page.locator("#toc a")
        self.assertGreaterEqual(toc_links.count(), 5)

        # 所有正文图片加载成功
        imgs = content.locator("img")
        self.assertGreaterEqual(imgs.count(), 2)
        self.page.wait_for_function(
            "Array.from(document.querySelectorAll('article .content.e-content img')).every(i => i.complete && i.naturalWidth > 0)"
        )

        # 详情折叠可展开
        details = content.locator("details").first
        self.assertFalse(self.page.evaluate("el => el.open", details.element_handle()))
        details.locator("summary").click()
        self.assertTrue(self.page.evaluate("el => el.open", details.element_handle()))

        self.assertEqual(self.page_errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)

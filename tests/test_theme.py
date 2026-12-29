#!/usr/bin/env python3
"""Hugo Cactus 构建与链接完整性测试（纯标准库 unittest，零第三方依赖）。

运行：
    python3 tests/test_theme.py
可用 HUGO_BIN 环境变量指定 Hugo 二进制（默认使用本机 .tools 中的 Hugo 或 PATH 中的 hugo）。
所有构建产物与临时站点均写入 tempfile 临时目录，测试结束自动清理，绝不污染仓库。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

THEME_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_SITE = THEME_ROOT / "exampleSite"
PALETTES_DIR = THEME_ROOT / "assets" / "css" / "palettes"

def find_hugo() -> str:
    if os.environ.get("HUGO_BIN"):
        return os.environ["HUGO_BIN"]
    default_bin = Path("/root/Projects/ws-cactus-hugo/.tools/hugo/hugo")
    if default_bin.exists():
        return str(default_bin)
    found = shutil.which("hugo")
    if not found:
        raise RuntimeError("找不到 Hugo 二进制，请设置 HUGO_BIN 环境变量")
    return found

HUGO_BIN = find_hugo()


def toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    raise TypeError(f"不支持的 TOML 值类型: {type(v)!r}")


def toml_fragment(data: dict, prefix: str = "") -> str:
    lines = []
    scalars = {k: v for k, v in data.items() if not isinstance(v, dict)}
    tables = {k: v for k, v in data.items() if isinstance(v, dict)}
    if prefix:
        lines.append(f"[{prefix}]")
    for k, v in scalars.items():
        lines.append(f"{k} = {toml_value(v)}")
    for k, v in tables.items():
        sub = f"{prefix}.{k}" if prefix else k
        frag = toml_fragment(v, sub)
        if frag:
            lines.append(frag)
    return "\n".join(lines) + "\n"


class LinkParser(HTMLParser):
    """收集 HTML 中的 href / src / srcset 引用。"""

    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if v is None:
                continue
            if k in ("href", "src", "action"):
                self.refs.append((tag, v))
            elif k == "srcset":
                for item in v.split(","):
                    url = item.strip().split(" ")[0]
                    if url:
                        self.refs.append((tag, url))


class ThemeBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._class_tmp = tempfile.TemporaryDirectory(prefix="cactus-theme-tests-")
        cls.class_root = Path(cls._class_tmp.name)
        cls.default_out = cls.class_root / "default-public"
        cls.run_hugo(cls.default_out, extra_args=["--printPathWarnings"])

    @classmethod
    def tearDownClass(cls) -> None:
        cls._class_tmp.cleanup()

    @classmethod
    def run_hugo(cls, out_dir: Path, overrides: dict | None = None,
                 base_url: str = "https://example.com/", extra_args: list[str] | None = None) -> str:
        cmd = [
            HUGO_BIN,
            "-s", str(EXAMPLE_SITE),
            "-d", str(out_dir),
            "--baseURL", base_url,
            "--themesDir", str(THEME_ROOT.parent),
            "--theme", THEME_ROOT.name,
            "--noBuildLock",
        ]
        cfg_files = [str(EXAMPLE_SITE / "hugo.toml")]
        tmp_override = None
        if overrides:
            tmp_override = out_dir.parent / f"override-{out_dir.name}.toml"
            tmp_override.parent.mkdir(parents=True, exist_ok=True)
            tmp_override.write_text(toml_fragment(overrides), encoding="utf-8")
            cfg_files.append(str(tmp_override))
        cmd += ["--config", ",".join(cfg_files)]
        if extra_args:
            cmd += extra_args
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            raise AssertionError(f"Hugo 构建失败 (rc={proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        return proc.stderr

    def build_tmp(self, overrides: dict | None = None, base_url: str = "https://example.com/",
                  mutate_site=None) -> Path:
        """在独立临时目录构建（可选修改站点文件副本），返回 public 目录。"""
        tmp = tempfile.TemporaryDirectory(prefix="cactus-variant-")
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        site_dir = EXAMPLE_SITE
        if mutate_site is not None:
            site_dir = root / "site"
            shutil.copytree(EXAMPLE_SITE, site_dir, ignore=shutil.ignore_patterns(".hugo_build.lock", "public", "resources"))
            mutate_site(site_dir)
        out = root / "public"
        if overrides or mutate_site is not None:
            # mutate_site 时同样使用副本配置
            if mutate_site is not None:
                cmd_overrides = overrides
                # 内联一次针对副本目录的构建以支持修改过的站点副本配置
                cmd = [
                    HUGO_BIN, "-s", str(site_dir), "-d", str(out),
                    "--baseURL", base_url,
                    "--themesDir", str(THEME_ROOT.parent), "--theme", THEME_ROOT.name,
                    "--noBuildLock", "--config", str(site_dir / "hugo.toml"),
                ]
                if cmd_overrides:
                    ov_file = root / "override.toml"
                    ov_file.write_text(toml_fragment(cmd_overrides), encoding="utf-8")
                    cmd[-1] += f",{ov_file}"
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                if proc.returncode != 0:
                    raise AssertionError(f"临时副本构建失败:\n{proc.stdout}\n{proc.stderr}")
            else:
                self.run_hugo(out, overrides=overrides, base_url=base_url)
        else:
            self.run_hugo(out, base_url=base_url)
        return out

    @staticmethod
    def read_html(pub: Path, rel: str) -> str:
        p = pub / rel
        if not p.exists():
            raise AssertionError(f"期望的 HTML 文件不存在: {p}")
        return p.read_text(encoding="utf-8")

    # 1. 默认构建成功且无路径警告
    def test_01_default_build_clean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run([
                HUGO_BIN, "-s", str(EXAMPLE_SITE), "-d", td,
                "--themesDir", str(THEME_ROOT.parent), "--theme", THEME_ROOT.name,
                "--noBuildLock", "--printPathWarnings",
            ], capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn("ERROR", proc.stderr)
            self.assertNotIn("WARN", proc.stderr, f"存在构建警告: {proc.stderr}")

    # 2. 四套配色分别构建且产出对应 CSS 变量值
    def test_02_four_color_schemes(self) -> None:
        expected_bg = {}
        for scheme in ("dark", "light", "classic", "white"):
            raw = (PALETTES_DIR / f"{scheme}.css").read_text(encoding="utf-8")
            m = re.search(r"--cactus-bg\s*:\s*([^;]+);", raw)
            self.assertIsNotNone(m)
            expected_bg[scheme] = m.group(1).strip()

        seen_bundles = set()
        for scheme, bg in expected_bg.items():
            with self.subTest(scheme=scheme):
                out = self.build_tmp(overrides={"params": {"colorscheme": scheme}})
                html = self.read_html(out, "index.html")
                href = re.search(r'<link rel="stylesheet" href="([^"]+)"', html).group(1)
                css_path = out / href.lstrip("/")
                css = css_path.read_text(encoding="utf-8")
                self.assertIn(f"--cactus-bg:{bg}", css.replace(" ", ""))
                seen_bundles.add(href)
        self.assertEqual(len(seen_bundles), 4, "四套配色应生成内容不同的 CSS 指纹文件")

    # 3. RTL 方向加载 rtl.css 并给 body 加 rtl 类
    def test_03_rtl_direction(self) -> None:
        out = self.build_tmp(overrides={"params": {"direction": "rtl"}})
        html = self.read_html(out, "index.html")
        body_tag = re.search(r"<body[^>]*>", html).group(0)
        self.assertIn("rtl", body_tag.split('class="')[1].split('"')[0].split())
        href = re.search(r'<link rel="stylesheet" href="([^"]+)"', html).group(1)
        css = (out / href.lstrip("/")).read_text(encoding="utf-8")
        self.assertIn("Vazir-Regular.woff2", css)

    # 4. 子路径部署链接完整性（0 死链）
    def test_04_subpath_link_integrity(self) -> None:
        base_url = "https://example.com/blog/sub/"
        out = self.build_tmp(base_url=base_url)
        broken = []
        checked = 0
        for html_file in out.rglob("*.html"):
            parser = LinkParser()
            parser.feed(html_file.read_text(encoding="utf-8"))
            page_url = urllib.parse.urljoin(
                base_url,
                str(html_file.relative_to(out).parent.as_posix()).replace(".", "") + "/",
            )
            for tag, ref in parser.refs:
                if ref.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:", "javascript:")) or ref.startswith("//"):
                    continue
                checked += 1
                # 先按页面 URL 解析相对路径（如 ../../demo/cover.jpg），再剥离子路径前缀
                resolved = urllib.parse.urljoin(page_url, ref)
                clean = urllib.parse.urlsplit(resolved).path
                clean = urllib.parse.unquote(clean)
                base_path = "/blog/sub"
                if clean == base_path:
                    rel = ""
                elif clean.startswith(base_path + "/"):
                    rel = clean[len(base_path) + 1:]
                else:
                    rel = clean.lstrip("/")
                target = out / rel
                candidates = [target, target / "index.html", out / (rel.rstrip("/") + ".html")]
                if not any(c.exists() for c in candidates):
                    broken.append(f"{html_file.relative_to(out)} -> {ref} (resolved rel={rel!r})")
        self.assertGreater(checked, 500, f"链接检查数量异常偏少: {checked}")
        self.assertEqual(broken, [], "发现死链:\n" + "\n".join(broken[:30]))

    # 5. searchindex.json 生成合法且收录非草稿文章
    def test_05_searchindex_json(self) -> None:
        pub = self.default_out
        raw = (pub / "searchindex.json").read_text(encoding="utf-8")
        data = json.loads(raw)
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 12)
        titles = [item["title"] for item in data]
        self.assertIn("你好，Cactus：在 Hugo 上重逢熟悉的绿洲", titles)
        self.assertFalse(any("未发布的草稿" in t for t in titles), "草稿文章不应进入搜索索引")
        for item in data:
            self.assertTrue(item["url"].startswith("/"))
            self.assertTrue(isinstance(item["content"], str) and len(item["content"]) > 0)
        en_data = json.loads((pub / "en" / "searchindex.json").read_text(encoding="utf-8"))
        self.assertTrue(any("Welcome to Cactus" in it["title"] for it in en_data))

    # 6. Post 与普通 Page 分流及外链文章
    def test_06_post_vs_page_routing(self) -> None:
        pub = self.default_out
        post = self.read_html(pub, "posts/long-showcase/index.html")
        for marker in ('id="header-post"', 'id="footer-post"', 'id="menu"', 'class="post h-entry"', 'class="posttitle p-name"'):
            self.assertIn(marker, post)
        self.assertNotIn('id="header"', post)  # 文章页按原版不渲染普通顶栏

        about = self.read_html(pub, "about/index.html")
        self.assertNotIn('id="header-post"', about)
        self.assertNotIn('id="footer-post"', about)
        self.assertIn('id="header"', about)

        home = self.read_html(pub, "index.html")
        self.assertRegex(home, r'<a[^>]*href="https://example\.com/blog/the-art-of-less"[^>]*target="_blank"[^>]*rel="noopener"')
        # 首页标题显示 Untitled 兜底逻辑 & 列表项结构
        self.assertIn('class="post-item"', home)

    # 7. 搜索/标签/分类特殊页结构与非空计数
    def test_07_search_tags_categories_pages(self) -> None:
        pub = self.default_out
        search = self.read_html(pub, "search/index.html")
        for marker in ('id="search"', 'id="search-input"', 'id="search-result"', 'class="search-no-result"', 'data-index-url="/searchindex.json"'):
            self.assertIn(marker, search)

        tags = self.read_html(pub, "tags/index.html")
        self.assertIn('id="tag-cloud"', tags)
        m = re.search(r'class="tag-cloud-title"[^>]*>(.*?)</div>', tags, re.S)
        self.assertIsNotNone(m)
        nums = re.findall(r"\d+", m.group(1))
        self.assertTrue(nums and int(nums[-1]) >= 10, f"标签计数异常: {m.group(1)!r}")
        self.assertIn("tag-cloud-tags", tags)

        cats = self.read_html(pub, "categories/index.html")
        self.assertIn('id="categories"', cats)
        mc = re.search(r'class="category-list-title"[^>]*>(.*?)</div>', cats, re.S)
        self.assertIsNotNone(mc)
        self.assertTrue(re.findall(r"\d+", mc.group(1)))
        self.assertGreater(cats.count("category-list-item"), 2)

    # 8. 404 页渲染 error_404 配置文案
    def test_08_error_404_page(self) -> None:
        html = self.read_html(self.default_out, "404.html")
        self.assertIn("404 Page Not Found", html)
        self.assertIn("temporarily unavailable", html)

    # 9. Chroma 服务端高亮与零行内事件 / 零第三方 JS、字体库
    def test_09_chroma_and_no_inline_handlers(self) -> None:
        pub = self.default_out
        post = self.read_html(pub, "posts/chroma-server-side/index.html")
        self.assertIn('class="highlight"', post)
        self.assertIn('lntable', post)
        self.assertRegex(post, r'<span class="(k|kd|nf)"')
        self.assertIn('class="lnt"', post)

        for html_file in pub.rglob("*.html"):
            text = html_file.read_text(encoding="utf-8")
            if 'http-equiv="refresh"' in text and len(text) < 1000:
                continue  # Hugo 默认语言重定向页
            for bad in ("onclick=", "onmouseover=", "onmouseout=", "window.prompt", "$("):
                self.assertNotIn(bad, text, f"{html_file.relative_to(pub)} 含有禁止内容 {bad}")
            for bad_attr in ("src=\"jquery", "src=\"/jquery", "font-awesome/css", "highlight.js"):
                if bad_attr == "highlight.js":
                    # 正文允许提及 highlight.js 名字，但不允许通过 <script src> 引入它
                    self.assertNotRegex(text, r'<script[^>]+src="[^"]*highlight', f"{html_file.relative_to(pub)} 引入了 highlight.js")
                else:
                    self.assertNotIn(bad_attr, text)
            for external_cdn in ("googletagmanager", "hm.baidu.com", "cloudflareinsights", "utteranc.es", ".disqus.com"):
                self.assertNotIn(external_cdn, text, f"默认关闭的第三方服务不应注入 {html_file}")

    # 10. CSS / JS 使用 Fingerprint + integrity 且为 min 产物
    def test_10_assets_fingerprint_integrity(self) -> None:
        pub = self.default_out
        html = self.read_html(pub, "index.html")
        css_m = re.search(r'<link rel="stylesheet" href="([^"]+\.min\.[^"]+\.css)" integrity="([^"]+)"', html)
        js_m = re.search(r'<script defer src="([^"]+\.min\.[^"]+\.js)" integrity="([^"]+)"', html)
        self.assertIsNotNone(css_m, "CSS 应带指纹与 integrity")
        self.assertIsNotNone(js_m, "JS 应带 defer 与 integrity")
        self.assertTrue(css_m.group(2).startswith("sha256-"))
        self.assertTrue(js_m.group(2).startswith("sha256-"))
        self.assertTrue((pub / css_m.group(1).lstrip("/")).exists())
        self.assertTrue((pub / js_m.group(1).lstrip("/")).exists())

    # 11. 中英文首页 i18n 渲染
    def test_11_i18n_zh_en(self) -> None:
        pub = self.default_out
        zh = self.read_html(pub, "index.html")
        en = self.read_html(pub, "en/index.html")
        self.assertIn("文章", zh)
        self.assertIn("在这里找到我", zh)
        self.assertIn("关于", zh)
        self.assertIn("Writing", en)
        self.assertIn("Find me on", en)
        self.assertIn("About", en)
        self.assertIn("Home", en)
        # 英文导航链接必须指向英文页面（不是中文 /about/）
        self.assertIn('href="/en/about/"', en)

    # 12. params.logo.grayout=false 移除 body 类
    def test_12_logo_grayout_toggle(self) -> None:
        default_html = self.read_html(self.default_out, "index.html")
        self.assertIn("logo-grayout", re.search(r"<body[^>]*>", default_html).group(0))
        out = self.build_tmp(overrides={"params": {"logo": {"grayout": False}}})
        off_html = self.read_html(out, "index.html")
        self.assertNotIn("logo-grayout", re.search(r"<body[^>]*>", off_html).group(0))

    # 13. show_all_posts=true 时分页正确生成
    def test_13_show_all_posts_pagination(self) -> None:
        out = self.build_tmp(overrides={
            "params": {"posts_overview": {"show_all_posts": True}},
            "pagination": {"pagerSize": 5},
        })
        home = self.read_html(out, "index.html")
        self.assertIn('class="pagination"', home)
        m = re.search(r'class="page-number">([^<]+)<', home)
        self.assertIsNotNone(m)
        self.assertIn("第 1 页", m.group(1))
        p2 = self.read_html(out, "page/2/index.html")
        self.assertIn("第 2 页", p2)

    # 14. 评论开关、MathJax 页面级开关与统计脚本开关
    def test_14_plugins_and_comments_toggles(self) -> None:
        def add_special_posts(site: Path) -> None:
            (site / "content" / "posts" / "no-comments.md").write_text(
                "---\ntitle: 关闭评论的测试文\ndate: 2026-10-01T10:00:00+08:00\ncomments: false\nmath: false\n---\n\n无评论测试。\n",
                encoding="utf-8",
            )

        overrides = {
            "params": {
                "disqus": {"enabled": True, "shortname": "cactus-demo"},
                "utterances": {"enabled": True, "repo": "example/cactus-comments", "issue_term": "pathname", "label": "Comment", "theme": "github-dark"},
                "mathjax": {"enabled": True},
                "google_analytics": {"enabled": True, "id": "G-EXAMPLE1"},
                "umami_analytics": {"enabled": True, "id": "umami-test-id", "host": "https://umami.example.com/", "script_name": "custom-umami.js"},
            }
        }
        out = self.build_tmp(overrides=overrides, mutate_site=add_special_posts)
        post = self.read_html(out, "posts/long-showcase/index.html")
        self.assertIn('id="disqus_thread"', post)
        self.assertIn('data-shortname="cactus-demo"', post)
        self.assertIn('id="utterances_thread"', post)
        self.assertIn('data-repo="example/cactus-comments"', post)
        self.assertIn('id="cactus-mathjax"', post)
        self.assertIn("googletagmanager.com/gtag/js?id=G-EXAMPLE1", post)
        self.assertIn('src="https://umami.example.com/custom-umami.js"', post)

        off = self.read_html(out, "posts/no-comments/index.html")
        self.assertNotIn('id="disqus_thread"', off)
        self.assertNotIn('id="utterances_thread"', off)
        self.assertNotIn('id="cactus-mathjax"', off)

    # 15. 社交链接标点枚举与 Projects 数据渲染
    def test_15_social_enum_and_projects(self) -> None:
        home = self.read_html(self.default_out, "index.html")
        about_m = re.search(r'<section id="about".*?</section>', home, re.S).group(0)
        self.assertIn('class="icon u-email"', about_m)
        self.assertIn('mailto:cactus@example.com', about_m)
        self.assertIn('rel="noopener me"', about_m)
        self.assertIn(" 和 ", about_m)
        inner = about_m[:about_m.rfind("</p>")].rstrip()
        self.assertTrue(inner.endswith("."), f"社交枚举末尾应以句号收尾: {inner[-60:]!r}")
        self.assertIn('id="projects"', home)
        self.assertEqual(home.count('class="project-item"'), 3)

    # 16. TOC 与 11 个原版分享平台
    def test_16_toc_and_share_platforms(self) -> None:
        post = self.read_html(self.default_out, "posts/long-showcase/index.html")
        self.assertIn('id="toc"', post)
        self.assertIn('id="toc-footer"', post)
        self.assertIn('class="toc-link"', post) if 'class="toc-link"' in post else self.assertIn('<a href="#', post)
        share_m = re.search(r'<div id="share"[^>]*>(.*?)</div>', post, re.S).group(1)
        self.assertEqual(share_m.count("<li>"), 11)
        for host in ("facebook.com", "twitter.com", "linkedin.com", "pinterest.com", "getpocket.com", "reddit.com",
                     "stumbleupon.com", "digg.com", "tumblr.com", "news.ycombinator.com", "mailto:"):
            self.assertIn(host, share_m)

    # 17. 归档按年份倒序分组
    def test_17_archive_year_grouping(self) -> None:
        out = self.build_tmp(overrides={"pagination": {"pagerSize": 30}})
        arch = self.read_html(out, "archives/index.html")
        years = re.findall(r'<li class="post-year"><h2>(\d{4})</h2></li>', arch)
        self.assertIn("2026", years)
        self.assertIn("2025", years)
        self.assertIn("2024", years)
        self.assertEqual(years, sorted(years, reverse=True), "年份应按倒序排列")
        self.assertIn("dt-published", arch)

    # 18. 站点自定义图标覆盖与高亮主题回退
    def test_18_custom_icon_and_highlight_fallback(self) -> None:
        def override_icon(site: Path) -> None:
            icon_dir = site / "assets" / "icons"
            icon_dir.mkdir(parents=True, exist_ok=True)
            (icon_dir / "github.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="5" fill="currentColor"/></svg>',
                encoding="utf-8",
            )

        out = self.build_tmp(
            overrides={"params": {"highlight": "not-a-real-theme"}},
            mutate_site=override_icon,
        )
        home = self.read_html(out, "index.html")
        self.assertIn('<circle cx="5" cy="5" r="5"', home, "站点 assets/icons/github.svg 应覆盖内置精灵图标")

        # 自定义高亮主题确实生效
        out2 = self.build_tmp(overrides={"params": {"highlight": "monokai"}})
        h2 = self.read_html(out2, "index.html")
        css_href = re.search(r'<link rel="stylesheet" href="([^"]+)"', h2).group(1)
        css2 = (out2 / css_href.lstrip("/")).read_text(encoding="utf-8")
        self.assertIn(".highlight", css2)

    # 19. 高亮配置非法时构建仍成功（warnf 回退不中断）
    def test_19_invalid_colorscheme_fallback(self) -> None:
        out = self.build_tmp(overrides={"params": {"colorscheme": "nonexistent-scheme"}})
        html = self.read_html(out, "index.html")
        self.assertIn("<html", html)

    # 20. Hexo 风格 params.nav（map 形式）兜底解析
    def test_20_hexo_nav_map_fallback(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="cactus-nav-map-")
        self.addCleanup(tmp.cleanup)
        site = Path(tmp.name) / "site"
        (site / "content" / "posts").mkdir(parents=True)
        (site / "content" / "archives").mkdir(parents=True)
        (site / "layouts").mkdir(parents=True)
        (site / "data").mkdir(parents=True)
        (site / "data" / "projects.yaml").write_text("[]\n", encoding="utf-8")
        cfg = f'''baseURL = "https://example.com/"
title = "Nav Test"
theme = "{THEME_ROOT.name}"
themesDir = {json.dumps(str(THEME_ROOT.parent))}
[markup.highlight]
noClasses = false
[params]
nav = {{ home = "/", about = "/about/", articles = "/archives/", projects = "https://github.com/example" }}
'''
        (site / "hugo.toml").write_text(cfg, encoding="utf-8")
        (site / "content" / "_index.md").write_text("---\ntitle: Home\n---\n", encoding="utf-8")
        (site / "content" / "about.md").write_text("---\ntitle: About\n---\nhi\n", encoding="utf-8")
        (site / "content" / "archives" / "_index.md").write_text("---\ntitle: Archives\ntype: archives\n---\n", encoding="utf-8")
        (site / "content" / "posts" / "p1.md").write_text("---\ntitle: P1\ndate: 2026-01-01\n---\n正文内容\n", encoding="utf-8")
        pub = Path(tmp.name) / "pub"
        proc = subprocess.run([HUGO_BIN, "-s", str(site), "-d", str(pub), "--noBuildLock"],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        html = (pub / "index.html").read_text(encoding="utf-8")
        nav_html = re.search(r'<div id="nav">(.*?)</div>\s*</header>', html, re.S).group(1)
        self.assertIn("Home", nav_html)
        self.assertIn("About", nav_html)
        self.assertIn("Projects", nav_html)
        self.assertLess(nav_html.index("Home"), nav_html.index("About"))
        self.assertLess(nav_html.index("About"), nav_html.index("Writing"))


    # 21. 全语法示例文章：搜索索引、Chroma 行号、TOC 目录与代码复制锚点
    def test_21_markdown_syntax_showcase(self) -> None:
        pub = self.default_out
        data = json.loads((pub / "searchindex.json").read_text(encoding="utf-8"))
        titles = [item["title"] for item in data]
        self.assertIn("Markdown 全语法示例 · 主题模板文", titles)
        hit = next(it for it in data if it["title"] == "Markdown 全语法示例 · 主题模板文")
        self.assertIn("markdown-syntax-showcase", hit["url"])

        html = self.read_html(pub, "posts/markdown-syntax-showcase/index.html")
        content = html.split('class="content e-content"', 1)[1].split('id="footer-post-container"', 1)[0]
        # .lnt 行号（Chroma 表格行号模式）与多语言高亮块
        self.assertIn('class="lnt"', content)
        self.assertGreaterEqual(content.count('class="lnt"'), 30)
        self.assertIn("lntable", content)
        self.assertGreaterEqual(content.count('class="highlight"'), 5)
        # 目录锚点：主题 toc.html 将 Hugo #TableOfContents 展开到 #toc / #toc-footer（避免重复 id）
        self.assertIn('id="toc"', html)
        self.assertIn('id="toc-footer"', html)
        toc_html = re.search(r'<div id="toc">(.*?)</div>', html, re.S).group(1)
        toc_anchors = re.findall(r'<a href="#([^"]+)"', toc_html)
        self.assertGreaterEqual(len(toc_anchors), 5)
        for anchor in toc_anchors:
            self.assertIn(f'id="{anchor}"', content)
        # .btn-copy 由打包后的 code-copy.js 在运行时挂载（静态 HTML 保持零内联脚本）
        script_src = re.search(r'<script defer src="([^"]+)"', html).group(1)
        js_text = (pub / script_src.lstrip("/")).read_text(encoding="utf-8")
        self.assertIn("btn-copy", js_text)
        # 常用 Markdown 元素锚点抽查
        for tag in ("h1", "h6", "table", "blockquote", "details", "summary", "abbr", "kbd", "del"):
            self.assertIn(f"<{tag}", content)
        self.assertIn('type="checkbox"', content)
        self.assertIn('class="footnote-ref"', content)
        # 示例页 math: true：默认 mathjax.enabled=false 时不注入外部脚本；开启后输出挂载节点
        self.assertNotIn('id="cactus-mathjax"', html)
        out_math = self.build_tmp(overrides={"params": {"mathjax": {"enabled": True}}})
        math_html = self.read_html(out_math, "posts/markdown-syntax-showcase/index.html")
        self.assertIn('id="cactus-mathjax"', math_html)

        # 行号修复回归保护：base.css 中 .lnt 不得再出现 inline-block / width:100% 横排规则
        base_css = (THEME_ROOT / "assets/css/highlight/base.css").read_text(encoding="utf-8")
        lnt_rule = re.search(r"\.highlight \.lnt\s*\{([^}]*)\}", base_css).group(1)
        self.assertNotIn("inline-block", lnt_rule)
        self.assertNotIn("width", lnt_rule)


if __name__ == "__main__":
    unittest.main(verbosity=2)

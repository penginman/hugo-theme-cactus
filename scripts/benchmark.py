#!/usr/bin/env python3
"""Cactus for Hugo 构建与静态资源字节基准脚本。

实测内容：
1. 在系统临时目录基于 exampleSite 生成 1,000 篇含代码块、标签、分类的文章，连续执行 3 次全新 Hugo 进程构建
   （每次清理输出目录、使用 time.perf_counter 计时），输出中位数毫秒数与每秒生成 HTML 页面数；
2. 统计本主题首页实际加载的压缩后 CSS / JS 字节与 woff2 字体字节（并附 gzip 后体积作参考）；
3. 与上游 Hexo Cactus 仓库 source/lib/ 下真实的 jquery、clipboard、font-awesome CSS/字体、justified-gallery
   文件大小对比。不虚构 Hexo 构建耗时（上游不含 highlight.js 客户端脚本，对比口径见输出说明）。

用法：
    python3 scripts/benchmark.py
    python3 scripts/benchmark.py --count 1000 --runs 3 --json /tmp/bench.json
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

THEME_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_SITE = THEME_ROOT / "exampleSite"
DEFAULT_HUGO = "/root/Projects/ws-cactus-hugo/.tools/hugo/hugo"
DEFAULT_REF = "/root/Projects/ws-cactus-hugo/reference/hexo-theme-cactus"


def find_hugo() -> str:
    if os.environ.get("HUGO_BIN"):
        return os.environ["HUGO_BIN"]
    if Path(DEFAULT_HUGO).exists():
        return DEFAULT_HUGO
    return shutil.which("hugo") or "hugo"


TAGS_POOL = ["Cactus", "Hugo", "CSS", "JavaScript", "Go", "Python", "性能优化", "静态站点",
             "设计美学", "极简主义", "博客", "写作", "前端工程", "构建工具", "响应式", "排版",
             "开源", "自动化", "测试", "基准测试"]
CATS_POOL = ["技术笔记", "前端", "生活随笔", "工具箱", "读书笔记", "性能"]


def make_post(i: int) -> str:
    year = 2021 + (i % 6)
    month = (i % 12) + 1
    day = (i % 27) + 1
    tags = [TAGS_POOL[i % len(TAGS_POOL)], TAGS_POOL[(i * 7) % len(TAGS_POOL)]]
    cat = CATS_POOL[i % len(CATS_POOL)]
    tag_lines = "\n".join(f'  - "{t}"' for t in tags)
    body = f"""---
title: "基准文章 {i:04d}：Cactus 静态构建与排版压力测试"
date: {year:04d}-{month:02d}-{day:02d}T10:00:00+08:00
tags:
{tag_lines}
categories: ["{cat}"]
---

这是用于衡量 Hugo 构建吞吐的合成文章第 **{i}** 篇。文章包含中文段落、Cactus 关键词、列表、引用与一段真实的 Go 代码块，模拟真实博客中长文的 Chroma 服务端高亮负担。

> 构建效率的对比必须来自真实测量，而不是纸面口号。

- 标签维度：{tags[0]}、{tags[1]}
- 分类维度：{cat}
- 正文填充：Hugo 使用 Go 模板并行渲染页面，服务端完成 Chroma 语法高亮，浏览器零解析成本。

```go
package bench

// Compute 演示一段带分支与字符串处理的代码
func Compute(items []int, prefix string) map[string]int {{
\tresult := make(map[string]int, len(items))
\tfor idx, value := range items {{
\t\tif value < 0 {{
\t\t\tcontinue
\t\t}}
\t\tkey := prefix + string(rune('a'+idx%26))
\t\tresult[key] = result[key] + value*idx
\t}}
\treturn result
}}
```
"""
    return body


def dir_bytes(root: Path) -> int:
    return sum(f.stat().st_size for f in root.rglob("*") if f.is_file())


def gz_size(p: Path) -> int:
    return len(gzip.compress(p.read_bytes(), compresslevel=9, mtime=0))


def run_benchmark(count: int, runs: int, ref_root: Path) -> dict:
    hugo = find_hugo()
    with tempfile.TemporaryDirectory(prefix="cactus-bench-") as td:
        tmp = Path(td)
        site = tmp / "site"
        shutil.copytree(EXAMPLE_SITE, site, ignore=shutil.ignore_patterns("public", "resources", ".hugo_build.lock"))
        posts_dir = site / "content" / "posts"
        if posts_dir.exists():
            shutil.rmtree(posts_dir)
        posts_dir.mkdir(parents=True)

        for i in range(1, count + 1):
            (posts_dir / f"bench-{i:04d}.md").write_text(make_post(i), encoding="utf-8")

        base_url = "https://example.com/bench/"
        times_ms = []
        page_counts = []
        out = tmp / "public"
        for run_idx in range(1, runs + 1):
            if out.exists():
                shutil.rmtree(out)
            cmd = [
                hugo, "-s", str(site), "-d", str(out),
                "--baseURL", base_url,
                "--themesDir", str(THEME_ROOT.parent), "--theme", THEME_ROOT.name,
                "--noBuildLock", "--quiet",
            ]
            t0 = time.perf_counter()
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            if proc.returncode != 0:
                raise RuntimeError(f"基准构建失败:\n{proc.stderr}\n{proc.stdout}")
            times_ms.append(round(elapsed_ms, 2))
            page_counts.append(sum(1 for _ in out.rglob("*.html")))

        median_ms = statistics.median(times_ms)
        median_pages = statistics.median(page_counts)
        pages_per_sec = round(median_pages / (median_ms / 1000.0), 1) if median_ms > 0 else 0

        # 静态资源字节（首页实际引用的单文件 CSS 与 JS + 正文使用的 woff2 字体）
        home_html = (out / "index.html").read_text(encoding="utf-8")
        css_rel = re.search(r'<link rel="stylesheet" href="([^"]+)"', home_html).group(1)
        js_rel = re.search(r'<script defer src="([^"]+)"', home_html).group(1)
        prefix = "/bench/"
        css_rel_clean = css_rel[len(prefix):] if css_rel.startswith(prefix) else css_rel.lstrip("/")
        js_rel_clean = js_rel[len(prefix):] if js_rel.startswith(prefix) else js_rel.lstrip("/")
        css_file = out / css_rel_clean
        js_file = out / js_rel_clean
        woff2_files = sorted((THEME_ROOT / "static" / "fonts").glob("MesloLGS-Regular.woff2"))

        cactus_assets = {
            "css_min_bytes": css_file.stat().st_size,
            "css_gzip_bytes": gz_size(css_file),
            "js_min_bytes": js_file.stat().st_size,
            "js_gzip_bytes": gz_size(js_file),
            "font_woff2_loaded_bytes": sum(f.stat().st_size for f in woff2_files),
            "font_woff2_all_theme_bytes": sum(
                f.stat().st_size for f in (THEME_ROOT / "static" / "fonts").glob("*.woff2")
            ),
        }
        cactus_assets["css_js_total_bytes"] = cactus_assets["css_min_bytes"] + cactus_assets["js_min_bytes"]
        cactus_assets["css_js_total_gzip_bytes"] = cactus_assets["css_gzip_bytes"] + cactus_assets["js_gzip_bytes"]
        cactus_assets["sprite_html_bytes"] = (THEME_ROOT / "layouts/partials/icons/sprite.html").stat().st_size
        cactus_assets["css_js_font_loaded_total_bytes"] = (
            cactus_assets["css_js_total_bytes"] + cactus_assets["font_woff2_loaded_bytes"]
        )
        cactus_assets["css_js_font_loaded_total_gzip_bytes"] = (
            cactus_assets["css_gzip_bytes"] + cactus_assets["js_gzip_bytes"]
            + sum(gz_size(f) for f in woff2_files)
        )

        # 上游本地库文件真实字节统计
        upstream = {"available": False, "files": {}, "total_bytes": 0, "total_gzip_bytes": 0}
        lib = ref_root / "source" / "lib"
        if lib.exists():
            upstream["available"] = True
            rel_files = [
                ("jquery/jquery.min.js", "jQuery 核心"),
                ("clipboard/clipboard.min.js", "clipboard.js 复制库"),
                ("font-awesome/css/all.min.css", "Font Awesome CSS"),
                ("font-awesome/webfonts/fa-brands-400.woff2", "FA 品牌图标字体 woff2"),
                ("font-awesome/webfonts/fa-regular-400.woff2", "FA 常规图标字体 woff2"),
                ("font-awesome/webfonts/fa-solid-900.woff2", "FA 实心图标字体 woff2"),
                ("justified-gallery/js/jquery.justifiedGallery.min.js", "justifiedGallery JS"),
                ("justified-gallery/css/justifiedGallery.min.css", "justifiedGallery CSS"),
            ]
            total_b = 0
            total_gz = 0
            for rel, label in rel_files:
                f = lib / rel
                if f.exists():
                    b = f.stat().st_size
                    g = gz_size(f)
                    upstream["files"][rel] = {"label": label, "bytes": b, "gzip_bytes": g}
                    total_b += b
                    total_gz += g
            # 上游主题自身业务 JS（source/js/main.js + search.js）
            for js_rel_path, label in (("source/js/main.js", "上游主题 main.js（未压缩）"),
                                       ("source/js/search.js", "上游主题 search.js（未压缩）")):
                f = ref_root / js_rel_path
                if f.exists():
                    b = f.stat().st_size
                    g = gz_size(f)
                    upstream["files"][js_rel_path] = {"label": label, "bytes": b, "gzip_bytes": g}
                    total_b += b
                    total_gz += g
            css_js_files = {k: v for k, v in upstream["files"].items() if k.endswith(".js") or k.endswith(".css")}
            upstream["css_js_bytes"] = sum(v["bytes"] for v in css_js_files.values())
            upstream["css_js_gzip_bytes"] = sum(v["gzip_bytes"] for v in css_js_files.values())
            fa_font_files = [f for f in (lib / "font-awesome" / "webfonts").glob("fa-*.woff2") if "v4compatibility" not in f.name]
            upstream["fa_woff2_bytes"] = sum(f.stat().st_size for f in fa_font_files)
            # 上游原版字体为 Meslo LG Regular TTF（_fonts.styl 原版引用 TTF）
            ttf = lib / "meslo-LG" / "MesloLGS-Regular.ttf"
            upstream["meslo_ttf_bytes"] = ttf.stat().st_size if ttf.exists() else 0
            upstream["font_total_bytes"] = upstream["fa_woff2_bytes"] + upstream["meslo_ttf_bytes"]
            upstream["total_bytes"] = total_b
            upstream["total_gzip_bytes"] = total_gz

        result = {
            "post_count": count,
            "runs": runs,
            "run_times_ms": times_ms,
            "median_build_ms": round(median_ms, 2),
            "min_build_ms": min(times_ms),
            "max_build_ms": max(times_ms),
            "html_pages_written_median": int(median_pages),
            "pages_per_second": pages_per_sec,
            "public_total_bytes": dir_bytes(out),
            "cactus_assets": cactus_assets,
            "upstream_assets": upstream,
        }
        return result


def main() -> None:
    ap = argparse.ArgumentParser(description="Cactus Hugo 1000 篇构建与资源字节基准")
    ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--reference", type=Path, default=Path(DEFAULT_REF))
    ap.add_argument("--json", type=Path, default=None, help="可选：将结果写入 JSON 文件")
    args = ap.parse_args()

    res = run_benchmark(args.count, args.runs, args.reference)
    print("=" * 72)
    print(f"Hugo 构建基准：{res['post_count']} 篇文章（含代码块/标签/分类）× {res['runs']} 次全新进程构建")
    print("=" * 72)
    print(f"各次耗时 (ms): {res['run_times_ms']}  （每次清理目标目录全新生成）")
    print(f"中位耗时: {res['median_build_ms']:.2f} ms （范围 {res['min_build_ms']:.0f}–{res['max_build_ms']:.0f} ms）")
    print(f"中位生成 HTML 文件数: {res['html_pages_written_median']}，吞吐: {res['pages_per_second']:,.1f} 页/秒")

    ca = res["cactus_assets"]
    print("\n本主题单页静态资源（磁盘实测字节）：")
    print(f"  Minify 后 CSS: {ca['css_min_bytes']:,} B（gzip -9 约 {ca['css_gzip_bytes']:,} B）")
    print(f"  Minify 后 JS:  {ca['js_min_bytes']:,} B（gzip -9 约 {ca['js_gzip_bytes']:,} B）")
    print(f"  Meslo woff2:   {ca['font_woff2_loaded_bytes']:,} B（RTL 时另有 Vazir woff2；内联 SVG 精灵计入 HTML 另注）")

    up = res["upstream_assets"]
    if up["available"]:
        print("\n上游 Hexo Cactus 本地库逐项实测字节（source/lib/）：")
        for rel, info in up["files"].items():
            print(f"  {rel:52s} {info['bytes']:>9,} B  ({info['label']})")
        print(f"  上游上述全部 JS/CSS 与 3 个 FA woff2 合计: {up['total_bytes']:,} B（gzip 约 {up['total_gzip_bytes']:,} B）")
        print(f"  运行时字体相关 woff2 合计: {up['fa_woff2_bytes']:,} B；原版正文 Meslo TTF: {up['meslo_ttf_bytes']:,} B")
        ratio = up["css_js_bytes"] / max(ca["css_js_total_bytes"], 1)
        print(f"  同口径 CSS+JS 文件对比: 上游 {up['css_js_bytes']:,} B vs 本主题 {ca['css_js_total_bytes']:,} B"
              f"（缩减 {ratio:.2f} 倍；gzip 后 {up['css_js_gzip_bytes']:,} B vs {ca['css_js_total_gzip_bytes']:,} B）")
        print("  口径说明：上游未含 highlight.js 客户端高亮库（本主题已用服务端 Chroma 取代）；本主题内联 SVG 精灵")
        print(f"            在 HTML 中传输（源文件 {ca['sprite_html_bytes']:,} B），不计入 CSS 文件字节；不虚构 Hexo 构建耗时。")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nJSON 结果已写入: {args.json}")


if __name__ == "__main__":
    main()

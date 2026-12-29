#!/usr/bin/env python3
"""Sync pure-CSS palettes, highlight styles and fonts from an upstream Hexo Cactus repository.

Optional maintenance tool — theme users never need to run this to build their Hugo site.
Requires: Python 3.11+ with PyYAML and fontTools (+ brotli), Node.js + npm (used in a temp dir to run Stylus).

Usage:
    python3 scripts/sync_from_hexo.py --upstream /path/to/hexo-theme-cactus
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml

PALETTES = ['dark', 'light', 'classic', 'white']
HL_DEFAULT = {'dark': 'rainbow', 'white': 'atelier-cave-light', 'light': 'github', 'classic': 'github'}
HL_THEMES = [
    'rainbow', 'github', 'atelier-cave-light', 'monokai', 'monokai-sublime',
    'solarized-dark', 'solarized-light', 'tomorrow', 'tomorrow-night', 'tomorrow-night-blue',
    'tomorrow-night-bright', 'tomorrow-night-eighties', 'vs', 'xcode', 'zenburn',
    'hybrid', 'gruvbox-dark', 'paraiso-dark', 'paraiso-light', 'ascetic',
]

VAR_MAP = [
    ('bg', 'bg', '$color-background'),
    ('bg_code', 'bg-code', '$color-background-code'),
    ('fm1', 'fm1', '$color-footer-mobile-1'),
    ('fm2', 'fm2', '$color-footer-mobile-2'),
    ('border', 'border', '$color-border'),
    ('scrollbar', 'scrollbar', '$color-scrollbar'),
    ('meta', 'meta', '$color-meta'),
    ('meta_code', 'meta-code', '$color-meta-code'),
    ('link', 'link', '$color-link'),
    ('text', 'text', '$color-text'),
    ('accent_1', 'accent-1', '$color-accent-1'),
    ('accent_2', 'accent-2', '$color-accent-2'),
    ('accent_3', 'accent-3', '$color-accent-3'),
    ('quote', 'quote', '$color-quote'),
]

# highlight.js token name → Chroma CSS classes
CHROMA_TOKENS = {
    'comment': ['c', 'c1', 'cm', 'cs'], 'quote': ['cm'],
    'keyword': ['k', 'kd', 'kg', 'kp', 'kr'], 'selector-tag': ['nt'],
    'literal': ['kc', 'ld'], 'type': ['kt'], 'addition': ['gi'],
    'number': ['m', 'mf', 'mh', 'mi', 'mo', 'il'], 'selector-attr': ['na'], 'selector-pseudo': ['na'],
    'string': ['s', 's1', 's2', 'sb', 'sc', 'sd', 'sh', 'ss'], 'doctag': ['cs', 'cp'], 'regexp': ['sr'],
    'title': ['nf'], 'name': ['na', 'nt'], 'section': ['ms'], 'built_in': ['nb'], 'builtin-name': ['nb', 'bp'],
    'params': ['n'], 'attr': ['na'], 'attribute': ['na'], 'variable': ['nv'], 'template-variable': ['nv'],
    'tag': ['nt'], 'symbol': ['no'], 'bullet': ['w'], 'link': ['sx'], 'formula': ['m'], 'meta': ['cp'],
    'meta-keyword': ['cp'], 'meta-string': ['s'], 'deletion': ['gd'], 'emphasis': ['em'], 'strong': ['strong'],
    'code': ['n'], 'operator': ['o'], 'punctuation': ['p'], 'subst': ['no'], 'property': ['py'],
    'selector-id': ['nn'], 'selector-class': ['nc'],
}

STYLUS_JS = r"""
const stylus = require('stylus');
const fs = require('fs');
const path = require('path');
const entry = process.argv[1];
const params = JSON.parse(process.argv[2]);
const src = fs.readFileSync(entry, 'utf8');
stylus(src)
  .set('filename', entry)
  .set('paths', [path.dirname(entry), process.argv[3]])
  .define('hexo-config', (keyNode) => {
    const key = keyNode && keyNode.string !== undefined ? keyNode.string : String(keyNode);
    const v = key.split('.').reduce((o, k) => (o && typeof o === 'object' ? o[k] : undefined), params);
    if (v === undefined || v === null || v === false) return new stylus.nodes.Boolean(false);
    if (v === true) return new stylus.nodes.Boolean(true);
    if (typeof v === 'number') return new stylus.nodes.Unit(v);
    return new stylus.nodes.String(String(v));
  })
  .render((err, css) => { if (err) { console.error(err.message); process.exit(1); } process.stdout.write(css); });
"""


class Syncer:
    def __init__(self, upstream: Path, theme_root: Path) -> None:
        self.up = upstream.resolve()
        self.theme = theme_root.resolve()
        self.node_modules = self._ensure_stylus()

    def _ensure_stylus(self) -> Path:
        """在系统临时目录安装 Stylus，绝不在主题仓库留下 node_modules 或 package.json。"""
        import atexit
        tmp_dir = tempfile.mkdtemp(prefix='cactus-stylus-')
        atexit.register(shutil.rmtree, tmp_dir, True)
        env = dict(os.environ, PATH='/root/.hermes/tools/node-26.15.1-linux-x64/bin:' + os.environ.get('PATH', ''))
        subprocess.run(['npm', 'install', '--no-save', '--no-package-lock', '--no-audit', '--no-fund', 'stylus@0.64.0'],
                       cwd=tmp_dir, env=env, check=True, capture_output=True, text=True)
        return Path(tmp_dir) / 'node_modules' 

    def _node_env(self) -> dict:
        return dict(os.environ, NODE_PATH=str(self.node_modules), PATH='/root/.hermes/tools/node-26.15.1-linux-x64/bin:' + os.environ.get('PATH', ''))

    def compile_stylus(self, entry_file: Path, css_root: Path, params: dict) -> str:
        r = subprocess.run(['node', '-e', STYLUS_JS, str(entry_file), json.dumps(params), str(css_root)],
                           env=self._node_env(), capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise RuntimeError(r.stderr[-1200:])
        return r.stdout

    def compile_style(self, params: dict, transform=None) -> str:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            shadow = Path(td) / 'css'
            shutil.copytree(self.up / 'source/css', shadow)
            if transform:
                for f in shadow.rglob('*.styl'):
                    f.write_text(transform(f.read_text(encoding='utf-8'), f), encoding='utf-8')
            return self.compile_stylus(shadow / 'style.styl', shadow, params)

    def build(self) -> None:
        theme = self.theme
        for d in ['assets/css/palettes', 'assets/css/highlight', 'static/fonts', 'static/images', 'i18n']:
            (theme / d).mkdir(parents=True, exist_ok=True)

        # Discover derived darken/lighten expressions
        all_styl = '\n'.join(p.read_text(encoding='utf-8') for p in (self.up / 'source/css').rglob('*.styl')
                             if '_colors' not in p.parts and '_highlight' not in p.parts)
        derived_exprs = sorted(set(re.findall(r'(?:darken|lighten)\(\s*\$color-[a-z0-9-]+\s*,\s*\d+%\s*\)', all_styl)))
        derived_keys = [f'--cactus-derived-{i}' for i in range(len(derived_exprs))]

        palette_vals: dict[str, dict] = {}
        for p in PALETTES:
            pal_styl = (self.up / f'source/css/_colors/{p}.styl').read_text(encoding='utf-8')
            probe_css = pal_styl + '\n' + '\n'.join(f'._p_{k}\n  color: {v}' for k, _, v in VAR_MAP) + '\n' + \
                '\n'.join(f'._d_{i}\n  color: {expr}' for i, expr in enumerate(derived_exprs)) + '\n'
            cfg = {'page_width': 48, 'colorscheme': p, 'highlight': HL_DEFAULT[p], 'logo': {'width': 50, 'height': 50, 'grayout': True}}
            with tempfile.TemporaryDirectory() as td:
                pf = Path(td) / 'probe.styl'
                pf.write_text(probe_css, encoding='utf-8')
                pcss = self.compile_stylus(pf, self.up / 'source/css', cfg)
            vals = {}
            for css_key, _, _ in VAR_MAP:
                m = re.search(rf'\._p_{css_key}\s*\{{[^}}]*?color:\s*([^;\n}}]+)', pcss)
                vals[css_key] = m.group(1).strip()
            for i, dk in enumerate(derived_keys):
                m = re.search(rf'\._d_{i}\s*\{{[^}}]*?color:\s*([^;\n}}]+)', pcss)
                vals[dk] = m.group(1).strip()
            full_css = self.compile_style(cfg)
            m_bg = re.search(r'\.highlight\s*\{[^}]*?background:\s*([^;\n}]+)', full_css)
            m_fg = re.search(r'\.highlight\s*\{[^}]*?color:\s*([^;\n}]+)', full_css)
            vals['highlight_bg'] = m_bg.group(1).strip() if m_bg else vals['bg']
            vals['highlight_fg'] = m_fg.group(1).strip() if m_fg else vals['text']
            palette_vals[p] = vals

        pal_vars_lines = [f'{sv} = unquote("var(--cactus-{vn})")' for _, vn, sv in VAR_MAP]
        pal_vars_lines.append('$highlight-bg = unquote("var(--cactus-highlight-bg)")')
        pal_vars_lines.append('$highlight-fg = unquote("var(--cactus-highlight-fg)")')
        var_pal_styl = '\n'.join(pal_vars_lines) + '\n'
        cfg_dark = {'page_width': 48, 'colorscheme': 'dark', 'highlight': 'none', 'logo': {'width': 50, 'height': 50, 'grayout': True}}

        def var_transform(txt: str, fp: Path) -> str:
            for expr, dk in zip(derived_exprs, derived_keys):
                txt = txt.replace(expr, f'unquote("var({dk})")')
            txt = re.sub(r'@import\s+"_highlight/"\s*\+\s*\$highlight', '', txt)
            if fp.name == 'style.styl':
                txt = txt.replace('@import "_colors/" + $colors', var_pal_styl)
            return txt

        main_raw = self.compile_style(cfg_dark, var_transform)

        def sub_logo(m: re.Match) -> str:
            b = m.group(0)
            b = b.replace('width: 50px', 'width: var(--cactus-logo-w, 50px)')
            b = b.replace('height: 50px', 'height: var(--cactus-logo-h, 50px)')
            b = b.replace('background-size: 50px 50px', 'background-size: var(--cactus-logo-w, 50px) var(--cactus-logo-h, 50px)')
            return b

        main_css = re.sub(r'#header #logo\s*\{[^}]*\}', sub_logo, main_raw)
        main_css = re.sub(r'(#header #title\s*\{[^}]*?min-height:\s*)50px', r'\1var(--cactus-logo-h, 50px)', main_css)
        main_css = re.sub(r'(\n\s*(?:-webkit-)?filter:\s*grayscale\(100%\);)', '', main_css)
        grayout_css = """/* Logo 悬停恢复彩色（params.logo.grayout 开启时在 <body> 加 .logo-grayout 类） */
body.logo-grayout #header #logo {
  filter: grayscale(100%);
  -webkit-filter: grayscale(100%);
}
body.logo-grayout #header:hover #logo {
  filter: none;
  -webkit-filter: none;
}
"""
        main_css = re.sub(r'url\(["\']?([^"\')]*MesloLGS-Regular\.ttf)["\']?\)\s*format\("truetype"\)',
                          'url("../fonts/MesloLGS-Regular.woff2") format("woff2"), url("../fonts/MesloLGS-Regular.ttf") format("truetype")', main_css)
        main_css = re.sub(r'(\.max-width\s*\{\s*max-width:\s*)48rem', r'\1var(--cactus-page-width, 48rem)', main_css)
        header = """/*
 * Cactus for Hugo — 主样式表（main.css）
 * 源自 Hexo Cactus 官方 Stylus 编译产物（MIT License，probberechts/hexo-theme-cactus）。
 *
 * 设计哲学：
 *   1. 布局与动效只维护这一份纯 CSS；配色只是 palettes/*.css 中的 CSS 变量表；
 *   2. 颜色、页宽（--cactus-page-width）、Logo 尺寸（--cactus-logo-w/h）由 params 注入；
 *   3. 无需 Sass/Stylus/Node，直接编辑本文件，Hugo 构建时自动压缩与指纹。
 */
"""
        (theme / 'assets/css/main.css').write_text(header + grayout_css + '\n' + main_css, encoding='utf-8')

        for p in PALETTES:
            lines = [f'/* Cactus 配色方案：{p}（对应 Hexo Cactus _colors/{p}.styl） */', ':root {']
            for css_key, var_name, _ in VAR_MAP:
                lines.append(f'  --cactus-{var_name}: {palette_vals[p][css_key]};')
            for dk in derived_keys:
                lines.append(f'  {dk}: {palette_vals[p][dk]};')
            lines.append(f'  --cactus-highlight-bg: {palette_vals[p]["highlight_bg"]};')
            lines.append(f'  --cactus-highlight-fg: {palette_vals[p]["highlight_fg"]};')
            lines.append('}')
            (theme / f'assets/css/palettes/{p}.css').write_text('\n'.join(lines) + '\n', encoding='utf-8')

        # RTL CSS
        rtl_styl = (self.up / 'source/css/rtl.styl').read_text(encoding='utf-8')
        rtl_body = rtl_styl[rtl_styl.index('.rtl\n'):]
        fontfaces = (
            '@font-face\n  font-family: Vazir\n  src: url("../fonts/Vazir-Regular.woff2") format("woff2")\n  font-weight: normal\n  font-display: swap\n\n'
            '@font-face\n  font-family: Vazir\n  src: url("../fonts/Vazir-Bold.woff2") format("woff2")\n  font-weight: bold\n  font-display: swap\n\n'
            '@font-face\n  font-family: Vazir\n  src: url("../fonts/Vazir-Light.woff2") format("woff2")\n  font-weight: 300\n  font-display: swap\n\n'
        )
        with tempfile.TemporaryDirectory() as td:
            tf = Path(td) / 'rtl.styl'
            tf.write_text(fontfaces + rtl_body, encoding='utf-8')
            rtl_css = self.compile_stylus(tf, self.up / 'source/css', {'page_width': 48})
        (theme / 'assets/css/rtl.css').write_text('/* Cactus RTL 样式（源自上游 rtl.styl，修正上游缺失的 Vazir-Regular.woff2 文件名） */\n' + rtl_css, encoding='utf-8')

        # 高亮容器基础布局（取上游 _highlight/index.styl 中 @import 之前的通用容器规则）
        idx_styl = (self.up / 'source/css/_highlight/index.styl').read_text(encoding='utf-8')
        idx_head = idx_styl[:idx_styl.index('@import')]
        with tempfile.TemporaryDirectory() as td:
            tf = Path(td) / 'hlbase.styl'
            idx_rhs = idx_head.replace('font-size: font-size', 'font-size: 14px').replace('line-height: font-size * line-height', 'line-height: 24px')
            tf.write_text(idx_rhs, encoding='utf-8')
            hl_base = self.compile_stylus(tf, self.up / 'source/css', {'page_width': 48}).replace('font-family: font-mono', 'font-family: "Menlo", "Meslo LG", monospace')
        # 兼容 Chroma 表格行号列（td.lntd:first-child pre），复用原版 .gutter pre 右对齐样式
        hl_base = hl_base.replace('.highlight .gutter pre {', '.highlight .gutter pre,\n.highlight .lntable td.lntd:first-child pre {', 1)
        hl_base += """
/* Hugo Chroma 表格结构适配（与原版 Hexo 高亮表格间距一致） */
.highlight .lntable { border-collapse: collapse; width: auto; margin: 0; }
.highlight .lntable td.lntd { border: none; padding: 0; vertical-align: top; }
.highlight .lntable td.lntd:last-child { padding-left: 20px; }
.highlight pre.chroma { margin: 0; padding: 0; background: transparent; }
/* 行号保持内联，靠 <pre> 内的换行符自然逐行竖排，与右侧 .line 一一对齐 */
.highlight .lnt { display: inline; }
"""
        (theme / 'assets/css/highlight/base.css').write_text(hl_base, encoding='utf-8')

        # 高亮主题映射到 Chroma
        for hl in HL_THEMES:
            styl_path = self.up / f'source/css/_highlight/{hl}.styl'
            if not styl_path.exists():
                continue
            raw = self.compile_stylus(styl_path, self.up / 'source/css', {'page_width': 48, 'highlight': hl})
            raw = re.sub(r'/\*.*?\*/', '', raw, flags=re.S)
            out_blocks = []
            for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', raw):
                sel = re.sub(r'\s+', ' ', m.group(1)).strip()
                decls = [d.strip() for d in m.group(2).split(';') if d.strip()]
                new_sels: list[str] = []
                for item in sel.split(','):
                    item = item.strip()
                    mm = re.search(r'\.code\s+(.*)$', item)
                    token_part = mm.group(1) if mm else ''
                    classes = re.findall(r'\.([a-zA-Z_-][a-zA-Z0-9_-]*)', token_part)
                    if not classes:
                        continue
                    ps = re.search(r'(\:{1,2}[a-zA-Z-]+.*)$', token_part)
                    suffix = ps.group(1) if ps else ''
                    groups = [CHROMA_TOKENS.get(c, [c]) for c in classes]
                    combos = ['']
                    for g in groups:
                        combos = [f'{pre} .{cls}' for pre in combos for cls in g][:32]
                    for c in combos:
                        s = '.highlight ' + c.strip() + suffix
                        if s not in new_sels:
                            new_sels.append(s)
                if new_sels:
                    out_blocks.append(f"{', '.join(new_sels)} {{\n" + ''.join(f'  {d};\n' for d in decls) + '}')
            body = f'/* 代码高亮主题：{hl}（源自 Hexo Cactus _highlight/{hl}.styl，1:1 映射到 Hugo Chroma 类名） */\n' + '\n'.join(out_blocks) + '\n'
            (theme / f'assets/css/highlight/{hl}.css').write_text(body, encoding='utf-8')

        # 字体与默认图片
        from fontTools.ttLib import TTFont
        tt = TTFont(str(self.up / 'source/lib/meslo-LG/MesloLGS-Regular.ttf'))
        tt.flavor = 'woff2'
        tt.save(str(theme / 'static/fonts/MesloLGS-Regular.woff2'))
        shutil.copy2(self.up / 'source/lib/meslo-LG/MesloLGS-Regular.ttf', theme / 'static/fonts/MesloLGS-Regular.ttf')
        for fn in ['Vazir-Regular.woff2', 'Vazir-Bold.woff2', 'Vazir-Light.woff2']:
            shutil.copy2(self.up / 'source/lib/vazir-font' / fn, theme / 'static/fonts' / fn)
        for img in ['logo.png', 'favicon.ico', 'favicon-192x192.png', 'apple-touch-icon.png']:
            shutil.copy2(self.up / 'source/images' / img, theme / 'static/images' / img)

        self.convert_i18n()
        print('Synced assets & 18 i18n files successfully. Remember to regenerate or check templates if upstream HTML changed.')

    def convert_i18n(self) -> None:
        mapping = {
            'default.yml': 'en.yaml', 'ar.yml': 'ar.yaml', 'ca.yml': 'ca.yaml', 'de.yml': 'de.yaml',
            'es.yml': 'es.yaml', 'fa.yml': 'fa.yaml', 'fr.yml': 'fr.yaml', 'it.yml': 'it.yaml',
            'kr.yml': 'ko.yaml', 'nl.yml': 'nl.yaml', 'pl.yml': 'pl.yaml', 'pt-br.yml': 'pt-BR.yaml',
            'ru.yml': 'ru.yaml', 'tr.yml': 'tr.yaml', 'ua.yml': 'uk.yaml', 'vi.yml': 'vi.yaml',
            'zh-CN.yml': 'zh-CN.yaml', 'zh-TW.yml': 'zh-TW.yaml',
        }

        def flatten(d: dict, prefix: str = '') -> dict:
            out: dict = {}
            for k, v in d.items():
                key = f'{prefix}.{k}' if prefix else str(k)
                if isinstance(v, dict):
                    out.update(flatten(v, key))
                else:
                    out[key] = v
            return out

        for src_name, dst_name in mapping.items():
            data = yaml.safe_load((self.up / 'languages' / src_name).read_text(encoding='utf-8')) or {}
            flat = flatten(data)
            (self.theme / 'i18n' / dst_name).write_text(
                '# Cactus i18n（译自 Hexo Cactus 官方 languages 文件）\n' + yaml.safe_dump(flat, allow_unicode=True, sort_keys=True, width=120),
                encoding='utf-8',
            )


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Sync CSS/fonts/i18n from upstream Hexo Cactus')
    ap.add_argument('--upstream', required=True, help='Path to hexo-theme-cactus repository')
    ap.add_argument('--theme-root', default=str(Path(__file__).resolve().parents[1]), help='Hugo theme root directory')
    args = ap.parse_args()
    Syncer(Path(args.upstream), Path(args.theme_root)).build()

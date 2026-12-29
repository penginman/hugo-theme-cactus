# Cactus for Hugo

A clean, responsive and minimal Hugo theme — **faithfully ported from [Hexo Cactus 3.0.0](https://github.com/probberechts/hexo-theme-cactus)** (by Pieter Robberechts, MIT).

Pure CSS + Go templates + dependency-free native JavaScript. No Node.js, no Sass/Tailwind, no jQuery, no Font Awesome font files, no highlight.js. Ships with 4 color schemes, RTL support, 18 languages, local JSON search, a zero-dependency justified photo gallery and server-side Chroma syntax highlighting.

[中文说明](README.zh-CN.md) · [维护手册（中文）](docs/MAINTAINING.md)

![Cactus dark screenshot](images/screenshot.png)

## Highlights

- **Pixel-faithful layout & DOM**: original Cactus CSS compiled to one `main.css` (0 selector-rule differences against upstream Stylus output across all 4 palettes); original `id`/`class` names preserved (`#header`, `#about`, `#writing`, `#projects`, `#header-post`, `#menu`, `#actions`, `#toc`, `#footer-post`, `.post-list`, `.tag-cloud` etc.).
- **4 color schemes**: `dark`, `light`, `classic`, `white` — each a tiny CSS custom-property table (`--cactus-*`), concatenated with layout at build time. Add your own palette in your site's `assets/css/palettes/` without touching the theme.
- **Original typography & images**: Meslo LG converted to compact WOFF2 (~157 KB vs 636 KB TTF, TTF fallback kept), Vazir WOFF2 for RTL, original Cactus logo and favicons, Gravatar logo/favicons with optional grayscale-to-color hover (`logo.grayout`).
- **Home page like Hexo**: Markdown description, `Find me on …` social links with exact `index.enum_comma` / `index.enum_and` / trailing `.` enumeration, `#writing` article list with optional tag cloud and pagination, `#projects` fed by `data/projects.yaml` (list or map).
- **Posts, archives & taxonomies**: post vs page separation (`post` h-entry with author/date/updated/category/tag; ordinary `page.ejs`-style pages for about/search/tags/categories), external-link posts (`link`), archive grouped by year (`<li class="post-year">`) with pagination and `sort_updated`, tag cloud (12–30px sized by post count, max 300) and category list pages, tag/category term pages.
- **Local search without plugins**: Hugo custom output format emits `searchindex.json`; native JS keeps the upstream `getAllCombinations` + rank + 100-character snippet algorithm, but builds DOM with `textContent` (zero XSS, safe for regex characters like `c++ (`).
- **Gallery, menus, TOC & code copy**:
  - Zero-dependency equal-height row gallery (`rowHeight: 140`, `margins: 4`, `lastRow: justify`) with `ResizeObserver` + load reflow.
  - Desktop/tablet sidebar (`≥1440px` initially open, 50/100px scroll thresholds via `requestAnimationFrame` + passive listeners) and mobile bottom bar (hide on scroll down / show on scroll up, mutually-exclusive subpanels).
  - Hugo `.TableOfContents` rendered in both desktop `#toc` and mobile `#toc-footer` with Cactus `toc-level-*` classes.
  - Code copy button with original `tooltipped tooltipped-sw` bubble and `copy_tip`/`copied` i18n labels; strips Chroma line numbers cleanly; Clipboard API with fallback.
  - All 11 original share targets preserved.
- **Inline SVG sprite (45 icons)**: Font Awesome Free 6.x paths (CC BY 4.0) + Simple Icons douban (CC0). Zero icon fonts, zero icon CSS. Site `assets/icons/<name>.svg` overrides any icon or adds new ones.
- **Comments, analytics, MathJax, SEO, i18n**: lazy-loaded Disqus & Utterances via IntersectionObserver; Google Analytics (gtag), Baidu, Cloudflare Web Analytics and Umami (only when `enabled`); MathJax v3 async loader; Open Graph, Twitter Cards, canonical, RSS `<link>`, custom safe `meta` tags and 404 page; 18 i18n YAML files; RTL auto-detection for `ar`/`fa`/`he`/`ur` as well as `direction = "rtl"`.
- **Build-time speed & caching**: Hugo Pipes `Concat` → `Minify` → `Fingerprint` for CSS and JS (SRI `integrity` included); `partialCached` for sprite, header, footer and the sorted post collection; Chroma highlighting done at build time.

## Requirements

- **Hugo ≥ 0.158.0** (developed and tested on `hugo v0.173.2` extended; no Sass needed so a standard Hugo build also works).
- No Node.js, npm or Go toolchain required to build a site.

## Quick Start

### 1. Try the example site immediately

From the repository root:

```bash
hugo -s exampleSite server
```

Open the printed local URL (default `http://localhost:1313/`). The example site is bilingual (`zh-CN` at `/` and `en` at `/en/`) and includes gallery images, an external-link post, updated-date posts and a long showcase post.

### 2. Install into an existing Hugo site

Clone (or copy) this repository to `themes/hugo-theme-cactus`:

```bash
git clone <your-repo-url> themes/hugo-theme-cactus
```

Add the following to your site's `hugo.toml`. **Important:** Hugo only deep-merges `[params]` from a theme's own `hugo.toml` — `outputs`, `outputFormats`, `mediaTypes` and `markup` must be declared in *your site config*:

```toml
theme = "hugo-theme-cactus"

paginate = 10 # or [pagination] pagerSize = 10

[outputs]
  home = ["HTML", "RSS", "SEARCHINDEX"] # generates searchindex.json on the home output

[mediaTypes]
  [mediaTypes."application/vnd.cactus.search+json"]
    suffixes = ["json"]

[outputFormats]
  [outputFormats.SEARCHINDEX]
    mediaType = "application/vnd.cactus.search+json"
    baseName = "searchindex"
    isPlainText = true
    notAlternative = true

[markup]
  [markup.highlight]
    codeFences = true
    lineNumbers = false          # add {linenos=table} on individual fences to show line numbers
    lineNumbersInTable = true
    noClasses = false            # REQUIRED: Chroma must emit CSS classes
    wrapperClass = "highlight"
  [markup.tableOfContents]
    startLevel = 1
    endLevel = 4

[taxonomies]
  tag = "tags"
  category = "categories"

# Optional, only if you want a standalone content/tags.md or content/categories.md
# to own the /tags/ and /categories/ URLs themselves (term pages /tags/<tag>/ stay enabled):
disableKinds = ["taxonomy"]
```

Create your content structure:

```text
content/
├── posts/             # regular blog posts (.md)
├── archives/_index.md # front matter: title = "Archives", type = "archives"
├── about.md           # ordinary page
├── search.md          # front matter: title = "Search", type = "search", search = true
├── tags.md            # front matter: title = "Tags", type = "tags" (used with disableKinds = ["taxonomy"])
└── categories.md      # front matter: title = "Categories", type = "categories"
```

For bilingual/multilingual sites use Hugo's file suffix convention (`post.en.md`, `about.en.md`, `archives/_index.en.md`) together with `[languages.en]` (see `exampleSite/hugo.toml`).

## Configuration Reference (Hexo ↔ Hugo)

All keys live under `params` in your site `hugo.toml` unless marked as top-level/site settings. See `exampleSite/hugo.toml` for a fully commented configuration.

| Hexo Cactus `_config.yml` / `theme_config` | Hugo setting | Default | Notes |
| --- | --- | --- | --- |
| `theme_config.projects_url` / `projects_url` | `params.projects_url` | `""` (falls back to `/`) | Target of the `#projects` heading link |
| `direction` | `params.direction` | `"ltr"` | `"rtl"` adds `rtl` body class and concatenates `rtl.css` (Vazir fonts) |
| `nav` | `[[menus.main]]` or `params.nav` | — | Menu labels prefer `i18n "nav.<identifier>"`, falling back to menu `name`. `params.nav` accepts a map (`home = "/"`) or list (`{name, url}`) |
| `social_links` | `params.social_links` | — | List of `{icon, link, label}`. `icon = "mail"` maps to envelope (`u-email`), `"rss"` to RSS, others to brand icons (`u-url`, `rel="noopener me"`). `label` falls back to `icon` for `title`/`aria-label` |
| `tags_overview` | `params.tags_overview` | `false` | Show tag cloud and `index.most_recent` heading inside `#writing` |
| `posts_overview.show_all_posts` | `params.posts_overview.show_all_posts` | `false` | Show all posts with `.Paginate` pagination instead of `post_count` |
| `posts_overview.post_count` | `params.posts_overview.post_count` | `5` | Number of recent posts on the home page |
| `posts_overview.sort_updated` | `params.posts_overview.sort_updated` | `false` | Sort by `.Lastmod` and show `dt-updated` dates in the list |
| `archive.sort_updated` | `params.archive.sort_updated` | `false` | Archive year grouping by `.Lastmod` |
| `post.show_updated` | `params.post.show_updated` | `false` | On posts, render `(Updated: <time class="dt-updated">…)` when `lastmod` differs from `date` |
| `copyright.start_year` / `end_year` | `params.copyright.start_year` / `end_year` | `2016` / `0` | `end_year = 0` uses the current year; prints a single year when `start >= end` |
| `error_404.*` | `params.error_404.{enabled,title,description}` | enabled | Rendered in `layouts/404.html` |
| `logo.*` | `params.logo.{enabled,width,height,url,gravatar,grayout}` | 50×50 `/images/logo.png` | `width`/`height` feed `--cactus-logo-w/h`; `grayout` toggles body class `logo-grayout` |
| `favicon.{desktop,android,apple}.*` | `params.favicon.{desktop,android,apple}.{url,gravatar}` | original icons | `gravatar = true` uses Gravatar URL `?s=48` / `192` / `180` |
| `gravatar.{email,hash}` | `params.gravatar.{email,hash}` | empty | `hash` preferred, else MD5 of trimmed lowercase email |
| `highlight` | `params.highlight` | `""` (palette default) | One of 20 built-in highlight themes; unknown name warns and falls back safely |
| `colorscheme` | `params.colorscheme` | `"dark"` | `dark` / `light` / `classic` / `white` or a custom file in site `assets/css/palettes/` |
| `page_width` | `params.page_width` | `48` | Page max-width in `rem` (`--cactus-page-width`) |
| `date_format` (Hexo `date_format`) | `params.date_format` | `"Jan 2, 2006"` | Go layout string; also converts `YYYY-MM-DD` style tokens automatically |
| `rss` | `params.rss` | `true` | `true` links the site RSS output, a string links that URL, `false` omits `<link rel="alternate">` |
| `open_graph.{fb_app_id,fb_admins,twitter_id}` | `params.open_graph.*` | empty | Also emits OG title/description/type/url/image and Twitter card tags |
| `mathjax.enabled` | `params.mathjax.enabled` | `false` | Loads MathJax v3 (`tex-chtml.js`) async; supports `params.mathjax.src` override |
| `disqus.{enabled,shortname}` | `params.disqus.*` | `false` | Lazy-loaded into `#disqus_thread` |
| `utterances.*` | `params.utterances.{enabled,repo,issue_term,label,theme}` | `false` | Lazy-loaded into `#utterances_thread` with matching script attributes |
| `google_analytics.{enabled,id}` | `params.google_analytics.*` | `false` | Async `gtag.js` + external queue setup in bundled JS |
| `baidu_analytics.{enabled,id}` | `params.baidu_analytics.*` | `false` | Async `hm.js` script |
| `cloudflare_analytics.{enabled,id}` | `params.cloudflare_analytics.*` | `false` | Deferred `beacon.min.js` with `data-cf-beacon` token |
| `umami_analytics.{enabled,id,host,script_name}` | `params.umami_analytics.*` | `false` | Async/defer script with `data-website-id` |

### Front Matter Fields

| Field | Type | Effect |
| --- | --- | --- |
| `link` | string | External-link post: title in post lists points to this URL with `target="_blank" rel="noopener"` |
| `author` | string | Overrides `params.author` in post header `.author` |
| `date` / `lastmod` | date | Publish and updated timestamps (ISO 8601 `datetime` attributes) |
| `photos` | list | Array of image paths/URLs (or `{src, width, height}` maps); renders `.article-gallery` above post content |
| `comments` | bool | Defaults to `true` on posts. Set `comments: false` to suppress Disqus/Utterances containers for that page |
| `math` | bool | When `params.mathjax.enabled = true`, defaults to `true`; set `math: false` to skip MathJax on that page |
| `images` / `thumbnail` / `banner` | list / string | Open Graph / Twitter preview image (`thumbnail` or `banner` first, else first of `images`) |
| `type` | string | `search`, `tags`, `categories` for special pages; `archives` for the archives section |
| `search` | bool | `search: true` on a regular page also renders the search form (like upstream `page.search`) |
| `meta` | list of strings / maps | Custom `<meta>` tags: e.g. `'name="robots";content="index,follow"'` or `{name = "robots", content = "..."}` (only `name`/`property`/`http-equiv` + `content` emitted, HTML-escaped) |

## Customization Without Touching Theme Files

Hugo's asset and i18n mount precedence means files in your **site's** directories override same-named theme files.

### Custom color palette

Create `assets/css/palettes/sepia.css` **in your site** (not in the theme) defining the `--cactus-*` variables under `:root`, then set `params.colorscheme = "sepia"`. Variables: `--cactus-bg`, `--cactus-bg-code`, `--cactus-fm1`, `--cactus-fm2`, `--cactus-border`, `--cactus-scrollbar`, `--cactus-meta`, `--cactus-meta-code`, `--cactus-link`, `--cactus-text`, `--cactus-accent-1`, `--cactus-accent-2`, `--cactus-accent-3`, `--cactus-quote`, `--cactus-derived-0` … `--cactus-derived-4`, `--cactus-highlight-bg`, `--cactus-highlight-fg`. Copy any of `assets/css/palettes/dark.css` as a starting point. You can also add `assets/css/custom.css` in your site for extra rules — it is automatically concatenated into the bundle.

### Custom or overridden icons

Place `assets/icons/<name>.svg` **in your site**. The icon partial inlines it directly (wrapped in a 1em auto-sized `.icon-custom` span):

- Same name as a built-in icon (e.g. `assets/icons/github.svg`) → overrides that icon everywhere on your site.
- New name (e.g. `assets/icons/wechat.svg`) → use it immediately via `social_links: [{icon = "wechat", link = "…"}]` or in templates with `partial "icon.html" (dict "name" "wechat")`.

### Code highlight themes

Built-in 20 palettes in `assets/css/highlight/`:
`rainbow`, `github`, `atelier-cave-light`, `monokai`, `monokai-sublime`, `solarized-dark`, `solarized-light`, `tomorrow`, `tomorrow-night`, `tomorrow-night-blue`, `tomorrow-night-bright`, `tomorrow-night-eighties`, `vs`, `xcode`, `zenburn`, `hybrid`, `gruvbox-dark`, `paraiso-dark`, `paraiso-light`, `ascetic`.

Default mapping when `params.highlight` is empty: `dark` → `rainbow`, `white` → `atelier-cave-light`, `light`/`classic` → `github`. To add a new theme, drop `assets/css/highlight/mytheme.css` (Chroma classes like `.highlight .k { color: … }`) into your site and set `params.highlight = "mytheme"`.

### Built-in SVG icons (45)

`bars`, `chevron-up`, `chevron-left`, `chevron-right`, `share-alt` (`share-nodes` path), `list`, `angle-left`, `angle-right`, `envelope`, `rss`, `arrow-up`, `archive`, `tag`, `clone`, `github`, `twitter`, `x-twitter`, `facebook`, `linkedin`, `pinterest`, `get-pocket`, `reddit`, `stumbleupon`, `digg`, `tumblr`, `mastodon`, `telegram`, `instagram`, `youtube`, `weibo`, `zhihu`, `bilibili`, `douban`, `gitlab`, `npm`, `stack-overflow`, `medium`, `keybase`, `steam`, `discord`, `slack`, `docker`, `android`, `apple`, `hacker-news`.

## Performance (Measured, Not Slogans)

Measured with `python3 scripts/benchmark.py` on this build machine (Hugo v0.173.2 extended, 1,000 posts with Go code blocks, tags and categories, 3 fresh Hugo subprocess builds to a cleaned destination directory):

- **Median build time**: 2,715.95 ms (range 2,499–2,756 ms across 3 runs; 1,535 HTML pages written including tag/category term pages and archive pagination → 565.2 HTML pages/s). Using `partialCached` on the sorted post collection removed ~200k redundant per-paginator iterations.
- **CSS + JS file bytes (same scope)**: Cactus Hugo **40,221 B** minified (gzip ≈ 9,873 B) vs upstream Hexo Cactus **231,773 B** for jQuery + clipboard.js + Font Awesome CSS + justifiedGallery JS/CSS + upstream `main.js`/`search.js` (**5.76× smaller** raw, **6.56× smaller** gzipped). Upstream figures do **not** include highlight.js client library or its CSS, so the real browser-side difference is larger.
- **Fonts**: Meslo LG WOFF2 is **157,160 B** vs upstream TTF **636,152 B**; replacing three Font Awesome WOFF2 fonts (**283,092 B**) with an inline SVG sprite in HTML eliminates ~283 KB of font requests.

Benchmarks vary with CPU and disk; run `python3 scripts/benchmark.py` on your own hardware for reproducible local numbers.

## Tests & Benchmarks

```bash
# Build, link-integrity, palette, routing, i18n and security tests (stdlib unittest only)
python3 tests/test_theme.py

# Real Chromium interaction tests (single browser, sequential, always closed via finally)
/usr/bin/python3 tests/test_browser.py

# 1,000-post benchmark + asset byte comparison against upstream source/lib/
python3 scripts/benchmark.py
```

Environment overrides: `HUGO_BIN` (path to Hugo binary), `CHROMIUM_BIN` (default `/usr/bin/chromium`). Playwright Python package is required only for `tests/test_browser.py`.

## Upstream Sync & Maintenance

`python3 scripts/sync_from_hexo.py --upstream /path/to/hexo-theme-cactus` regenerates base CSS/palettes/highlight CSS/RTL/fonts/i18n from a newer Hexo Cactus checkout using Stylus in a temporary npm directory. It does **not** merge `.ejs` template logic changes — see [docs/MAINTAINING.md](docs/MAINTAINING.md) for the file-by-file mapping, diff commands and review checklist.

## License & Credits

- Theme code: **MIT License** (see [LICENSE](LICENSE)), including upstream copyright for Hexo Cactus by Pieter Robberechts.
- SVG icon paths: Font Awesome Free 6.x icons under **CC BY 4.0** (© Fonticons, Inc., https://fontawesome.com/license/free); `douban` icon from Simple Icons (**CC0 1.0**).
- Fonts: Meslo LG and Vazir — see upstream repositories for their respective open font licenses.

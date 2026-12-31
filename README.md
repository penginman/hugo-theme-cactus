# Cactus for Hugo

A clean, responsive, minimal Hugo theme — faithfully ported from [Hexo Cactus 3.0.0](https://github.com/probberechts/hexo-theme-cactus) (by Pieter Robberechts, MIT).

Pure CSS + Hugo Go templates + zero-dependency vanilla JavaScript. No Node.js build chain, no Sass/Tailwind, no jQuery, no icon fonts, and no client-side highlight.js. Comes with 4 color schemes, RTL support, 18 interface languages, local JSON search, a justified photo gallery, and build-time Chroma syntax highlighting.

[简体中文说明](README.zh-CN.md)

![Cactus dark color scheme screenshot](images/screenshot.png)

## Highlights

- **Faithful Cactus layout & typography**: original Cactus CSS layout with Meslo LG WOFF2 (plus TTF fallback), Vazir WOFF2 for RTL, original logo and favicons, and Gravatar logo/favicon support with optional grayscale-to-color hover (`logo.grayout`).
- **4 color schemes + live switcher**: `dark`, `light`, `classic`, `white` are bundled into one minified, fingerprinted stylesheet scoped by `data-cactus-theme`. A switcher button at the far right of the top navigation bar on non-post pages cycles `Dark → White → Light → Classic → Dark`, remembers the choice in `localStorage`, and restores it via an external synchronous script (`theme-init.js`) before paint (no FOUC, no inline JS). Post pages respect the saved scheme without showing the button. Set `params.theme_switcher = false` to disable it.
- **Clean home page**: Markdown bio in `#about` immediately followed by the latest post list in `#writing` (no `Writing` heading by default, and no tag cloud unless `tags_overview = true`), `post_count` items when not paginating, plus a `#projects` section fed by `data/projects.yaml`.
- **Posts, archives & taxonomies**: clear separation between blog posts (sidebar/TOC/share actions) and ordinary pages (`about`, search, tag cloud, categories); external-link posts (`link`); year-grouped archives with pagination; sized tag cloud (12–30px, up to 300 tags); tag and category term pages.
- **Local search, zero plugins**: Hugo custom output format emits `searchindex.json`; a vanilla-JS search builds results safely with `textContent`. Non-post top bars and the post action bar include a magnifier button that opens a search modal: results update live as you type (120 ms debounce; Enter or the **Search** button also works); close with **Esc**, the close button, or the backdrop. The standalone `/search/` page (`type = "search"`) remains available and still searches live as you type.
- **Posts experience**: Hugo `.TableOfContents` on desktop and mobile, one-click code copy (strips line numbers), 11 share targets, and an equal-height photo gallery (`photos` front matter).
- **48 inline SVG icons**: Font Awesome Free 6.x paths plus Simple Icons douban. Zero icon font files or icon CSS requests. Site-level `assets/icons/<name>.svg` overrides or extends them.
- **Optional integrations (all off by default)**: lazy-loaded Disqus, Utterances & Twikoo comments, Google Analytics, Baidu Analytics, Cloudflare Web Analytics, Umami, and MathJax v3. Built-in Open Graph, Twitter Cards, canonical URLs, RSS, and a custom 404 page.
- **Fast builds & delivery**: Hugo Pipes `Concat` → `Minify` → `Fingerprint` for CSS and JS (with SRI `integrity`), cached partials, server-side Chroma highlighting, and RTL auto-detection for `ar`, `fa`, `he`, and `ur`.

## Requirements

- **Hugo ≥ 0.166.0** (declared in `theme.toml` as `min_version = "0.166.0"`). Both **extended** and **standard** editions work — the theme uses pure CSS and Hugo's built-in Chroma highlighter, with no Sass/SCSS pipeline. Developed and tested on `hugo v0.173.2` extended, and verified on `hugo v0.166.0` standard.
  - Why ≥ 0.166.0: theme partials use `return <value>` inside `{{ partial … }}` templates, which Hugo supports from v0.166.0.
- **To build your site**: no Node.js, npm, Python, or Sass is needed.
- **Method 1 (Hugo Modules) only**: Hugo Modules commands such as `hugo mod init` and `hugo mod get` invoke the Go toolchain and `git`, so **Go ≥ 1.12 and git must be installed on the machine that fetches the module** (Go is not needed afterwards if you vendor the module or use the `themes/` methods). If your build machine has no Go, use Method 2 or Method 3, or run `hugo mod vendor` once and commit `_vendor`.

## Installation

> **Repo URL placeholder:** the examples below use `github.com/penginman/hugo-theme-cactus` (`penginman/hugo-theme-cactus`). Replace `penginman/hugo-theme-cactus` with the actual GitHub owner and repository name once the repository is published. If you clone into `themes/cactus` instead of `themes/hugo-theme-cactus`, set `theme = "cactus"` in your site config accordingly.

### Method 1: Hugo Modules (recommended for Hugo Modules sites)

Run inside your Hugo site's root directory (requires Go and git on that machine):

```bash
# Only needed once if your site does not already have go.mod:
hugo mod init github.com/your-username/your-site

hugo mod get -u github.com/penginman/hugo-theme-cactus
```

Add the module import to your site's `hugo.toml` (do **not** set `theme = …` at the same time — `module.imports` replaces `theme`):

```toml
[module]
  [[module.imports]]
    path = "github.com/penginman/hugo-theme-cactus"
```

Optional: vendor the theme into `_vendor` so future builds do not need Go or network access:

```bash
hugo mod vendor
```

### Method 2: Git clone into `themes/` (classic, works everywhere)

From your Hugo site's root directory:

```bash
git clone https://github.com/penginman/hugo-theme-cactus.git themes/hugo-theme-cactus
```

Then set `theme = "hugo-theme-cactus"` in your site's `hugo.toml` (see Quick Start below). To update later: `git -C themes/hugo-theme-cactus pull`.

### Method 3: Download release or ZIP manually

1. Download a release archive or the repository ZIP from `https://github.com/penginman/hugo-theme-cactus` (or your fork's Code → Download ZIP).
2. Unzip it and move the extracted folder to `themes/hugo-theme-cactus` inside your Hugo site, so that `themes/hugo-theme-cactus/theme.toml` exists.
3. Set `theme = "hugo-theme-cactus"` in your site's `hugo.toml`.

## Quick Start

### Try the bundled example site

Clone or download this repository so the theme folder is named `hugo-theme-cactus` (the example site's `hugo.toml` uses `themesDir = "../.."` and `theme = "hugo-theme-cactus"`, i.e. it expects `<parent-dir>/hugo-theme-cactus/exampleSite`), then run from the repository root:

```bash
git clone https://github.com/penginman/hugo-theme-cactus.git hugo-theme-cactus
cd hugo-theme-cactus
hugo -s exampleSite server -D
```

Open the printed local URL (default `http://localhost:1313/`). The example site is bilingual (`zh-CN` at `/` and `en` at `/en/`) and demonstrates posts, archives, search, tags, categories, a photo gallery, an external-link post, and a full Markdown syntax showcase. If your folder is named differently, point Hugo at its parent directory and folder name explicitly, e.g. `hugo -s exampleSite server -D --themesDir .. --theme .` (or `--themesDir <parent-of-theme> --theme <theme-folder-name>`).

### Configure an existing Hugo site

Create a new site if needed (`hugo new site my-blog --format toml`, then `cd my-blog`) and install the theme by one of the three methods above.

**Important — Hugo does not merge these blocks from the theme's `hugo.toml`.** Hugo automatically deep-merges only `[params]` from a theme's `hugo.toml`. `outputs`, `outputFormats`, `mediaTypes`, and `markup` are **site-level settings** and must be written into **your site's own `hugo.toml`** (or `hugo.yaml` equivalent). Without `SEARCHINDEX` in `outputs.home` and `noClasses = false` in `markup.highlight`, local search and server-side code highlighting colors will not work.

Copy this block into your site's `hugo.toml` (if `baseURL`, `theme`, or `paginate` already exist in the file, update the existing lines instead of duplicating them; for `theme`, use `"hugo-theme-cactus"` for `themes/` installs, or omit `theme` when using Hugo Modules):

```toml
baseURL = "https://example.com/"
theme = "hugo-theme-cactus" # omit when installing via Hugo Modules [module.imports]

# Pagination size (or [pagination] pagerSize = 10)
paginate = 10

# 1. Local search index output (required for searchindex.json)
[outputs]
  home = ["HTML", "RSS", "SEARCHINDEX"]

[mediaTypes]
  [mediaTypes."application/vnd.cactus.search+json"]
    suffixes = ["json"]

[outputFormats]
  [outputFormats.SEARCHINDEX]
    mediaType = "application/vnd.cactus.search+json"
    baseName = "searchindex"
    isPlainText = true
    notAlternative = true

# 2. Chroma server-side highlighting & TOC (required for colored code blocks)
[markup]
  [markup.highlight]
    codeFences = true
    lineNumbers = false          # add {linenos=table} on individual code fences to show line numbers
    lineNumbersInTable = true
    noClasses = false            # REQUIRED: emit CSS classes so Cactus highlight themes apply
    style = "monokai"             # fallback inline style token (CSS classes come from params.highlight)
    tabWidth = 4
    wrapperClass = "highlight"
  [markup.tableOfContents]
    startLevel = 1
    endLevel = 4
  [markup.goldmark.renderer]
    unsafe = true                # optional: allow raw HTML in Markdown (useful when migrating from Hexo)

# 3. Taxonomies & special-page routing
[taxonomies]
  tag = "tags"
  category = "categories"

# Recommended when using content/tags.md and content/categories.md as the Cactus tag-cloud and category pages
# (avoids /tags/ and /categories/ colliding with Hugo's default taxonomy list pages; /tags/<tag>/ term pages still work):
disableKinds = ["taxonomy"]
```

Add `[params]` for your site identity and navigation (all keys are documented in Configuration below):

```toml
[params]
  author = "Your Name"
  description = "A quiet, minimal place on the web." # home page bio; Markdown supported
  colorscheme = "dark"          # initial default color scheme: dark / light / classic / white
  theme_switcher = true         # show Dark/White/Light/Classic cycle button at far right of top nav
  date_format = "Jan 2, 2006"
  tags_overview = false         # false = no tag cloud on home; true = show tag cloud above post list

  [params.posts_overview]
    show_all_posts = false      # false = show post_count latest posts; true = paginate all posts
    post_count = 5              # number of posts on home when show_all_posts = false

  [[params.social_links]]
    icon = "github"
    link = "https://github.com/your-username"
  [[params.social_links]]
    icon = "mail"
    label = "cactus@example.com"
    link = "mailto:cactus@example.com"

# Navigation option A: Hugo menus (recommended, per-language capable)
[[menus.main]]
  identifier = "home"
  name = "Home"
  url = "/"
  weight = 10
[[menus.main]]
  identifier = "about"
  name = "About"
  url = "/about/"
  weight = 20
[[menus.main]]
  identifier = "articles"
  name = "Archives"
  url = "/archives/"
  weight = 30
```

Create the matching content files:

```bash
# Regular posts live in content/posts/
hugo new content posts/my-first-post.md

# Special pages (or copy them from exampleSite/content/):
# content/archives/_index.md -> title = "Archives", type = "archives"
# content/about.md           -> regular Markdown page
# content/search.md          -> title = "Search", type = "search", comments = false
# content/tags.md            -> title = "Tags", type = "tags", comments = false
# content/categories.md      -> title = "Categories", type = "categories", comments = false
```

Minimal front matter for `content/archives/_index.md`, `content/search.md`, `content/tags.md`, and `content/categories.md`:

| File | Front matter (TOML) |
| --- | --- |
| `content/archives/_index.md` | `title = "Archives"` + `type = "archives"` |
| `content/search.md` | `title = "Search"` + `type = "search"` + `comments = false` |
| `content/tags.md` | `title = "Tags"` + `type = "tags"` + `comments = false` |
| `content/categories.md` | `title = "Categories"` + `type = "categories"` + `comments = false` |

You can copy ready-made versions from `exampleSite/content/` (`archives/_index.md`, `search.md`, `tags.md`, `categories.md`, `about.md`). If you prefer Hugo's default `/tags/` and `/categories/` index pages instead of custom `tags.md`/`categories.md` pages, omit `disableKinds = ["taxonomy"]` and do not create `content/tags.md` / `content/categories.md`.

Start the dev server (add `-D` to include drafts):

```bash
hugo server -D
```

### New post template: full Markdown syntax

Copy `exampleSite/content/posts/markdown-syntax-showcase.md` from this repository into your site's `content/posts/` folder to start from a complete Markdown template. It covers headings (H1–H6 with TOC), emphasis, ordered/unordered/task lists, blockquotes, tables, fenced code blocks in several languages (with and without `{linenos=table}` line numbers), footnotes, inline HTML, emoji, and MathJax math, plus notes on unsupported extensions. Remember to edit `title` and `date` after copying.

### Projects section (`data/projects.yaml`)

Create `data/projects.yaml` in your site to populate the home page `#projects` section. Both a list and a top-level `projects:` list are supported:

```yaml
- name: my-project
  url: https://github.com/your-username/my-project
  desc: A short description with **Markdown** support.
- name: another-project
  url: https://example.com
  desc: Another project.
```

## Configuration Reference (Hexo ↔ Hugo)

Unless noted otherwise, all keys go under `[params]` in your site's `hugo.toml`. The theme's defaults live in the theme's root `hugo.toml` and are deep-merged automatically; `exampleSite/hugo.toml` shows a fully commented bilingual configuration.

### Site parameters

| Hexo Cactus `_config.yml` / `theme_config` | Hugo setting | Default | Notes |
| --- | --- | --- | --- |
| — (site title / description) | `title` (top-level) / `params.description` | — / `""` | Site title; `params.description` is rendered as Markdown in the home `#about` section (falls back to page/site description) |
| `author` | `params.author` | `.Site.Title` on posts | Default author name in post headers and footer; overridable per language or per post |
| `colorscheme` | `params.colorscheme` | `"dark"` | Initial default scheme: `dark`, `light`, `classic`, `white` (or a custom palette in `assets/css/palettes/`, which applies until switched) |
| `theme_switcher` | `params.theme_switcher` | `true` | Show the color-scheme cycle button (`Dark → White → Light → Classic`) at the far right of the top nav on non-post pages; saved in `localStorage` key `cactus-color-scheme` and applied on all pages including posts |
| `direction` | `params.direction` | `"ltr"` | `"rtl"` adds `rtl` body class and merges `rtl.css` (Vazir font). Languages `ar`, `fa`, `he`, `ur` also trigger RTL automatically |
| `highlight` | `params.highlight` | `""` (palette default) | One of the 20 built-in highlight themes (see Customization). Unknown names warn and fall back safely |
| `page_width` | `params.page_width` | `48` | Page max-width in `rem` (`--cactus-page-width`) |
| `nav` | `menus.main` or `params.nav` | — | Navigation menu; see Navigation below |
| `social_links` | `params.social_links` | — | List of `{icon, link, label}`. `icon = "mail"` renders the envelope with `u-email`, `"rss"` renders RSS, others use icon names and `u-url` (`rel="noopener me"`). `label` defaults to `icon` for `title`/`aria-label` |
| `projects_url` | `params.projects_url` | `""` (falls back to `/`) | Target URL of the `#projects` heading link |
| `tags_overview` | `params.tags_overview` | `false` | `false` hides the home tag cloud (the `Most recent` subtitle is always shown); `true` renders the tag cloud block above the post list. Top-nav tag links are unaffected. The `#writing` `.h1` heading is omitted so `#about` flows straight into the post list |
| `posts_overview.show_all_posts` | `params.posts_overview.show_all_posts` | `false` | `true` paginates all posts on home; `false` shows `post_count` recent posts |
| `posts_overview.post_count` | `params.posts_overview.post_count` | `5` | Number of recent posts on home when `show_all_posts = false` |
| `posts_overview.sort_updated` | `params.posts_overview.sort_updated` | `false` | Sort home posts by `.Lastmod` and show updated dates |
| `archive.sort_updated` | `params.archive.sort_updated` | `false` | Group and sort archives by `.Lastmod` year |
| `post.show_updated` | `params.post.show_updated` | `false` | Show `(Updated: …)` on posts when `lastmod` differs from `date` |
| `date_format` | `params.date_format` | `"Jan 2, 2006"` | Go layout string (e.g. `"2006-01-02"`); also converts `YYYY-MM-DD` style tokens automatically |
| — | `params.search` | `true` | `true` shows the magnifier search-modal trigger in the non-post header and in the post action bar (`false` hides those buttons). The standalone search page is still controlled by `type = "search"` or front matter `search = true` |
| `copyright.start_year` / `end_year` | `params.copyright.start_year` / `end_year` | `2016` / `0` | `end_year = 0` uses the current year; prints a single year when `start >= end` |
| `error_404.*` | `params.error_404.{enabled,title,description}` | enabled | 404 page title and description |
| `logo.*` | `params.logo.{enabled,width,height,url,gravatar,grayout}` | 50×50 `/images/logo.png` | `gravatar = true` uses Gravatar; `grayout = true` shows grayscale logo until hover |
| `favicon.{desktop,android,apple}.*` | `params.favicon.{desktop,android,apple}.{url,gravatar}` | `/images/favicon.ico`, `/images/favicon-192x192.png`, `/images/apple-touch-icon.png` | `gravatar = true` uses Gravatar images (`?s=48` / `192` / `180`) |
| `gravatar.{email,hash}` | `params.gravatar.{email,hash}` | empty | `hash` (MD5) takes precedence; otherwise MD5 of trimmed lowercase `email` is computed locally and only the hash URL is requested |
| `rss` | `params.rss` | `true` | `true` links the site's RSS output, a string links that custom RSS URL, `false` omits `<link rel="alternate">` |
| `open_graph.{fb_app_id,fb_admins,twitter_id}` | `params.open_graph.{fb_app_id,fb_admins,twitter_id}` | empty | Open Graph and Twitter Card metadata; `twitter_id` automatically gets a leading `@` |

### Third-party services (all disabled by default)

| Hexo setting | Hugo setting | Default | Notes |
| --- | --- | --- | --- |
| `mathjax.enabled` | `params.mathjax.enabled` (+ `src`) | `false` | Loads MathJax v3 (`tex-chtml.js`) asynchronously; `src` overrides CDN URL. Pages still respect front matter `math` |
| `disqus.{enabled,shortname}` | `params.disqus.{enabled,shortname}` | `false` | Lazy-loads Disqus into `#disqus_thread` when scrolled into view |
| `utterances.*` | `params.utterances.{enabled,repo,issue_term,label,theme}` | `false` (`issue_term = "pathname"`, `theme = "github-dark"`) | Lazy-loads Utterances; `repo` must be `"owner/repo"` |
| `twikoo.*` | `params.twikoo.{enabled,envId,lang}` | `false` (`lang = "zh-CN"`) | Lazy-loads Twikoo (self-hosted comments); `envId` is the Tencent Cloud envId or a full Vercel URL |
| `google_analytics.{enabled,id}` | `params.google_analytics.{enabled,id}` | `false` | Loads `gtag.js` asynchronously (e.g. `id = "G-XXXXXXXXXX"`) |
| `baidu_analytics.{enabled,id}` | `params.baidu_analytics.{enabled,id}` | `false` | Loads Baidu `hm.js` asynchronously |
| `cloudflare_analytics.{enabled,id}` | `params.cloudflare_analytics.{enabled,id}` | `false` | Loads `beacon.min.js` deferred with `data-cf-beacon` token |
| `umami_analytics.{enabled,id,host,script_name}` | `params.umami_analytics.{enabled,id,host,script_name}` | `false` (`script_name = "umami.js"`) | Loads Umami script from `host` with `data-website-id` |

### Navigation (`menus.main` vs `params.nav`)

`menus.main` takes priority whenever it has entries. Menu labels prefer the translation key `nav.<identifier>` from the active language's `i18n` file (so `identifier = "home"` localizes automatically), falling back to `name`.

**Option A — Hugo `menus.main` (recommended):**

```toml
[[menus.main]]
  identifier = "home"
  name = "Home"
  url = "/"
  weight = 10
[[menus.main]]
  identifier = "about"
  name = "About"
  url = "/about/"
  weight = 20
[[menus.main]]
  identifier = "articles"
  name = "Writing"
  url = "/archives/"
  weight = 30
```

For multilingual sites, use per-language menus (`[[languages.en.menus.main]]`, `[[languages.zh-CN.menus.main]]` — see `exampleSite/hugo.toml`). URLs are handled by Hugo with your `baseURL` subpath applied.

**Option B — `params.nav` (Hexo-compatible fallback):**

Map form (key order: `home`, `about`, `articles`, `projects`, `search` first, then remaining keys alphabetically):

```toml
[params.nav]
  home = "/"
  about = "/about/"
  articles = "/archives/"
  projects = "https://github.com/penginman/hugo-theme-cactus"
```

Or list form (`identifier`/`name`/`label` and `url`/`link` are accepted):

```toml
[[params.nav]]
  name = "Home"
  url = "/"
[[params.nav]]
  name = "About"
  url = "/about/"
```

### Social link icons

Built-in icon names (45) usable in `params.social_links` (`icon = "..."`) and custom templates:

`android`, `angle-left`, `angle-right`, `apple`, `archive`, `arrow-up`, `bars`, `bilibili`, `chevron-left`, `chevron-right`, `chevron-up`, `clone`, `digg`, `discord`, `docker`, `douban`, `envelope`, `facebook`, `get-pocket`, `github`, `gitlab`, `hacker-news`, `instagram`, `keybase`, `linkedin`, `list`, `mastodon`, `medium`, `npm`, `pinterest`, `reddit`, `rss`, `share-alt`, `slack`, `stack-overflow`, `steam`, `stumbleupon`, `tag`, `telegram`, `tumblr`, `twitter`, `weibo`, `x-twitter`, `youtube`, `zhihu`.

Special aliases: `icon = "mail"` maps to `envelope` (with `u-email` class); `icon = "rss"` uses the RSS icon. Any custom SVG placed at your site's `assets/icons/<name>.svg` can also be used via `icon = "<name>"` (e.g. `assets/icons/wechat.svg` → `icon = "wechat"`).

### Multilingual & i18n

The theme ships 18 UI language files in `i18n/`:

`ar`, `ca`, `de`, `en`, `es`, `fa`, `fr`, `it`, `ko`, `nl`, `pl`, `pt-BR`, `ru`, `tr`, `uk`, `vi`, `zh-CN`, `zh-TW`.

To switch the UI language, set `defaultContentLanguage` (and declare `[languages.<lang>]` explicitly, especially for codes like `zh-CN`). To run a multilingual site:

```toml
defaultContentLanguage = "zh-CN"
defaultContentLanguageInSubdir = false

[languages.zh-CN]
  label = "简体中文"
  title = "我的博客"
[languages.en]
  label = "English"
  title = "My Blog"
```

Then name translated content files with language suffixes (`posts/hello.en.md`, `about.en.md`, `archives/_index.en.md`) and define per-language `[[languages.<lang>.menus.main]]` and `[languages.<lang>.params]`. Copy the exact structure from `exampleSite/hugo.toml` and `exampleSite/content/`.

### Search modal & color switcher behavior

- **Search modal**: click the magnifier icon in the top-right tools group of the home/archive/about header, or in the desktop post action bar. Results update **live as you type** (120 ms debounce); **Enter** or the **Search** button also triggers a query immediately. Results come from `searchindex.json` (Chinese/English keywords and multi-word combinations supported, XSS-safe `textContent` rendering). Close via **Esc**, the × button, or clicking the dimmed backdrop. If `menus.main` (or `params.nav`) also contains a `search` entry, the menu text link to `/search/` is kept and the magnifier is the modal shortcut.
- **Color switcher**: the rightmost button on non-post headers cycles `dark → white → light → classic → dark`. Four palettes and their matching default highlight themes (`dark → rainbow`, `white → atelier-cave-light`, `light/classic → github`) are all scoped by `:root[data-cactus-theme="…"]` in the same fingerprinted CSS bundle, so switching updates page colors and syntax colors together. Choosing a scheme persists under `localStorage` key `cactus-color-scheme` and is restored by `theme-init.js` before first paint (zero inline scripts). Setting `params.highlight` explicitly overrides highlight colors globally for all four schemes. Setting `params.theme_switcher = false` removes the switcher button and `theme-init.js`.

Note: if your `baseURL` is `https://example.com/blog/`, keep the trailing slash — Cactus converts internal root-relative links (logo, favicons, menus, `searchindex.json`) with Hugo's subpath-aware URL helpers.

## Front Matter Fields

```toml
+++
title = "A Post Title"
date = 2026-12-29T12:00:00+08:00
lastmod = 2026-12-30T09:00:00+08:00
draft = false
description = "A short summary for SEO meta tags and previews."
author = "Guest Author"
tags = ["Hugo", "Cactus"]
categories = ["Notes"]
comments = true
math = false
+++
```

| Field | Type | Effect |
| --- | --- | --- |
| `title` | string | Post/page title (H1 / `<title>`). |
| `date` | date | Publish date shown in post lists and post header (ISO 8601 `<time datetime>`). |
| `lastmod` | date | Last modified date; used when `sort_updated` or `post.show_updated` is enabled. |
| `draft` | bool | Hugo built-in draft flag. Drafts are excluded from production builds; preview locally with `hugo server -D`. |
| `description` | string | Used for `<meta name="description">` (falls back to `.Summary` then `params.description`). |
| `author` | string | Overrides `params.author` in the post header byline. |
| `link` | string | External-link post: the post's title in lists points directly to this URL with `target="_blank" rel="noopener"`. |
| `photos` | list | Gallery above the post body (`.article-gallery`). Items can be strings (`"/images/a.jpg"`) or maps (`{src = "/images/a.jpg", width = 1200, height = 800}`). |
| `comments` | bool | Defaults to `true`. Set `comments = false` to disable Disqus/Utterances/Twikoo on that specific page. |
| `math` | bool | When `params.mathjax.enabled = true`, defaults to loading MathJax; set `math = false` to skip MathJax on that page. (MathJax only loads when `params.mathjax.enabled = true`.) |
| `meta` | list of strings or maps | Custom `<meta>` tags in `<head>`. String example: `'name="robots";content="index,follow"'`. Map example: `{name = "robots", content = "index,follow"}` or `{property = "og:locale", content = "en_US"}`. Only `name`/`property`/`http-equiv` + `content` are emitted, HTML-escaped. |
| `images` / `thumbnail` / `banner` | list / string | Social preview image for Open Graph / Twitter Cards (`thumbnail` or `banner` first, else first of `images`). |
| `type` | string | Special page types: `search`, `tags`, `categories`; section archive uses `archives`. |
| `search` | bool | Set `search = true` on a regular page to render the local search box on it. |
| `tags` / `categories` | list | Hugo taxonomies; rendered as tag/category links in post metadata and tag cloud / category pages. |

## Customization (Without Touching Theme Files)

Hugo's asset mount precedence means files in **your site's** `assets/` directory take priority over same-named theme files. Keep your customizations in your site so updating the theme never overwrites them.

### Custom color palette

Create `assets/css/palettes/sepia.css` **in your site** (not inside the theme) defining all `--cactus-*` variables under `:root`. Copy `assets/css/palettes/dark.css` from the theme as a starting point:

```css
:root {
  --cactus-bg: #f5efe0;
  --cactus-bg-code: #ebe3d0;
  --cactus-fm1: #ebe3d0;
  --cactus-fm2: #ddd2ba;
  --cactus-border: #b0a58e;
  --cactus-scrollbar: #b0a58e;
  --cactus-meta: #7a705d;
  --cactus-meta-code: #7a705d;
  --cactus-link: #9c4221;
  --cactus-text: #3d352b;
  --cactus-accent-1: #2f855a;
  --cactus-accent-2: #3d352b;
  --cactus-accent-3: #5c5042;
  --cactus-quote: #276749;
  --cactus-derived-0: #8c8270;
  --cactus-derived-1: #8c8270;
  --cactus-derived-2: #9e9583;
  --cactus-derived-3: #6e6556;
  --cactus-derived-4: #6e6556;
  --cactus-highlight-bg: #e2d7be;
  --cactus-highlight-fg: #3d352b;
}
```

Then set `params.colorscheme = "sepia"` in your site's `hugo.toml`. If the palette name is not found, the theme logs a warning and falls back to `dark`.

For small extra CSS overrides, create `assets/css/custom.css` **in your site** — when present, it is automatically concatenated into the minified CSS bundle.

### Override or add icons

Place `assets/icons/<name>.svg` **in your site** containing a complete `<svg …>…</svg>` element. The icon partial inlines its contents directly (wrapped in a `1em` auto-sized `.icon-custom` span):

- **Same name as a built-in icon** (e.g. `assets/icons/github.svg`) → overrides that icon everywhere on your site.
- **New name** (e.g. `assets/icons/wechat.svg`) → use immediately in `params.social_links` with `icon = "wechat"`, or in your own templates via `{{ partial "icon.html" (dict "name" "wechat") }}`.

### Code highlight themes

20 built-in Chroma highlight themes ship in `assets/css/highlight/`:

`ascetic`, `atelier-cave-light`, `github`, `gruvbox-dark`, `hybrid`, `monokai`, `monokai-sublime`, `paraiso-dark`, `paraiso-light`, `rainbow`, `solarized-dark`, `solarized-light`, `tomorrow`, `tomorrow-night`, `tomorrow-night-blue`, `tomorrow-night-bright`, `tomorrow-night-eighties`, `vs`, `xcode`, `zenburn`.

Default mapping when `params.highlight` is empty (`""`):
- `dark` → `rainbow`
- `white` → `atelier-cave-light`
- `light` / `classic` → `github`

To set one globally, use e.g. `params.highlight = "monokai"`. To add a custom highlight theme, drop `assets/css/highlight/mytheme.css` **in your site** (targeting Chroma classes such as `.highlight .k { color: #...; }`) and set `params.highlight = "mytheme"`. Unknown highlight names warn and fall back to the palette default instead of failing the build.

### Overriding templates and layouts

Because this is a standard Hugo theme, any template in `layouts/` can be overridden by placing a file at the same path under **your site's** `layouts/` directory (for example `layouts/partials/header.html`).

## Subpath Deployment

Cactus supports deploying under a subpath such as `https://example.com/blog/`:

1. Set `baseURL = "https://example.com/blog/"` in your site config — **keep the trailing slash**.
2. Internal asset, favicon, logo, navigation, and search-index URLs are resolved through Hugo's `relURL`/menu helpers so they include the `/blog/` prefix automatically.
3. Build with `hugo` and verify locally with `hugo server --baseURL https://example.com/blog/`.

## Performance (Measured)

Measured on the development machine with **Hugo v0.173.2 extended** using **1,000 synthetic posts** (each containing Go code blocks, tags, and categories), running 3 fresh Hugo builds into a cleaned destination directory and taking the median:

- **Median build time**: **2,715.95 ms** (range 2,499–2,756 ms across 3 runs), producing **1,535 HTML pages** (posts plus tag/category term pages and archive pagination) — about **565.2 HTML pages/second**.
- **CSS + JS bundle size**: **57,822 B** minified (**~12,122 B gzipped**, plus a 219 B minified synchronous `theme-init.js`) per page, compared with **231,773 B** raw (**~64,825 B gzipped**) for the upstream Hexo Cactus client stack (jQuery + clipboard.js + Font Awesome CSS + justifiedGallery JS/CSS + upstream `main.js`/`search.js`) — **4.01× smaller raw and 5.35× smaller gzipped**. Upstream figures do **not** include highlight.js or its CSS, so the browser-side difference with highlighting enabled is larger still.
- **Fonts & icons**: Meslo LG WOFF2 is **157,160 B** vs **636,152 B** upstream TTF. Replacing three Font Awesome WOFF2 files (**283,092 B** total) with a single inline SVG sprite removes ~283 KB of font downloads per fresh visit.

Absolute timings vary with CPU and disk; asset byte sizes depend only on the bundled theme files.

## Known Limitations & FAQ

### Known limitations

- **Goldmark built-ins only**: Hugo's default Markdown engine is Goldmark. It does **not** natively render **Mermaid** diagrams, **MDX** (JSX components in Markdown), **Admonitions/Callouts** (`:::note` or `> [!NOTE]` GitHub alerts), Obsidian `[[wiki links]]`, or `==highlights==`. Use Hugo shortcodes, custom render hooks, or native HTML (with `[markup.goldmark.renderer] unsafe = true`) for those features.
- **No client-side highlight.js**: code highlighting happens at build time via Chroma. Make sure `noClasses = false` is set in your site config or code blocks will render uncolored.
- **No built-in comment system**: comments require an external provider (Disqus, Utterances, or Twikoo) configured in `[params]`.

### FAQ

**Q: My code blocks have no colors, or the search page never finds anything.**
Check that your site's own `hugo.toml` contains `[markup.highlight] noClasses = false` and `[outputs] home = ["HTML", "RSS", "SEARCHINDEX"]` (plus the `mediaTypes` and `outputFormats` blocks). Hugo does not inherit those from the theme. Also verify `searchindex.json` is generated at your site's root output URL.

**Q: `/tags/` and `/categories/` don't look like the Cactus tag cloud / category pages, or build gives duplicate-path warnings.**
Create `content/tags.md` (`type = "tags"`) and `content/categories.md` (`type = "categories"`) and set `disableKinds = ["taxonomy"]` (see Quick Start). Term pages like `/tags/hugo/` and `/categories/notes/` remain enabled.

**Q: Hugo fails with `language name must be all lower case` when using `zh-CN`.**
When `defaultContentLanguage = "zh-CN"` is set without an explicit `[languages.zh-CN]` table, some Hugo versions validate the raw language name strictly. Declare `[languages.zh-CN]` explicitly in `hugo.toml` (as `exampleSite/hugo.toml` does).

**Q: How do I use a custom favicon or Gravatar avatar?**
- Custom files: place your favicons in your site's `static/images/` (e.g. `static/images/favicon.ico`, `favicon-192x192.png`, `apple-touch-icon.png`) and point `params.favicon.*.url` to them (leading `/` works with subpath deployment because Cactus resolves them via `relURL`).
- Gravatar: set `params.gravatar.email = "cactus@example.com"` (or precomputed `hash`), then set `params.logo.gravatar = true` and/or `params.favicon.desktop.gravatar = true` (and `android`/`apple` as desired). The theme only sends the MD5 hash to Gravatar, never your email address in plain text.

**Q: How do I switch RTL or change language?**
Set `params.direction = "rtl"` (applies `rtl` body class, `dir="rtl"`, and Vazir fonts/RTL CSS). Sites whose language is `ar`, `fa`, `he`, or `ur` enable RTL automatically. To switch interface language, change `defaultContentLanguage` and declare `[languages.<lang>]` using one of the 18 `i18n/` codes.

**Q: Do analytics, comments, or MathJax make external requests on page load by default?**
No. All of them are `enabled = false` by default, so a default site makes zero third-party requests. When enabled, scripts load with `async`/`defer`, and Disqus/Utterances/Twikoo load lazily only when scrolled near the viewport.

**Q: Does Hugo Modules installation work without Go installed?**
Not directly — `hugo mod init` and `hugo mod get` shell out to `go`. Either install Go on the machine that fetches modules (or run `hugo mod vendor` once and commit `_vendor`), or install via Method 2 (`git clone` into `themes/`) / Method 3 (ZIP). Building a site that already has the theme in `themes/` or `_vendor` needs no Go, Node, npm, or Python.

**Q: Where can I get help or report a bug?**
Open an issue on the GitHub repository (`https://github.com/penginman/hugo-theme-cactus/issues`, replacing `penginman/hugo-theme-cactus` with the real repository path once published). Include your Hugo version (`hugo version`), installation method, and a minimal reproduction config.

## Contributing & License

Contributions (bug reports, i18n improvements, bug fixes, documentation improvements) are welcome via pull requests. Please keep the theme dependency-free (no Node/npm build step, no jQuery, no client-side CSS framework) and keep the four original color palettes and layout classes faithful to upstream Cactus.

- **Theme code**: [MIT License](LICENSE), including the upstream copyrights for [Hexo Cactus](https://github.com/probberechts/hexo-theme-cactus) by Pieter Robberechts and the original color-scheme contributors (Gabriela Thumé, Natalya Kosenko).
- **SVG icon paths**: Font Awesome Free 6.x icons under **CC BY 4.0** (© Fonticons, Inc., https://fontawesome.com/license/free); `douban` icon from Simple Icons under **CC0 1.0**.
- **Fonts**: Meslo LG and Vazir are redistributed under their respective open font licenses.

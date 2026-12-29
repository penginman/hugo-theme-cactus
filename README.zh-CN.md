# Cactus for Hugo（仙人掌主题 Hugo 版）

一款干净、响应式、极简的 Hugo 主题——**忠实移植自 [Hexo Cactus 3.0.0](https://github.com/probberechts/hexo-theme-cactus)**（原作者 Pieter Robberechts，MIT 许可）。

整站样式与脚本只由「纯 CSS + 原生 Go template + 零依赖原生 JavaScript」构成：不需要 Node.js，没有 Sass/Tailwind 构建链，没有 jQuery，没有 Font Awesome 图标字体，也没有客户端 highlight.js。保留 4 套配色、RTL（从右往左）排版、18 种语言、本地 JSON 搜索、等高行照片画廊与服务端 Chroma 代码高亮。

[English README](README.md) · [深度维护手册](docs/MAINTAINING.md)

![Cactus 深色配色首页截图](images/screenshot.png)

## 功能一览

- **原汁原味的骨架与样式**：`assets/css/main.css` 来自原版 Stylus 编译结果（代入四套调色板后已脚本验证与原版 **0 规则差异**）；完整保留原版 `id` 与 class（`#header`、`#about`、`#writing`、`#projects`、`#header-post`、`#menu`、`#actions`、`#toc`、`#footer-post`、`#nav-footer`、`#toc-footer`、`#share-footer`、`#actions-footer` 等）。
- **四套配色与自由扩展**：`dark`、`light`、`classic`、`white`，每套配色只是极小的 CSS 变量表（`--cactus-*`），构建时与布局样式合并压缩。你也可以在自己站点放一套新配色，不用改主题一行代码。
- **原版字体、Logo 与 Gravatar**：Meslo LG 转为体积仅约 1/4 的 WOFF2（157 KB，保留 TTF 兜底），RTL 自动使用 Vazir WOFF2 字体；保留原版 Logo 与三档 favicon，支持 Gravatar 头像做 Logo/favicon，支持 `logo.grayout` 悬停恢复彩色。
- **首页还原度**：Markdown 简介、`find_me_on` + `enum_comma` + `enum_and` + 句号的社交链接枚举标点（完全按上游 `index.ejs` 逻辑）、`#writing` 最新文章列表与可选标签云、`#projects` 读取 `data/projects.yaml`（兼容列表和 map）。
- **文章、归档、标签与分类**：博文（`post h-entry`）与普通页面（`about`、搜索、标签云、分类页）明确分流；支持 `link` 外链文章新窗口打开、按年份倒序分组的归档页与分页、`sort_updated` 按更新日期排序、12–30px 字号分级的标签云（最多 300 个）以及分类列表页和词条页。
- **零插件本地搜索**：通过 Hugo 自定义输出格式生成 `searchindex.json`，原生 JS 完整保留上游 `getAllCombinations` 词组组合、rank 计数与 100 字符摘要算法，但全部用 `textContent` 拼装 DOM——零 XSS 风险，`c++ (` 这类含正则元字符的查询也绝不抛错。
- **画廊、菜单、TOC 与代码复制**：
  - 零依赖等高行画廊（参数对齐 `rowHeight: 140, margins: 4, lastRow: "justify"`），支持 `ResizeObserver` 缩放重排与图片加载后重排；
  - 桌面/平板文章菜单（`≥1440px` 初始展开、原版 50/100px 滚动阈值、`requestAnimationFrame` 节流 + `{ passive: true }`）与移动端底部操作栏（向下滚隐藏、向上滚显示、子面板互斥展开）；
  - Hugo `.TableOfContents` 同时渲染到 `#toc` 和 `#toc-footer`，自动补齐原版 `toc-level-*` 类；
  - 原版 `btn-copy tooltipped tooltipped-sw` 复制按钮与 `copy_tip`/`copied` 文案气泡，自动剔除 Chroma 行号，Clipboard API 失败时回退到 `textarea` 复制；
  - 原版 **11 个分享平台**一个不少。
- **内联 SVG 精灵（45 个图标）**：图标路径取自 Font Awesome Free 6.x（CC BY 4.0）与 Simple Icons（CC0），零字体文件、零额外请求。在自己站点 `assets/icons/` 放一个同名 SVG 即可覆盖或新增图标。
- **评论、统计、MathJax、SEO 与 18 种语言**：Disqus / Utterances 进入视口才懒加载；GA(gtag)、百度统计、Cloudflare Web Analytics、Umami 默认全关，开启时全部 `async`/`defer`；MathJax v3 异步加载；Open Graph、Twitter Card、canonical、RSS `<link>`、防注入自定义 `meta` 与 404 页；18 份 i18n YAML；`direction = "rtl"` 或语言为 `ar`/`fa`/`he`/`ur` 自动启用 RTL。
- **工程级性能**：CSS 与 JS 均走 Hugo Pipes `Concat → Minify → Fingerprint`，输出单文件并带 SRI `integrity` 指纹校验；SVG 精灵、顶栏、页脚和排序后的文章集合均用 `partialCached` 缓存；代码高亮全部在构建期由 Chroma 完成。

## 运行要求

- **Hugo ≥ 0.158.0**（开发与测试均基于 `hugo v0.173.2` extended 实测通过；纯 CSS 不需要 Sass，因此标准版 Hugo 同样可用）。
- 构建站点不需要 Node.js、npm 或 Go 工具链。

## 快速开始

### 方式一：直接跑示例站（最省心）

在仓库根目录执行：

```bash
hugo -s exampleSite server
```

打开终端提示的地址（默认 `http://localhost:1313/`）。示例站默认中文在 `/`、英文在 `/en/`，内置 13 篇中文示例（含外链、更新日期、6 张本地相册图、长文五种代码块等）和 3 篇英文示例。

> 示例站 `hugo.toml` 中 `themesDir = "../.."` 与 `theme = "hugo-theme-cactus"` 约定主题文件夹名为 `hugo-theme-cactus`。如果你把主题文件夹改成了别的名字，请在命令行加上 `--themesDir <主题父目录> --theme <主题文件夹名>`。

### 方式二：装进你自己的 Hugo 站点

把本仓库放到站点的 `themes/hugo-theme-cactus`：

```bash
git clone <你的仓库地址> themes/hugo-theme-cactus
```

在你的站点 `hugo.toml` 中加入下面这段配置。**这里有个 Hugo 机制必须知道**：Hugo 只会自动合并主题 `hugo.toml` 里的 `[params]`，`outputs`、`outputFormats`、`mediaTypes` 和 `markup` **不会**从主题配置合并，必须写在站点自己的 `hugo.toml` 里：

```toml
theme = "hugo-theme-cactus"

# 分页大小（也可写 [pagination] pagerSize = 10）
paginate = 10

# 首页输出里加入 SEARCHINDEX，生成搜索用的 searchindex.json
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

[markup]
  [markup.highlight]
    codeFences = true
    lineNumbers = false          # 需要行号的代码块单独写 ```go {linenos=table}
    lineNumbersInTable = true
    noClasses = false            # 必须为 false：让 Chroma 输出 CSS class
    wrapperClass = "highlight"
  [markup.tableOfContents]
    startLevel = 1
    endLevel = 4

[taxonomies]
  tag = "tags"
  category = "categories"

# 如果你像下方一样用 content/tags.md、content/categories.md 占据 /tags/、/categories/ 路径，
# 开启下面这行可以避免 Hugo 自带 taxonomy 索引页路径冲突（/tags/<具体标签>/ 词条页不受影响）：
disableKinds = ["taxonomy"]
```

推荐的内容目录约定：

```text
content/
├── posts/             # 博文（默认 section 为 posts，属于博文）
├── archives/_index.md # front matter 写 title = "归档", type = "archives"
├── about.md           # 普通页面
├── search.md          # front matter 写 title = "搜索", type = "search", search = true
├── tags.md            # front matter 写 title = "标签", type = "tags"（配合 disableKinds）
└── categories.md      # front matter 写 title = "分类", type = "categories"
```

多语言站点推荐直接用文件名后缀（例如 `posts/my-post.en.md`、`about.en.md`、`archives/_index.en.md`），配合 `[languages.en]` 即可——参考 `exampleSite/` 的实际写法。

新建文章可复制 `exampleSite/content/posts/markdown-syntax-showcase.md` 作为全语法模板：它覆盖了 Hugo Goldmark 默认支持的常用标记（标题层级、强调、列表与任务列表、引用、表格、多语言带行号代码块、脚注、原生 HTML、公式及不支持扩展说明），图片与站内链接均使用子路径部署友好的相对路径。

## 配置对照表（Hexo `_config.yml` ↔ Hugo `params`）

除特别说明外，下列键都放在站点 `hugo.toml` 的 `[params]` 下。`exampleSite/hugo.toml` 里有每个键的中文注释和完整示例。

| Hexo Cactus 配置项 | Hugo 配置键 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `projects_url` | `params.projects_url` | 空（回退 `/`） | 首页 Projects 标题链接地址 |
| `direction` | `params.direction` | `"ltr"` | `"rtl"` 时 `<body>` 加 `rtl` 类并在样式包中加入 `rtl.css`（Vazir 字体） |
| `nav` | `[[menus.main]]` 或 `params.nav` | — | 菜单文案优先取 `i18n "nav.<identifier>"`，缺失时用菜单 `name`；`params.nav` 兼容 Hexo map 写法和列表写法 |
| `social_links` | `params.social_links` | — | 每项 `{icon, link, label}`：`mail` 用信封图标和 `u-email`，`rss` 用 `rss`，其余用品牌图标与 `u-url`、`rel="noopener me"`；`label` 缺省取 `icon` |
| `tags_overview` | `params.tags_overview` | `false` | 首页 `#writing` 是否显示标签云和“最新发布”小标题 |
| `posts_overview.show_all_posts` | `params.posts_overview.show_all_posts` | `false` | 开启后首页分页显示全部文章，底部带 `.pagination` |
| `posts_overview.post_count` | `params.posts_overview.post_count` | `5` | 首页文章列表条数（`show_all_posts = false` 时生效） |
| `posts_overview.sort_updated` | `params.posts_overview.sort_updated` | `false` | 按 `lastmod` 排序并在列表显示更新日期 |
| `archive.sort_updated` | `params.archive.sort_updated` | `false` | 归档按 `lastmod` 年份分组与排序 |
| `post.show_updated` | `params.post.show_updated` | `false` | 文章页 `lastmod` 不同于 `date` 时显示 `(Updated: …)`（原版文案） |
| `copyright.start_year / end_year` | `params.copyright.start_year / end_year` | `2016` / `0` | `end_year = 0` 自动取今年；起止相同只显示一年 |
| `error_404.*` | `params.error_404.{enabled,title,description}` | 开启 | 控制 `404.html` 标题和说明文案 |
| `logo.*` | `params.logo.{enabled,width,height,url,gravatar,grayout}` | 50×50 `/images/logo.png` | `width`/`height` 注入 `--cactus-logo-w/h`；`grayout` 控制 `<body>` 的 `logo-grayout` 类 |
| `favicon.*` | `params.favicon.{desktop,android,apple}.{url,gravatar}` | 原版三档图标 | `gravatar = true` 时改用 Gravatar 头像（`?s=48/192/180`） |
| `gravatar.*` | `params.gravatar.{email,hash}` | 空 | 优先用 `hash`，否则对 `email` 去空格转小写后算 MD5 |
| `highlight` | `params.highlight` | 空（随配色默认） | 20 种内置高亮主题之一；填错名字只会 `warnf` 并回退，不会让构建崩掉 |
| `colorscheme` | `params.colorscheme` | `"dark"` | `dark`/`light`/`classic`/`white` 或站点自定义调色板文件名 |
| `page_width` | `params.page_width` | `48` | 页面最大宽度（单位 `rem`） |
| `date_format` | `params.date_format` | `"Jan 2, 2006"` | Go 时间格式（如 `"2006-01-02"`），同时兼容 `YYYY-MM-DD` 写法 |
| `rss` | `params.rss` | `true` | `true` 输出站点 RSS 链接；字符串指定自定义 RSS 地址；`false` 不输出 |
| `open_graph.*` | `params.open_graph.{fb_app_id,fb_admins,twitter_id}` | 空 | 输出 OG/Twitter 卡片 meta，`twitter_id` 自动补 `@` |
| `mathjax.enabled` | `params.mathjax.enabled` | `false` | 异步加载 MathJax v3（`tex-chtml.js`）；可用 `params.mathjax.src` 换 CDN |
| `disqus.{enabled,shortname}` | `params.disqus.*` | `false` | 进入视口懒加载 `#disqus_thread` |
| `utterances.*` | `params.utterances.{enabled,repo,issue_term,label,theme}` | `false` | 懒加载到 `#utterances_thread`，script 属性与原版一致 |
| `google_analytics.*` | `params.google_analytics.{enabled,id}` | `false` | `async` 加载 `gtag.js`，配置队列在外部打包 JS 中完成 |
| `baidu_analytics.*` | `params.baidu_analytics.{enabled,id}` | `false` | `async` 加载 `hm.js` |
| `cloudflare_analytics.*` | `params.cloudflare_analytics.{enabled,id}` | `false` | `defer` 加载 `beacon.min.js` 并带 `data-cf-beacon` |
| `umami_analytics.*` | `params.umami_analytics.{enabled,id,host,script_name}` | `false` | `async defer` 加载 Umami 脚本 |

### Front Matter（文章头信息）字段

| 字段 | 类型 | 作用 |
| --- | --- | --- |
| `link` | 字符串 | 外链文章：列表中的标题直接指向外链，`target="_blank" rel="noopener"` |
| `author` | 字符串 | 覆盖文章页顶部的作者名（默认取 `params.author`） |
| `date` / `lastmod` | 日期 | 发布时间 / 更新时间，输出 ISO 8601 `<time datetime>` |
| `photos` | 数组 | 相册图片列表，支持 `"/demo/a.jpg"` 字符串或 `{src, width, height}`；渲染 `.article-gallery` |
| `comments` | 布尔值 | 文章默认 `true`；显式写 `comments: false` 则这篇文章不输出任何评论容器 |
| `math` | 布尔值 | 开启 `params.mathjax.enabled` 后默认启用；写 `math: false` 可让单篇不加载 MathJax |
| `images` / `thumbnail` / `banner` | 数组 / 字符串 | OG/Twitter 分享缩略图（优先 `thumbnail`/`banner`，再取 `images` 第一张） |
| `type` | 字符串 | 特殊页面类型：`search`、`tags`、`categories`；归档 section 写 `archives` |
| `search` | 布尔值 | 普通页设 `search: true` 也会渲染搜索框（对齐上游 `page.search`） |
| `meta` | 字符串数组或 map | 自定义 `<meta>`：如 `'name="robots";content="index,follow"'` 或 `{name = "robots", content = "..."}`（只允许 `name`/`property`/`http-equiv` 与 `content` 且自动转义，防 XSS） |

## 不改主题文件做自定义

利用 Hugo 的资源与多语言挂载优先级，**放在你自己站点同名目录下的文件会优先于主题文件**。

### 自定义配色

在**你的站点**新建 `assets/css/palettes/sepia.css`，在 `:root` 下定义 `--cactus-*` 变量（直接复制主题的 `assets/css/palettes/dark.css` 改色最省事），然后把 `params.colorscheme = "sepia"`。需要定义的变量共 22 个：
`--cactus-bg`、`--cactus-bg-code`、`--cactus-fm1`、`--cactus-fm2`、`--cactus-border`、`--cactus-scrollbar`、`--cactus-meta`、`--cactus-meta-code`、`--cactus-link`、`--cactus-text`、`--cactus-accent-1`、`--cactus-accent-2`、`--cactus-accent-3`、`--cactus-quote`、`--cactus-derived-0` 到 `--cactus-derived-4`、`--cactus-highlight-bg`、`--cactus-highlight-fg`。

如果你想加几条全局覆盖样式，也可以在站点放 `assets/css/custom.css`，主题检测到后会自动拼进压缩包。

### 自定义或覆盖图标

在**你的站点**放 `assets/icons/<名字>.svg` 即可，图标 partial 会直接内联这个 SVG 文件（外层套一个自动缩放到 `1em` 的 `.icon-custom` 容器）：

- 与内置图标同名（如 `assets/icons/github.svg`）：**全站覆盖**那个图标；
- 新名字（如 `assets/icons/wechat.svg`）：立即可在 `social_links` 里写 `icon = "wechat"` 使用，或用 `partial "icon.html" (dict "name" "wechat")` 调用。

### 代码高亮配色

内置 20 套高亮配色（位于 `assets/css/highlight/`）：
`rainbow`、`github`、`atelier-cave-light`、`monokai`、`monokai-sublime`、`solarized-dark`、`solarized-light`、`tomorrow`、`tomorrow-night`、`tomorrow-night-blue`、`tomorrow-night-bright`、`tomorrow-night-eighties`、`vs`、`xcode`、`zenburn`、`hybrid`、`gruvbox-dark`、`paraiso-dark`、`paraiso-light`、`ascetic`。

未设置 `params.highlight` 时随调色板默认：`dark` → `rainbow`、`white` → `atelier-cave-light`、`light`/`classic` → `github`。新增自己的高亮配色只需在站点放 `assets/css/highlight/<名字>.css`（写 Chroma 类名如 `.highlight .k`），再设 `params.highlight = "<名字>"`。

## 实测性能数据（不喊口号，只报实测）

由 `python3 scripts/benchmark.py` 在本机构建环境实测（Hugo v0.173.2 extended，1,000 篇带 Go 代码块/标签/分类的文章，连续 3 次清理目标目录并启动全新 Hugo 进程计时）：

- **构建耗时与吞吐**：中位耗时 **2,715.95 ms**（3 次范围 2,499–2,756 ms），实际产出 **1,535 个 HTML 页面**（含文章、标签/分类词条页、归档分页页），吞吐 **565.2 页/秒**。对排序后的文章集合使用 `partialCached` 后，消除了约 20 万次分页器重复遍历。
- **CSS+JS 文件字节（严格同口径）**：本主题 **40,221 B**（压缩后 gzip 约 **9,873 B**）对比上游 jQuery + clipboard.js + Font Awesome CSS + justifiedGallery JS/CSS + 原版 `main.js`/`search.js` 合计 **231,773 B**（gzip 约 **64,825 B**）——原始体积小 **5.76 倍**，gzip 后小 **6.56 倍**。上游这个数字还**没有算** highlight.js 客户端库，浏览器端真实差距只会更大。
- **字体体积**：Meslo LG WOFF2 为 **157,160 B**（上游原版 TTF 为 **636,152 B**）；内联 SVG 精灵替代了三个 Font Awesome WOFF2 字体（合计 **283,092 B**）的额外网络请求。

不同 CPU/磁盘跑分会有浮动，请在自己机器上跑 `python3 scripts/benchmark.py` 获得可复现数据。

## 测试与基准

```bash
# 构建、配色、子路径 0 死链、分流、i18n、安全与指纹测试（仅标准库 unittest）
python3 tests/test_theme.py

# 真实 Chromium 交互测试（单浏览器串行、finally 必关闭）
/usr/bin/python3 tests/test_browser.py

# 1000 篇构建基准与上游 source/lib/ 资产字节对比
python3 scripts/benchmark.py
```

可用环境变量：`HUGO_BIN`（指定 Hugo 路径）、`CHROMIUM_BIN`（默认 `/usr/bin/chromium`）。只有浏览器测试需要 Python 包 `playwright`。

## 上游同步与二次维护

当 Hexo Cactus 上游发布新版本时，运行 `python3 scripts/sync_from_hexo.py --upstream /path/to/hexo-theme-cactus` 可以重新生成基础 CSS、调色板、高亮、RTL、字体和 i18n（它会在系统临时目录安装 Stylus，不会把 `node_modules` 留在主题里）。但它**不会**替你合并 `.ejs` 模板逻辑改动——具体的文件对照表、`diff` 命令和核对清单请阅读 [docs/MAINTAINING.md](docs/MAINTAINING.md)。

## 许可与致谢

- 主题代码：**MIT License**（见 [LICENSE](LICENSE)），包含上游 Hexo Cactus 作者 Pieter Robberechts 的原始版权。
- 内联 SVG 图标路径：Font Awesome Free 6.x（图标部分 **CC BY 4.0**，版权 Fonticons, Inc.）；`douban` 图标来自 Simple Icons（**CC0 1.0**）。
- 字体：Meslo LG 与 Vazir，请遵循各自上游仓库声明的开放字体许可。

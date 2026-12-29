# Cactus for Hugo 维护手册（写给未来的自己）

这本手册写给未来要长期维护这套主题的舰长本人。它不讲空话：告诉你每一块逻辑住在哪个文件、为什么这么写、想改的时候动哪里最稳，以及踩过哪些 Hugo 0.17x 的坑。

配套阅读：[英文 README](../README.md) · [中文快速上手](../README.zh-CN.md)

---

## 目录

1. [设计哲学一页纸](#1-设计哲学一页纸)
2. [目录与文件导览表](#2-目录与文件导览表)
3. [手把手常见维护任务（①–⑦）](#3-手把手常见维护任务①⑦)
4. [同步上游 Hexo Cactus 新版指南](#4-同步上游-hexo-cactus-新版指南)
5. [如何跑测试与基准](#5-如何跑测试与基准)
6. [常见坑与排障备忘](#6-常见坑与排障备忘)

---

## 1. 设计哲学一页纸

### 1.1 为什么只有「1 份纯 CSS + 调色板变量」

原版 Hexo Cactus 用 Stylus 的 `hexo-config()` 在构建期把四套配色编译成四份完整 CSS。移植时我们保留原版编译后的唯一布局样式 `assets/css/main.css`（它已与上游 Stylus 产物做规则级对比验证，**0 规则差异**），只把其中所有颜色替换成 `var(--cactus-*)`。

好处非常实在：

- 想改布局/间距/字号，只改 `main.css` 一个文件，没有 Sass、没有 Node、没有编译脚本。
- 换配色不再换整份样式，只是换一张 22 行的 CSS 变量表（`palettes/<name>.css`），最终仍合并压缩成**一个** CSS 文件发给浏览器。
- 用户自定义配色只需要在自己站点 `assets/css/palettes/my.css` 写变量表，`params.colorscheme = "my"` 即可，Hugo 的 `resources.Get` 会优先命中站点文件。
- 页宽和 Logo 宽高是唯一需要随 `params` 改变的非颜色变量，通过一个 6 行的 `<style>` 小块注入 `:root` 变量（`--cactus-page-width`、`--cactus-logo-w`、`--cactus-logo-h`），`main.css` 已经引用这些变量，所以零重复选择器、零内联元素样式。

> 写作提示：新建文章可复制 `exampleSite/content/posts/markdown-syntax-showcase.md` 作为全语法模板。另外，Chroma 行号样式由 `assets/css/highlight/base.css` 与 `scripts/sync_from_hexo.py` 共同维护（`.lnt` 保持 `display: inline` 靠 `<pre>` 内换行符竖排，第一列 `td.lntd:first-child pre` 复用原版 `.gutter pre` 右对齐样式）；改行号样式时两处必须一起改。

补充的两个极小样式文件：

- `assets/css/icons.css`：只放 SVG 图标度量（`width/height: 1em`、`vertical-align: -.125em`）、尺寸类（`.icon-lg`、`.icon-2x`）和复制按钮细节，不含任何布局重写。
- `assets/css/compat.css`：放运行时零依赖画廊（`.article-gallery`）和 Hugo `.TableOfContents` 转 `<ol>` 后的少量重置。两者都进同一个 Concat 包，不产生额外网络请求。

### 1.2 为什么图标用内联 SVG 精灵

Font Awesome 原版要下载 `all.min.css`（约 100 KB）和三个 woff2 字体（约 283 KB），而且图标字体的 baseline 偶尔会出现像素抖动。我们把 45 个图标做成 `<symbol id="icon-...">` 放在页面顶部的隐藏 `<svg>` 精灵里：

- 零字体、零图标 CSS、零网络请求；`<use href="#icon-...">` 只指向**当前页内的 `#id`**，在子路径部署（如 `/blog/sub/`）下最稳。
- 用 `fill="currentColor"` 继承文字颜色，菜单激活态（`.active` 改变文字颜色）和悬停变色自动生效。
- 尺寸对齐 Font Awesome 原版度量：`1em` 边长、`vertical-align: -.125em`、`fa-lg` 对应 `.icon-lg`（`1.333em`）、`fa-2x` 对应 `.icon-2x`（`2em`）。
- 站点自己的 `assets/icons/<name>.svg` 永远优先（`resources.Get "icons/<name>.svg"`），方便用户不改主题就能加自己的图标或覆盖内置图标。

### 1.3 为什么高亮放在服务端 Chroma

上游在浏览器里加载 highlight.js 解析 DOM，代码块越多首屏越慢、长页面滚动越卡。Chroma 是 Hugo 内置的 Go 语法高亮器，在构建期就把颜色 `<span class="k">` 写好，配合原版 20 套高亮配色映射到 Chroma 类名的 CSS，浏览器直接看到带颜色的代码。

行号说明：Hugo 中 fenced code block 默认不带行号，需要行号时在围栏信息串写 `{linenos=table}`（例如 ```` ```go {linenos=table} ````）。复制按钮兼容有表格行号（取最后一个 `td.lntd` 的代码列并移除 `.lnt`/`.ln`）和无行号块两种结构，剪贴板里只有干净代码。

### 1.4 为什么搜索用原生 JSON + 零依赖 JS

上游搜索依赖 `hexo-generator-search` 插件生成 XML 再用 jQuery 发 Ajax 解析 XML。在 Hugo 中直接用自定义输出格式（`SEARCHINDEX`，`isPlainText = true`）让首页同时输出 `searchindex.json`，每条记录只有 `{title, url, content}`（`content` 为 `.Plain` 纯文本截断到 8,000 字符以内（7950 字符 + 省略号余量）防索引过大）。

前端搜索算法忠实保留上游逻辑（`getAllCombinations` 词组组合、按词数降序、rank 计数、`firstOccur - 20` 到 `+80` 的 100 字摘要），但把上游的字符串拼 HTML 改成纯 DOM 创建 + `textContent`：关键词先用 `escapeRegExp` 转义再做 split，奇数段包 `<em class="search-keyword">`，无论用户输入 `<script>` 还是 `c++ (` 都不会产生 XSS 或正则语法异常。

### 1.5 缓存用在哪里（缓存层次与 key 设计）

| 层 | 位置 | 缓存方式与 key | 为什么这样设计 key |
| --- | --- | --- | --- |
| 静态 partial | `baseof.html` 调用 `icons/sprite.html` | `partialCached` key = 固定 `"cactus-sprite"` | 精灵内容只取决于主题内置文件，所有页面、所有语言完全相同 |
| 语言级 partial | `baseof.html` 调用 `header.html` / `footer.html` | `partialCached` key = `"header-" + Language.Lang`、`"footer-" + Language.Lang + "-" + 年份` | 顶栏/页脚与当前页 URL 无关，只随语言、站点配置和版权年份变化 |
| 站点文章集合 | `index.html`、`archives/list.html`、`_default/list.html` 调用 `post_collection.html` | `partialCached` key = `"post-collection-" + Language.Lang + "-" + sortUpdated` | 集合只随语言与排序开关变化；一次构建只需算一次（实测 1000 篇构建从约 6.8s 降到约 2.5s） |
| 编译资源 | `styles.html` 与 `scripts.html` | Hugo Pipes `Concat → Minify → Fingerprint` | Hugo 按输入内容哈希复用产物；文件名带内容哈希，浏览器与 CDN 缓存天然安全 |
| 服务端高亮 | Hugo Chroma 输出 | Hugo 按页面内容编译缓存 | 页面内容不变时无需重新高亮 |

> **自定义 partial 的 key 口诀**：先问「这个 partial 的输出会随什么变？」——如果随语言变就把 `.Site.Language.Lang` 放进 key；随参数变就把该参数（如 `$colorscheme`）放进 key；随当前页 URL/内容变，就不要用固定 key 的 `partialCached`（宁可普通 `partial` 或带上 `.RelPermalink`）。key 漏了变量会导致「改了这个页面的配置，另一个页面却显示旧缓存」这种最难查的 bug。

---

## 2. 目录与文件导览表

### 2.1 `layouts/` 页面模板

| 文件 | 一句话职责 |
| --- | --- |
| `baseof.html` | 基础骨架：`<html lang dir>`、`<body>`（尺寸类、`ltr`/`rtl`、`logo-grayout`、tooltip 的 `data-*`）、精灵、按 is_post 挂载桌面侧栏/顶栏/移动底栏/页脚 |
| `index.html` | 首页 `index.ejs` 对应：`#about`（简介+社交枚举）、`#writing`（归档链接、可选标签云、文章列表或分页）、`#projects`（`hugo.Data.projects`） |
| `404.html` | 404 页：`<article class="post">` + `.content` 中的 `error_404` 标题和描述 |
| `index.searchindex.json` | 自定义 JSON 输出模板：把非草稿博文的 `title`/`RelPermalink`/截断纯文本序列化成 JSON 数组 |
| `_default/single.html` | 单页分流器：博文走 `post/article.html`，其余（含搜索/标签/分类/普通页）走 `post/page.html` |
| `_default/list.html` | 通用列表（如 `/posts/` section 或未单独指定布局的列表）：特殊 type 分流到普通页，其余走 `archive.html` |
| `_default/term.html` | 兼容布局查找路径的词条页入口，同样委托 `term_body.html`（与 `term/list.html` 共用同一实现，零重复代码） |
| `_default/taxonomy.html` | 分类法索引兜底模板（仅当用户**没有**设 `disableKinds = ["taxonomy"]` 时渲染 `/tags/` 索引） |
| `term/list.html` | 标签/分类**词条页**（如 `/tags/go/`）的主入口：委托给 `term_body.html`。放在 `term/list.html` 是因为 Hugo 新模板查找规则对 `kind=term` 优先找它 |
| `archives/list.html` | 归档 section（`content/archives/`）专用列表模板：调用 `post_collection` 并交给 `archive.html` |

### 2.2 `layouts/partials/` 与通用工具 partial

| partial | 参数契约与一句话职责 |
| --- | --- |
| `is_post.html` | 参数：Page。返回布尔值：是否属于博文（`Kind == "page"` 且在 `MainSections` 或 `Type` 为 `post/posts`，且非特殊 `type`/`search: true`） |
| `href.html` | 参数：URL 字符串。把站内路径转成带 `baseURL` 子路径前缀的相对路径；`http(s)://`、`mailto:`、`tel:`、`#` 原样返回。**只用于未经解析的原始字符串，切勿对 `MenuEntry.URL` 或 `.RelPermalink` 二次调用** |
| `icon.html` | 参数：`dict "name" ... "cls" ... "size"`（`size` 可为 `"lg"` 或 `"2x"`）。先查 `resources.Get "icons/<name>.svg"` 有则内联，否则输出精灵 `<use>` |
| `icons/sprite.html` | 45 个 SVG `<symbol>` 集合（文件头注释标明 Font Awesome CC BY 4.0 与 Simple Icons CC0 许可来源） |
| `nav_items.html` | 参数：Page。返回 `[{label, url, id}]`：`.Site.Menus.main` 优先（`MenuEntry.URL` 直接用），否则解析 `params.nav`（map 或列表），文案按 `i18n nav.<id>` → `name` 兜底 |
| `gravatar_base.html` | 参数：gravatar 配置 dict。返回 `https://www.gravatar.com/avatar/<md5>`（优先 `hash` 否则算 `email` 的 MD5），无配置返回空串 |
| `header.html` | 原版 `#header`：Logo（普通或 Gravatar `srcset`）、`#title` 站点名、`#nav` 含汉堡 `<li class="icon">` 与菜单项 |
| `footer.html` | 原版 `#footer`：`footer.copyright` + 年份区间 + 作者/站点名 + 右侧导航链接 |
| `styles.html` | 用 Hugo Pipes 合并调色板、`main.css`、高亮基座、高亮主题、`icons.css`、`compat.css`、RTL（按需）、站点 `custom.css`（如有）并 Minify/Fingerprint，外加运行时尺寸变量 `<style>` 块 |
| `scripts.html` | 把 `assets/js/` 下 8 个 JS 文件 Concat/Minify/Fingerprint 成一个 `defer` 脚本（带 SRI `integrity`）；按需输出 `#cactus-mathjax` 挂载节点 |
| `head.html` | `<head>` 全套：charset/viewport 等、按 `page_title.js` 规则拼 `<title>`、description/canonical、OG/Twitter、自定义 `meta`、三档 favicon、RSS `<link>`、统计 partial、样式 partial |
| `opengraph.html` | OG 与 Twitter Card meta（图片优先 `thumbnail`/`banner`/`images[0]`，相对路径转 `absURL`） |
| `custom_meta.html` | 渲染 front matter `meta`（字符串 `'k="v";k2="v2"'` 或 map），只允许 `name`/`property`/`http-equiv` 与 `content` 并自动转义 |
| `analytics.html` | 统计脚本标签（GA、Umami、百度、Cloudflare），只在 `enabled = true` 且 id 非空时输出 |
| `search.html` | 原版 `#search` 表单：`data-index-url` 传给 JS，`input#search-input` + `#search-result` + `.search-no-result` |
| `comments.html` | 评论容器：尊重 `comments: false`（用 `isset` 判断而不是 `default true`），渲染 `#disqus_thread` / `#utterances_thread` 的 `data-*` |
| `pagination.html` | `.pagination` 分页条：`<a>` 前后箭头 + `<span class="page-number">` 用 `pagination.page` 本地化文案 |
| `archive.html` | `#archive` + `.post-list`：按年份变化插入 `<li class="post-year"><h2>YYYY</h2></li>`，底部挂分页 partial；参数 `{page, pages, sortUpdated}` |
| `term_body.html` | 词条页正文共用片段（按 `archive.sort_updated` 调用 `archive.html` 渲染 `.Pages`） |
| `tag_cloud_links.html` | 标签云链接生成器：按文章数线性映射 `minFont–maxFont`（如 12–30px）字号，按数量降序，最多 `amount` 个；参数 `{page, taxonomy, minFont, maxFont, amount}` |
| `post_collection.html` | 返回当前语言全部博文按 `Date` 或 `Lastmod` 倒序的 slice（被 `partialCached` 调用） |

### 2.3 `layouts/partials/post/` 文章相关 partial

| partial | 对应上游 `.ejs` 与职责 |
| --- | --- |
| `article.html` | `post.ejs`：`<article class="post h-entry">`、标题、`meta`（作者 `p-author` + 日期 + 分类 + 标签）、画廊、`.content.e-content` 和评论区 |
| `page.html` | `page.ejs`：普通 `<article class="post">` 按 `type`/`search` 渲染搜索框、`#tag-cloud`、`#categories` 或 `{{ .Content }}`（普通页不加载评论，与原版一致） |
| `title.html` | `title.ejs`：列表（`index: true`）输出 `<a>`（有 `link` 时指向外链 `target="_blank" rel="noopener"`），正文页输出 `<h1 class="... p-name">`，空标题显示 `Untitled` |
| `date.html` | `date.ejs`：`dt-published` 与可选 `dt-updated`（支持 Go 时间格式与 `YYYY-MM-DD`），参数 `{page, class, isPost, sortUpdated}` |
| `category.html` | `category.ejs`：`.article-category` + `archive` 图标 + `.category-link`（分隔符 ` › `） |
| `tag.html` | `tag.ejs`：`.article-tag` + `tag` 图标 + `tag-link p-category`（CSS 自动补 `#` 前缀） |
| `gallery.html` | `gallery.ejs`：`front matter photos` 渲染 `.article-gallery` 与 `.gallery-item`（支持字符串或 `{src,width,height}`） |
| `share.html` | `share.ejs`：11 个原版分享平台链接（用 `querify` 编码 URL 参数），参数 `{page, size}` |
| `toc.html` | 把 `.TableOfContents` 剥掉外层 `<nav id="TableOfContents">`（避免桌面/移动两份 TOC 出现重复 id）并把 `<ul>` 转成 `<ol>`，无标题项返回空串 |
| `actions_desktop.html` | `actions_desktop.ejs`：`#header-post`、`#menu-icon`、`#menu-icon-tablet`、`#top-icon-tablet`、`#menu > #nav/#actions/#share/#toc`，悬停提示由 `data-tip` 驱动 |
| `actions_mobile.html` | `actions_mobile.ejs`：`#footer-post-container` → `#footer-post` → `#nav-footer`/`#toc-footer`/`#share-footer`/`#actions-footer` |
| `item.html` | 单个 `<li class="post-item">`（`date` + `<span>` 包 `title`），首页、归档和词条页共用 |

### 2.4 `assets/js/` 原生 JS 模块（统一 Concat 进一个包，无全局依赖）

| 文件 | 一句话职责 | 无对应 DOM 时的行为 |
| --- | --- | --- |
| `nav.js` | 顶部汉堡切换 `.responsive`；桌面/平板菜单初始显隐与点击；rAF 节流被动滚动监听（50/100px 阈值切换 `#menu > #nav`、`#menu-icon-tablet`/`#top-icon-tablet`）；移动底栏滚动显隐与子面板互斥展开；给 TOC 补 `toc-level-*`/`toc-link` 类 | 直接 return |
| `actions.js` | 桌面 `#actions` 的 `data-tip` 提示显隐、`data-share-toggle` 切换 `#header-post #share`、所有 `[data-scroll-top]` 平滑回顶（尊重 `prefers-reduced-motion`） | 直接跳过 |
| `code-copy.js` | 在每个 `.highlight` 内插入 `span.btn-copy.tooltipped.tooltipped-sw`（含 clone SVG），提取去行号代码复制并切换 tooltip 文案（1.5s 恢复） | 找不到 `.highlight` 就 no-op |
| `gallery.js` | 零依赖等高行画廊算法（140px 行高、4px 边距、最后一行 justify），监听图片 `load`、`window.load` 与 `ResizeObserver` 重排 | 没有 `.article-gallery` 就 no-op |
| `search.js` | 预取 `searchindex.json` 索引，实现上游组合/rank/100 字摘要算法并用安全 DOM 渲染结果、控制 `.search-no-result` | 检测不到 `#search-input` 立即 no-op |
| `comments.js` | 用 `IntersectionObserver`（rootMargin 300px）懒加载 Disqus `embed.js` 与 Utterances `client.js`，配置通过 `data-*` 传入 | 没有评论容器就不做事 |
| `analytics.js` | 给 `async` 加载的 `gtag.js` 准备 `dataLayer` 与 `gtag('config', id)` 队列（id 从 script URL 读取） | 没有 GA script 标签就 no-op |
| `mathjax.js` | 检测到 `#cactus-mathjax` 时设置 `window.MathJax`（支持 `$...$` 与 `\(...\)` 行内数学）并异步注入 v3 `tex-chtml.js` | 没有挂载节点就 no-op |

### 2.5 `assets/css/`、`i18n/` 与其他目录

| 路径 | 说明 |
| --- | --- |
| `assets/css/main.css` | 原版 Stylus 编译的**唯一布局样式源**（颜色全部是 `var(--cactus-*)`）。除上游改版外不要手改结构规则 |
| `assets/css/palettes/{dark,light,classic,white}.css` | 4 个极小配色变量表 |
| `assets/css/highlight/base.css` + 20 个 `<name>.css` | 高亮容器布局与 Chroma `.lntable` 适配 + 20 套原版高亮配色映射 |
| `assets/css/rtl.css` | RTL 规则与 Vazir 三个字重的 `@font-face`（文件名已修正为 `Vazir-{Regular,Bold,Light}.woff2`） |
| `assets/css/icons.css` / `compat.css` | 新增的极小辅助样式（SVG 图标度量、复制按钮光标、画廊基础样式、TOC `<ol>` 重置） |
| `assets/icons/README.md` | 说明目录用途；**故意不放同名 SVG**，避免意外覆盖精灵内置图标（示例自定义图标放在 `exampleSite/assets/icons/example-bolt.svg`） |
| `static/fonts/` | `MesloLGS-Regular.woff2` + `.ttf` 兜底、`Vazir-{Regular,Bold,Light}.woff2` |
| `static/images/` | 原版 `logo.png`、`favicon.ico`、`favicon-192x192.png`、`apple-touch-icon.png` |
| `i18n/*.yaml` | 18 种语言翻译，扁平 dot-key（如 `nav.home`、`index.articles`、`pagination.page`） |
| `scripts/sync_from_hexo.py` | 从上游 Hexo 仓库重新生成基础 CSS/字体/i18n 的维护脚本（只在上游升级时手动跑） |
| `scripts/benchmark.py` | 1,000 篇合成文章构建基准与资产字节对比脚本 |
| `tests/test_theme.py` / `test_browser.py` | 20 项构建/链接测试 + 14 项真实 Chromium 交互测试 |

---

## 3. 手把手常见维护任务（①–⑦）

### ① 新增一套自己的配色（不改主题一行代码）

1. 打开主题里现有的 `assets/css/palettes/dark.css`，把里面的 `:root { ... }` 整段复制下来。
2. 在**你自己站点**（不是主题目录）创建 `assets/css/palettes/my.css`，粘贴后修改颜色和变量注释。要保证 22 个变量都定义全：
   - 基础色：`--cactus-bg`（页面底色）、`--cactus-bg-code`（代码块底色）、`--cactus-fm1`（移动底栏底色）、`--cactus-fm2`（移动子面板底色）、`--cactus-border`、`--cactus-scrollbar`；
   - 文字与链接：`--cactus-text`、`--cactus-meta`、`--cactus-meta-code`、`--cactus-link`、`--cactus-quote`；
   - 三个强调色：`--cactus-accent-1`（菜单/汉堡/标题下划线主色）、`--cactus-accent-2`、`--cactus-accent-3`；
   - 派生色 `--cactus-derived-0` 到 `--cactus-derived-4`（原版由主色 `lighten`/`darken` 算出的几个灰度/弱强调色，分别用于四级目录文字、悬停背景、引用底线、代码说明文字悬停等）；
   - `--cactus-highlight-bg`、`--cactus-highlight-fg`。
3. 在站点 `hugo.toml` 设置：

   ```toml
   [params]
     colorscheme = "my"
   ```

4. 重新构建即可。`styles.html` 里的 `resources.Get "css/palettes/my.css"` 会自动找到站点里的文件；如果该文件不存在，只会 `warnf` 并安全回退到 `dark`。

> 如果你还想写几条不通过变量表达的覆盖规则，可以在站点放 `assets/css/custom.css`——`styles.html` 会检测并自动拼到 CSS 包的最后，优先级刚好压过前面的规则。

### ② 新增一个社交图标（或覆盖现有图标）

1. 准备一份干净的 SVG（建议从 [Font Awesome](https://fontawesome.com/) 或 [Simple Icons](https://simpleicons.org/) 下载，保留其 `viewBox`，内部用 `fill="currentColor"` 或让 `path` 不带固定颜色以继承文字色）。
2. 把它存到**你站点的** `assets/icons/<图标名>.svg`：
   - 想加 `wechat`：存为 `assets/icons/wechat.svg`。
   - 想把内置 `github` 换成自己画的版本：存为 `assets/icons/github.svg`（同名即覆盖）。
3. 在 `hugo.toml` 的 `social_links` 中引用这个名字：

   ```toml
   [[params.social_links]]
     icon = "wechat"
     label = "我的微信"
     link = "https://example.com/contact"
   ```

主题 `icon.html` 查找顺序是：站点 `assets/icons/<name>.svg` → 主题 `assets/icons/<name>.svg` → 精灵 `<symbol id="icon-<name>">`。内联自定义 SVG 会自动包在 `.icon-custom` 里，尺寸自动缩放到 `1em`（不需要你手动删 SVG 的宽高属性）。

### ③ 修改布局、间距或字号去 `main.css` 哪一段

`main.css` 按上游 Stylus import 顺序排列，找起来非常规律（直接搜索选择器名即可）：

- 全局字体与正文基础：`body` 规则块（`font-family: "Menlo", "Meslo LG", monospace`、`font-size: 14px`、`line-height: 1.725`）。`@font-face`（Meslo LG 字体声明）在文件前部约 450 行附近。
- 页面最大宽度与移动端边距：搜索 `.max-width`（`max-width: var(--cactus-page-width, 48rem)`）和下面的 `@media (max-width: 480px) .px3`。
- 顶栏（Logo 浮动、标题字号、`#nav` 链接分隔线与移动汉堡）：搜索 `#header` 连续段落（约 620–725 行），其中 `#header #nav ul` 控制导航字号与分隔线，`#header #nav ul.responsive li` 控制手机展开样式。
- 文章页桌面/平板侧栏：搜索 `#header-post`（含 `#menu-icon`、`#menu-icon-tablet`、`#top-icon-tablet`、`#actions`、`#share`、`#toc` 和 500/900/1199px 断点）。
- 移动端底部操作栏：搜索 `#footer-post`（`position: fixed` 底部那条）。
- 首页/归档列表：`ul.post-list` 与 `.post-item`、`.meta`（日期宽度 `min-width: 100px` 与上下边距在这里调）。
- 文章正文排版：搜索 `.content`（h2 前的 `#` 前缀、blockquote 左侧引号、表格/图片等）与 `.posttitle`、`.article-tag`、`.article-category`。
- 标签云与分类列表：搜索 `#tag-cloud` 和 `#categories`。
- 页脚：搜索 `#footer`（`position: absolute; bottom: 0`，注意它依赖外层 `.content` 的 flex 布局）。
- 代码块外观：文件末尾的 `pre`、`code`、`.highlight` 与 `.btn-copy`（复制按钮位置 `right: 20px`）。

改完保存即可，`hugo server` 会热更新；正式构建时 Hugo Pipes 会自动 Minify 和重新计算文件名指纹，不用担心浏览器缓存到旧 CSS。

### ④ 调整页宽 / Logo 尺寸为什么能「即时生效」

- `params.page_width = 60` 与 `params.logo.width = 64`、`params.logo.height = 64` 修改后，**不需要碰任何 CSS 文件**。
- 原理：`styles.html` 在每个页面的 `<head>` 输出一个极小的 `<style>` 块，只写三条 `:root` 变量：`--cactus-page-width: 60rem`、`--cactus-logo-w: 64px`、`--cactus-logo-h: 64px`。
- `main.css` 中的 `.max-width` 写的是 `max-width: var(--cactus-page-width, 48rem)`，`#header #logo` 写的是 `width: var(--cactus-logo-w, 50px); height: var(--cactus-logo-h, 50px)`。CSS 自定义属性在运行时覆盖默认值（逗号后面的 `48rem`/`50px` 只是没配置时的兜底），所以一条规则同时支持默认值和用户覆盖值。
- 注意 `gravatar = true` 时 `<img>` 的 `srcset` 尺寸仍按 `logo.width` 请求对应像素的头像，两者保持一致。

### ⑤ 更换代码高亮主题（内置 20 个 + 如何加新主题）

内置 20 个主题与对应文件（都在 `assets/css/highlight/`）：

`rainbow`、`github`、`atelier-cave-light`、`monokai`、`monokai-sublime`、`solarized-dark`、`solarized-light`、`tomorrow`、`tomorrow-night`、`tomorrow-night-blue`、`tomorrow-night-bright`、`tomorrow-night-eighties`、`vs`、`xcode`、`zenburn`、`hybrid`、`gruvbox-dark`、`paraiso-dark`、`paraiso-light`、`ascetic`。

切换方法：在站点 `hugo.toml` 写 `params.highlight = "monokai"`（注意与 `colorscheme` 是两个独立配置，`colorscheme` 管页面底色文字色，`highlight` 只管代码块内 token 颜色）。

默认映射（`params.highlight` 留空时）：

| 调色板 `colorscheme` | 默认高亮主题 |
| --- | --- |
| `dark` | `rainbow` |
| `white` | `atelier-cave-light` |
| `light` / `classic` | `github` |

添加新主题：
1. 在**你的站点**建 `assets/css/highlight/solarized-custom.css`；
2. 里面写 Chroma 的 CSS 类选择器（`.highlight .k { color: ... }`、`.highlight .s`、`.highlight .c1`、`.highlight .nf` 等——Chroma 常用类名速查：`.k` 关键字、`.kd` 声明关键字、`.s`/`.s2` 字符串、`.c`/`.c1` 注释、`.m` 数字、`.nf` 函数名、`.nb` 内置名、`.o` 运算符、`.p` 标点）；
3. 设 `params.highlight = "solarized-custom"`。`resources.Get "css/highlight/..."` 会优先取你站点这份文件；若文件名打错了，`styles.html` 会 `warnf` 并回退到当前调色板的默认高亮主题，绝不会中断构建。

### ⑥ 切换多语言与新增翻译键

内置 18 个语言文件与对应语言（`ls i18n/` 的精确清单）：

| 文件 | 语言 | 备注 | 文件 | 语言 |
| --- | --- | --- | --- | --- |
| `ar.yaml` | 阿拉伯语 | RTL | `ko.yaml` | 韩语 |
| `ca.yaml` | 加泰罗尼亚语 | LTR | `nl.yaml` | 荷兰语 |
| `de.yaml` | 德语 | LTR | `pl.yaml` | 波兰语 |
| `en.yaml` | 英语 | LTR | `pt-BR.yaml` | 巴西葡萄牙语 |
| `es.yaml` | 西班牙语 | LTR | `ru.yaml` | 俄语 |
| `fa.yaml` | 波斯语 | RTL | `tr.yaml` | 土耳其语 |
| `fr.yaml` | 法语 | LTR | `uk.yaml` | 乌克兰语 |
| `it.yaml` | 意大利语 | LTR | `vi.yaml` | 越南语 |
| `zh-CN.yaml` | 简体中文 | 语言键 `zh-CN` | `zh-TW.yaml` | 繁体中文 |

合计正好 18 个文件（`ar, ca, de, en, es, fa, fr, it, ko, nl, pl, pt-BR, ru, tr, uk, vi, zh-CN, zh-TW`）。RTL 代码还额外识别 `he`（希伯来语）和 `ur`（乌尔都语）：以后想加这两种语言时，自建 `he.yaml` 或 `ur.yaml` 即自动加载 RTL 样式。

切换语言的方法（与 `exampleSite/hugo.toml` 一致）：

1. 声明 `[languages.zh-CN]`（写 `label = "简体中文"`、`title = "..."`、`[languages.zh-CN.params]` 等）和 `[languages.en]`，把 `defaultContentLanguage` 设成默认语言代码。
   - Hugo 0.173 对语言名有严格校验：若只写 `defaultContentLanguage = "zh-CN"` 而**没有**显式写 `[languages.zh-CN]` 表，可能报 `language name must be all lower case`。像 `exampleSite` 那样显式写 `[languages.zh-CN]` 表就完全正常。
   - 菜单建议按语言各写一份 `[[languages.zh-CN.menus.main]]` 和 `[[languages.en.menus.main]]`，英文菜单的内部链接写 `/en/about/` 这类带语言前缀的路径；`url = "/"` 会自动解析到当前语言首页。
2. 内容用 `.en.md` 文件后缀建英文翻译页（如 `content/about.en.md`、`content/posts/hello.en.md`），URL 会自动带 `/en/`。

**新增或修改翻译文案键（不改主题 `i18n/` 文件）**：
- 只想改某一个键：在**你的站点**建 `i18n/zh-CN.yaml`（文件名与主题对应语言文件一致），只写你要覆盖的键即可，例如：

  ```yaml
  index.articles: 我的文章
  tooltip.copy_tip: 点我复制代码
  ```

  Hugo 会把站点 `i18n/` 与主题 `i18n/` 合并，同名 key 以站点为准（已实测验证生效）。
- 只想加一个业务自定义文案：同样可以在站点 `i18n/zh-CN.yaml` 写 `my_company.slogan: 认真生活`，模板里用 `{{ i18n "my_company.slogan" }}` 读取。少量纯业务文字也可以直接放 `[params]` 配置里用 `site.Params` 读，更直观。

### ⑦ 从 Hexo `_config.yml` 逐项迁移配置对照表

把 Hexo `_config.yml`（或 `theme_config`）里的键搬到 Hugo 站点 `hugo.toml` 的 `[params]` 下时，逐项对照如下（`exampleSite/hugo.toml` 可直接抄）：

| Hexo 键 | Hugo 位置与写法 | 迁移注意点 |
| --- | --- | --- |
| `projects_url` | `params.projects_url` | 字符串 URL（外链或站内路径均可） |
| `direction` | `params.direction` | `"rtl"` 或 `"ltr"` |
| `nav` | `[[menus.main]]`（推荐）或 `params.nav` | `menus.main` 每项 `{identifier, name, url, weight}` 保证顺序；若直接粘贴 Hexo 的 map `params.nav = { home = "/", about = "/about/", ... }` 也支持，map 按 home/about/articles/projects/search 优先序输出 |
| `social_links` | `[[params.social_links]]` | 每项 `{icon, link, label}`，字段名与上游完全一样 |
| `tags_overview` | `params.tags_overview` | 布尔值 |
| `posts_overview` | `[params.posts_overview]` 下 `show_all_posts` / `post_count` / `sort_updated` | 子表字段名完全同名 |
| `archive` | `[params.archive]` 下 `sort_updated` | 同名字段 |
| `post` | `[params.post]` 下 `show_updated` | 子表字段同名；front matter 也可单篇覆盖部分行为 |
| `copyright` | `[params.copyright]` 下 `start_year` / `end_year` | `end_year` 不填或 `0` 用当前年份 |
| `error_404` | `[params.error_404]` 下 `enabled` / `title` / `description` | 同名子表 |
| `logo` | `[params.logo]` 下 `enabled` / `width` / `height` / `url` / `gravatar` / `grayout` | 与上游 6 个选项一一对应 |
| `favicon` | `[params.favicon.{desktop,android,apple}]` 下 `url` / `gravatar` | 三档与上游一致 |
| `highlight` | `params.highlight` | 上游在 `source/css/_highlight/` 里的 Stylus 主题名大部分直接可用（20 个内置映射） |
| `colorscheme` | `params.colorscheme` | 四选一或自定义调色板文件名 |
| `page_width` | `params.page_width` | 数字（`rem` 单位） |
| `rss` | `params.rss` | `true`/`false` 或自定义 RSS 路径字符串。Hugo 本身会输出 `index.xml`，`params.rss` 控制 `<head>` 里的 `<link rel="alternate">` |
| `open_graph` | `[params.open_graph]` 下 `fb_app_id` / `fb_admins` / `twitter_id` | `twitter_id` 可带或不带 `@` |
| `mathjax` | `[params.mathjax]` 下 `enabled` | 上游 MathJax 2 自动升级为 v3 `tex-chtml.js`，支持 `$` 和 `\(` 分隔符 |
| `disqus` | `[params.disqus]` 下 `enabled` / `shortname` | 使用新版 Universal `embed.js` 懒加载 |
| `utterances` | `[params.utterances]` 下 `enabled` / `repo` / `issue_term` / `label` / `theme` | 全部透传给 `client.js` 的 script 属性 |
| `google_analytics` | `[params.google_analytics]` 下 `enabled` / `id` | 推荐填现代 `G-XXXX` 或 `UA-` id（gtag 端点） |
| `baidu_analytics` | `[params.baidu_analytics]` 下 `enabled` / `id` | 异步加载 `hm.js` |
| `cloudflare_analytics` | `[params.cloudflare_analytics]` 下 `enabled` / `id` | `id` 填 beacon token |
| `umami_analytics` | `[params.umami_analytics]` 下 `enabled` / `id` / `host` / `script_name` | `host` 末尾有没有 `/` 都能正确处理 |
| `gravatar` | `[params.gravatar]` 下 `email` / `hash` | `hash` 优先；只把 MD5 哈希拼到头像 URL 中 |
| `date_format`（站点级） | `params.date_format` | Hexo 的 `YYYY-MM-DD` 可直接写，会自动转换成 Go 的 `2006-01-02` |
| 上游 `cdn.*` | **已废弃删除** | 本主题所有本地资源都不走 CDN，无需迁移该配置 |

---

## 4. 同步上游 Hexo Cactus 新版指南

当上游 `probberechts/hexo-theme-cactus` 发布新版本（例如样式微调、新增配色、新增 i18n 键）时，按下面步骤安全升级。

### 4.1 第一步：看清哪些脚本能自动重新生成，哪些必须手工合并

运行：

```bash
python3 scripts/sync_from_hexo.py --upstream /path/to/hexo-theme-cactus
```

这个脚本做的事情：

- 在系统临时目录（`tempfile.mkdtemp` + `atexit` 清理）执行 `npm install stylus`，**绝不会**在主题仓库里留下 `node_modules/` 或 `package.json`；
- 用 Stylus 把上游 `style.styl`（去 highlight）与四个 `_colors/*.styl` 编译出来，把颜色映射成 `--cactus-*` 变量，重写 `assets/css/main.css` 与 `assets/css/palettes/*.css`；
- 把内置 20 套 `_highlight/*.styl` 映射为 Chroma 类名生成 `assets/css/highlight/*.css` 与 `base.css`；
- 重新生成 `rtl.css`（注意检查 Vazir 字体文件名是否仍为 `Vazir-Regular.woff2`）、复制字体、`static/images/` 图标，并把上游 `languages/*.yml` 转成 `i18n/*.yaml`。

**它不会、也不能替你做的事情**：

- 不会修改 `layouts/` 下任何模板（`.ejs` 到 `.html` 的模板逻辑转换需要人工判断）；
- 不会更新 `assets/css/icons.css` 或 `assets/css/compat.css`（这是我们手写的补充样式，脚本不碰它们）；
- 不会同步上游 `source/js/main.js` 或 `source/js/search.js` 的新增 JS 逻辑（我们要评估后手工更新 `assets/js/` 里的对应原生模块）。

### 4.2 第二步：对比模板改动（具体 diff 命令）

把上游新旧两个 tag/checkout 分别放在临时目录（或者直接在只读参考仓库里 `git diff v3.0.0..master -- layout source/js`）：

```bash
# 查看上游 layout/ 与 scripts/、source/js 在两个版本间的全部改动
cd /path/to/hexo-theme-cactus
git log --oneline v3.0.0..master -- layout scripts source/js

# 并排比较上游某两个 commit 的 layout 目录差异
diff -ru <(git show <old>:layout/) <(git show <new>:layout/) || true

# 或者保留一份旧版上游解压目录，用普通 diff -ru（加上 --exclude=.git）
diff -ru --exclude=.git /tmp/hexo-cactus-old/layout /path/to/hexo-theme-cactus/layout

# 对本主题重新生成 CSS 后，用 git diff 检查脚本覆盖了什么（前提是你先 commit 过当前状态）
cd /path/to/hugo-theme-cactus
git diff --stat assets/ i18n/ static/
git diff assets/css/main.css | head -120
```

### 4.3 `.ejs` 文件 ↔ 本主题模板对照清单（改了哪个 `.ejs` 就去改这里）

| 上游文件（`layout/...`） | 本主题对应文件 |
| --- | --- |
| `layout.ejs` | `layouts/baseof.html` |
| `index.ejs` | `layouts/index.html` |
| `post.ejs` | `layouts/partials/post/article.html` |
| `page.ejs` | `layouts/partials/post/page.html`（普通页/搜索/标签/分类分流在 `is_post.html` 与 `_default/single.html`） |
| `archive.ejs` | `layouts/partials/archive.html`（入口在 `layouts/archives/list.html`、`term/list.html`、`_default/list.html`） |
| `404.ejs` | `layouts/404.html` |
| `_partial/head.ejs` | `layouts/partials/head.html`、`opengraph.html`、`custom_meta.html`、`styles.html` |
| `_partial/header.ejs` | `layouts/partials/header.html` + `nav_items.html` |
| `_partial/footer.ejs` | `layouts/partials/footer.html` + `nav_items.html` |
| `_partial/scripts.ejs` | `layouts/partials/scripts.html` + `assets/js/*.js`（评论/MathJax/统计逻辑分别在 `comments.html` / `analytics.html` / `mathjax.js`） |
| `_partial/search.ejs` | `layouts/partials/search.html` + `assets/js/search.js` |
| `_partial/comments.ejs` | `layouts/partials/comments.html` + `assets/js/comments.js` |
| `_partial/pagination.ejs` | `layouts/partials/pagination.html` |
| `_partial/post/actions_desktop.ejs` | `layouts/partials/post/actions_desktop.html` + `assets/js/nav.js` / `actions.js` |
| `_partial/post/actions_mobile.ejs` | `layouts/partials/post/actions_mobile.html` + `assets/js/nav.js` / `actions.js` |
| `_partial/post/category.ejs` / `tag.ejs` | `layouts/partials/post/category.html` / `tag.html` |
| `_partial/post/date.ejs` / `title.ejs` / `gallery.ejs` | `layouts/partials/post/date.html` / `title.html` / `gallery.html` |
| `_partial/post/share.ejs` | `layouts/partials/post/share.html`（图标名注意映射到精灵里已有的 `<symbol>`） |
| `scripts/page_title.js` / `meta.js` / `thumbnail.js` | `head.html`（标题、meta 规则）、`custom_meta.html`、`opengraph.html`（缩略图） |
| `source/js/main.js` / `search.js` | `assets/js/nav.js` / `actions.js` 与 `assets/js/search.js` |

### 4.4 同步后核对清单（每次必走）

1. 对比 `main.css` 新增的选择器是否包含我们没用到的 Font Awesome `fa-*` 规则（若有，检查是否该转 SVG 图标类，不要引回图标字体）。
2. 对比 `i18n/*.yaml` 是否有新增 key，补齐 18 个文件的翻译（特别是 `index.*`、`post.*`、`tooltip.*`）。
3. 检查是否出现了新的社交图标或新分享平台——若新增图标不在 45 个精灵里，优先放进主题精灵或站点 `assets/icons/`。
4. 跑完整测试与基准：
   ```bash
   python3 tests/test_theme.py
   /usr/bin/python3 tests/test_browser.py
   python3 scripts/benchmark.py
   ```
5. 检查仓库卫生：`find . -name node_modules -o -name package.json -o -name public -o -name resources -o -name .hugo_build.lock` 应为空，`git status` 只包含预期改动。

---

## 5. 如何跑测试与基准

以下命令都在**主题仓库根目录**执行。

```bash
# 0. 指定 Hugo 二进制（可选，不设时默认找 /root/Projects/ws-cactus-hugo/.tools/hugo/hugo 或 PATH 中的 hugo）
export HUGO_BIN=/path/to/hugo

# 1. 构建与链接完整性测试（20 项，纯标准库 unittest，约 3 秒跑完，全部输出写入临时目录）
python3 tests/test_theme.py
# 或用 unittest 方式单独跑某一项：
# python3 -m unittest tests.test_theme.ThemeBuildTests.test_04_subpath_link_integrity

# 2. 真实 Chromium 交互测试（14 项，Playwright）
# 本机约定使用 /usr/bin/python3（已装 playwright），Chromium 在 /usr/bin/chromium：
/usr/bin/python3 tests/test_browser.py
# 若 Chromium 在别处：
# CHROMIUM_BIN=/path/to/chromium /usr/bin/python3 tests/test_browser.py

# 3. 1000 篇文章构建基准（3 次全新进程构建）与上游本地库资产字节对比
python3 scripts/benchmark.py
# 自定义参数与导出 JSON：
# python3 scripts/benchmark.py --count 1000 --runs 3 --json /tmp/bench.json
```

测试纪律（`tests/test_browser.py` 已严格遵守，未来改测试也请保持）：

- 全局只启动**一个** Chromium 实例（`setUpClass` 启动，`tearDownClass` 在 `try/finally` 里关闭），每个测试只开独立的 `browser.new_context()` 并在 `tearDown` 关闭；
- 本地用 `ThreadingHTTPServer` 绑定随机空闲端口（先 bind 端口 `0` 拿号再传给 Hugo `--baseURL`），服务完 `shutdown()` + `server_close()`；
- 跑完执行 `pgrep -x chromium` 应当没有任何输出。

---

## 6. 常见坑与排障备忘

### 6.1 部署与缓存相关

- **Cloudflare / CDN 4 小时缓存问题**：本主题 CSS 和 JS 经过 `resources.Fingerprint`，URL 形如 `css/cactus.min.7b045c…34a.css`，内容一变文件名就变，天然免疫 4h/30d 强缓存与 HTML 引用旧文件不一致的问题。只有 `static/` 下的固定路径文件（如 `/images/logo.png`、`/fonts/...`）用固定 URL——若你替换了同名静态图片又挂了 CDN，手动清一下这几个固定 URL 的 CDN 缓存即可。
- **`baseURL` 末尾必须带斜杠、子路径部署要整体检查**：
  - 正确：`https://example.com/blog/sub/`；错误：`https://example.com/blog/sub`（少斜杠时 Hugo 拼接相对路径容易出岔子）。
  - 写自定义模板时，站内原始字符串路径用 `partial "href.html" $u`（它会先去掉开头 `/` 再做 `relURL`，保证拼上 `/blog/sub/`）；外链、`mailto:`、`tel:`、`#` 它会原样返回。
  - **千万别对 `.RelPermalink`、`MenuEntry.URL` 或 `Paginator.Prev.URL` 再用 `relURL` 或 `href.html`**：它们已经是含 baseURL 子路径的成品 URL，再套一层会变成 `/blog/sub/blog/sub/...` 死链（我们在测试中专门抓过并修掉了这个问题，`test_04` 的子路径 0 死链断言会守住它）。
- **CSS 里字体的 `../fonts/` 路径**：合并压缩后的 CSS 发布在 `<baseURL>/css/cactus.min.<hash>.css`，里面相对路径 `../fonts/MesloLGS-Regular.woff2` 正好解析到 `<baseURL>/fonts/...`（`static/fonts/` 原样复制到该位置）。如果以后把 Pipes 输出目录名从 `css` 改成别的层级，记得同步检查 `main.css`/`rtl.css` 的字体相对路径。

### 6.2 图标与覆盖机制相关

- **`assets/icons` 覆盖规则**：`icon.html` 只看文件名 `icons/<name>.svg`。所以主题目录下的 `assets/icons/` 我们故意只放 `README.md` 不放 SVG——否则你在主题里放一个 `github.svg`，用户即使想用自己的 `github.svg` 或内置精灵，优先级关系也会让人困惑。用户的自定义或覆盖文件一律放在**用户站点**的 `assets/icons/` 里。
- **sprite `<use>` 失效排查**：`href` 用的是 `#icon-...` 而不是外部 `sprite.svg#icon-...`，只要 `baseof.html` 里输出了精灵 partial，同页引用永远有效。如果自定义页面模板没继承 `baseof.html` 又想用 `icon.html`，记得自己加一行 `{{ partialCached "icons/sprite.html" . "cactus-sprite" }}`。

### 6.3 `partialCached` 与模板缓存相关

- 自定义 pure partial 用 `partialCached` 时，**key 必须覆盖所有影响输出的变量**（语言、主题参数值、方向等）。例如你写了一个根据 `params.colorscheme` 变色的卡片，key 就要写 `printf "card-%s-%s" .Site.Language.Lang site.Params.colorscheme`，别只写 `"card"`。
- `partialCached` 不适合缓存依赖当前页正文/当前页 URL 的 partial（比如 `#toc` 或评论容器），这些用普通 `partial` 每次按页渲染。

### 6.4 上游行为与 DOM 结构的「故意保留」

- **文章页有重复的 id（`#menu`、`#share`）**：原版 `actions_desktop.ejs` 的 `<span id="menu">` 和 `actions_mobile.ejs` 的 `<a id="menu">` 就是同名的（`#share` 同理）。为了「严格保留上游所有 id/class」，我们保留了这个结构，所以 JS 里**绝不裸用** `document.getElementById('menu')` 或全局 `querySelector('#share')`，而是限定在容器内查（`#header-post #menu`、`#footer-post #actions-footer > a#menu`）。以后改 JS 请保持这种容器作用域写法。
- **`#menu-icon-tablet` 在 ≥900px 时被 CSS 强制隐藏**：原版 `actions_desktop.styl` 写了 `@media (min-width: 900px) { #menu-icon-tablet { display: none !important } }`，同时 `@media (max-width: 900px)` 隐藏 `#menu-icon`。
  - 所以在 `1024px` 视口下用户实际能看到并点击的菜单图标是 `#menu-icon`；`#menu-icon-tablet` 只在 `<900px`（如 `800px`）才在界面上可见。
  - 我们的 `test_06` 同时测了 `1024px` 点 `#menu-icon` 展开、`800px` 点 `#menu-icon-tablet` 展开，以及 `1024px` 对 `#menu-icon-tablet` 派发 click 事件验证其监听器绑定正常。不要为了「让 1024px 也能用鼠标点 tablet 图标」去改 CSS 放开它，否则 1024px 屏幕上会并排出现**两个汉堡图标**。
- **移动底栏三个子面板互斥 vs 原版独立 toggle**：上游三个按钮各管各的 toggle，用户很容易把菜单、目录、分享三个面板叠在一起。我们按 WO 允许的优化方案做成了互斥展开（点开当前面板时收起另外两个），体验更干净，测试行为也确定。
- **标签/分类标题不用空白的 `counter.*` 文案**：上游 18 种语言里的 `counter.tag_cloud.one/other` 等值是空字符串，直接 `i18n` 会渲染出空白标题。我们改用 `{{ i18n "index.topics" }} ({{ 计数 }})` 和 `{{ i18n "nav.category" }} ({{ 计数 }})`，任何语言下标题旁都有明确数字。
- **`comments: false` 不能用 `default true` 判断**：Go template（以及 Hugo）的 `default` 函数会把布尔 `false` 当成「空值/零值」而返回默认值 `true`！判断「默认开启但允许显式关闭」的开关（如 `comments`、`math`、`logo.grayout`、`logo.enabled`）必须用 `isset .Params "key"` 或给变量赋初值后 `if isset` 再赋值的写法。`comments.html` 和 `baseof.html` 里都有现成范例。

### 6.5 Go template 与 Hugo 0.17x 专属陷阱

- **管道符 `|` 把值塞给最后一个参数**：`a | f x` 等价于 `f x a`。
  - Hugo 的 `strings.TrimPrefix`、`replaceRE`、`truncate` 的签名把输入字符串放在最后，所以 `$x | strings.TrimPrefix "/"` 是对的；
  - 但 `replace` 的签名是 `replace 输入 旧串 新串`（输入在最前！），`$x | replace "a" "b"` 会变成去替换 `"a"` 这个字面量！同理 `strings.Trim` 输入也在最前，且 Hugo 没有 `strings.ReplaceAll`（用非管道 `replace` 代替）。不确定时一律写显式括号调用：`replace $x "旧" "新"`、`strings.Trim $s " "`。
- **`.Params.type` 在 Hugo 0.169+ 已弃用**：直接读 `.Type`（它会自动优先取 front matter 的 `type` 字段）。
- **`reflect` 命名空间只有 `IsMap` / `IsSlice` 常用**，没有 `reflect.IsString`；判字符串类型用 `eq (printf "%T" $v) "string"` 或 `strings.TrimSpace` 等安全处理。也没有 `typeOf`/`typeIs` 函数，Go 内置的 `printf "%T"` 永远可靠。
- **`MenuEntry.URL` 与 `Paginator.Prev.URL` 不是同一类型**：前者是 MenuEntry 上已解析好的 URL 字符串，后者是 `*page.Pager` 上的 `.URL`（Pager 没有 `.RelPermalink`）。
- **Hugo 只从主题 `hugo.toml` 合并 `[params]`**：`outputs`、`markup.highlight`（特别是 `noClasses = false`）和 `outputFormats` 必须写在用户站点 `hugo.toml` 里。所以给用户讲安装步骤时，一定要给包含这些段落的开箱 `hugo.toml` 片段（`README.md` 与 `README.zh-CN.md` 里已经写好可直接复制的完整块）。
- **`--printUnusedTemplates` 已知提示**：示例站为了用 `content/tags.md`（`type = "tags"`）占据 `/tags/` 而不与 Hugo 自带 taxonomy 索引页撞 URL，设置了 `disableKinds = ["taxonomy"]`。因此 `layouts/_default/taxonomy.html`（给不禁用 `taxonomy` 的用户准备的兜底）以及兼容旧查找路径的 `layouts/_default/term.html`（主入口 `term/list.html` 生效）在示例站构建时会被 `--printUnusedTemplates` 各报一条 `unused` 提示——这是**主动关闭 taxonomy kind 与兼容路径**的预期现象，不影响功能。不加 `--printUnusedTemplates` 的常规构建（含 `--printPathWarnings`）是 0 WARN、0 ERROR。

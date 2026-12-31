# Cactus for Hugo（仙人掌主题 Hugo 版）

一款干净、响应式、极简的 Hugo 主题——**忠实移植自 [Hexo Cactus 3.0.0](https://github.com/probberechts/hexo-theme-cactus)**（原作者 Pieter Robberechts，MIT 许可）。

样式与交互仅由「纯 CSS + Hugo Go 模板 + 零依赖原生 JavaScript」构成：不需要 Node.js 构建链，没有 Sass/Tailwind，没有 jQuery，没有图标字体文件，也没有客户端 highlight.js。内置 4 套配色、RTL（从右往左）排版、18 种界面语言、本地 JSON 搜索、等高行照片画廊与服务端 Chroma 代码高亮。

[English README](README.md)

![Cactus 深色配色首页截图](images/screenshot.png)

## 功能一览

- **原汁原味的排版与配色**：沿用原版 Cactus 布局样式与经典 DOM 结构，Meslo LG 等宽字体（WOFF2 压缩版，保留 TTF 兜底），RTL 自动加载 Vazir 字体；保留原版 Logo 与三档 favicon，支持 Gravatar 头像与 `logo.grayout` 灰度悬停恢复彩色。
- **四套配色轮询切换**：`dark`、`white`、`light`、`classic` 四套变量表与各自默认代码高亮一起按 `data-cactus-theme` 作用域合并进一个压缩、带指纹的 CSS 文件。非文章页顶栏最右端有配色切换按钮，点击按 `Dark → White → Light → Classic → Dark` 循环切换，用 `localStorage` 记忆，并由 `<head>` 中的外部同步小脚本 `theme-init.js` 在首屏绘制前恢复（无闪烁 FOUC、零内联 JS）。文章页应用已记忆的配色，但不显示切换按钮。设 `params.theme_switcher = false` 可关闭。
- **干净直接的首页**：`#about` Markdown 简介与社交链接下面直接接 `#writing` 最新文章列表（默认无 `articles` 大标题，保留「最新发布」小标题、无标签云，设 `tags_overview = true` 可重新开启标签云），文章数量由 `params.posts_overview.post_count` 控制，也支持 `show_all_posts` 分页；另有 `data/projects.yaml` 驱动的 `#projects` 列表。
- **文章、归档与分类标签**：博文（侧栏菜单、TOC、分享按钮）与普通页面（关于、搜索、标签云、分类列表）明确分流；支持 `link` 外链文章新窗口打开、按年份倒序分组的归档分页、12–30px 字号分级标签云（最多 300 个）以及标签/分类词条页。
- **零插件本地搜索 + 顶栏搜索弹层**：Hugo 自定义输出格式生成 `searchindex.json`，原生 JS 用 `textContent` 安全构建结果 DOM。非文章页顶栏右侧与文章页右侧操作栏提供放大镜入口，点击弹出搜索浮层：**输入即实时出结果**（120ms 防抖；按回车或点「搜索」按钮也可立即查询），按 **Esc**、点关闭按钮或点遮罩可关闭。独立 `/search/` 页（`type = "search"`）仍保留原有实时搜索。
- **阅读与互动细节**：桌面端与移动端目录（TOC）、一键复制代码（自动剔除行号）、11 个分享平台、基于 `photos` 参数的等高行照片画廊。
- **48 个内联 SVG 图标**：路径取自 Font Awesome Free 6.x 与 Simple Icons 豆瓣图标，零图标字体请求。在站点 `assets/icons/<名字>.svg` 放同名文件即可覆盖或新增图标。
- **可选第三方集成（默认全部关闭）**：进入视口才懒加载的 Disqus、Utterances 与 Twikoo 评论、Google Analytics、百度统计、Cloudflare Web Analytics、Umami，以及 MathJax v3。内置 Open Graph、Twitter Card、canonical、RSS `<link>` 与自定义 404 页。
- **构建与加载性能**：CSS 与 JS 经 Hugo Pipes `Concat → Minify → Fingerprint` 合并压缩并带 SRI `integrity` 校验；缓存 partial；构建期 Chroma 高亮；语言为 `ar`/`fa`/`he`/`ur` 或 `direction = "rtl"` 时自动启用 RTL。

## 运行要求

- **Hugo ≥ 0.166.0**（`theme.toml` 中声明 `min_version = "0.166.0"`）。**extended（扩展版）与 standard（标准版）均可**——主题使用纯 CSS 与 Hugo 内置 Chroma 高亮，不跑 Sass/SCSS 流水线。开发与测试基于 `hugo v0.173.2` extended，并已在 `hugo v0.166.0` standard 实测通过。
  - 最低版本定为 0.166.0 的原因：主题 partial 模板使用了 `return <值>` 语法返回字符串/切片，该语法自 Hugo v0.166.0 起支持。
- **构建站点本身**：不需要 Node.js、npm、Python 或 Sass。
- **仅「方式一：Hugo Modules」额外需要**：`hugo mod init`、`hugo mod get` 等命令底层会调用 Go 工具链和 `git`，因此**执行模块拉取的机器上需安装 Go（≥ 1.12）与 git**（之后构建不再需要 Go，除非你更新模块；也可执行一次 `hugo mod vendor` 提交 `_vendor` 彻底摆脱依赖）。若服务器没有 Go，直接用方式二或方式三即可。

## 安装

> **仓库地址占位说明：** 下文所有 `github.com/penginman/hugo-theme-cactus`（即 `penginman/hugo-theme-cactus`）均为占位符。仓库正式建仓后，请把 `penginman/hugo-theme-cactus` 替换为真实的 GitHub 用户名/组织名与仓库名。若把主题目录克隆为 `themes/cactus`，记得把站点配置里的 `theme` 改成 `"cactus"`。

### 方式一：Hugo Modules（适合已使用 Hugo Modules 的站点）

在你的 Hugo 站点根目录执行（执行机器需有 Go 与 git）：

```bash
# 仅当站点还没有 go.mod 时执行一次：
hugo mod init github.com/your-username/your-site

hugo mod get -u github.com/penginman/hugo-theme-cactus
```

在站点 `hugo.toml` 中加入模块导入（使用模块时**不要**再写 `theme = …`，`module.imports` 会替代它）：

```toml
[module]
  [[module.imports]]
    path = "github.com/penginman/hugo-theme-cactus"
```

可选：把主题 vendor 到本地 `_vendor` 目录并提交，之后构建不再访问网络也不需要 Go：

```bash
hugo mod vendor
```

### 方式二：Git clone 到 `themes/`（最通用，推荐新手）

在你的 Hugo 站点根目录执行：

```bash
git clone https://github.com/penginman/hugo-theme-cactus.git themes/hugo-theme-cactus
```

然后在站点 `hugo.toml` 中设置 `theme = "hugo-theme-cactus"`（完整配置见下方「快速开始」）。以后升级只需运行 `git -C themes/hugo-theme-cactus pull`。

### 方式三：手动下载 Release 或 ZIP

1. 从 `https://github.com/penginman/hugo-theme-cactus` 下载 Release 压缩包或仓库 ZIP（Code → Download ZIP）。
2. 解压后将主题文件夹移动到站点的 `themes/hugo-theme-cactus` 目录，确保存在 `themes/hugo-theme-cactus/theme.toml`。
3. 在站点 `hugo.toml` 中设置 `theme = "hugo-theme-cactus"`。

## 快速开始

### 立即体验内置示例站

克隆或解压本仓库，并确保主题文件夹名为 `hugo-theme-cactus`（示例站 `hugo.toml` 写了 `themesDir = "../.."` 与 `theme = "hugo-theme-cactus"`，即约定目录结构为 `<父目录>/hugo-theme-cactus/exampleSite`）：

```bash
git clone https://github.com/penginman/hugo-theme-cactus.git hugo-theme-cactus
cd hugo-theme-cactus
hugo -s exampleSite server -D
```

打开终端输出的地址（默认 `http://localhost:1313/`）。示例站为双语站（中文在 `/`，英文在 `/en/`），包含文章、归档、搜索、标签、分类、相册、外链文章和全语法 Markdown 演示。若你修改了主题文件夹名，在命令行显式指定即可，例如：`hugo -s exampleSite server -D --themesDir .. --theme .`（或 `--themesDir <主题父目录> --theme <主题文件夹名>`）。

### 接入你自己的 Hugo 站点

如果还没有站点，先新建一个（`hugo new site my-blog --format toml`，然后 `cd my-blog`），并用上面三种方式之一安装主题。

**重要提醒——以下配置 Hugo 不会从主题自动合并！** Hugo 只会自动深度合并主题 `hugo.toml` 中的 `[params]`。`outputs`、`outputFormats`、`mediaTypes` 和 `markup` 属于站点级配置，**必须写进你自己站点的 `hugo.toml`**（或对应的 `hugo.yaml`）。漏掉 `outputs.home` 里的 `SEARCHINDEX` 或 `markup.highlight` 里的 `noClasses = false`，本地搜索和代码高亮颜色就会失效。

把下面这段完整复制到站点 `hugo.toml`（如果文件里已经有 `baseURL`、`theme` 或 `paginate`，请直接改原有那一行的值、不要重复写同名键；`themes/` 方式安装保留 `theme = "hugo-theme-cactus"`，用 Hugo Modules 安装时请删掉 `theme` 这一行）：

```toml
baseURL = "https://example.com/"
theme = "hugo-theme-cactus" # 使用 Hugo Modules [module.imports] 时省略此行

# 分页大小（也可写 [pagination] pagerSize = 10）
paginate = 10

# 1. 本地搜索索引输出（本地搜索必需）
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

# 2. Chroma 服务端高亮与目录（代码块着色必需）
[markup]
  [markup.highlight]
    codeFences = true
    lineNumbers = false          # 单个代码块加 {linenos=table} 即可显示行号
    lineNumbersInTable = true
    noClasses = false            # 必须为 false：让 Chroma 输出 CSS class，套用主题高亮配色
    style = "monokai"
    tabWidth = 4
    wrapperClass = "highlight"
  [markup.tableOfContents]
    startLevel = 1
    endLevel = 4
  [markup.goldmark.renderer]
    unsafe = true                # 可选：允许 Markdown 内嵌原生 HTML（从 Hexo 迁移旧文时很实用）

# 3. 分类标签与特殊页面路由
[taxonomies]
  tag = "tags"
  category = "categories"

# 推荐：当你用 content/tags.md 和 content/categories.md 作为 Cactus 标签云页/分类页时开启，
# 避免与 Hugo 默认 taxonomy 索引页的 /tags/、/categories/ 路径冲突（/tags/<标签>/ 词条页不受影响）：
disableKinds = ["taxonomy"]
```

再补充 `[params]` 站点信息与导航（全部参数说明见下方「配置对照表」）：

```toml
[params]
  author = "你的名字"
  description = "在喧嚣的世界里留一片安静的绿洲。" # 首页简介，支持 Markdown
  colorscheme = "dark"          # 首次访问默认配色：dark / light / classic / white
  theme_switcher = true         # 非文章页顶栏最右显示 Dark/White/Light/Classic 轮询按钮
  date_format = "Jan 2, 2006"
  tags_overview = false         # false = 首页不显示标签云；true = 在文章列表上方显示标签云

  [params.posts_overview]
    show_all_posts = false      # false = 显示 post_count 篇最新文章；true = 分页显示全部文章
    post_count = 5              # show_all_posts = false 时首页文章数量

  [[params.social_links]]
    icon = "github"
    link = "https://github.com/your-username"
  [[params.social_links]]
    icon = "mail"
    label = "cactus@example.com"
    link = "mailto:cactus@example.com"

# 导航写法 A：Hugo 标准菜单（推荐，支持多语言分别配置）
[[menus.main]]
  identifier = "home"
  name = "首页"
  url = "/"
  weight = 10
[[menus.main]]
  identifier = "about"
  name = "关于"
  url = "/about/"
  weight = 20
[[menus.main]]
  identifier = "articles"
  name = "归档"
  url = "/archives/"
  weight = 30
```

创建对应的内容文件：

```bash
# 普通博文放在 content/posts/ 下
hugo new content posts/my-first-post.md
```

特殊页面的 front matter 写法如下（也可直接从 `exampleSite/content/` 复制现成文件）：

| 站点文件路径 | Front matter（TOML 写法，放在 `+++` 之间） |
| --- | --- |
| `content/archives/_index.md` | `title = "归档"`、`type = "archives"` |
| `content/search.md` | `title = "搜索"`、`type = "search"`、`comments = false` |
| `content/tags.md` | `title = "标签"`、`type = "tags"`、`comments = false` |
| `content/categories.md` | `title = "分类"`、`type = "categories"`、`comments = false` |
| `content/about.md` | `title = "关于"`（普通页面，无需 `type`） |

> 如果你更想用 Hugo 自带的 `/tags/`、`/categories/` taxonomy 列表页，而不是自定义标签云/分类列表页：删掉 `disableKinds = ["taxonomy"]`，并且不要创建 `content/tags.md` 与 `content/categories.md` 即可。具体标签词条页 `/tags/<标签>/` 无论哪种方式都正常工作。

启动本地预览（`-D` 表示包含草稿）：

```bash
hugo server -D
```

### 新建文章：Markdown 全语法模板

直接复制仓库里的 `exampleSite/content/posts/markdown-syntax-showcase.md` 到你站点的 `content/posts/` 目录，就能以一篇全语法模板开始写作。它覆盖标题（H1–H6 与自动目录）、强调、有序/无序/任务列表、引用、表格、多语言围栏代码块（含 `{linenos=table}` 行号用法）、脚注、原生 HTML、Emoji 与 MathJax 公式，并说明了哪些扩展语法不受 Goldmark 原生支持。复制后记得修改 `title` 和 `date`。

### 首页项目列表（`data/projects.yaml`）

在站点 `data/projects.yaml` 中配置首页 `#projects` 区块。支持直接写列表，也支持顶层 `projects:` 键包一层列表：

```yaml
- name: my-project
  url: https://github.com/your-username/my-project
  desc: 一句简短的 **Markdown** 项目介绍。
- name: another-project
  url: https://example.com
  desc: 另一个项目介绍。
```

## 配置对照表（Hexo `_config.yml` ↔ Hugo `params`）

除特别说明外，所有参数都放在站点 `hugo.toml` 的 `[params]` 下。主题默认值在主题根目录 `hugo.toml` 中，会自动深度合并；带完整中文注释的示例配置见 `exampleSite/hugo.toml`。

### 站点与外观参数

| Hexo Cactus 配置项 | Hugo 配置键 | 默认值 | 说明 |
| --- | --- | --- | --- |
| 站点标题 / 描述 | 顶层 `title` / `params.description` | — / `""` | 站点标题；`params.description` 作为首页 `#about` 简介并以 Markdown 渲染（未设置时回退页面/站点描述） |
| `author` | `params.author` | 页脚回退 `.Site.Title` | 文章页署名与页脚默认作者名；可按语言或单篇文章覆盖 |
| `colorscheme` | `params.colorscheme` | `"dark"` | 首次访问默认配色：`dark` / `light` / `classic` / `white`（或自定义调色板文件名，在用户手动切换前生效） |
| `theme_switcher` | `params.theme_switcher` | `true` | 是否在非文章页顶栏最右端显示配色轮询按钮（`Dark → White → Light → Classic`）；选择结果存于 `localStorage` 的 `cactus-color-scheme`，文章页同样按记忆配色渲染但不显示按钮 |
| `direction` | `params.direction` | `"ltr"` | `"rtl"` 加 `rtl` body 类并合并 `rtl.css`（Vazir 字体）；语言为 `ar`/`fa`/`he`/`ur` 也会自动启用 |
| `highlight` | `params.highlight` | `""`（随配色默认） | 20 种内置高亮主题之一（见「自定义」）；填错名字只警告并回退，不会构建失败 |
| `page_width` | `params.page_width` | `48` | 页面最大宽度，单位 `rem`（`--cactus-page-width`） |
| `nav` | `menus.main` 或 `params.nav` | — | 导航菜单，详见下方「导航配置」 |
| `social_links` | `params.social_links` | — | 列表项 `{icon, link, label}`：`icon = "mail"` 用信封图标并带 `u-email` 类，`"rss"` 用 RSS 图标，其余按图标名渲染并带 `u-url`、`rel="noopener me"`；`label` 缺省取 `icon` 作为悬停提示 |
| `projects_url` | `params.projects_url` | `""`（回退 `/`） | 首页 `#projects` 标题链接指向的地址 |
| `tags_overview` | `params.tags_overview` | `false` | `false` 时首页不渲染标签云（「最新发布 / Most recent」小标题固定保留）；`true` 时在文章列表上方恢复标签云块。顶部导航栏「标签」链接不受影响；`#writing` 的 `.h1` 标题已去掉，简介后接小标题与文章列表 |
| `posts_overview.show_all_posts` | `params.posts_overview.show_all_posts` | `false` | `true` 首页分页显示全部文章；`false` 只显示最近 `post_count` 篇 |
| `posts_overview.post_count` | `params.posts_overview.post_count` | `5` | 首页文章列表条数（`show_all_posts = false` 时生效） |
| `posts_overview.sort_updated` | `params.posts_overview.sort_updated` | `false` | 首页按 `lastmod` 排序并显示更新日期 |
| `archive.sort_updated` | `params.archive.sort_updated` | `false` | 归档页按 `lastmod` 年份分组与排序 |
| `post.show_updated` | `params.post.show_updated` | `false` | 当 `lastmod` 不同于 `date` 时，在文章页显示 `(Updated: …)` |
| `date_format` | `params.date_format` | `"Jan 2, 2006"` | Go 时间格式（如 `"2006-01-02"`），同时兼容 `YYYY-MM-DD` 记号自动转换 |
| — | `params.search` | `true` | `true` 时显示非文章页顶栏与文章侧栏操作区里的搜索弹层放大镜按钮（`false` 则隐藏这些入口）；独立搜索页是否渲染搜索框仍由该页 `type = "search"` 或 `search = true` 控制 |
| `copyright.start_year / end_year` | `params.copyright.start_year / end_year` | `2016` / `0` | `end_year = 0` 自动取当前年份；起止相同只显示一年 |
| `error_404.*` | `params.error_404.{enabled,title,description}` | 开启 | 404 页面标题与说明文案 |
| `logo.*` | `params.logo.{enabled,width,height,url,gravatar,grayout}` | 50×50 `/images/logo.png` | `gravatar = true` 使用 Gravatar 头像；`grayout = true` 平时灰度、悬停变彩色 |
| `favicon.*` | `params.favicon.{desktop,android,apple}.{url,gravatar}` | `/images/favicon.ico`、`favicon-192x192.png`、`apple-touch-icon.png` | `gravatar = true` 改用 Gravatar 头像（`?s=48/192/180`） |
| `gravatar.*` | `params.gravatar.{email,hash}` | 空 | 优先用 `hash`（MD5），否则本地计算去空格转小写后的 `email` 的 MD5；只会向 Gravatar 请求哈希 URL，不发送明文邮箱 |
| `rss` | `params.rss` | `true` | `true` 链接站点 RSS；字符串指定自定义 RSS 地址；`false` 不输出 RSS `<link>` |
| `open_graph.*` | `params.open_graph.{fb_app_id,fb_admins,twitter_id}` | 空 | 输出 Open Graph 与 Twitter Card 元数据，`twitter_id` 自动补 `@` |

### 第三方服务（默认全部关闭）

| Hexo 配置项 | Hugo 配置键 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `mathjax.enabled` | `params.mathjax.enabled`（另支持 `src`） | `false` | 异步加载 MathJax v3（`tex-chtml.js`）；`src` 可换自定义 CDN；仍受单篇 `math` front matter 控制 |
| `disqus.*` | `params.disqus.{enabled,shortname}` | `false` | 滚动进入视口时才懒加载 Disqus 到 `#disqus_thread` |
| `utterances.*` | `params.utterances.{enabled,repo,issue_term,label,theme}` | `false`（`issue_term = "pathname"`，`theme = "github-dark"`） | 懒加载 Utterances，`repo` 格式为 `"owner/repo"` |
| `twikoo.*` | `params.twikoo.{enabled,envId,lang}` | `false`（`lang = "zh-CN"`） | 懒加载 Twikoo（自建评论服务），`envId` 腾讯云环境填 envId，Vercel 自建填完整地址 |
| `google_analytics.*` | `params.google_analytics.{enabled,id}` | `false` | `async` 加载 `gtag.js`（例如 `id = "G-XXXXXXXXXX"`） |
| `baidu_analytics.*` | `params.baidu_analytics.{enabled,id}` | `false` | `async` 加载百度 `hm.js` |
| `cloudflare_analytics.*` | `params.cloudflare_analytics.{enabled,id}` | `false` | `defer` 加载 `beacon.min.js` 并带 `data-cf-beacon` |
| `umami_analytics.*` | `params.umami_analytics.{enabled,id,host,script_name}` | `false`（`script_name = "umami.js"`） | 从 `host` 加载 Umami 脚本并带 `data-website-id` |

### 导航配置（`menus.main` 与 `params.nav`）

只要 `menus.main` 有内容，就优先使用 Hugo 菜单。菜单文案优先取当前语言 `i18n` 里的 `nav.<identifier>` 翻译（比如 `identifier = "home"` 会自动随语言显示「首页 / Home」），找不到翻译时回退到 `name`。

**写法 A：Hugo 标准菜单 `menus.main`（推荐）**

```toml
[[menus.main]]
  identifier = "home"
  name = "首页"
  url = "/"
  weight = 10
[[menus.main]]
  identifier = "about"
  name = "关于"
  url = "/about/"
  weight = 20
[[menus.main]]
  identifier = "articles"
  name = "归档"
  url = "/archives/"
  weight = 30
```

多语言站点请用每种语言自己的菜单（如 `[[languages.en.menus.main]]`、`[[languages.zh-CN.menus.main]]`，参考 `exampleSite/hugo.toml`）。菜单 URL 由 Hugo 处理，会自动适配 `baseURL` 子路径。

**写法 B：`params.nav`（兼容 Hexo 的兜底写法）**

Map 写法（优先按 `home`、`about`、`articles`、`projects`、`search` 顺序，其余键按字母序排列）：

```toml
[params.nav]
  home = "/"
  about = "/about/"
  articles = "/archives/"
  projects = "https://github.com/penginman/hugo-theme-cactus"
```

或列表写法（支持 `identifier`/`name`/`label` 与 `url`/`link`）：

```toml
[[params.nav]]
  name = "首页"
  url = "/"
[[params.nav]]
  name = "关于"
  url = "/about/"
```

### 社交链接图标名

`params.social_links` 的 `icon` 可直接使用以下 45 个内置图标名：

`android`、`angle-left`、`angle-right`、`apple`、`archive`、`arrow-up`、`bars`、`bilibili`、`chevron-left`、`chevron-right`、`chevron-up`、`clone`、`digg`、`discord`、`docker`、`douban`、`envelope`、`facebook`、`get-pocket`、`github`、`gitlab`、`hacker-news`、`instagram`、`keybase`、`linkedin`、`list`、`mastodon`、`medium`、`npm`、`pinterest`、`reddit`、`rss`、`share-alt`、`slack`、`stack-overflow`、`steam`、`stumbleupon`、`tag`、`telegram`、`tumblr`、`twitter`、`weibo`、`x-twitter`、`youtube`、`zhihu`。

特殊别名：`icon = "mail"` 自动映射为 `envelope`（信封图标）；`icon = "rss"` 使用 RSS 图标。放在你站点 `assets/icons/<名字>.svg` 的自定义图标同样可以直接写 `icon = "<名字>"`（例如 `wechat.svg` 对应 `icon = "wechat"`）。

### 多语言与 RTL

主题在 `i18n/` 内置 18 种界面语言：

`ar`、`ca`、`de`、`en`、`es`、`fa`、`fr`、`it`、`ko`、`nl`、`pl`、`pt-BR`、`ru`、`tr`、`uk`、`vi`、`zh-CN`、`zh-TW`。

只切换界面语言：修改 `defaultContentLanguage` 并显式声明 `[languages.<语言代码>]`（`zh-CN` 这类带大写字母的代码尤其要显式声明）。做多语言站点示例：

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

然后内容文件用语言后缀区分（如 `posts/hello.en.md`、`about.en.md`、`archives/_index.en.md`），并配置各语言的 `[[languages.<语言>.menus.main]]` 与 `[languages.<语言>.params]`。直接参考 `exampleSite/hugo.toml` 和 `exampleSite/content/` 目录结构最省事。

## Front Matter（文章头信息）字段

```toml
+++
title = "文章标题"
date = 2026-12-29T12:00:00+08:00
lastmod = 2026-12-30T09:00:00+08:00
draft = false
description = "一句话摘要，用于 SEO 描述与预览。"
author = "特约作者"
tags = ["Hugo", "Cactus"]
categories = ["随笔"]
comments = true
math = false
+++
```

| 字段 | 类型 | 作用 |
| --- | --- | --- |
| `title` | 字符串 | 文章/页面标题（H1 与 `<title>`） |
| `date` | 日期 | 发布日期，显示在文章列表与文章头部（ISO 8601 `<time datetime>`） |
| `lastmod` | 日期 | 更新时间；开启 `sort_updated` 或 `post.show_updated` 时使用 |
| `draft` | 布尔值 | Hugo 内置草稿标记。正式构建不输出草稿；本地用 `hugo server -D` 预览草稿 |
| `description` | 字符串 | 用作 `<meta name="description">`（缺省依次回退 `.Summary`、`params.description`） |
| `author` | 字符串 | 覆盖 `params.author`，作为本文顶部署名 |
| `link` | 字符串 | 外链文章：列表中的标题直接指向该 URL，带 `target="_blank" rel="noopener"` |
| `photos` | 数组 | 正文上方照片画廊（`.article-gallery`）。元素可为字符串 `"/images/a.jpg"` 或 map `{src = "/images/a.jpg", width = 1200, height = 800}` |
| `comments` | 布尔值 | 默认 `true`；写 `comments = false` 则单篇不输出 Disqus/Utterances/Twikoo 容器 |
| `math` | 布尔值 | 当站点开启 `params.mathjax.enabled = true` 时默认加载 MathJax；写 `math = false` 可让本页跳过。只有全局 `mathjax.enabled = true` 才会真正加载脚本 |
| `meta` | 字符串数组或 map | 自定义 `<head>` `<meta>` 标签。字符串写法：`'name="robots";content="index,follow"'`；map 写法：`{name = "robots", content = "index,follow"}` 或 `{property = "og:locale", content = "zh_CN"}`。只输出 `name`/`property`/`http-equiv` 与 `content` 且自动 HTML 转义 |
| `images` / `thumbnail` / `banner` | 数组 / 字符串 | OG/Twitter 分享缩略图（优先 `thumbnail` 或 `banner`，再取 `images` 第一张） |
| `type` | 字符串 | 特殊页面类型：`search`、`tags`、`categories`；归档 section 写 `archives` |
| `search` | 布尔值 | 普通页面设 `search = true` 也会渲染本地搜索框 |
| `tags` / `categories` | 数组 | Hugo 分类法字段，渲染文章标签/分类链接、标签云和分类列表 |

## 不改主题文件做自定义

利用 Hugo 的资源挂载优先级：**放在你自己站点 `assets/` 下的同名文件会优先于主题文件**。所有自定义都放在站点目录里，升级主题时不会覆盖你的修改。

### 自定义配色

在**你的站点**新建 `assets/css/palettes/sepia.css`，在 `:root` 下定义全套 `--cactus-*` 变量（直接复制主题 `assets/css/palettes/dark.css` 改色最稳妥）：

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

然后把站点配置里的 `params.colorscheme` 设为 `"sepia"`。找不到配色文件时主题会打印警告并回退到 `dark`。

如果只想微调几条样式，在**你的站点**新建 `assets/css/custom.css`，主题检测到后会自动拼进压缩后的 CSS 包。

### 覆盖或新增图标

在**你的站点**放 `assets/icons/<名字>.svg`（内容为完整的 `<svg …>…</svg>`）。图标 partial 会直接内联文件内容（外层套自动缩放到 `1em` 的 `.icon-custom` 容器）：

- **与内置图标同名**（如 `assets/icons/github.svg`）：全站覆盖该内置图标。
- **新名字**（如 `assets/icons/wechat.svg`）：立即可在 `params.social_links` 里写 `icon = "wechat"` 使用，或在自定义模板里调用 `{{ partial "icon.html" (dict "name" "wechat") }}`。

### 自定义代码高亮配色

`assets/css/highlight/` 内置 20 套高亮配色：

`ascetic`、`atelier-cave-light`、`github`、`gruvbox-dark`、`hybrid`、`monokai`、`monokai-sublime`、`paraiso-dark`、`paraiso-light`、`rainbow`、`solarized-dark`、`solarized-light`、`tomorrow`、`tomorrow-night`、`tomorrow-night-blue`、`tomorrow-night-bright`、`tomorrow-night-eighties`、`vs`、`xcode`、`zenburn`。

未设置 `params.highlight`（留空 `""`）时按调色板默认映射：
- `dark` → `rainbow`
- `white` → `atelier-cave-light`
- `light` / `classic` → `github`

指定全局高亮主题例如写 `params.highlight = "monokai"`。想加自己的高亮主题，在**你的站点**放 `assets/css/highlight/mytheme.css`（编写 Chroma 类样式，例如 `.highlight .k { color: #...; }`），再设置 `params.highlight = "mytheme"`。填了不存在的名字只会警告并回退到默认高亮配色。

### 覆盖模板文件

这是标准 Hugo 主题：任何 `layouts/` 下的模板都可以通过在**你的站点**同名路径放置文件来覆盖（例如站点 `layouts/partials/header.html` 覆盖主题同名 partial）。

## 子路径部署

Cactus 支持部署在子路径下，例如 `https://example.com/blog/`：

1. 站点 `hugo.toml` 里设置 `baseURL = "https://example.com/blog/"`——**末尾斜杠请保留**。
2. CSS/JS 资源、Logo、favicon、导航链接与 `searchindex.json`（含搜索浮层 `data-index-url`）都通过 Hugo `relURL`/菜单 URL 机制生成，会自动带上 `/blog/` 前缀。

## 搜索弹层与配色轮询说明

- **搜索弹层**：点击非文章页顶栏右侧工具组或文章右侧操作栏的放大镜打开。**实时搜索**——输入关键词后经 120ms 防抖即显示结果，按 **回车** 或点击 **搜索** 按钮也可立即查询（可用中文/英文单词及多词组合）。结果通过 `textContent` 安全渲染并高亮关键词，无结果时显示 `search.no_results` 提示。按 **Esc**、点右上角 × 关闭按钮或点击半透明遮罩均可关闭。若 `menus.main` / `params.nav` 中已配置 `search` 菜单项，原菜单文字链接继续指向 `/search/` 独立搜索页，不与放大镜冲突，也不会产生重复 DOM id。
- **配色轮询**：非文章页顶栏最右按钮按 `dark → white → light → classic → dark` 循环；四套默认高亮主题随配色同步切换（`dark→rainbow`、`white→atelier-cave-light`、`light/classic→github`）。选择写入 `localStorage` 的 `cactus-color-scheme`，刷新后由 `<head>` 内同步加载的外部 `theme-init.js` 提前恢复 `data-cactus-theme` 属性，零内联脚本、无闪烁。若显式配置 `params.highlight = "monokai"` 则作为全局高亮覆盖固定生效；设 `params.theme_switcher = false` 可同时隐藏按钮并停止加载 `theme-init.js`。

文章列表分页（`show_all_posts = true`）使用站点 `hugo.toml` 的 `[pagination] pagerSize` 控制每页条数，分页条直接跟在列表下方、不带额外标题。
3. 执行 `hugo` 构建，或本地用 `hugo server --baseURL https://example.com/blog/` 验证子路径访问。

## 实测性能数据

在开发机上用 **Hugo v0.173.2 extended** 实测：生成 **1,000 篇**带 Go 代码块、标签和分类的合成文章，连续 3 次清理输出目录并启动全新 Hugo 进程构建，取中位数：

- **构建耗时与吞吐**：中位耗时 **2,715.95 ms**（3 次范围 2,499–2,756 ms），共产出 **1,535 个 HTML 页面**（含文章、标签/分类词条页、归档分页页），吞吐约 **565.2 页/秒**。
- **CSS + JS 体积**：合并压缩后每页 **57,822 B**（gzip 约 **12,122 B**，另有 219 B 同步防闪烁 `theme-init.js`）；对比上游 Hexo Cactus 前端资源栈（jQuery + clipboard.js + Font Awesome CSS + justifiedGallery JS/CSS + 原版 `main.js`/`search.js`）合计 **231,773 B**（gzip 约 **64,825 B**），原始体积约为上游的 1/4（缩小约 75%）、gzip 后约为上游的 1/5.35（缩小约 81%）。上游数字还**未计入** highlight.js 客户端库及其 CSS，算上代码高亮后浏览器端差距更大。
- **字体与图标**：Meslo LG WOFF2 为 **157,160 B**（上游 TTF 为 **636,152 B**）；内联 SVG 精灵替代了三个 Font Awesome WOFF2 文件（合计 **283,092 B**），首次访问省去约 283 KB 字体下载。

不同 CPU/磁盘下构建耗时会浮动；静态资源字节数只取决于主题自带文件本身。

## 已知限制与常见问题（FAQ）

### 已知限制

- **只支持 Hugo Goldmark 原生语法**：Hugo 默认 Markdown 引擎是 Goldmark，**不原生渲染 Mermaid 图表、MDX（Markdown 中写 JSX 组件）、Admonitions 提示框（`:::note` 或 GitHub `> [!NOTE]`）、Obsidian `[[维基链接]]` 与 `==高亮==`**。这些需求请用 Hugo 短代码（shortcodes）、自定义 render hook，或配合 `[markup.goldmark.renderer] unsafe = true` 写原生 HTML。
- **不用客户端 highlight.js**：代码高亮全部在构建期由 Chroma 完成。务必在站点配置 `noClasses = false`，否则代码块没有颜色。
- **无内置评论后端**：评论依赖第三方服务（Disqus、Utterances 或 Twikoo），需在 `[params]` 中配置启用。

### FAQ

**Q：代码块没有颜色，或者搜索页搜不到任何内容？**
检查**你自己站点**的 `hugo.toml` 是否写了 `[markup.highlight] noClasses = false` 和 `[outputs] home = ["HTML", "RSS", "SEARCHINDEX"]`（以及配套的 `mediaTypes`、`outputFormats` 段）。Hugo 不会从主题继承这几段。另外确认站点根路径下确实生成了 `searchindex.json`。

**Q：`/tags/`、`/categories/` 不是 Cactus 的标签云/分类页，或者提示路径冲突？**
按「快速开始」创建 `content/tags.md`（`type = "tags"`）、`content/categories.md`（`type = "categories"`）并设置 `disableKinds = ["taxonomy"]`。`/tags/<标签>/` 等词条页不受影响。

**Q：设置 `defaultContentLanguage = "zh-CN"` 后报错 `language name must be all lower case`？**
部分 Hugo 版本在未显式声明语言表时会严格校验原始语言名大小写。请在 `hugo.toml` 中显式加上 `[languages.zh-CN]` 表（参考 `exampleSite/hugo.toml` 的写法）即可。

**Q：怎么换 favicon 或用 Gravatar 当头像/图标？**
- 自定义图标文件：把图标放进站点 `static/images/`（如 `favicon.ico`、`favicon-192x192.png`、`apple-touch-icon.png`），并把 `params.favicon.*.url` 指向它们（以 `/` 开头的路径会被 Cactus 用 `relURL` 处理，子路径部署也能正确带前缀）。
- Gravatar：设置 `params.gravatar.email = "cactus@example.com"`（或预先算好的 `hash`），再打开 `params.logo.gravatar = true` 和/或 `params.favicon.desktop.gravatar = true`（以及 `android`/`apple`）。主题只把 MD5 哈希发给 Gravatar，不会发送明文邮箱。

**Q：如何切换 RTL 或界面语言？**
设置 `params.direction = "rtl"`（会加上 `rtl` body 类和 `dir="rtl"`，并合并 Vazir 字体与 RTL 样式）。当站点语言为 `ar`、`fa`、`he`、`ur` 时也会自动开启 RTL。切换语言请改 `defaultContentLanguage` 并声明 `[languages.<代码>]`（支持上文列出的 18 种 `i18n` 语言）。

**Q：默认情况下页面加载会请求第三方统计、评论或 MathJax 服务吗？**
不会。它们默认全部 `enabled = false`，默认站点零第三方请求。开启后脚本也都用 `async`/`defer` 加载，Disqus、Utterances 与 Twikoo 只在滚动接近视口时才懒加载。

**Q：服务器没装 Go，能用 Hugo Modules 安装吗？**
不能直接用 `hugo mod get`（它会调用 `go` 命令）。你可以任选其一：在拉取模块的机器上装 Go；先在有 Go 的机器上执行 `hugo mod vendor` 并把 `_vendor` 一起部署/提交；或者直接改用方式二（`git clone` 到 `themes/`）或方式三（下载 ZIP）。只要主题已在 `themes/` 或 `_vendor` 中，构建站点完全不需要 Go、Node、npm 或 Python。

**Q：遇到问题去哪反馈？**
到 GitHub 仓库提 Issue（`https://github.com/penginman/hugo-theme-cactus/issues`，建仓后将 `penginman/hugo-theme-cactus` 替换为真实路径）。附上 `hugo version` 输出、安装方式和最小可复现配置。

## 贡献与许可致谢

欢迎通过 Pull Request 提交问题修复、翻译改进与文档改进。请保持主题零前端构建依赖（不引入 Node/npm 构建步骤、jQuery 或客户端 CSS 框架），并保持对原版四套配色与布局结构的忠实还原。

- **主题代码**：[MIT License](LICENSE)，包含上游 [Hexo Cactus](https://github.com/probberechts/hexo-theme-cactus) 作者 Pieter Robberechts 及配色贡献者（Gabriela Thumé、Natalya Kosenko）的原始版权。
- **内联 SVG 图标路径**：Font Awesome Free 6.x 图标遵循 **CC BY 4.0**（© Fonticons, Inc.，https://fontawesome.com/license/free）；`douban` 图标来自 Simple Icons，遵循 **CC0 1.0**。
- **字体**：Meslo LG 与 Vazir 按各自上游开放字体许可再分发。

---
title: "Markdown 全语法示例 · 主题模板文"
date: "2026-12-29T12:00:00+08:00"
tags:
  - Markdown
  - 模板
  - Hugo
categories:
  - 教程
summary: "一篇覆盖 Hugo Goldmark 默认支持的全部常用标记的原创模板文；新建文章时可直接复制本文替换内容。"
math: true
---

> **使用提示**：本文可作为新文章的模板直接复制（复制后修改 `title`、`date`、`tags`、`categories`、`summary` 即可）。
> 全文原创撰写，标记分类骨架参考 [CommonMark Spec](https://spec.commonmark.org/)、[GitHub Flavored Markdown Spec](https://github.github.com/gfm/) 与 [GitHub Flavored Markdown Elements Showcase](https://gist.github.com/johnfoderaro/d2daac65c97fbbedd5ddf59cf816167b)，未逐字复制任何第三方示例文本。

## 1. 标题层级与自动目录

下方依次展示正文内的 H1–H6 六级标题（文章自身的标题已作为页面主标题渲染）。主题目录面板默认收录 1–4 级标题，点击侧边 `#toc` 或移动端底部目录按钮即可跳转。

# 一级标题 H1（正文内演示）

## 二级标题 H2：章节

### 三级标题 H3：小节

#### 四级标题 H4：要点

##### 五级标题 H5：细节补充

###### 六级标题 H6：最小标题

## 2. 段落、换行与行内强调

普通段落用来承载正文叙述，行高与字间距沿用原版主题的排版节奏。下面这一句演示行内强制换行：  
这行文字由上一行行尾的两个空格触发 `<br>` 换行。

行内样式一览：*斜体（asterisk）*、_斜体（underscore）_、**粗体**、__粗体（underscore）__、***加粗斜体***、~~删除线~~、`行内代码` 与转义后的字面符号 \*不是斜体\*。

## 3. 列表与任务列表

无序列表与嵌套结构：

- 第一层条目 A
  - 第二层条目 A.1（缩进两个或四个空格均可）
  - 第二层条目 A.2
    - 第三层条目 A.2.1
- 第一层条目 B

有序列表（起始序号可自定义）：

3. 第三步：从 3 开始编号
4. 第四步：自动顺延
   1. 嵌套有序项 4.1
   2. 嵌套有序项 4.2
5. 第五步：回到外层

GFM 任务列表（只读复选框，用于核对写作或发布清单）：

- [x] 配置 `lineNumbersInTable = true` 与表格行号样式
- [x] 确认行号竖排且与代码行逐行对齐
- [ ] 替换为你的真实正文与封面图

## 4. 引用块与水平分割线

单层引用：

> 简约不是少，而是没有多余。—— 主题设计理念示意语

嵌套引用、引用内列表与代码：

> 外层引用段落，说明引用块的颜色与引号样式。
>
> > 内层引用：多级嵌套仍保持左侧留白与主题引用色。
>
> - 引用内列表项 1
> - 引用内列表项 2
>
> 引用内代码：`hugo --gc --minify`

分割线 `---`（三个及以上连字符）：

---

## 5. 链接与图片

- 行内链接：[CommonMark 官网](https://commonmark.org/)（外部链接）
- 带 title 属性的链接：[GFM 规范](https://github.github.com/gfm/ "GitHub Flavored Markdown Spec")（鼠标悬停可看到提示）
- 引用式链接：[Hugo 文档][hugo-docs] 与 [Markdown 指南][md-guide]
- 自动链接：<https://example.com/docs/autolink>（Goldmark 默认开启 GFM autolink 扩展，裸写 https://example.com/gfm-autolink 也会识别）
- 站内相对路径链接：[Chroma 高亮说明][rel-link-chroma]（使用相对路径引用式链接，部署在任意子路径下同样可达）

[hugo-docs]: https://gohugo.io/documentation/
[md-guide]: https://www.markdownguide.org/
[rel-link-chroma]: ../chroma-server-side/

图片使用 `exampleSite/static/demo/` 下已提供的本地演示图，配合相对当前页面 URL 的路径（`../../demo/...`）保证在任意子路径部署下都能命中静态资源：

![主题演示封面图：暖色几何桌面静物](../../demo/cover.jpg)

图注说明（Markdown 本身没有原生 caption 语法，可用脚注或图片下方小字段落补充，也可点击上方图片在新标签页查看原图 [查看原图](../../demo/cover.jpg)）：

![画廊示例图 1](../../demo/gallery-1.jpg)
![画廊示例图 2](../../demo/gallery-2.jpg)

## 6. 表格（GFM Table）

| 语法特性 | 对齐方式 | 示例 / 写法 |
| :--- | :---: | ---: |
| 行内代码混排 | 居中 | `git status` 与 `git diff` |
| 左对齐文本 | 左对齐 | 字符靠左排列 |
| 数值右对齐 | 右对齐 | 12,345.67 |
| 链接混排 | 左对齐 | [项目主页](https://example.com/project) |
| 强调混排 | 居中 | **粗体** 与 *斜体* |

## 7. 多语言带行号代码块（Chroma 高亮 + 复制按钮）

以下代码块均带 `{linenos=table}`，生成左右两列 `<td class="lntd">` 表格：左列为竖排 `.lnt` 行号，右列为 `.line` 代码行；鼠标悬停代码块左上角/右上角区域可点击复制按钮，复制内容会自动剔除行号。

### Go

```go {linenos=table}
package main

import (
	"fmt"
	"strings"
)

func greet(name string) string {
	return fmt.Sprintf("Hello, %s!", strings.TrimSpace(name))
}

func main() {
	fmt.Println(greet("  Reader  "))
}
```

### Python

```python {linenos=table}
from pathlib import Path


def list_markdown_files(root: Path) -> list[Path]:
    """Return sorted markdown files under root."""
    return sorted(p for p in root.rglob("*.md") if p.is_file())


if __name__ == "__main__":
    for path in list_markdown_files(Path("content")):
        print(path.as_posix())
```

### JavaScript

```javascript {linenos=table}
const weights = [0.2, 0.3, 0.5];

function weightedScore(values, w = weights) {
  return values.reduce((acc, v, i) => acc + v * (w[i] ?? 0), 0);
}

const score = weightedScore([80, 90, 100]);
console.log(`score = ${score.toFixed(1)}`);
```

### Bash

```bash {linenos=table}
#!/usr/bin/env bash
set -euo pipefail

THEME_DIR="${1:-themes/my-theme}"
THEME_NAME="${THEME_DIR##*/}"

echo "Building site with theme $THEME_NAME in $THEME_DIR"
hugo --theme "$THEME_NAME" --gc --minify
```

### JSON

```json {linenos=table}
{
  "name": "my-hugo-site",
  "version": "3.0.0",
  "private": true,
  "scripts": {
    "build": "hugo --gc --minify"
  },
  "colorschemes": ["dark", "light", "classic", "white"]
}
```

下面额外给一段不带行号的普通围栏代码块作对比（行号由 `{linenos=table}` 显式开启）：

```text
plain block without line numbers
second line stays clean
```

## 8. 脚注、转义与 HTML 实体

Goldmark 默认开启脚注扩展[^footnote-default]，多条脚注会自动汇集到文末 `.footnotes` 区域并附带返回正文的回链[^second-note]。

常用需要转义的字符：反斜杠 `\\`、星号 `\*`、下划线 `\_`、方括号 `\[`、井号 `\#`、反引号 `` \` ``、竖线 `\|`（表格内尤其常用）、小于号 `\<`。

HTML 实体：版权 `&copy;` → ©、注册商标 `&reg;` → ®、不折叠空格 `&nbsp;` →  、希腊字母 `&alpha;` → α、尖括号字面量 `&lt;div&gt;` → &lt;div&gt;。

[^footnote-default]: Goldmark 内置 footnote 扩展，无需安装额外插件；本文 front matter 未关闭它。
[^second-note]: 第二条脚注用于验证脚注编号递增、末尾 `<ol>` 列表与返回锚点。

## 9. 原生 HTML 元素

示例站 `hugo.toml` 已设置 `markup.goldmark.renderer.unsafe = true`，因此正文可直接写安全的原生 HTML（如从 Hexo 迁移的旧文章）。如果站点关闭 `unsafe`，原生 HTML 会被注释替换。

折叠面板 `<details>` / `<summary>`（点击下面这行可展开收起）：

<details>
<summary>点击展开：内置实现原理速览</summary>

- 高亮在构建时由 Chroma 完成，浏览器零解析开销。
- 复制按钮由本地原生 JS 动态挂载，HTML 源码中没有内联点击事件。

</details>

行内缩写与按键：Hugo 基于 <abbr title="Hypertext Preprocessor">PHP</abbr> 吗？不是——它基于 <abbr title="Go Programming Language">Go</abbr> 语言编写；快捷键如 <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> 或 <kbd>⌘</kbd> + <kbd>K</kbd>。

行内 HTML 与块级元素：

<div>
  块级容器内文字与 <strong>加粗</strong>、<em>斜体</em>、<mark>高亮标记</mark>、<sub>下标</sub> / <sup>上标</sup>。
</div>

## 10. Emoji 与数学公式

常用 Emoji 直接以 Unicode 字符写入即可正常显示：🌵 🌿 ✨ ✅ ⚠️ 🚀 📚 💡

行内公式用单美元符号包裹（例如质能方程 $E = mc^2$ 或欧拉恒等式 $e^{i\pi} + 1 = 0$）。本文在 front matter 中设置 `math: true`，站点开启 `params.mathjax.enabled` 时会自动加载 MathJax v3；默认演示站关闭 MathJax 且要求零外部请求，此时公式以可读的 LaTeX 源码形式保留显示。

独立块级公式（单独成段书写 `$$` 块，避免在公式内使用会被 Markdown 当作转义处理的 `\,` 等反斜杠标点，或改用 `\cdot` 等纯字母命令）：

$$
\int_{0}^{1} x^2 \cdot dx = \frac{1}{3}, \qquad \sum_{k=1}^{n} k = \frac{n(n+1)}{2}
$$

## 11. Hugo 默认不支持的扩展

以下语法常见于其他平台，但 **不属于 CommonMark / GFM，也不是 Hugo Goldmark 默认开箱能力**。如果在页面上看到它们以纯文本原样出现，通常不是主题样式坏了，而是渲染器或扩展未开启：

- **Mermaid 流程图 / 时序图**：Goldmark 不会把 ```` ```mermaid ```` 渲染成 SVG，只会当作普通代码块。需要额外配置代码块 render hook 或引入 Mermaid 短代码与客户端脚本。
- **MDX（在 Markdown 中写 JSX 组件）**：Hugo 使用 Go 模板与 Goldmark，不解析 JSX / React 组件语法；动态交互请改用 Hugo 短代码（shortcodes）或原生 HTML。
- **Admonitions / Callouts（`:::note` 或 `> [!NOTE]`）**：GitHub 网页 UI 会把 `> [!NOTE]` 渲染成提示框，但 Goldmark 默认只把它当作普通引用块，`:::note` 容器指令也不会自动生效；需要自定义 render hook、短代码或站点级 Markdown 渲染扩展。
- **Obsidian 维基链接 `[[页面]]` 与高亮 `==文字==`**：非 GFM 标准，需要 Hugo Blackfriday 旧引擎遗留选项或第三方扩展支持。

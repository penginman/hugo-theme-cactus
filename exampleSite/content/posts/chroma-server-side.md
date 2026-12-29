---
title: 把语法高亮交给服务端：Chroma 与零 highlight.js
date: '2026-11-28T11:00:00+08:00'
lastmod: '2026-12-10T16:45:00+08:00'
tags:
- Hugo
- Go
- 代码高亮
categories:
- 前端
---

Hexo Cactus 依赖 highlight.js 在浏览器里逐块扫描 DOM 并替换 HTML。文章里的代码块一多，首屏脚本体积与解析耗时都会线性上涨。

本主题改用 Hugo 内置的 **Chroma** 在构建时完成词法分析，直接输出 `<span class="k">` 等语义化标签；配色仍沿用原版 20 套高亮主题的颜色映射。

## 一个带行号的 Go 示例

下面代码块使用表格行号模式（点击右上角按钮复制时，行号会被干净剔除）：

```go {linenos=table}
package main

import (
	"fmt"
	"strings"
)

func greet(names []string) []string {
	out := make([]string, 0, len(names))
	for _, name := range names {
		out = append(out, fmt.Sprintf("Hello, %s!", strings.TrimSpace(name)))
	}
	return out
}
```

复制按钮的提示文案通过 `<body>` 的 `data-copy-tip` / `data-copied-tip` 属性传递，HTML 中没有任何内联脚本事件。


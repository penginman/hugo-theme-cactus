---
title: 长文示例：代码、数学、表格与目录的完整演练
date: '2026-07-01T10:00:00+08:00'
tags:
- 教程
- Hugo
- Markdown
- 代码
categories:
- 教程
---

这是一篇综合演练文章，涵盖多级标题目录（TOC）、五种语言的代码块、数学公式、引用、表格与本地图片。你可以用它体验桌面右侧菜单、平板菜单图标和移动端底部操作栏。

![山间暮色](cover.jpg)

## 初识 Cactus 的目录

文章页右侧（窄屏下收起为图标或底部按钮）会显示基于标题生成的目录。点击目录项即可平滑定位到对应章节。

### 桌面与平板菜单

当视口宽度不小于 `1440px` 时，侧边菜单默认展开；在 `1024px` 平板宽度下点击右上菜单图标即可展开。

### 移动端底栏

在 `375px` 宽的手机视口下，向下滚动会隐藏底部操作栏，向上滚动则会重新唤出它。

## 五种编程语言代码块

### Go

```go
package main

import "fmt"

func main() {
	nums := []int{1, 2, 3}
	for _, n := range nums {
		fmt.Println(n * n)
	}
}
```

### Python

```python
def fib(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

### JavaScript

```javascript
const sum = (list) => list.reduce((acc, x) => acc + x, 0);
console.log(sum([1, 2, 3, 4]));
```

### C++

```cpp
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    for (auto it = v.begin(); it != v.end(); ++it) {
        std::cout << *it << "\n";
    }
}
```

### Bash

```bash
#!/usr/bin/env bash
for file in *.md; do
  echo "Building $file"
done
```

## 数学公式示例

行内公式 $E = mc^2$ 与独立公式块：

$$
\int_{a}^{b} f(x)\,dx = F(b) - F(a)
$$

数学渲染（MathJax v3）默认关闭，可在 `params.mathjax.enabled` 开启。

## 引用与表格

> 简洁不是把东西藏起来，而是让重要的东西显而易见。

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `colorscheme` | `dark` | 四套配色或站点自定义配色 |
| `page_width` | `48` | 页面最大宽度（rem） |
| `post.show_updated` | `true` | 显示文章更新日期 |

## 结语

希望这份示例能让你直观感受 Cactus 的文字节奏。


---
title: 告别 jQuery：用原生事件委托重写交互
date: '2026-11-10T20:15:00+08:00'
tags:
- JavaScript
- 原生JS
- Cactus
categories:
- 前端
---

上游主题的交互大多靠 jQuery 选择器与 `onclick` / `onmouseover` 行内属性串联。这在现代浏览器里不仅显得局促，还让 HTML 充斥着重复字符串。

现在所有逻辑都收拢在 `assets/js/` 下的八个小模块中：

- `nav.js`：移动汉堡、桌面/平板菜单与 50/100px 滚动阈值、底部面板互斥展开；
- `actions.js`：桌面侧栏悬停提示、分享面板开关、平滑回顶；
- `code-copy.js`、`gallery.js`、`search.js`：各自只处理一件事。

即便是 `c++ (` 这样充满正则元字符的搜索词，搜索脚本也用字符串转义与 `textContent` 安全处理，绝不抛正则语法异常。


---
title: 一份 CSS，四套配色：变量驱动的极简美学
date: '2026-12-12T15:30:00+08:00'
tags:
- CSS
- 设计
- Cactus
categories:
- 前端
---

在 Hexo 时代，Cactus 使用 Stylus 在构建期把四套配色分别编译成四份样式表。换配色意味着改配置重新编译主题。

移植到 Hugo 后，我们把**布局规则**与**颜色变量**彻底解耦：`main.css` 只维护一份布局，所有颜色都写成 `var(--cactus-bg)`、`var(--cactus-accent-1)` 这样的自定义属性；`palettes/*.css` 则只是四张极小的变量表。

## 带来的好处

- 切换配色零成本，用户还可以直接在站点 `assets/css/palettes/` 放同名文件覆盖；
- Hugo Pipes 把调色板、布局、高亮、图标样式合并成**一个**带指纹的压缩 CSS 文件；
- 页宽 `--cactus-page-width` 与 Logo 尺寸 `--cactus-logo-w` / `--cactus-logo-h` 由 `<style>` 小块注入，改配置立即生效。

> 设计的高级感，往往来自做减法，而不是不停地加东西。


---
title: Server-side highlighting with Chroma
date: '2026-11-20T10:00:00+00:00'
tags:
- Cactus
- Chroma
categories:
- Engineering
---

Syntax highlighting happens at build time via Chroma. The browser never downloads highlight.js or Font Awesome icon fonts — icons are an inline SVG sprite with site-level overrides.

```python
def greet(name: str) -> str:
    return f"Hello, {name}"
```


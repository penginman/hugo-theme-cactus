/*
 * MathJax v3 按需异步加载：仅当 params.mathjax.enabled 且页面未设 math: false 时输出挂载节点。
 */
(function () {
  'use strict';

  var mount = document.getElementById('cactus-mathjax');
  if (!mount) return;

  window.MathJax = {
    tex: {
      inlineMath: [['$', '$'], ['\\(', '\\)']],
      displayMath: [['$$', '$$'], ['\\[', '\\]']]
    },
    options: {
      skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']
    }
  };

  var s = document.createElement('script');
  s.id = 'MathJax-script';
  s.async = true;
  s.src = mount.getAttribute('data-src') || 'https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js';
  document.head.appendChild(s);
})();

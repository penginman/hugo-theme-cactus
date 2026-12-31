/*
 * 评论懒加载：Disqus 与 Utterances 仅在容器进入视口时注入官方脚本。
 * 参数经容器 data-* 传递，配置在脚本 URL 或官方属性上完成，无需页面内联脚本。
 */
(function () {
  'use strict';

  function loadDisqus(box) {
    if (box.getAttribute('data-loaded')) return;
    var shortname = box.getAttribute('data-shortname');
    if (!shortname) return;
    box.setAttribute('data-loaded', '1');
    window.disqus_shortname = shortname;
    window.disqus_config = function () {
      this.page.url = box.getAttribute('data-page-url') || window.location.href;
      this.page.identifier = box.getAttribute('data-page-id') || window.location.pathname;
    };
    var s = document.createElement('script');
    s.src = 'https://' + encodeURIComponent(shortname) + '.disqus.com/embed.js';
    s.async = true;
    (document.head || document.body).appendChild(s);
  }

  function loadUtterances(box) {
    if (box.getAttribute('data-loaded')) return;
    var repo = box.getAttribute('data-repo');
    if (!repo) return;
    box.setAttribute('data-loaded', '1');
    var s = document.createElement('script');
    s.src = 'https://utteranc.es/client.js';
    s.setAttribute('repo', repo);
    s.setAttribute('issue-term', box.getAttribute('data-issue-term') || 'pathname');
    s.setAttribute('label', box.getAttribute('data-label') || 'Comment');
    s.setAttribute('theme', box.getAttribute('data-theme') || 'github-light');
    s.setAttribute('crossorigin', 'anonymous');
    s.async = true;
    box.appendChild(s);
  }

  function loadTwikoo(box) {
    if (box.getAttribute('data-loaded')) return;
    var envId = box.getAttribute('data-env-id');
    if (!envId) return;
    box.setAttribute('data-loaded', '1');
    var s = document.createElement('script');
    s.src = 'https://cdn.jsdelivr.net/npm/twikoo/dist/twikoo.all.min.js';
    s.async = true;
    s.onload = function () {
      if (!window.twikoo) return;
      window.twikoo.init({
        envId: envId, // 腾讯云环境填 envId；Vercel 环境填完整地址
        el: box, // 容器元素
        lang: box.getAttribute('data-lang') || 'zh-CN'
      });
    };
    (document.head || document.body).appendChild(s);
  }

  function watch(el, fn) {
    if (typeof window.IntersectionObserver !== 'function') {
      fn(el);
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          fn(entry.target);
          io.disconnect();
        }
      });
    }, { rootMargin: '300px 0px' });
    io.observe(el);
  }

  var disqus = document.getElementById('disqus_thread');
  if (disqus) watch(disqus, loadDisqus);
  var utterances = document.getElementById('utterances_thread');
  if (utterances) watch(utterances, loadUtterances);
  var twikoo = document.getElementById('twikoo_container');
  if (twikoo) watch(twikoo, loadTwikoo);
})();

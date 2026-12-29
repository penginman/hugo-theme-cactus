/*
 * 桌面侧栏动作（上一篇/下一篇/回顶/分享提示与面板切换），纯事件监听替代原版 hover 行内脚本。
 */
(function () {
  'use strict';

  var reduceMotion = function () {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  };

  function initDesktopActions() {
    var root = document.getElementById('header-post');
    if (!root) return;
    var actions = root.querySelector('#actions');

    if (actions) {
      Array.prototype.forEach.call(actions.querySelectorAll('a[data-tip]'), function (link) {
        var info = document.getElementById(link.getAttribute('data-tip'));
        if (!info) return;
        var reveal = function () { info.style.display = 'inline'; };
        var conceal = function () { info.style.display = 'none'; };
        link.addEventListener('mouseenter', reveal);
        link.addEventListener('focus', reveal);
        link.addEventListener('mouseleave', conceal);
        link.addEventListener('blur', conceal);
      });
    }

    var shareBtn = root.querySelector('#actions a[data-share-toggle]');
    var sharePanel = root.querySelector('#menu > #share');
    if (shareBtn && sharePanel) {
      shareBtn.addEventListener('click', function (e) {
        e.preventDefault();
        var shown = window.getComputedStyle(sharePanel).display !== 'none';
        sharePanel.style.display = shown ? 'none' : 'block';
      });
    }
  }

  function initScrollTop() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-scroll-top]'), function (el) {
      el.addEventListener('click', function (e) {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: reduceMotion() ? 'auto' : 'smooth' });
      });
    });
  }

  initDesktopActions();
  initScrollTop();
})();

/* 四套配色轮询切换：dark → white → light → classic → dark，localStorage 记忆。 */
(function () {
  'use strict';

  var ORDER = ['dark', 'white', 'light', 'classic'];
  var STORAGE_KEY = 'cactus-color-scheme';
  var toastTimer = null;

  function nameFor(scheme) {
    return scheme.charAt(0).toUpperCase() + scheme.slice(1);
  }

  function labelFor(btn, scheme) {
    var prefix = btn.getAttribute('data-label') || 'Theme';
    return prefix + ': ' + nameFor(scheme);
  }

  function showToast(scheme) {
    var btns = document.querySelectorAll('[data-theme-switcher]');
    Array.prototype.forEach.call(btns, function (btn) {
      var toast = btn.querySelector('.theme-switcher-toast');
      if (!toast) return;
      toast.textContent = nameFor(scheme);
      toast.classList.add('is-visible');
    });
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      Array.prototype.forEach.call(btns, function (btn) {
        var toast = btn.querySelector('.theme-switcher-toast');
        if (toast) toast.classList.remove('is-visible');
      });
      toastTimer = null;
    }, 2200);
  }

  function syncButtons(scheme) {
    var btns = document.querySelectorAll('[data-theme-switcher]');
    Array.prototype.forEach.call(btns, function (btn) {
      btn.setAttribute('data-current-theme', scheme);
      btn.setAttribute('aria-label', labelFor(btn, scheme));
      btn.setAttribute('title', labelFor(btn, scheme));
      var toast = btn.querySelector('.theme-switcher-toast');
      if (toast) toast.textContent = nameFor(scheme);
    });
  }

  function init() {
    var root = document.documentElement;
    var current = root.getAttribute('data-cactus-theme');
    if (ORDER.indexOf(current) === -1) current = 'dark';
    syncButtons(current);

    var btns = document.querySelectorAll('[data-theme-switcher]');
    Array.prototype.forEach.call(btns, function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        var cur = root.getAttribute('data-cactus-theme');
        var idx = ORDER.indexOf(cur);
        var next = ORDER[(idx + 1) % ORDER.length];
        root.setAttribute('data-cactus-theme', next);
        try { window.localStorage.setItem(STORAGE_KEY, next); } catch (err) {}
        syncButtons(next);
        showToast(next);
      });
    });
  }

  init();
})();

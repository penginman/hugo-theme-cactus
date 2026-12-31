/* 在首屏 CSS 应用前同步恢复用户记忆的配色，避免闪烁（FOUC）。外部同步小脚本，无内联脚本。 */
(function () {
  'use strict';
  var allowed = ['dark', 'white', 'light', 'classic'];
  try {
    var saved = window.localStorage.getItem('cactus-color-scheme');
    if (saved && allowed.indexOf(saved) !== -1) {
      document.documentElement.setAttribute('data-cactus-theme', saved);
    }
  } catch (e) { /* 隐私模式禁用 localStorage 时忽略 */ }
})();

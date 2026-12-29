/*
 * Google Analytics gtag 初始化队列（gtag.js 脚本本体以 async 标签由模板加载）。
 * 其余统计平台（Baidu / Cloudflare / Umami）直接用 <script async/defer> 引入，零配置脚本。
 */
(function () {
  'use strict';

  var gaScript = document.querySelector('script[src*="googletagmanager.com/gtag/js"]');
  if (!gaScript) return;

  var id = '';
  try {
    id = new URL(gaScript.src, window.location.href).searchParams.get('id') || '';
  } catch (e) {
    id = '';
  }
  if (!id) return;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  if (!window.gtag) window.gtag = gtag;
  window.gtag('js', new Date());
  window.gtag('config', id);
})();

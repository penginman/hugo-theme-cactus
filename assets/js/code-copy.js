/*
 * 代码块一键复制：服务端 Chroma 高亮无需客户端解析，只在 DOM 上挂接复制按钮。
 * 文案通过 <body data-copy-tip / data-copied-tip> 注入，不拼接任何内联 JS。
 */
(function () {
  'use strict';

  var SVG_NS = 'http://www.w3.org/2000/svg';

  function buildCopyIcon() {
    var svg = document.createElementNS(SVG_NS, 'svg');
    svg.setAttribute('class', 'icon-svg');
    svg.setAttribute('aria-hidden', 'true');
    var use = document.createElementNS(SVG_NS, 'use');
    use.setAttribute('href', '#icon-clone');
    svg.appendChild(use);
    return svg;
  }

  /* 兼容 Chroma 表格行号（取最后一个 td.lntd 代码列）与无表格代码块，剔除行号节点 */
  function extractCode(block) {
    var pre = null;
    var cells = block.querySelectorAll('td.lntd');
    if (cells.length) {
      pre = cells[cells.length - 1].querySelector('pre');
    }
    if (!pre) pre = block.querySelector('pre.chroma') || block.querySelector('pre');
    if (!pre) return '';

    var clone = pre.cloneNode(true);
    Array.prototype.forEach.call(clone.querySelectorAll('.lnt, .ln'), function (node) {
      if (node.parentNode) node.parentNode.removeChild(node);
    });
    return clone.textContent.replace(/\n+$/, '');
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      try {
        var ok = document.execCommand('copy');
        document.body.removeChild(area);
        ok ? resolve() : reject(new Error('execCommand copy failed'));
      } catch (err) {
        document.body.removeChild(area);
        reject(err);
      }
    });
  }

  function init() {
    var blocks = document.querySelectorAll('.highlight');
    if (!blocks.length) return;

    var body = document.body;
    var copyTip = body.getAttribute('data-copy-tip') || 'Copy to clipboard!';
    var copiedTip = body.getAttribute('data-copied-tip') || 'Copied!';

    Array.prototype.forEach.call(blocks, function (block) {
      if (block.querySelector('.btn-copy')) return;

      var btn = document.createElement('span');
      btn.className = 'btn-copy tooltipped tooltipped-sw';
      btn.setAttribute('role', 'button');
      btn.setAttribute('tabindex', '0');
      btn.setAttribute('aria-label', copyTip);
      btn.appendChild(buildCopyIcon());

      var timer = null;
      var run = function () {
        copyText(extractCode(block)).then(function () {
          btn.setAttribute('aria-label', copiedTip);
          if (timer) window.clearTimeout(timer);
          timer = window.setTimeout(function () {
            btn.setAttribute('aria-label', copyTip);
          }, 1500);
        }).catch(function () {
          /* 剪贴板权限被拒时保持安静，不污染控制台 */
        });
      };

      btn.addEventListener('click', run);
      btn.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          run();
        }
      });

      block.insertBefore(btn, block.firstChild);
    });
  }

  init();
})();

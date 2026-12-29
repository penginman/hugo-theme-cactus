/*
 * 零依赖等高行照片画廊：复刻 justifiedGallery 的核心参数（rowHeight: 140, margins: 4, lastRow: "justify"）。
 * 按图片自然宽高比贪心组行，行内等比缩放至同一高度；监听 load 与 ResizeObserver 自动重排。
 */
(function () {
  'use strict';

  var ROW_HEIGHT = 140;
  var MARGINS = 4;
  var DEFAULT_RATIO = 3 / 2;

  function ratioOf(img) {
    if (img.naturalWidth && img.naturalHeight) return img.naturalWidth / img.naturalHeight;
    var w = parseFloat(img.getAttribute('width'));
    var h = parseFloat(img.getAttribute('height'));
    return (w > 0 && h > 0) ? (w / h) : DEFAULT_RATIO;
  }

  function layoutGallery(gallery) {
    var items = Array.prototype.slice.call(gallery.querySelectorAll('.gallery-item'));
    if (!items.length) return;

    var containerWidth = gallery.clientWidth;
    if (containerWidth <= 0) return;

    var rows = [];
    var current = [];
    var ratioSum = 0;

    items.forEach(function (item) {
      var img = item.querySelector('img');
      var r = img ? ratioOf(img) : DEFAULT_RATIO;
      // 若加入当前图后行高会被压到目标值以下，则先结算当前行（至少 1 张）
      var candidateHeight = (containerWidth - (current.length + 1) * MARGINS * 2) / (ratioSum + r);
      if (current.length > 0 && candidateHeight < ROW_HEIGHT) {
        rows.push(current);
        current = [];
        ratioSum = 0;
      }
      current.push({ el: item, ratio: r });
      ratioSum += r;
    });
    if (current.length) rows.push(current);

    rows.forEach(function (row) {
      var sum = row.reduce(function (acc, it) { return acc + it.ratio; }, 0);
      // lastRow: "justify" —— 最后一行同样撑满整行宽度
      var rowHeight = (containerWidth - row.length * MARGINS * 2) / sum;
      row.forEach(function (it) {
        it.el.style.margin = MARGINS + 'px';
        it.el.style.flex = '0 0 auto';
        it.el.style.width = Math.max(0, Math.floor(it.ratio * rowHeight * 100) / 100 - 0.5) + 'px';
        it.el.style.height = Math.floor(rowHeight * 100) / 100 + 'px';
      });
    });
  }

  function init() {
    var galleries = document.querySelectorAll('.article-gallery');
    if (!galleries.length) return;

    var rafId = null;
    function schedule() {
      if (rafId) return;
      rafId = window.requestAnimationFrame(function () {
        rafId = null;
        Array.prototype.forEach.call(galleries, layoutGallery);
      });
    }

    Array.prototype.forEach.call(galleries, function (g) {
      Array.prototype.forEach.call(g.querySelectorAll('img'), function (img) {
        if (!img.complete) img.addEventListener('load', schedule, { once: true });
      });
      if (typeof window.ResizeObserver === 'function') {
        var lastWidth = g.clientWidth;
        var ro = new ResizeObserver(function () {
          if (g.clientWidth !== lastWidth) {
            lastWidth = g.clientWidth;
            schedule();
          }
        });
        ro.observe(g);
      }
    });

    window.addEventListener('load', schedule);
    schedule();
  }

  init();
})();

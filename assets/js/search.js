/*
 * 本地 JSON 搜索：保留上游 search.js 的词组组合、rank 计数与 100 字符摘要算法，
 * 改为纯原生 DOM 构建（textContent 渲染标题与摘要片段，彻底杜绝 XSS 与正则注入）。
 * 同时支持独立搜索页（#search / #search-input / #search-result，实时刷新）
 * 与顶栏搜索浮层（#search-modal / #search-modal-input / #search-modal-result，回车或按钮静态触发）。
 */
(function () {
  'use strict';

  function getAllCombinations(keywords) {
    var result = [];
    for (var i = 0; i < keywords.length; i++) {
      for (var j = i + 1; j < keywords.length + 1; j++) {
        result.push(keywords.slice(i, j).join(' '));
      }
    }
    return result.sort(function (a, b) {
      return b.split(' ').length - a.split(' ').length;
    });
  }

  function escapeRegExp(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  }

  function safeUrl(url) {
    if (typeof url !== 'string') return '#';
    if (/^https?:\/\//i.test(url) || url.charAt(0) === '/' || url.charAt(0) === '.') return url;
    return '#';
  }

  /* 用捕获组 split 切分并仅用 textContent 拼装，奇数下标即命中片段，包 <em class="search-keyword"> */
  function buildSnippet(text, keywords) {
    var frag = document.createDocumentFragment();
    var nonEmpty = keywords.filter(function (k) { return k.length > 0; });
    if (!nonEmpty.length) {
      frag.appendChild(document.createTextNode(text));
      return frag;
    }
    var re = new RegExp('(' + nonEmpty.map(escapeRegExp).join('|') + ')', 'gi');
    var parts = text.split(re);
    for (var i = 0; i < parts.length; i++) {
      if (!parts[i]) continue;
      if (i % 2 === 1) {
        var em = document.createElement('em');
        em.className = 'search-keyword';
        em.textContent = parts[i];
        frag.appendChild(em);
      } else {
        frag.appendChild(document.createTextNode(parts[i]));
      }
    }
    return frag;
  }

  function createSearchController(opts) {
    var input = opts.input;
    var resultArea = opts.resultArea;
    var noResult = opts.noResult;
    var live = opts.live !== false; // 独立搜索页与浮层均实时；输入防抖 120ms
    var debounceMs = opts.debounceMs || 0;
    var debounceTimer = null;
    var indexUrl = opts.indexUrl;
    var datas = null;
    var loading = null;

    function clearChildren(el) {
      while (el.firstChild) el.removeChild(el.firstChild);
    }

    function update() {
      var raw = input.value.trim().toLowerCase();
      clearChildren(resultArea);

      if (!raw) {
        if (noResult) noResult.style.display = 'none';
        return;
      }

      var tokens = raw.split(/\s+/).filter(function (t) { return t.length > 0; });
      var keywords = getAllCombinations(tokens);
      if (!datas) return; // 索引加载完成后会自动重算

      var resultList = [];
      datas.forEach(function (data) {
        var title = (data.title && data.title.trim()) ? data.title.trim() : 'Untitled';
        var content = (data.content || '').trim();
        if (!content) return; // 与上游一致：只匹配正文非空的文章

        var titleLower = title.toLowerCase();
        var contentLower = content.toLowerCase();
        var matches = 0;
        var firstOccur = -1;

        keywords.forEach(function (kw) {
          var indexTitle = titleLower.indexOf(kw);
          var indexContent = contentLower.indexOf(kw);
          if (indexTitle >= 0 || indexContent >= 0) {
            matches += 1;
            if (firstOccur < 0) firstOccur = indexContent < 0 ? 0 : indexContent;
          }
        });

        if (matches > 0) {
          resultList.push({ rank: matches, title: title, content: content, firstOccur: firstOccur, url: data.url });
        }
      });

      if (resultList.length) {
        resultList.sort(function (a, b) { return b.rank - a.rank; });
        var ul = document.createElement('ul');
        ul.className = 'search-result-list';

        resultList.forEach(function (item) {
          var li = document.createElement('li');
          var a = document.createElement('a');
          a.className = 'search-result-title';
          a.setAttribute('href', safeUrl(item.url));
          a.textContent = item.title;
          li.appendChild(a);

          var start = Math.max(item.firstOccur - 20, 0);
          var end = item.firstOccur + 80;
          if (start === 0) end = 100;
          if (end > item.content.length) end = item.content.length;

          var p = document.createElement('p');
          p.className = 'search-result';
          p.appendChild(buildSnippet(item.content.substring(start, end), keywords));
          p.appendChild(document.createTextNode('...'));
          li.appendChild(p);
          ul.appendChild(li);
        });

        resultArea.appendChild(ul);
        if (noResult) noResult.style.display = 'none';
      } else if (noResult) {
        noResult.style.display = 'block';
      }
    }

    function loadIndex() {
      if (datas) return Promise.resolve(datas);
      if (!loading) {
        loading = fetch(indexUrl, { credentials: 'same-origin' })
          .then(function (res) {
            if (!res.ok) throw new Error('search index HTTP ' + res.status);
            return res.json();
          })
          .then(function (json) {
            datas = Array.isArray(json) ? json : [];
            update();
            return datas;
          })
          .catch(function () {
            loading = null;
            return [];
          });
      }
      return loading;
    }

    function scheduleUpdate() {
      if (debounceTimer) window.clearTimeout(debounceTimer);
      if (!debounceMs) { update(); return; }
      debounceTimer = window.setTimeout(function () {
        debounceTimer = null;
        update();
      }, debounceMs);
    }

    input.addEventListener('focus', loadIndex);
    if (live) input.addEventListener('input', scheduleUpdate);

    return { update: update, loadIndex: loadIndex };
  }

  function initStandaloneSearch() {
    var input = document.getElementById('search-input');
    var resultArea = document.getElementById('search-result');
    if (!input || !resultArea) return;

    var section = document.getElementById('search');
    var indexUrl = (section && section.getAttribute('data-index-url')) || 'searchindex.json';
    var noResult = section ? section.querySelector('.search-no-result') : document.querySelector('#search .search-no-result');
    var form = section ? section.querySelector('form') : null;

    var ctrl = createSearchController({
      input: input, resultArea: resultArea, noResult: noResult, indexUrl: indexUrl, live: true
    });

    if (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        ctrl.loadIndex().then(function () { ctrl.update(); });
      });
    }

    input.addEventListener('keydown', function (e) {
      if (e.which === 13 || e.key === 'Enter') e.preventDefault();
    });

    ctrl.loadIndex();
  }

  function initSearchModal() {
    var modal = document.getElementById('search-modal');
    if (!modal) return;
    var input = document.getElementById('search-modal-input');
    var resultArea = document.getElementById('search-modal-result');
    if (!input || !resultArea) return;

    var noResult = modal.querySelector('.search-modal-no-result');
    var form = modal.querySelector('.search-modal-form');
    var indexUrl = modal.getAttribute('data-index-url') || 'searchindex.json';
    var lastTrigger = null;
    var ctrl = createSearchController({
      input: input, resultArea: resultArea, noResult: noResult,
      indexUrl: indexUrl, live: true, debounceMs: 120
    });

    function isOpen() {
      return window.getComputedStyle(modal).display !== 'none';
    }

    function openModal(trigger) {
      lastTrigger = trigger || document.activeElement;
      modal.style.display = 'block';
      modal.setAttribute('data-open', 'true');
      document.body.classList.add('search-modal-open');
      ctrl.loadIndex();
      window.setTimeout(function () { input.focus(); }, 0);
    }

    function closeModal() {
      modal.style.display = 'none';
      modal.removeAttribute('data-open');
      document.body.classList.remove('search-modal-open');
      if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus();
    }

    Array.prototype.forEach.call(document.querySelectorAll('[data-search-modal-open]'), function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        if (isOpen()) closeModal();
        else openModal(btn);
      });
    });

    Array.prototype.forEach.call(modal.querySelectorAll('[data-search-modal-close]'), function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        closeModal();
      });
    });

    document.addEventListener('keydown', function (e) {
      if (!isOpen()) return;
      if (e.key === 'Escape' || e.keyCode === 27) {
        e.preventDefault();
        closeModal();
      }
    });

    if (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        ctrl.loadIndex().then(function () { ctrl.update(); });
      });
    }

    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.which === 13) {
        e.preventDefault();
        e.stopPropagation();
        ctrl.loadIndex().then(function () { ctrl.update(); });
      }
    });

    // 浮层结果内点击文章链接时正常跳转；预取索引避免首次回车空等
    ctrl.loadIndex();
  }

  initStandaloneSearch();
  initSearchModal();
})();

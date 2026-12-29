/*
 * 导航与菜单交互（替代上游 jQuery main.js 及行内 onclick/onmouseover）。
 * 作用域全部限定在容器内：原版 #menu / #share / #nav 在桌面与移动底栏存在同名 id，切勿全局混选。
 */
(function () {
  'use strict';

  var reduceMotion = function () {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  };

  function scrollToTop() {
    window.scrollTo({ top: 0, behavior: reduceMotion() ? 'auto' : 'smooth' });
  }

  function isShown(el) {
    return !!el && window.getComputedStyle(el).display !== 'none';
  }

  function show(el, display) {
    if (el) el.style.display = display || 'block';
  }

  function hide(el) {
    if (el) el.style.display = 'none';
  }

  function toggle(el, display) {
    if (!el) return false;
    var next = !isShown(el);
    el.style.display = next ? (display || 'block') : 'none';
    return next;
  }

  /* 为 Hugo .TableOfContents 的嵌套列表补上原版 toc-level-* / toc-link 类名 */
  function decorateToc() {
    var containers = document.querySelectorAll('#toc, #toc-footer');
    Array.prototype.forEach.call(containers, function (container) {
      Array.prototype.forEach.call(container.querySelectorAll('li'), function (li) {
        var depth = 1;
        for (var p = li.parentElement; p && p !== container; p = p.parentElement) {
          if (p.tagName === 'UL' || p.tagName === 'OL') depth += 1;
        }
        li.classList.add('toc-item', 'toc-level-' + Math.min(depth, 6));
      });
      Array.prototype.forEach.call(container.querySelectorAll('a'), function (a) {
        a.classList.add('toc-link');
      });
    });
  }

  /* 移动端顶部导航汉堡切换 */
  function initHeaderNav() {
    var burger = document.querySelector('#header > #nav > ul > .icon');
    var list = document.querySelector('#header > #nav > ul');
    if (!burger || !list) return;
    burger.addEventListener('click', function (e) {
      e.preventDefault();
      list.classList.toggle('responsive');
    });
  }

  /* 文章页桌面/平板侧边菜单与滚动显隐（原版 50/100px 阈值） */
  function initPostMenu() {
    var root = document.getElementById('header-post');
    if (!root) return;

    var menu = root.querySelector('#menu');
    var nav = root.querySelector('#menu > #nav');
    var iconDesktop = root.querySelector('#menu-icon');
    var iconTablet = root.querySelector('#menu-icon-tablet');
    var topTablet = root.querySelector('#top-icon-tablet');
    var icons = [iconDesktop, iconTablet];

    function setMenu(open) {
      show(menu, 'block');
      if (!open) hide(menu);
      icons.forEach(function (ic) {
        if (!ic) return;
        ic.classList.toggle('active', open);
      });
    }

    if (window.innerWidth >= 1440) setMenu(true);

    [iconDesktop, iconTablet].forEach(function (btn) {
      if (!btn) return;
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        setMenu(!isShown(menu));
      });
    });

    if (topTablet) {
      topTablet.addEventListener('click', function (e) {
        e.preventDefault();
        scrollToTop();
      });
    }

    var footerPost = document.getElementById('footer-post');
    var lastScrollTop = 0;
    var ticking = false;

    function onScrollFrame() {
      ticking = false;

      if (menu) {
        // 与 jQuery menu.offset().top 等价：文档坐标下的菜单顶部位置
        var topDistance = menu.getBoundingClientRect().top + window.pageYOffset;
        if (nav) {
          if (!isShown(nav) && topDistance < 50) show(nav, 'inline');
          else if (isShown(nav) && topDistance > 100) hide(nav);
        }
        if (iconDesktop && iconTablet && topTablet && !isShown(iconDesktop)) {
          if (topDistance < 50) {
            show(iconTablet, 'block');
            hide(topTablet);
          } else if (topDistance > 100) {
            hide(iconTablet);
            show(topTablet, 'block');
          }
        }
      }

      if (footerPost) {
        var y = window.pageYOffset || document.documentElement.scrollTop || 0;
        if (y > lastScrollTop) hide(footerPost);
        else show(footerPost, '');
        lastScrollTop = y;

        closeMobilePanels();
        var topBtn = footerPost.querySelector('#actions-footer > #top');
        if (y < 50) hide(topBtn);
        else if (y > 100) show(topBtn, 'inline-block');
      }
    }

    function requestTick() {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(onScrollFrame);
      }
    }

    window.addEventListener('scroll', requestTick, { passive: true });
  }

  /* 移动底栏：三个子面板互斥展开，保证移动端小屏操作可预期 */
  var mobilePanels = ['#nav-footer', '#toc-footer', '#share-footer'];

  function closeMobilePanels() {
    var footerPost = document.getElementById('footer-post');
    if (!footerPost) return;
    mobilePanels.forEach(function (sel) {
      hide(footerPost.querySelector(sel));
    });
  }

  function initMobileFooter() {
    var footerPost = document.getElementById('footer-post');
    if (!footerPost) return;
    var actions = footerPost.querySelector('#actions-footer');
    if (!actions) return;

    var bindings = [
      { selector: '> a#menu', panel: '#nav-footer' },
      { selector: '> a#toc', panel: '#toc-footer' },
      { selector: '> a#share', panel: '#share-footer' }
    ];

    bindings.forEach(function (b) {
      var btn = actions.querySelector('#actions-footer ' + b.selector);
      if (!btn) return;
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        var target = footerPost.querySelector(b.panel);
        if (!target) return;
        var willOpen = !isShown(target);
        closeMobilePanels();
        if (willOpen) show(target, 'block');
      });
    });
  }

  decorateToc();
  initHeaderNav();
  initPostMenu();
  initMobileFooter();
})();

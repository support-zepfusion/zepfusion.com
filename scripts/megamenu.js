/* Zepfusion mega menu behaviour: desktop panels (hover intent, click, keyboard)
   and the mobile accordion drawer. Replaces the old single-dropdown and hamburger scripts. */
(function () {
  'use strict';
  var nav = document.getElementById('navbar');
  if (!nav || !nav.classList.contains('zf-mm')) return;

  var desktopMQ = window.matchMedia('(min-width: 1024px)');
  var hoverMQ = window.matchMedia('(hover: hover) and (pointer: fine)');
  var reduceMQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  var items = Array.prototype.slice.call(nav.querySelectorAll('.zf-mm-item'));
  var OPEN_DELAY = 120;   // hover-intent before opening
  var CLOSE_DELAY = 220;  // grace period before closing
  var openTimer = null, closeTimer = null, current = null;

  function btnOf(item) { return item.querySelector('.zf-mm-top'); }

  function setOpen(item, on) {
    var btn = btnOf(item);
    item.classList.toggle('is-open', on);
    if (btn) btn.setAttribute('aria-expanded', on ? 'true' : 'false');
  }
  function openItem(item) {
    if (current && current !== item) setOpen(current, false);
    setOpen(item, true);
    current = item;
    nav.classList.add('zf-mm-open-panel');
    showHeader();
  }
  function closeAll(returnFocus) {
    clearTimeout(openTimer); clearTimeout(closeTimer);
    var prev = current;
    items.forEach(function (it) { setOpen(it, false); });
    current = null;
    nav.classList.remove('zf-mm-open-panel');
    if (returnFocus && prev) { var b = btnOf(prev); if (b) b.focus(); }
  }

  items.forEach(function (item) {
    var btn = btnOf(item);
    var panel = item.querySelector('.zf-mm-panel');
    if (!btn || !panel) return;
    var openedByHover = false;

    btn.addEventListener('click', function (e) {
      e.preventDefault();
      clearTimeout(openTimer); clearTimeout(closeTimer);
      if (item.classList.contains('is-open') && !openedByHover) {
        closeAll(false);
      } else {
        openItem(item);
      }
      openedByHover = false;
    });

    btn.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        openItem(item);
        var first = panel.querySelector('a[href]');
        if (first) first.focus();
      } else if (e.key === 'ArrowUp' && item.classList.contains('is-open')) {
        e.preventDefault();
        closeAll(true);
      }
    });

    item.addEventListener('mouseenter', function () {
      if (!hoverMQ.matches || !desktopMQ.matches) return;
      clearTimeout(closeTimer);
      if (item.classList.contains('is-open')) return;
      openTimer = setTimeout(function () { openItem(item); openedByHover = true; }, current ? 40 : OPEN_DELAY);
    });
    item.addEventListener('mouseleave', function () {
      if (!hoverMQ.matches || !desktopMQ.matches) return;
      clearTimeout(openTimer);
      openedByHover = false;
      closeTimer = setTimeout(function () { if (current === item) closeAll(false); }, CLOSE_DELAY);
    });
    // Keyboard: close when focus leaves the item entirely.
    item.addEventListener('focusout', function (e) {
      if (!desktopMQ.matches) return;
      var to = e.relatedTarget;
      if (to && item.contains(to)) return;
      if (current === item) closeAll(false);
    });
  });

  // Panels span the full bar, so leaving a panel sideways should close it too.
  nav.addEventListener('mouseleave', function () {
    if (!hoverMQ.matches || !desktopMQ.matches || !current) return;
    clearTimeout(openTimer);
    closeTimer = setTimeout(function () { closeAll(false); }, CLOSE_DELAY);
  });
  nav.addEventListener('mouseenter', function () { clearTimeout(closeTimer); });

  document.addEventListener('click', function (e) {
    if (current && !nav.contains(e.target)) closeAll(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (current) { closeAll(true); }
    if (drawerOpen()) { closeDrawer(true); }
  });

  /* ---------- Sticky header: hide on scroll down, show on scroll up ---------- */
  var lastY = window.pageYOffset || 0;
  var ticking = false;
  function showHeader() { nav.classList.remove('zf-mm-hidden'); }
  function onScroll() {
    var y = window.pageYOffset || 0;
    var delta = y - lastY;
    nav.classList.toggle('scrolled', y > 20);
    if (current || drawerOpen() || nav.contains(document.activeElement) && document.activeElement !== document.body) {
      showHeader();
    } else if (y > 160 && delta > 6) {
      nav.classList.add('zf-mm-hidden');
    } else if (delta < -6 || y <= 160) {
      showHeader();
    }
    if (Math.abs(delta) > 6 || y <= 160) lastY = y;
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
  }, { passive: true });
  nav.addEventListener('focusin', showHeader);

  /* ---------- Mobile drawer ---------- */
  var burger = document.getElementById('hamburger');
  var drawer = document.getElementById('mobile-menu');
  function drawerOpen() { return !!(drawer && drawer.classList.contains('open')); }
  function setDrawerTop() {
    if (!drawer) return;
    var r = nav.getBoundingClientRect();
    drawer.style.setProperty('--zf-mm-top', Math.max(0, Math.round(r.bottom)) + 'px');
  }
  var lockedY = 0;
  function lockScroll(on) {
    var html = document.documentElement;
    if (on) {
      lockedY = window.pageYOffset || 0;
      html.classList.add('zf-mm-lock');
    } else {
      html.classList.remove('zf-mm-lock');
    }
  }
  function openDrawer() {
    if (!drawer || !burger) return;
    showHeader();
    setDrawerTop();
    drawer.classList.add('open');
    drawer.removeAttribute('aria-hidden');
    burger.setAttribute('aria-expanded', 'true');
    burger.setAttribute('aria-label', 'Close menu');
    lockScroll(true);
    var first = drawer.querySelector('.zf-mm-acc-btn, a[href]');
    if (first) setTimeout(function () { first.focus({ preventScroll: true }); }, reduceMQ.matches ? 0 : 120);
  }
  function closeDrawer(returnFocus) {
    if (!drawer || !burger || !drawerOpen()) return;
    drawer.classList.remove('open');
    drawer.setAttribute('aria-hidden', 'true');
    burger.setAttribute('aria-expanded', 'false');
    burger.setAttribute('aria-label', 'Open menu');
    lockScroll(false);
    if (returnFocus) burger.focus();
  }
  if (burger && drawer) {
    drawer.setAttribute('aria-hidden', 'true');
    burger.setAttribute('aria-controls', 'mobile-menu');
    burger.setAttribute('aria-expanded', 'false');
    if (!burger.getAttribute('aria-label')) burger.setAttribute('aria-label', 'Open menu');
    burger.addEventListener('click', function (e) {
      e.stopPropagation();
      if (drawerOpen()) closeDrawer(false); else openDrawer();
    });
    drawer.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('a[href]') : null;
      if (a) closeDrawer(false);
    });
    window.addEventListener('resize', function () { if (drawerOpen()) setDrawerTop(); });
  }

  // Accordion sections
  var accBtns = Array.prototype.slice.call(nav.querySelectorAll('.zf-mm-acc-btn'));
  accBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var acc = b.parentNode;
      var willOpen = !acc.classList.contains('is-expanded');
      accBtns.forEach(function (o) {
        o.parentNode.classList.remove('is-expanded');
        o.setAttribute('aria-expanded', 'false');
      });
      if (willOpen) {
        acc.classList.add('is-expanded');
        b.setAttribute('aria-expanded', 'true');
      }
    });
  });

  function onBreakpoint() {
    closeAll(false);
    if (desktopMQ.matches) closeDrawer(false);
  }
  if (desktopMQ.addEventListener) desktopMQ.addEventListener('change', onBreakpoint);
  else if (desktopMQ.addListener) desktopMQ.addListener(onBreakpoint);
})();

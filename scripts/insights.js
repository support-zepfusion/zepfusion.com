/* Zepfusion Insights: hub search/category filter, article share, TOC highlight. No dependencies. */
(function () {
  'use strict';

  function norm(s) { return (s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }

  // ---------- Hub: search + category tabs ----------
  var hub = document.querySelector('[data-zf-blog-hub]');
  if (hub) {
    var input = hub.querySelector('#zf-blog-search');
    var tabs = Array.prototype.slice.call(hub.querySelectorAll('.zf-blog-tab'));
    var cards = Array.prototype.slice.call(hub.querySelectorAll('[data-zf-post]'));
    var empty = hub.querySelector('.zf-blog-empty');
    var status = hub.querySelector('.zf-blog-status');
    var more = hub.querySelector('.zf-blog-more');
    var PAGE = 9;
    var shownLimit = PAGE;
    var params = new URLSearchParams(window.location.search);
    var category = params.get('category') || 'all';
    if (!tabs.some(function (t) { return t.getAttribute('data-category') === category; })) category = 'all';
    if (input && params.get('q')) input.value = params.get('q');

    function apply(resetLimit) {
      if (resetLimit) shownLimit = PAGE;
      var q = norm(input ? input.value : '');
      var terms = q ? q.split(' ') : [];
      var matched = cards.filter(function (card) {
        var cats = (card.getAttribute('data-category') || '').split(/\s+/);
        var inCat = category === 'all' || cats.indexOf(category) !== -1;
        var hay = norm(card.getAttribute('data-search') || card.textContent);
        var inSearch = terms.every(function (t) { return hay.indexOf(t) !== -1; });
        return inCat && inSearch;
      });
      cards.forEach(function (card) {
        var idx = matched.indexOf(card);
        card.hidden = idx === -1 || idx >= shownLimit;
      });
      // Featured styling only when the newest post is the first visible card and no filter narrows the list
      cards.forEach(function (card) { card.classList.remove('zf-blog-card--featured-off'); });
      tabs.forEach(function (t) { t.setAttribute('aria-pressed', t.getAttribute('data-category') === category ? 'true' : 'false'); });
      if (empty) empty.hidden = matched.length !== 0;
      if (more) more.hidden = matched.length <= shownLimit;
      if (status) {
        var filtered = q || category !== 'all';
        status.textContent = filtered ? matched.length + (matched.length === 1 ? ' insight' : ' insights') + ' found' : '';
      }
    }

    if (input) {
      input.addEventListener('input', function () { apply(true); });
      var form = input.form;
      if (form) form.addEventListener('submit', function (e) { e.preventDefault(); apply(true); });
    }
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        category = t.getAttribute('data-category') || 'all';
        apply(true);
        try {
          var url = new URL(window.location.href);
          if (category === 'all') url.searchParams.delete('category'); else url.searchParams.set('category', category);
          window.history.replaceState(null, '', url.pathname + url.search + url.hash);
        } catch (err) { /* ignore */ }
      });
    });
    if (more) {
      var moreBtn = more.querySelector('button');
      if (moreBtn) moreBtn.addEventListener('click', function () {
        shownLimit += PAGE;
        apply(false);
        var first = cards.filter(function (c) { return !c.hidden; })[shownLimit - PAGE];
        if (first) first.focus();
      });
    }
    apply(true);
  }

  // ---------- Article: copy link ----------
  var copyBtn = document.querySelector('[data-zf-copy-link]');
  if (copyBtn) {
    var copyStatus = document.querySelector('.zf-blog-share-status');
    copyBtn.addEventListener('click', function () {
      var url = copyBtn.getAttribute('data-url') || window.location.href.split('#')[0];
      function done(ok) {
        if (copyStatus) copyStatus.textContent = ok ? 'Link copied' : 'Copy failed. Copy the address from your browser.';
        window.setTimeout(function () { if (copyStatus) copyStatus.textContent = ''; }, 3000);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { done(true); }, function () { fallback(url, done); });
      } else {
        fallback(url, done);
      }
    });
  }
  function fallback(text, done) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      done(ok);
    } catch (e) { done(false); }
  }

  // ---------- Article: table of contents highlight ----------
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.zf-blog-toc a[href^="#"]'));
  if (tocLinks.length) {
    var ids = [];
    tocLinks.forEach(function (a) {
      var id = decodeURIComponent(a.getAttribute('href').slice(1));
      if (ids.indexOf(id) === -1 && document.getElementById(id)) ids.push(id);
    });
    var headings = ids.map(function (id) { return document.getElementById(id); });
    var current = null;
    function setActive(id) {
      if (id === current) return;
      current = id;
      tocLinks.forEach(function (a) {
        var on = decodeURIComponent(a.getAttribute('href').slice(1)) === id;
        a.classList.toggle('is-active', on);
        if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
      });
    }
    function update() {
      var offset = 130;
      var active = headings[0];
      for (var i = 0; i < headings.length; i++) {
        if (headings[i].getBoundingClientRect().top - offset <= 0) active = headings[i];
      }
      var doc = document.documentElement;
      if (window.innerHeight + window.scrollY >= doc.scrollHeight - 4) active = headings[headings.length - 1];
      if (active) setActive(active.id);
    }
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function () { update(); }, { rootMargin: '-120px 0px -60% 0px', threshold: [0, 1] });
      headings.forEach(function (h) { io.observe(h); });
    }
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () { update(); ticking = false; });
    }, { passive: true });
    window.addEventListener('resize', update);
    update();

    // Close the mobile TOC after choosing a section
    tocLinks.forEach(function (a) {
      a.addEventListener('click', function () {
        var d = a.closest('details');
        if (d) d.open = false;
      });
    });
  }
})();

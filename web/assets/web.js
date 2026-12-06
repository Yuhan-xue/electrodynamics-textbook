/* 电动力学 · 研读本 — reading interface */
(function () {
  'use strict';

  const doc = document.documentElement;
  const body = document.body;
  const STORE = 'edyn-web-v1';
  const store = {
    get(key, fallback) {
      try { const v = localStorage.getItem(STORE + ':' + key); return v === null ? fallback : v; }
      catch (e) { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem(STORE + ':' + key, value); } catch (e) {}
    }
  };

  /* ------------------------------------------------------------ theme */
  function setTheme(theme) {
    doc.dataset.theme = theme;
    document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
      b.setAttribute('aria-label', theme === 'dark' ? '切换到浅色模式' : '切换到深色模式');
      b.setAttribute('title', theme === 'dark' ? '浅色模式' : '深色模式');
      const sun = b.querySelector('.i-sun');
      const moon = b.querySelector('.i-moon');
      if (sun && moon) {
        sun.style.display = theme === 'dark' ? 'block' : 'none';
        moon.style.display = theme === 'dark' ? 'none' : 'block';
      }
    });
  }
  setTheme(store.get('theme', 'light'));
  const forcedTheme = new URLSearchParams(location.search).get('theme');
  if (forcedTheme === 'dark' || forcedTheme === 'light') setTheme(forcedTheme);
  document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const next = doc.dataset.theme === 'dark' ? 'light' : 'dark';
      setTheme(next);
      store.set('theme', next);
    });
  });

  /* ------------------------------------------------------------ font size */
  const sizes = { s: '17px', m: '18px', l: '20px' };
  function setFont(size) {
    if (!sizes[size]) size = 'm';
    doc.style.setProperty('--reader', sizes[size]);
    store.set('font', size);
  }
  setFont(store.get('font', 'm'));
  document.querySelectorAll('[data-font-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const order = ['m', 'l', 's'];
      const cur = store.get('font', 'm');
      const next = order[(order.indexOf(cur) + 1) % order.length];
      setFont(next);
      toast(next === 's' ? '字号：小' : next === 'l' ? '字号：大' : '字号：标准');
    });
  });

  /* ------------------------------------------------------------ mobile nav */
  const menuBtn = document.querySelector('[data-menu-toggle]');
  const scrim = document.querySelector('.scrim');
  function closeNav() { body.classList.remove('nav-open'); if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false'); }
  function openNav() { body.classList.add('nav-open'); if (menuBtn) menuBtn.setAttribute('aria-expanded', 'true'); }
  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      body.classList.contains('nav-open') ? closeNav() : openNav();
    });
  }
  if (scrim) scrim.addEventListener('click', closeNav);
  document.querySelectorAll('.sidebar a').forEach(function (a) { a.addEventListener('click', closeNav); });

  /* ------------------------------------------------------------ progress + position */
  const progress = document.querySelector('.progress-track i');
  function updateProgress() {
    if (!progress) return;
    const h = document.documentElement.scrollHeight - window.innerHeight;
    progress.style.width = (h > 0 ? Math.min(100, Math.max(0, window.scrollY / h * 100)) : 0) + '%';
  }
  window.addEventListener('scroll', updateProgress, { passive: true });
  window.addEventListener('resize', updateProgress);
  updateProgress();

  const docId = body.getAttribute('data-doc');
  let posTimer = null;
  function savePosition() {
    if (!docId) return;
    if (window.scrollY < 300) return;
    store.set('pos:' + docId, JSON.stringify({ y: window.scrollY, t: Date.now() }));
  }
  window.addEventListener('scroll', function () {
    if (posTimer) return;
    posTimer = setTimeout(function () { posTimer = null; savePosition(); }, 700);
  }, { passive: true });

  if (docId) {
    let saved = null;
    try { saved = JSON.parse(store.get('pos:' + docId, 'null')); } catch (e) {}
    if (saved && saved.y > 450 && Date.now() - saved.t < 1000 * 60 * 60 * 6) {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'resume-chip';
      chip.innerHTML = '<span>上次读到 ' + Math.round(saved.y / Math.max(1, document.documentElement.scrollHeight - window.innerHeight) * 100) + '%</span><b>继续</b>';
      chip.addEventListener('click', function () {
        window.scrollTo({ top: saved.y, behavior: 'smooth' });
        chip.remove();
      });
      document.body.appendChild(chip);
      setTimeout(function () { if (chip.isConnected) chip.classList.add('out'); }, 9000);
      setTimeout(function () { if (chip.isConnected) chip.remove(); }, 9600);
    }
  }

  /* ------------------------------------------------------------ section tracking */
  const sectionLinks = Array.prototype.slice.call(document.querySelectorAll('[data-section-link]'));
  if (sectionLinks.length) {
    const byId = {};
    sectionLinks.forEach(function (a) {
      const id = decodeURIComponent((a.getAttribute('href') || '').split('#')[1] || '');
      if (id) { (byId[id] = byId[id] || []).push(a); }
    });
    const heads = Array.prototype.slice.call(document.querySelectorAll('.prose h2[id], .prose h3[id]'));
    function activate(id) {
      sectionLinks.forEach(function (a) { a.classList.remove('active'); });
      (byId[id] || []).forEach(function (a) { a.classList.add('active'); });
    }
    if ('IntersectionObserver' in window && heads.length) {
      const io = new IntersectionObserver(function (entries) {
        const visible = entries.filter(function (e) { return e.isIntersecting; })
          .sort(function (a, b) { return a.target.getBoundingClientRect().top - b.target.getBoundingClientRect().top; });
        if (visible.length) activate(visible[0].target.id);
      }, { rootMargin: '-18% 0px -72% 0px', threshold: 0 });
      heads.forEach(function (h) { io.observe(h); });
    }
    window.addEventListener('scroll', function () {
      if (!heads.length) return;
      let current = heads[0].id;
      for (let i = 0; i < heads.length; i++) {
        if (heads[i].getBoundingClientRect().top < window.innerHeight * 0.28) current = heads[i].id;
      }
      activate(current);
    }, { passive: true });
  }

  /* ------------------------------------------------------------ keyboard */
  document.addEventListener('keydown', function (e) {
    if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === '/' && !e.shiftKey) {
      if (openSearch) { e.preventDefault(); openSearch(); }
      return;
    }
    if (e.key === 'Escape') { closeNav(); if (closeSearch) closeSearch(); if (closeLightbox) closeLightbox(); return; }
    if (body.classList.contains('doc-page')) {
      const prev = document.querySelector('.pager a[rel="prev"]');
      const next = document.querySelector('.pager a[rel="next"]');
      if (e.key === 'ArrowLeft' && prev) { window.location.href = prev.href; }
      if (e.key === 'ArrowRight' && next) { window.location.href = next.href; }
    }
  });

  /* ------------------------------------------------------------ toast */
  let toastTimer = null;
  function toast(text) {
    let el = document.querySelector('.toast');
    if (!el) { el = document.createElement('div'); el.className = 'toast'; document.body.appendChild(el); }
    el.textContent = text;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, 1800);
  }

  /* ------------------------------------------------------------ search */
  let searchIndex = null;
  let searchPromise = null;
  let openSearch = null;
  let closeSearch = null;
  const layer = document.querySelector('[data-search-layer]');
  if (layer) {
    const input = layer.querySelector('input');
    const results = layer.querySelector('[data-search-results]');
    const trigger = document.querySelector('[data-search-open]');
    let active = -1;

    function esc(s) {
      return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    function mark(text, q) {
      const safe = esc(text);
      if (!q) return safe;
      const needle = esc(q);
      const i = safe.toLowerCase().indexOf(needle.toLowerCase());
      if (i < 0) return safe;
      return safe.slice(0, i) + '<mark>' + safe.slice(i, i + needle.length) + '</mark>' + safe.slice(i + needle.length);
    }
    function load() {
      if (searchIndex) return Promise.resolve(searchIndex);
      if (searchPromise) return searchPromise;
      searchPromise = fetch('assets/search.json').then(function (r) {
        if (!r.ok) throw new Error('search index ' + r.status);
        return r.json();
      }).then(function (data) { searchIndex = data; return data; }).catch(function (err) {
        searchPromise = null;
        throw err;
      });
      return searchPromise;
    }
    function score(item, q) {
      const title = (item.title || '').toLowerCase();
      const text = (item.text || '').toLowerCase();
      const ql = q.toLowerCase();
      let s = 0;
      if (title === ql) s += 100;
      if (title.indexOf(ql) >= 0) s += 30;
      if ((item.docTitle || '').toLowerCase().indexOf(ql) >= 0) s += 10;
      if (text.indexOf(ql) >= 0) s += 4;
      return s;
    }
    function render(q) {
      if (!q) { results.innerHTML = '<div class="search-empty">输入关键词，检索全书章节、小节与例题。</div>'; return; }
      const docs = searchIndex || [];
      const hits = [];
      docs.forEach(function (d) {
        (d.sections || []).forEach(function (s) {
          const sc = score({ title: s.title, text: s.text, docTitle: d.title }, q);
          if (sc > 0) hits.push({ doc: d, sec: s, score: sc });
        });
      });
      hits.sort(function (a, b) { return b.score - a.score || a.doc.order - b.doc.order; });
      if (!hits.length) {
        results.innerHTML = '<div class="search-empty">没有找到“' + esc(q) + '”。试试更短的关键词。</div>';
        return;
      }
      results.innerHTML = hits.slice(0, 24).map(function (h, i) {
        return '<a class="search-result" data-i="' + i + '" href="' + esc(h.sec.url) + '">' +
          '<div class="meta">' + esc(h.doc.label || '') + ' · ' + esc(h.doc.title) + '</div>' +
          '<div class="title">' + mark(h.sec.title, q) + '</div>' +
          (h.sec.text ? '<p class="excerpt">' + mark(h.sec.text, q) + '</p>' : '') +
          '</a>';
      }).join('');
      active = -1;
    }
    function show() {
      layer.classList.add('open');
      layer.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
      input.focus();
      input.select();
      if (!searchIndex) {
        results.innerHTML = '<div class="search-empty">正在建立索引…</div>';
        load().then(function () { render(input.value.trim()); }).catch(function () {
          results.innerHTML = '<div class="search-empty">搜索索引未能加载；可直接使用左侧目录。</div>';
        });
      } else { render(input.value.trim()); }
    }
    function hide() {
      layer.classList.remove('open');
      layer.setAttribute('aria-hidden', 'true');
      document.body.style.overflow = '';
      if (trigger) trigger.focus();
    }
    openSearch = show;
    closeSearch = hide;
    if (trigger) trigger.addEventListener('click', show);
    layer.addEventListener('click', function (e) {
      if (e.target === layer) hide();
      const a = e.target.closest('.search-result');
      if (a) hide();
    });
    input.addEventListener('input', function () {
      const q = input.value.trim();
      if (!searchIndex) { load().then(function () { render(q); }).catch(function () {}); return; }
      render(q);
    });
    input.addEventListener('keydown', function (e) {
      const items = Array.prototype.slice.call(results.querySelectorAll('.search-result'));
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!items.length) return;
        active = e.key === 'ArrowDown' ? (active + 1) % items.length : (active - 1 + items.length) % items.length;
        items.forEach(function (x, i) { x.classList.toggle('active', i === active); });
        items[active].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter' && items.length) {
        e.preventDefault();
        (active >= 0 ? items[active] : items[0]).click();
      }
    });
  }

  /* ------------------------------------------------------------ lightbox */
  let closeLightbox = null;
  const figs = document.querySelectorAll('a[data-lightbox]');
  if (figs.length) {
    const box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', '图片预览');
    box.innerHTML = '<button type="button" aria-label="关闭">×</button><img alt="">';
    document.body.appendChild(box);
    const img = box.querySelector('img');
    const close = function () { box.classList.remove('open'); document.body.style.overflow = ''; };
    closeLightbox = close;
    figs.forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        img.src = a.getAttribute('href');
        img.alt = a.querySelector('img') ? a.querySelector('img').alt : '';
        box.classList.add('open');
        document.body.style.overflow = 'hidden';
        box.querySelector('button').focus();
      });
    });
    box.addEventListener('click', function (e) {
      if (e.target === box || e.target.tagName === 'BUTTON') close();
    });
  }

  /* ------------------------------------------------------------ filter bars */
  document.querySelectorAll('[data-filter]').forEach(function (bar) {
    bar.addEventListener('click', function (e) {
      const btn = e.target.closest('[data-diff]');
      if (!btn) return;
      const val = btn.getAttribute('data-diff');
      bar.querySelectorAll('[data-diff]').forEach(function (b) { b.classList.toggle('active', b === btn); });
      document.querySelectorAll('[data-exam-diff]').forEach(function (row) {
        row.style.display = (val === 'all' || row.getAttribute('data-exam-diff') === val) ? '' : 'none';
      });
      document.querySelectorAll('[data-exam-group]').forEach(function (g) {
        const visible = g.querySelectorAll('[data-exam-diff]:not([style*="none"])').length;
        g.style.display = visible ? '' : 'none';
      });
    });
  });
})();

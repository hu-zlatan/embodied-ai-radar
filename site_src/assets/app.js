// Embodied AI Radar — language toggle + instant search. No dependencies, no tracking.
(function () {
  var root = document.documentElement;
  function lang() { return root.classList.contains('zh') ? 'zh' : 'en'; }
  function setLang(l) {
    root.classList.toggle('zh', l === 'zh');
    root.lang = l === 'zh' ? 'zh-CN' : 'en';
    try { localStorage.setItem('lang', l); } catch (e) {}
    document.querySelectorAll('option[data-en]').forEach(function (o) { o.textContent = o.dataset[l]; });
    document.querySelectorAll('input[data-en]').forEach(function (o) { o.placeholder = o.dataset[l]; });
    if (window.__radarRender) window.__radarRender();
    if (typeof cmdkDlg !== 'undefined' && cmdkDlg && cmdkDlg._render) cmdkDlg._render();
  }
  var btn = document.getElementById('lang');
  if (btn) btn.addEventListener('click', function () { setLang(lang() === 'zh' ? 'en' : 'zh'); });
  setLang(lang());

  // Theme toggle (U-01)
  var mqDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)');
  function currentTheme() {
    var t = root.dataset.theme;
    return (t === 'dark' || t === 'light') ? t : (mqDark && mqDark.matches ? 'dark' : 'light');
  }
  function applyTheme(t) {
    root.dataset.theme = t;
    try { localStorage.setItem('theme', t); } catch (e) {}
    document.querySelectorAll('#theme,[data-act="theme"]').forEach(function (el) {
      el.setAttribute('aria-pressed', String(t === 'dark'));
      el.title = t === 'dark' ? (lang() === 'zh' ? '切换浅色模式' : 'Switch to light mode') : (lang() === 'zh' ? '切换深色模式' : 'Switch to dark mode');
    });
  }
  var thBtn = document.getElementById('theme');
  if (thBtn) {
    thBtn.setAttribute('aria-pressed', String(currentTheme() === 'dark'));
    thBtn.addEventListener('click', function () { applyTheme(currentTheme() === 'dark' ? 'light' : 'dark'); });
  }

  // Unified polite toast + clipboard helper (U-03 / U-05)
  var toastEl = null, toastTimer = null;
  function showToast(msg) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.id = 'ear-toast';
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      toastEl.setAttribute('aria-atomic', 'true');
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 1800);
  }
  function fallbackCopy(txt, okMsg) {
    var ta = document.createElement('textarea');
    ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    ta.remove();
    showToast(okMsg);
    return true;
  }
  function copyText(txt, okMsg) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(txt).then(function () { showToast(okMsg); return true; }).catch(function () { return fallbackCopy(txt, okMsg); });
    }
    return Promise.resolve(fallbackCopy(txt, okMsg));
  }

  // Mobile native <dialog id="nav-drawer"> (U-02 + Patch P-2)
  var navBtn = document.getElementById('nav-open');
  var navDlg = null;
  function closeDlg(dlg, trigger) {
    if (!dlg || !dlg.open) return;
    dlg.close();
    root.classList.remove('dlg-open');
    if (trigger) { trigger.setAttribute('aria-expanded', 'false'); trigger.focus(); }
  }
  function openNavDrawer() {
    if (!navDlg) {
      navDlg = document.createElement('dialog');
      navDlg.id = 'nav-drawer';
      navDlg.className = 'ear-dlg';
      navDlg.setAttribute('aria-label', 'Navigation');
      var navLinks = Array.prototype.slice.call(document.querySelectorAll('.top nav a')).map(function (a) { return a.outerHTML; }).join('');
      var ghEl = document.querySelector('.top .hgh');
      var dyEl = document.querySelector('.top .hdy') || document.querySelector('.dy-foot');
      var dyTxt = (document.querySelector('.dy-foot') || {}).textContent || '抖音 @kian0711';
      navDlg.innerHTML =
        '<div class="dr-head"><strong><span lang="en">Menu</span><span lang="zh">导航</span></strong>' +
        '<button type="button" class="hb" data-dr-close aria-label="Close">✕</button></div>' +
        '<div class="dr-links">' + navLinks + '</div>' +
        '<div class="dr-foot">' +
        '<button type="button" class="hb" data-dr-lang><span lang="en">中文</span><span lang="zh">EN</span></button>' +
        (ghEl ? '<a class="hb" href="' + ghEl.href + '" rel="noopener"><i class="igh"></i> ' + ghEl.textContent.trim() + '</a>' : '') +
        (dyEl ? '<a class="hb" href="' + dyEl.href + '" rel="noopener"><i class="idy"></i> ' + dyTxt + '</a>' : '') +
        '</div>';
      document.body.appendChild(navDlg);
      navDlg.addEventListener('click', function (ev) {
        if (ev.target === navDlg || ev.target.closest('[data-dr-close]')) { closeDlg(navDlg, navBtn); return; }
        if (ev.target.closest('[data-dr-lang]')) setLang(lang() === 'zh' ? 'en' : 'zh');
      });
      navDlg.addEventListener('close', function () {
        root.classList.remove('dlg-open');
        if (navBtn) navBtn.setAttribute('aria-expanded', 'false');
      });
    }
    navBtn.setAttribute('aria-controls', 'nav-drawer');
    navBtn.setAttribute('aria-expanded', 'true');
    root.classList.add('dlg-open');
    navDlg.showModal();
  }
  if (navBtn) navBtn.addEventListener('click', openNavDrawer);

  // Home trending segmented Shelf switch & horizontal stepper controls (U-04 / U-13)
  function syncTrendScroll(box) {
    if (!box) return;
    var list = box.querySelector('.tcol.is-on .poplist');
    var prevBtn = box.querySelector('.tsbtn[data-ts="-1"]');
    var nextBtn = box.querySelector('.tsbtn[data-ts="1"]');
    if (!list) return;
    var maxScroll = Math.max(0, list.scrollWidth - list.clientWidth);
    var atStart = list.scrollLeft <= 2;
    var atEnd = maxScroll <= 2 || list.scrollLeft >= maxScroll - 2;
    list.classList.toggle('at-end', atEnd);
    if (prevBtn) prevBtn.disabled = atStart;
    if (nextBtn) nextBtn.disabled = atEnd;
  }
  document.querySelectorAll('.trend-box').forEach(function (box) {
    box.querySelectorAll('.tcol .poplist').forEach(function (list) {
      list.addEventListener('scroll', function () { syncTrendScroll(box); }, { passive: true });
    });
    syncTrendScroll(box);
  });
  window.addEventListener('resize', function () {
    document.querySelectorAll('.trend-box').forEach(syncTrendScroll);
  });
  document.addEventListener('click', function (ev) {
    var seg = ev.target.closest && ev.target.closest('.tseg[data-tk]');
    if (seg) {
      var box = seg.closest('.trend-box'), k = seg.dataset.tk;
      if (!box) return;
      box.querySelectorAll('.tseg').forEach(function (b) { var on = b.dataset.tk === k; b.classList.toggle('is-on', on); b.setAttribute('aria-selected', String(on)); });
      box.querySelectorAll('.tcol').forEach(function (c) { c.classList.toggle('is-on', c.dataset.tk === k); });
      requestAnimationFrame(function () { syncTrendScroll(box); });
      return;
    }
    var ts = ev.target.closest && ev.target.closest('.tsbtn[data-ts]');
    if (!ts) return;
    var tbox = ts.closest('.trend-box');
    var activeList = tbox && tbox.querySelector('.tcol.is-on .poplist');
    if (!activeList) return;
    var dir = parseInt(ts.dataset.ts, 10) || 1;
    var step = Math.max(256, Math.round(activeList.clientWidth * 0.72));
    activeList.scrollBy({ left: dir * step, behavior: 'smooth' });
  });

  // One-click list BibTeX + entry action bar copy (U-03 / U-05)
  function synthBibFromCard(cardEl) {
    var title = (cardEl.querySelector('h3,h1') || {}).textContent || '';
    title = title.replace(/\s+/g, ' ').trim();
    var auEl = cardEl.querySelector('.authors');
    var au = auEl ? auEl.textContent.replace(/,\s*/g, ' and ').replace(/\s+et al\.?$/, ' and others').trim() : 'Anonymous';
    var aid = cardEl.dataset.aid || (cardEl.id && cardEl.id.indexOf('arxiv-') === 0 ? cardEl.id.slice(6) : '');
    var yr = cardEl.dataset.y || (cardEl.dataset.pub || '').slice(0, 4) || String(new Date().getFullYear());
    var firstWord = (title.match(/[A-Za-z]{3,}/) || ['paper'])[0].toLowerCase();
    var last = (au.split(' and ')[0].split(/\s+/).pop() || 'ref').toLowerCase().replace(/[^a-z]/g, '') || 'ref';
    var key = last + yr + firstWord;
    var lines = ['@misc{' + key + ',', '  title = {{' + title + '}},', '  author = {' + au + '},', '  year = {' + yr + '},'];
    if (aid) {
      lines.push('  eprint = {' + aid + '},', '  archivePrefix = {arXiv},');
      if (cardEl.dataset.pc) lines.push('  primaryClass = {' + cardEl.dataset.pc + '},');
      lines.push('  url = {https://arxiv.org/abs/' + aid + '},');
    }
    lines.push('}');
    return lines.join('\n');
  }
  var bibCache = new Map();
  document.addEventListener('click', function (ev) {
    var cb = ev.target.closest && ev.target.closest('button.cite-btn');
    if (cb && !cb.dataset.copy) {
      var cardEl = cb.closest('.card');
      if (!cardEl) return;
      var okMsg = lang() === 'zh' ? '已复制 BibTeX ✓' : 'Copied BibTeX ✓';
      var perma = cardEl.querySelector('a.perma');
      if (perma && !cardEl.classList.contains('feed')) {
        var href = perma.getAttribute('href');
        if (bibCache.has(href)) { copyText(bibCache.get(href), okMsg); return; }
        fetch(href).then(function (r) { return r.ok ? r.text() : ''; }).then(function (html) {
          var m = /<details class="bib"[\s\S]*?<pre>([\s\S]*?)<\/pre>/i.exec(html);
          var txt = '';
          if (m) {
            var tmp = document.createElement('textarea');
            tmp.innerHTML = m[1];
            txt = tmp.value;
          } else {
            txt = synthBibFromCard(cardEl);
          }
          bibCache.set(href, txt);
          copyText(txt, okMsg);
        }).catch(function () { copyText(synthBibFromCard(cardEl), okMsg); });
        return;
      }
      copyText(synthBibFromCard(cardEl), okMsg);
      return;
    }
    var b = ev.target.closest && ev.target.closest('[data-act="copy-bib"],[data-act="copy-md"],[data-copy]');
    if (!b) return;
    if (b.dataset.copy) {
      copyText(b.dataset.copy, lang() === 'zh' ? '已复制命令 ✓' : 'Copied command ✓');
      return;
    }
    if (b.dataset.act === 'copy-bib') {
      var pre = document.querySelector('#entry-bib pre, details.bib pre');
      if (pre) copyText(pre.textContent, lang() === 'zh' ? '已复制 BibTeX ✓' : 'Copied BibTeX ✓');
      return;
    }
    if (b.dataset.act === 'copy-md') {
      var take = document.querySelector('.take-callout .take [lang="' + lang() + '"]');
      var summary = take ? take.textContent.trim() : '';
      var md = '- **[' + b.dataset.title + '](' + b.dataset.url + ')**' + (summary ? ' — ' + summary : '');
      copyText(md, lang() === 'zh' ? '已复制 Markdown ✓' : 'Copied Markdown ✓');
    }
  });

  // Align hash targets under content-visibility: auto (U-03)
  function alignHashTarget() {
    if (!location.hash || location.hash.length < 2) return;
    var el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (el && (el.classList.contains('card') || el.closest('.pg-sess'))) {
      requestAnimationFrame(function () { el.scrollIntoView({ block: 'start' }); });
    }
  }
  window.addEventListener('hashchange', alignHashTarget);
  if (location.hash) window.addEventListener('load', alignHashTarget);

  // Code tracker: filter and sort the static list; ?q=&topic=&license=&sort=&active=1 keeps a view shareable.
  var cfl = document.getElementById('cf-list');
  if (cfl) {
    var cq = document.getElementById('cf-q'), ct = document.getElementById('cf-t'), cl = document.getElementById('cf-l'), cs = document.getElementById('cf-s'), ca = document.getElementById('cf-a'), cn = document.getElementById('cf-n');
    var crows = Array.prototype.slice.call(cfl.children);
    var ctext = crows.map(function (r) { return r.textContent.toLowerCase(); });
    var cpar = new URLSearchParams(location.search);
    var cset = function (el, v) { if (el && v && Array.prototype.some.call(el.options, function (o) { return o.value === v; })) el.value = v; };
    cq.value = cpar.get('q') || ''; cset(ct, cpar.get('topic')); cset(cl, cpar.get('license')); cset(cs, cpar.get('sort')); ca.checked = cpar.get('active') === '1';
    var csince = new Date(Date.now() - 183 * 864e5).toISOString().slice(0, 10);
    var capply = function () {
      var q = cq.value.trim().toLowerCase().split(/\s+/).filter(Boolean), t = ct.value, l = cl ? cl.value : '', k = cs.value, a = ca.checked, n = 0;
      crows.forEach(function (r, i) {
        var d = r.dataset;
        var ok = (!t || d.t.split(' ').indexOf(t) >= 0) && (!l || d.l === l) && (!a || d.p >= csince) && q.every(function (w) { return ctext[i].indexOf(w) >= 0; });
        r.hidden = !ok; if (ok) n++;
      });
      crows.slice().sort(function (x, y) {
        var a1 = x.dataset, b1 = y.dataset;
        if (k === 'p') return b1.p < a1.p ? -1 : b1.p > a1.p ? 1 : b1.s - a1.s;
        return (b1[k] - a1[k]) || (b1.s - a1.s);
      }).forEach(function (r) { cfl.appendChild(r); });
      cn.textContent = n + ' / ' + crows.length;
      var u = new URLSearchParams();
      if (cq.value.trim()) u.set('q', cq.value.trim());
      if (t) u.set('topic', t);
      if (l) u.set('license', l);
      if (k !== 's') u.set('sort', k);
      if (a) u.set('active', '1');
      if (cpar.get('lang')) u.set('lang', cpar.get('lang'));
      var str = u.toString();
      history.replaceState(null, '', location.pathname + (str ? '?' + str : ''));
    };
    [cq, ct, cl, cs, ca].forEach(function (el) { if (el) el.addEventListener(el === cq ? 'input' : 'change', capply); });
    capply();
  }

  // Filter box on long venue pages: ?q=&topic=&code=1 keeps a filtered view shareable.
  var vf = document.getElementById('vf');
  if (vf) {
    var vq = document.getElementById('vf-q'), vt = document.getElementById('vf-t'), vc = document.getElementById('vf-c'), vn = document.getElementById('vf-n'), vh = document.getElementById('vf-h'), vk = document.getElementById('vf-k');
    var vcards = Array.prototype.slice.call(document.querySelectorAll('.cards .card'));
    var vtext = vcards.map(function (c) {
      var h = c.querySelector('h3'), a = c.querySelector('.authors');
      return ((h ? h.textContent : '') + ' ' + (a ? a.textContent : '')).toLowerCase();
    });
    var vm = document.getElementById('vf-m'), my = null;
    var vapply = function () {
      var q = vq.value.trim().toLowerCase(), t = vt.value, code = vc.checked, honor = vh && vh.checked, k = vk ? vk.value : '', shown = new Set();
      vcards.forEach(function (c, i) {
        var ok = (!q || vtext[i].indexOf(q) >= 0) && (!t || (' ' + c.dataset.t + ' ').indexOf(' ' + t + ' ') >= 0) && (!k || (' ' + c.dataset.k + ' ').indexOf(' ' + k + ' ') >= 0) && (!code || c.dataset.c) && (!honor || c.dataset.h) && (!(vm && vm.checked) || my.has(c.dataset.id));
        c.hidden = !ok;
        if (ok) shown.add(c.dataset.id || i);
      });
      vn.textContent = shown.size + ' / ' + new Set(vcards.map(function (c, i) { return c.dataset.id || i; })).size;
      Array.prototype.forEach.call(document.querySelectorAll('.pg-sess'), function (b) { b.hidden = !b.querySelector('.card:not([hidden])'); });
      var u = new URLSearchParams();
      if (q) u.set('q', vq.value.trim());
      if (t) u.set('topic', t);
      if (k) u.set('theme', k);
      if (code) u.set('code', '1');
      if (honor) u.set('honor', '1');
      if (vm && vm.checked) u.set('mine', '1');
      try { history.replaceState(null, '', (u.toString() ? '?' + u : location.pathname) + location.hash); } catch (e) {}
    };
    var vp = new URLSearchParams(location.search);
    vq.value = vp.get('q') || '';
    vt.value = vp.get('topic') || '';
    if (vk) vk.value = vp.get('theme') || '';
    vc.checked = vp.get('code') === '1';
    if (vh) vh.checked = vp.get('honor') === '1';
    if (vm) my = mySchedule(vf, vm, vp, vcards, function () { vapply(); });
    if (vm) sessionClock();
    [vq, vt, vc].concat(vh ? [vh] : []).concat(vk ? [vk] : []).concat(vm ? [vm] : []).forEach(function (el) { el.addEventListener(el === vq ? 'input' : 'change', vapply); });
    vapply();
  }

  // Program guide: 'Now / Next' bar and session times in the viewer's own time zone, both from data-when (UTC).
  // The bar shows only before and during the conference. Listed times stay in venue time; a line is added for remote viewers.
  function sessionClock() {
    var bar = document.getElementById('pg-now');
    function bi(en, zh) { return '<span lang="en">' + en + '</span><span lang="zh">' + zh + '</span>'; }
    function utc(s) { var m = /^(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)/.exec(s || ''); return m ? new Date(Date.UTC(+m[1], m[2] - 1, +m[3], +m[4], +m[5])) : null; }
    var list = [];
    document.querySelectorAll('.pg-sess').forEach(function (b) {
      var w = (b.dataset.when || '').split('/'), s = utc(w[0]), e = utc(w[1]);
      if (s && e) list.push({ b: b, s: s, e: e });
    });
    if (!bar || !list.length) return;
    list.sort(function (x, y) { return x.s - y.s; });
    function fmt(d, loc, day) {
      var o = { hour: '2-digit', minute: '2-digit', hour12: false };
      if (day) { o.weekday = 'short'; o.month = 'numeric'; o.day = 'numeric'; }
      try { return d.toLocaleString(loc, o); } catch (e) { return d.toISOString().slice(0, 16).replace('T', ' ') + ' UTC'; }
    }
    if (list[0].s.getTimezoneOffset() !== 360) {  // venue is UTC-6 in November
      list.forEach(function (x) {
        var p = document.createElement('p');
        p.className = 'pg-local';
        p.innerHTML = bi('Your time: ' + fmt(x.s, 'en-US', true) + '–' + fmt(x.e, 'en-US'), '你的时间：' + fmt(x.s, 'zh-CN', true) + '–' + fmt(x.e, 'zh-CN'));
        x.b.querySelector('p.muted').after(p);
      });
    }
    function name(x) { return '<a href="#' + x.b.querySelector('h3').id + '">' + x.b.querySelector('h3').innerHTML + '</a>'; }
    function until(ms) {
      var m = Math.max(1, Math.ceil(ms / 60000)), h = Math.round(m / 60), d = Math.round(m / 1440);
      if (m < 60) return bi('in ' + m + ' min', m + ' 分钟后');
      if (m < 2880) return bi('in ' + h + ' h', h + ' 小时后');
      return bi('in ' + d + ' days', d + ' 天后');
    }
    function tick() {
      var now = new Date(), on = list.filter(function (x) { return x.s <= now && now < x.e; }), later = list.filter(function (x) { return x.s > now; });
      var next = later.filter(function (x) { return +x.s === +later[0].s; }), html = '';
      if (on.length) html += '<p><b>' + bi('Now', '正在进行') + '</b> ' + on.map(name).join(' · ') + '</p>';
      if (next.length) html += '<p><b>' + bi('Next', '接下来') + '</b> ' + until(next[0].s - now) + ': ' + next.map(name).join(' · ') + '</p>';
      bar.innerHTML = html;
      bar.hidden = !html;
    }
    tick();
    setInterval(tick, 60000);
  }

  // Program guide: a personal schedule. ☆ on a card saves it in this browser; the panel lists saved papers
  // by session, with a share link (?my=id,id), plain text and a calendar file. Nothing leaves the browser.
  function mySchedule(vf, vm, params, cards, refilter) {
    var key = 'my:' + vf.dataset.store, panel = document.getElementById('pg-my'), mem = new Set();
    function bi(en, zh) { return '<span lang="en">' + en + '</span><span lang="zh">' + zh + '</span>'; }
    function esc(s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
    function save() { try { localStorage.setItem(key, Array.from(mem).join(',')); } catch (e) {} }
    try { (localStorage.getItem(key) || '').split(',').filter(Boolean).forEach(function (i) { mem.add(i); }); } catch (e) {}
    var known = new Set(cards.map(function (c) { return c.dataset.id; }));
    var shared = (params.get('my') || '').split(',').filter(function (i) { return known.has(i) && !mem.has(i); });
    shared.forEach(function (i) { mem.add(i); });
    if (shared.length) save();
    vm.checked = params.get('mine') === '1';
    function sessions() {  // sessions in page order, each with its saved papers
      var out = [];
      document.querySelectorAll('.pg-sess').forEach(function (b) {
        var ps = [];
        b.querySelectorAll('.card[data-id]').forEach(function (c) {
          if (!mem.has(c.dataset.id)) return;
          var pb = c.querySelector('.badge[href^="#s-P"]');
          ps.push({ title: c.querySelector('h3').textContent, url: c.querySelector('h3 a').href, no: pb ? pb.textContent.split('#').pop().trim() : '' });
        });
        if (ps.length) out.push({ b: b, ps: ps });
      });
      return out;
    }
    function asText(list) {
      return list.map(function (s) {
        var h = s.b.querySelector('h3').cloneNode(true), other = lang() === 'zh' ? 'en' : 'zh';
        h.querySelectorAll('[lang="' + other + '"], .bi-sep').forEach(function (e) { e.remove(); });
        return h.textContent.replace(/\s+/g, ' ').trim() + ' — ' + s.b.querySelector('p.muted').textContent + '\n' +
          s.ps.map(function (p) { return '  - ' + (s.b.dataset.kind === 'poster' && p.no ? '#' + p.no + ' ' : '') + p.title + ' ' + p.url; }).join('\n');
      }).join('\n\n');
    }
    function icsEsc(s) { return s.replace(/\\/g, '\\\\').replace(/([,;])/g, '\\$1').replace(/\n/g, '\\n'); }
    function fold(l) { var o = []; while (l.length > 70) { o.push(l.slice(0, 70)); l = ' ' + l.slice(70); } o.push(l); return o.join('\r\n'); }
    function ics(list) {
      var name = panel.dataset.name, stamp = new Date().toISOString().replace(/[-:]|\.\d+/g, '');
      var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Embodied AI Radar//Program guide//EN', 'CALSCALE:GREGORIAN'];
      list.forEach(function (s) {
        var w = s.b.dataset.when.split('/'), k = s.b.dataset.kind;
        if (w.length !== 2) return;
        var summary = name + ' ' + (k === 'poster' ? 'Poster session ' : k === 'oral' ? 'Oral ' : 'Spotlight ') + s.b.dataset.sid + (k === 'poster' ? '' : ': ' + s.b.dataset.name);
        var desc = s.ps.map(function (p) { return (k === 'poster' && p.no ? '#' + p.no + ' ' : '') + p.title; }).join('\n');
        lines.push('BEGIN:VEVENT', 'UID:' + s.b.dataset.sid + '-' + w[0] + '@embodied-ai-radar', 'DTSTAMP:' + stamp, 'DTSTART:' + w[0], 'DTEND:' + w[1],
          fold('SUMMARY:' + icsEsc(summary)), fold('LOCATION:' + icsEsc(s.b.dataset.place)), fold('DESCRIPTION:' + icsEsc(desc)), 'END:VEVENT');
      });
      lines.push('END:VCALENDAR');
      return lines.join('\r\n') + '\r\n';
    }
    function link() { return location.origin + location.pathname + '?my=' + Array.from(mem).join(','); }
    function render() {
      document.querySelectorAll('.pg-save').forEach(function (b) {
        var on = mem.has(b.dataset.id);
        b.setAttribute('aria-pressed', on);
        b.innerHTML = on ? '★ ' + bi('Saved', '已保存') : '☆ ' + bi('Save', '保存');
      });
      panel.hidden = !mem.size;
      if (!mem.size) { panel.innerHTML = ''; if (vm.checked) vm.checked = false; return; }
      var list = sessions();
      panel.innerHTML = '<details open><summary>' + bi('My schedule', '我的日程') + ' (' + mem.size + ')</summary>' +
        (shared.length ? '<p class="muted">' + bi('Added ' + shared.length + ' from the shared link.', '已从分享链接添加 ' + shared.length + ' 篇。') + '</p>' : '') +
        list.map(function (s) {
          return '<h4>' + s.b.querySelector('h3').innerHTML + '</h4><p class="muted">' + esc(s.b.querySelector('p.muted').textContent) + '</p><ul>' + s.ps.map(function (p) {
            return '<li>' + (s.b.dataset.kind === 'poster' && p.no ? '<b>#' + esc(p.no) + '</b> ' : '') + '<a href="' + esc(p.url) + '" rel="noopener">' + esc(p.title) + '</a></li>';
          }).join('') + '</ul>';
        }).join('') +
        '<div class="pg-acts"><button type="button" data-a="link">' + bi('Copy share link', '复制分享链接') + '</button><button type="button" data-a="text">' + bi('Copy as text', '复制为文本') + '</button><button type="button" data-a="ics">' + bi('Calendar file (.ics)', '日历文件 (.ics)') + '</button><button type="button" data-a="clear">' + bi('Clear', '清空') + '</button></div></details>';
    }
    cards.forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'pg-save'; b.dataset.id = c.dataset.id;
      c.querySelector('.meta').appendChild(b);
    });
    document.addEventListener('click', function (ev) {
      var b = ev.target.closest && ev.target.closest('.pg-save');
      if (b) {
        if (mem.has(b.dataset.id)) mem.delete(b.dataset.id); else mem.add(b.dataset.id);
        shared = []; save(); render(); refilter();
        return;
      }
      var a = ev.target.closest && ev.target.closest('#pg-my button[data-a]');
      if (!a) return;
      var act = a.dataset.a, list = sessions();
      if (act === 'clear') {
        if (!confirm(lang() === 'zh' ? '清空我的日程？' : 'Clear your schedule?')) return;
        mem.clear(); shared = []; save(); render(); refilter();
      } else if (act === 'ics') {
        var u = URL.createObjectURL(new Blob([ics(list)], { type: 'text/calendar;charset=utf-8' })), l = document.createElement('a');
        l.href = u; l.download = vf.dataset.store + '-my-schedule.ics'; document.body.appendChild(l); l.click(); l.remove();
        setTimeout(function () { URL.revokeObjectURL(u); }, 1000);
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(act === 'link' ? link() : asText(list)).then(function () {
          var old = a.innerHTML;
          a.textContent = lang() === 'zh' ? '已复制 ✓' : 'Copied ✓';
          setTimeout(function () { a.innerHTML = old; }, 1500);
        });
      }
    });
    render();
    return mem;
  }

  // BibTeX copy buttons (cards are static HTML; the <pre> stays selectable without JS).
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('button.copy');
    if (!b) return;
    var pre = b.parentNode && b.parentNode.querySelector('pre');
    if (!pre) return;
    copyText(pre.textContent, lang() === 'zh' ? '已复制 BibTeX ✓' : 'Copied BibTeX ✓');
  });

  // Card / Compact view toggle (U-06 / P1-7)
  function initViewToggle() {
    var lists = document.querySelectorAll('.cards:not(.single)');
    var total = document.querySelectorAll('.cards:not(.single) .card').length;
    if (!lists.length || (total < 4 && !document.getElementById('search'))) return;
    if (document.getElementById('view-toggle')) return;
    var bar = document.createElement('div');
    bar.id = 'view-toggle';
    bar.className = 'view-bar';
    var cur = root.dataset.view === 'compact' ? 'compact' : 'card';
    bar.innerHTML =
      '<div class="view-seg" role="group" aria-label="View mode">' +
      '<button type="button" data-vm="card" aria-pressed="' + (cur === 'card') + '"><span lang="en">Cards</span><span lang="zh">卡片</span></button>' +
      '<button type="button" data-vm="compact" aria-pressed="' + (cur === 'compact') + '"><span lang="en">Compact</span><span lang="zh">紧凑</span></button></div>';
    var secHead = document.querySelector('.sec-head');
    if (secHead) {
      bar.classList.add('in-head');
      secHead.appendChild(bar);
    } else {
      var anchor = document.querySelector('.filters') || lists[0];
      if (!anchor) return;
      anchor.parentNode.insertBefore(bar, anchor === lists[0] ? lists[0] : anchor.nextSibling);
    }
    bar.addEventListener('click', function (ev) {
      var b = ev.target.closest && ev.target.closest('button[data-vm]');
      if (!b) return;
      var v = b.dataset.vm;
      if (v === 'compact') root.dataset.view = 'compact'; else delete root.dataset.view;
      try { localStorage.setItem('view', v); } catch (e) {}
      bar.querySelectorAll('button[data-vm]').forEach(function (x) { x.setAttribute('aria-pressed', String(x.dataset.vm === v)); });
    });
  }
  initViewToggle();

  // Star banner compatibility (null-safe when omitted from header, Patch P-4).
  function starbarOff() { root.classList.add('nostar'); try { localStorage.setItem('starbar', 'off'); } catch (e) {} }
  var sbx = document.getElementById('starbar-x'), sbg = document.getElementById('starbar-go');
  if (sbx) sbx.addEventListener('click', starbarOff);
  if (sbg) sbg.addEventListener('click', starbarOff);

  // Shared root-safe search engine & data loaders (U-07)
  var ROOT = root.dataset.root || '';
  function rootUrl(rel) { return ROOT + rel; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]; }); }
  function norm(s) {
    return String(s || '').toLowerCase()
      .replace(/π\*?/g, 'pi').replace(/[Ψψ]/g, 'psi').replace(/[λΛ]/g, 'lambda');
  }
  function repoText(u) {
    if (!u) return '';
    var m = /github\.com\/([^/?#]+\/[^/?#]+)/i.exec(u);
    if (!m) return '';
    var slug = m[1].replace(/\/+$/, '').toLowerCase();
    return slug + ' ' + slug.replace(/[-_/]+/g, ' ');
  }
  function urlText(u) {
    if (!u) return '';
    return String(u).replace(/^https?:\/\//i, '').replace(/[/?#=&._-]+/g, ' ').toLowerCase();
  }
  function withSpaced(s) {
    var n = norm(s);
    return n.indexOf('-') >= 0 ? n + ' ' + n.replace(/-/g, ' ') : n;
  }
  function prepItem(it) {
    var repo = repoText(it.c) || repoText(it.l) || repoText(it.p);
    var proj = urlText(it.p || it.pj);
    it._t = withSpaced([it.t, it.al].filter(Boolean).join(' '));
    it._id = norm([it.a, String(it.a || '').replace(/\./g, '-'), it.id, String(it.id || '').replace(/\./g, '-'), repo].filter(Boolean).join(' '));
    it._tg = withSpaced((it.tg || []).join(' '));
    it._m = withSpaced([it.o, it.au, it.v, it.pc].filter(Boolean).join(' '));
    it._b = withSpaced([it.en, it.zh, it.ab, proj].filter(Boolean).join(' '));
    it._s = [it._t, it._id, it._tg, it._m, it._b].join(' ');
    it._repo = repo ? repo.split(' ')[0] : '';
  }
  var indexData = null, indexPromise = null, manifestData = null, manifestPromise = null;
  function loadIndex() {
    if (indexData) return Promise.resolve(indexData);
    if (!indexPromise) {
      indexPromise = fetch(rootUrl('data/index.json')).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      }).then(function (j) {
        j.items.forEach(prepItem);
        indexData = j;
        return j;
      }).catch(function (err) {
        indexPromise = null;
        throw err;
      });
    }
    return indexPromise;
  }
  function loadManifest() {
    if (manifestData) return Promise.resolve(manifestData);
    if (!manifestPromise) {
      manifestPromise = fetch(rootUrl('api/v1/manifest.json')).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      }).then(function (j) {
        manifestData = j;
        return j;
      }).catch(function () { return null; });
    }
    return manifestPromise;
  }
  // Chinese query expansion: feed papers are English-only, so common Chinese terms are
  // mapped to English terms (matched against the lowercased index text). A Chinese
  // token without spaces ("人形机器人强化学习") is split greedily into known terms, each ANDed.
  var ZH = {
    '具身智能': ['embodied'], '具身': ['embodied'], '机器人': ['robot'],
    '机器人智能体': ['robot-use', 'rua', 'agentic'], '智能体': ['agent', 'agentic', 'rua'],
    '代码策略': ['code-as-policy', 'coding-agent', 'coding agent', 'harness'], '框架': ['harness', 'framework'],
    '机械臂': ['arm', 'manipulator'], '操作': ['manipulat'], '操控': ['manipulat'],
    '灵巧抓取': ['dexterous grasp', 'dexter'], '灵巧手': ['dexter', 'hand'], '灵巧操作': ['dexter'], '灵巧': ['dexter'], '抓取': ['grasp'],
    '视触觉': ['visuotactile', 'visual-tactile', 'visuo-tactile'], '触觉传感器': ['tactile', 'gelsight', 'digit'], '触觉': ['tactile', 'touch'],
    '人形机器人': ['humanoid'], '人形': ['humanoid'], '双足': ['biped', 'humanoid'], '四足': ['quadruped', 'legged'], '足式': ['legged'], '轮式': ['wheeled', 'mobile'],
    '运动控制': ['locomotion'], '步态': ['gait', 'locomotion'], '跑酷': ['parkour'], '全身控制': ['whole-body', 'whole body'], '全身遥操作': ['whole-body teleop', 'teleop'],
    '双臂': ['bimanual', 'dual-arm'], '移动操作': ['mobile manipulation'], '具身导航': ['vln', 'navigation'], '导航': ['navigat'],
    '视觉语言导航': ['vision-and-language navigation', 'vision-language navigation', 'vln'],
    '世界动作模型': ['world action model', 'world-action', 'wam'], '世界动作': ['world-action', 'world action', 'wam'],
    '世界模型': ['world model'], '视频生成': ['video generation'], '视频预测': ['video prediction', 'future video'],
    '扩散策略': ['diffusion polic'], '扩散': ['diffusion'], '流匹配': ['flow matching', 'flow-matching'], '动作块': ['action chunk'],
    '离线强化学习': ['offline rl', 'offline reinforcement'], '强化学习': ['reinforcement', 'rl'],
    '模仿学习': ['imitation', 'behavior cloning', 'behaviour cloning'], '行为克隆': ['behavior cloning', 'behaviour cloning'],
    '自我改进': ['self-improv', 'self-evolv', 'rsi'], '自进化': ['self-evolv', 'self-improv', 'rsi'], '记忆': ['memory'], '蒸馏': ['distill'],
    '大语言模型': ['llm', 'language model'], '大模型': ['llm', 'language model', 'foundation model'],
    '基础模型': ['foundation model'], '视觉语言模型': ['vlm', 'vision-language model', 'vision language model'],
    '视觉语言动作': ['vla', 'vision-language-action'], '多模态': ['multimodal', 'multi-modal'], '多视角': ['multi-view', 'multiview'],
    '虚实迁移': ['sim-to-real', 'sim2real'], '仿真': ['simulat'], '数据集': ['dataset'], '基准测试': ['benchmark'], '基准': ['benchmark'],
    '评测': ['benchmark', 'evaluat'], '遥操作': ['teleop'], '运动规划': ['motion planning'], '路径规划': ['path planning'],
    '轨迹优化': ['trajectory optimization'], '轨迹': ['trajector'], '模型预测控制': ['mpc', 'model predictive'],
    '安全过滤': ['safety filter', 'cbf'], '安全': ['safe'], '点云': ['point cloud'], '三维重建': ['3d reconstruction', 'reconstruct'], '重建': ['reconstruct'],
    '建图': ['mapping'], '定位': ['locali'], '位姿估计': ['pose estimation'], '位姿': ['pose'], '深度估计': ['depth estimation'],
    '分割': ['segment'], '检测': ['detect'], '标定': ['calibrat'], '自动驾驶': ['driving', 'autonomous vehicle'],
    '无人机': ['drone', 'uav', 'aerial', 'quadrotor'], '水下': ['underwater'], '软体': ['soft robot'],
    '人机交互': ['human-robot interaction', 'hri'], '多机器人': ['multi-robot'], '泛化': ['generaliz'], '零样本': ['zero-shot'],
    '推理': ['reasoning'], '规划': ['plan'], '视频': ['video'], '语言': ['language'], '开源权重': ['open-weights', 'open weights'], '开源': ['open-source', 'open source'],
    '实时': ['real-time', 'realtime'], '工业': ['industrial'], '接触丰富': ['contact-rich'], '接触': ['contact'],
    '低成本': ['low-cost', 'low cost'], '硬件': ['hardware'], '传感器': ['sensor'], '力控': ['force control', 'impedance'],
    '阻抗控制': ['impedance'], '预训练': ['pretrain', 'pre-train'], '后训练': ['post-train'], '微调': ['fine-tun'],
    '跨具身': ['cross-embodiment'], '长时程': ['long-horizon'], '可变形': ['deformable'], '布料': ['cloth'],
    '装配': ['assembl'], '倒水': ['pour'], '家务': ['household'], '家庭': ['household', 'home'], '里程计': ['odometry'], '激光雷达': ['lidar'], '综述': ['survey']
  };
  var ZH_KEYS = Object.keys(ZH).sort(function (a, b) { return b.length - a.length; });
  var CJK = /[㐀-鿿]/, GENERIC = ['机器人', '具身', '具身智能'], SHORT_ASCII = /^[a-z0-9]{1,3}$/;
  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function makeMatcher(term) {
    var t = norm(term).trim();
    if (!t) return null;
    if (SHORT_ASCII.test(t)) {
      var re = new RegExp('(?:^|[^a-z0-9])' + escapeRe(t) + '(?:$|[^a-z0-9])');
      return { t: t, test: function (s) { return re.test(s); }, word: re };
    }
    var wre = CJK.test(t) ? null : new RegExp('(?:^|[^a-z0-9])' + escapeRe(t) + '(?:$|[^a-z0-9])');
    return { t: t, test: function (s) { return s.indexOf(t) >= 0; }, word: wre };
  }
  // Returns a list of groups; an item matches when, for every group, it matches any term in it.
  function queryGroups(text) {
    var groups = [];
    norm(text).split(/\s+/).filter(Boolean).forEach(function (t) {
      if (!CJK.test(t)) {
        var alts = [t];
        if (t.indexOf('-') >= 0) alts.push(t.replace(/-/g, ' '));
        groups.push(alts);
        return;
      }
      if (ZH[t]) { groups.push([t].concat(ZH[t])); return; }
      var found = [], i = 0;
      while (i < t.length) {
        var k = null;
        for (var j = 0; j < ZH_KEYS.length; j++) if (t.substr(i, ZH_KEYS[j].length) === ZH_KEYS[j]) { k = ZH_KEYS[j]; break; }
        if (k) { found.push([k].concat(ZH[k])); i += k.length; } else i++;
      }
      // Generic words ("机器人", "具身") only narrow results when nothing more specific was typed.
      var specific = found.filter(function (g) { return GENERIC.indexOf(g[0]) < 0; });
      if (specific.length) found = specific;
      if (found.length) groups = groups.concat(found); else groups.push([t]);
    });
    return groups;
  }
  function scoreItem(it, compiledGroups, rawNorm) {
    if (!compiledGroups.length) return 0;
    var score = 0;
    if (rawNorm) {
      var rawNoDot = rawNorm.replace(/\./g, '-');
      if ((it.a && (it.a === rawNorm || String(it.a).replace(/\./g, '-') === rawNoDot)) || it.id === rawNorm || String(it.id || '').replace(/\./g, '-') === rawNoDot) score += 160;
      if (it._repo && (it._repo === rawNorm || it._repo.split('/')[1] === rawNorm)) score += 140;
      if (it._t === rawNorm || it._t.indexOf(rawNorm + ':') === 0 || it._t.indexOf(rawNorm + ' ') === 0) score += 120;
      else if (rawNorm.indexOf(' ') >= 0 && it._t.indexOf(rawNorm) >= 0) score += 45;
    }
    for (var i = 0; i < compiledGroups.length; i++) {
      var g = compiledGroups[i], best = 0;
      for (var j = 0; j < g.length; j++) {
        var m = g[j];
        if (!m.test(it._s)) continue;
        var s = 0;
        if (m.test(it._id)) s = Math.max(s, 85);
        if (m.test(it._t)) {
          if (it._t.indexOf(m.t) === 0 || it._t.indexOf(m.t + ':') === 0) s = Math.max(s, 75);
          else if (!m.word || m.word.test(it._t)) s = Math.max(s, 62);
          else s = Math.max(s, 40);
        }
        if (m.test(it._tg)) s = Math.max(s, 30);
        if (m.test(it._m)) s = Math.max(s, 22);
        if (m.test(it._b)) s = Math.max(s, 10);
        if (s > best) best = s;
      }
      if (!best) return -1;
      score += best;
    }
    if (it.k === 'c') score += 8 + (it.h || 0) * 5;
    if (it.s) score += Math.log10(it.s + 1) * 3;
    if (it.u) score += Math.log10(it.u + 1) * 2;
    return score;
  }
  window.__radarQueryGroups = queryGroups;
  window.__radarPrepItem = prepItem;
  window.__radarScoreItem = function (it, text) {
    var gs = queryGroups(text).map(function (g) { return g.map(makeMatcher).filter(Boolean); });
    return scoreItem(it, gs, norm(text).trim());
  };

  // Global quick search <dialog id="cmdk"> with combobox A11y (U-07 + Patch W2-3 + P2-10)
  var cmdkDlg = null, cmdkTrigger = null, cmdkSel = 0, cmdkItems = [];
  var cmdkState = { q: '', emb: '', code: false };
  function normArxivId(it) {
    var raw = it.a || (it.k === 'f' ? it.id : '');
    if (!raw && it.id && /^arxiv[-.]/i.test(String(it.id))) raw = String(it.id).replace(/^arxiv[-.]/i, '');
    if (!raw) return '';
    return String(raw).trim().toLowerCase().replace(/v\d+$/, '').replace(/-/g, '.');
  }
  function isEditable(el) {
    if (!el) return false;
    var t = el.tagName;
    return t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || el.isContentEditable;
  }
  function ensureCmdk() {
    if (cmdkDlg) return cmdkDlg;
    cmdkDlg = document.createElement('dialog');
    cmdkDlg.id = 'cmdk';
    cmdkDlg.className = 'ear-dlg';
    cmdkDlg.setAttribute('aria-label', 'Quick search');
    cmdkDlg.innerHTML =
      '<div class="cmdk-top"><i class="iq" aria-hidden="true"></i>' +
      '<input id="cmdk-q" type="search" autocomplete="off" spellcheck="false" role="combobox" aria-autocomplete="list" aria-expanded="true" aria-controls="cmdk-list" placeholder="Search papers, repos, arXiv IDs…">' +
      '<button type="button" class="hb" data-cmdk-close aria-label="Close">Esc</button></div>' +
      '<div class="cmdk-bar"><select id="cmdk-emb" aria-label="Robot type"><option value="">All robots</option></select>' +
      '<label class="cmdk-chk"><input id="cmdk-code" type="checkbox"> <span id="cmdk-code-lbl">Has code</span></label>' +
      '<a id="cmdk-full" class="cmdk-full" href="' + rootUrl('search.html') + '">Advanced search →</a></div>' +
      '<div id="cmdk-list" class="cmdk-list" role="listbox"></div>' +
      '<div class="cmdk-foot"><span id="cmdk-hint">↑↓ Navigate · ↵ Open · Esc Close</span><span id="cmdk-stat"></span></div>';
    document.body.appendChild(cmdkDlg);
    var inp = cmdkDlg.querySelector('#cmdk-q'), embSel = cmdkDlg.querySelector('#cmdk-emb'), codeChk = cmdkDlg.querySelector('#cmdk-code');
    var codeLbl = cmdkDlg.querySelector('#cmdk-code-lbl'), hintEl = cmdkDlg.querySelector('#cmdk-hint');
    var listEl = cmdkDlg.querySelector('#cmdk-list'), statEl = cmdkDlg.querySelector('#cmdk-stat'), fullA = cmdkDlg.querySelector('#cmdk-full');
    function syncCmdkLang(zh) {
      inp.placeholder = zh ? '搜索论文、代码仓库、arXiv 编号或中文词…' : 'Search papers, repos, arXiv IDs…';
      if (embSel.options.length) embSel.options[0].textContent = zh ? '全部机器人形态' : 'All robots';
      for (var oi = 1; oi < embSel.options.length; oi++) {
        var op = embSel.options[oi];
        if (op.dataset.en) op.textContent = (zh ? op.dataset.zh : op.dataset.en) + ' (' + op.dataset.n + ')';
      }
      if (codeLbl) codeLbl.textContent = zh ? '有代码' : 'Has code';
      if (hintEl) hintEl.textContent = zh ? '↑↓ 选择 · ↵ 打开 · Esc 关闭' : '↑↓ Navigate · ↵ Open · Esc Close';
      fullA.textContent = zh ? '前往高级搜索 →' : 'Advanced search →';
    }
    function updateActive() {
      var rows = listEl.querySelectorAll('.cmdk-item');
      if (!rows.length) {
        inp.removeAttribute('aria-activedescendant');
        return;
      }
      rows.forEach(function (r, idx) {
        var on = idx === cmdkSel;
        r.classList.toggle('is-act', on);
        r.setAttribute('aria-selected', String(on));
        if (on) {
          if (r.id) inp.setAttribute('aria-activedescendant', r.id);
          r.scrollIntoView({ block: 'nearest' });
        }
      });
    }
    function renderCmdk() {
      var zh = lang() === 'zh';
      syncCmdkLang(zh);
      var qv = cmdkState.q.trim(), ev = cmdkState.emb, cv = cmdkState.code;
      var sp = new URLSearchParams();
      if (qv) sp.set('q', qv);
      if (ev) sp.set('robot', ev);
      if (cv) sp.set('code', '1');
      fullA.href = rootUrl('search.html') + (sp.toString() ? '?' + sp.toString() : '');
      cmdkSel = 0; cmdkItems = [];
      if (!qv && !ev && !cv) {
        if (!manifestData) {
          listEl.innerHTML = '<p class="cmdk-msg">' + (zh ? '加载快捷入口…' : 'Loading shortcuts…') + '</p>';
          updateActive();
          return;
        }
        var optIdx = 0;
        var html = '<div class="cmdk-grp">' + (zh ? '热门主题' : 'Topics') + '</div>';
        (manifestData.topics || []).slice(0, 6).forEach(function (t) {
          var href = rootUrl('topics/' + t.id + '.html');
          cmdkItems.push(href);
          html += '<a id="cmdk-opt-' + (optIdx++) + '" class="cmdk-item" role="option" href="' + href + '"><span class="cmdk-t">' + esc(zh ? t.zh : t.en) + '</span><span class="cmdk-m">' + t.curated + '</span></a>';
        });
        html += '<div class="cmdk-grp">' + (zh ? '近期顶会' : 'Venues') + '</div>';
        (manifestData.venues || []).slice(0, 5).forEach(function (v) {
          var href = rootUrl('venues/' + v.slug + '.html');
          cmdkItems.push(href);
          html += '<a id="cmdk-opt-' + (optIdx++) + '" class="cmdk-item" role="option" href="' + href + '"><span class="cmdk-t">' + esc(v.venue) + '</span><span class="cmdk-m">' + v.total + '</span></a>';
        });
        listEl.innerHTML = html;
        statEl.textContent = manifestData.counts ? (zh ? (manifestData.counts.curated + ' 篇精选') : (manifestData.counts.curated + ' curated')) : '';
        updateActive();
        return;
      }
      if (!indexData) {
        listEl.innerHTML = '<p class="cmdk-msg">' + (zh ? '正在加载索引…' : 'Loading search index…') + '</p>';
        updateActive();
        loadIndex().then(renderCmdk).catch(function () {
          listEl.innerHTML = '<p class="cmdk-msg">' + (zh ? '索引加载失败，请使用高级搜索页。' : 'Index unavailable. Open Search page.') + '</p>';
          updateActive();
        });
        return;
      }
      var rawNorm = norm(qv), groups = queryGroups(qv).map(function (g) { return g.map(makeMatcher).filter(Boolean); });
      var scored = [];
      for (var i = 0; i < indexData.items.length; i++) {
        var it = indexData.items[i];
        if (ev && (it.em || []).indexOf(ev) < 0) continue;
        if (cv && !it.c) continue;
        var sc = groups.length ? scoreItem(it, groups, rawNorm) : 0;
        if (sc < 0) continue;
        scored.push({ it: it, sc: sc });
      }
      var byAid = Object.create(null), deduped = [];
      for (var di = 0; di < scored.length; di++) {
        var entry = scored[di], aid = normArxivId(entry.it);
        if (!aid) { deduped.push(entry); continue; }
        var prev = byAid[aid];
        if (!prev) {
          byAid[aid] = entry;
          deduped.push(entry);
        } else {
          if (prev.it.k !== 'c' && entry.it.k === 'c') prev.it = entry.it;
          if (entry.sc > prev.sc) prev.sc = entry.sc;
        }
      }
      deduped.sort(function (a, b) {
        if (groups.length && a.sc !== b.sc) return b.sc - a.sc;
        if (a.it.k !== b.it.k) return a.it.k === 'c' ? -1 : 1;
        return ((b.it.h || 0) - (a.it.h || 0)) || ((b.it.s || 0) - (a.it.s || 0));
      });
      statEl.textContent = zh ? ('命中 ' + deduped.length + ' 条') : (deduped.length + ' matches');
      if (!deduped.length) {
        var relax = '';
        if (ev || cv) relax += '<button type="button" class="hb" data-relax="filters">' + (zh ? '放宽：清除形态/代码筛选' : 'Relax: clear robot/code filters') + '</button>';
        relax += '<button type="button" class="hb" data-relax="reset">' + (zh ? '重置并查看热门主题' : 'Reset & browse topics') + '</button>';
        listEl.innerHTML = '<div class="cmdk-empty"><p>' + (zh ? '未找到匹配条目。' : 'No matching entries found.') + '</p><div class="cmdk-acts">' + relax + '</div></div>';
        updateActive();
        return;
      }
      var top = deduped.slice(0, 12);
      listEl.innerHTML = top.map(function (x, idx) {
        var it = x.it;
        var href = it.k === 'c' ? rootUrl('e/' + String(it.id).replace(/\./g, '-') + '.html') : ('https://arxiv.org/abs/' + encodeURIComponent(it.id));
        cmdkItems.push(href);
        var meta = (it.k === 'c' ? (it.y + (it.v ? ' · ' + it.v : '') + (it.s != null ? ' · ★' + it.s : '')) : ('arXiv · ' + (it.d || '')));
        return '<a id="cmdk-opt-' + idx + '" class="cmdk-item" role="option" href="' + esc(href) + '"' + (it.k === 'f' ? ' rel="noopener"' : '') + '>' +
          '<span class="cmdk-t">' + esc(it.t) + '</span><span class="cmdk-m">' + esc(meta) + '</span></a>';
      }).join('');
      updateActive();
    }
    var tmr;
    inp.addEventListener('input', function () { cmdkState.q = inp.value; clearTimeout(tmr); tmr = setTimeout(renderCmdk, 90); });
    embSel.addEventListener('change', function () { cmdkState.emb = embSel.value; renderCmdk(); });
    codeChk.addEventListener('change', function () { cmdkState.code = codeChk.checked; renderCmdk(); });
    cmdkDlg.addEventListener('click', function (ev) {
      if (ev.target === cmdkDlg || ev.target.closest('[data-cmdk-close]')) { closeDlg(cmdkDlg, cmdkTrigger); return; }
      var rl = ev.target.closest && ev.target.closest('[data-relax]');
      if (rl) {
        if (rl.dataset.relax === 'filters') { cmdkState.emb = ''; cmdkState.code = false; embSel.value = ''; codeChk.checked = false; }
        else { cmdkState.q = ''; cmdkState.emb = ''; cmdkState.code = false; inp.value = ''; embSel.value = ''; codeChk.checked = false; }
        renderCmdk(); inp.focus();
      }
    });
    cmdkDlg.addEventListener('keydown', function (ev) {
      if (!cmdkItems.length) return;
      if (ev.key === 'ArrowDown') { ev.preventDefault(); cmdkSel = (cmdkSel + 1) % cmdkItems.length; updateActive(); }
      else if (ev.key === 'ArrowUp') { ev.preventDefault(); cmdkSel = (cmdkSel - 1 + cmdkItems.length) % cmdkItems.length; updateActive(); }
      else if (ev.key === 'Enter' && !ev.isComposing) {
        var cur = listEl.querySelectorAll('.cmdk-item')[cmdkSel];
        if (cur) { ev.preventDefault(); cur.click(); }
      }
    });
    cmdkDlg.addEventListener('close', function () { root.classList.remove('dlg-open'); });
    cmdkDlg._render = renderCmdk;
    loadManifest().then(function (m) {
      if (m && m.robot_types && embSel.options.length <= 1) {
        m.robot_types.forEach(function (rt) {
          var o = document.createElement('option');
          o.value = rt.id; o.dataset.en = rt.en; o.dataset.zh = rt.zh; o.dataset.n = rt.curated;
          o.textContent = (lang() === 'zh' ? rt.zh : rt.en) + ' (' + rt.curated + ')';
          embSel.appendChild(o);
        });
      }
      if (cmdkDlg.open) renderCmdk();
    });
    return cmdkDlg;
  }
  function openCmdk(trigger) {
    var pageQ = document.getElementById('q');
    if (pageQ) { pageQ.focus(); pageQ.select(); return; }
    cmdkTrigger = trigger || document.activeElement;
    var d = ensureCmdk();
    root.classList.add('dlg-open');
    if (!d.open) d.showModal();
    d._render();
    loadIndex().catch(function () {});
    var inp = d.querySelector('#cmdk-q');
    if (inp) { inp.focus(); inp.select(); }
  }
  var cmdkBtn = document.getElementById('cmdk-btn');
  if (cmdkBtn) cmdkBtn.addEventListener('click', function (ev) { ev.preventDefault(); openCmdk(cmdkBtn); });
  document.addEventListener('keydown', function (ev) {
    if (ev.isComposing || ev.altKey) return;
    if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === 'k') {
      ev.preventDefault();
      if (cmdkDlg && cmdkDlg.open) closeDlg(cmdkDlg, cmdkTrigger); else openCmdk(document.activeElement);
    } else if (ev.key === '/' && !ev.metaKey && !ev.ctrlKey && !isEditable(document.activeElement) && !(cmdkDlg && cmdkDlg.open)) {
      ev.preventDefault();
      openCmdk(document.activeElement);
    }
  });

  var q = document.getElementById('q');
  // Search moved from the home page to search.html: forward old shared links (index.html?q=…&topic=…).
  if (!q && document.getElementById('home-static')) {
    var lp = new URLSearchParams(location.search);
    if (['q', 'topic', 'robot', 'venue', 'src', 'code', 'sort'].some(function (k) { return lp.get(k); })) {
      location.replace('search.html' + location.search);
      return;
    }
  }
  if (q) document.querySelectorAll('.hsearch').forEach(function (f) { f.hidden = true; });  // the page has its own box
  if (!q) return;
  q.focus();
  var fTopic = document.getElementById('f-topic'), fKind = document.getElementById('f-kind'),
      fCode = document.getElementById('f-code'), fSort = document.getElementById('f-sort'), fEmb = document.getElementById('f-emb'), fVen = document.getElementById('f-venue'), out = document.getElementById('results'),
      count = document.getElementById('count'), home = document.getElementById('home-static');
  var data = null;
  function venueBadge(v) {  // links to venues/<slug>.html when the build made a page for this venue+year
    if (!v) return '';
    var m = /^(.+?) ((?:19|20)\d\d)\b/.exec(String(v).trim()), k = m ? m[1] + ' ' + m[2] : null;
    var slug = k && data && data.venues ? data.venues[k] : null;
    return slug ? ' <a class="badge venue" href="' + rootUrl('venues/' + esc(slug) + '.html') + '">' + esc(v) + '</a>' : ' <span class="badge venue">' + esc(v) + '</span>';
  }
  function load(cb) {
    if (data) return cb();
    loadIndex().then(function (j) {
      data = j;
      cb();
    }).catch(function () { count.textContent = 'Could not load the search index.'; });
  }
  function topicChips(tp) {
    return (tp || []).map(function (t) { var n = data.topics[t]; return n ? '<a class="chip topic t-' + t + '" href="' + rootUrl('topics/' + t + '.html') + '">' + esc(n[lang() === 'zh' ? 1 : 0]) + '</a>' : ''; }).join('');
  }
  function embChips(em) {
    return (em || []).map(function (m) { var n = (data.emb || {})[m]; return n ? '<span class="chip emb">' + esc(n[lang() === 'zh' ? 1 : 0]) + '</span>' : ''; }).join('');
  }
  function hfLink(id, u) {
    return u ? ' · <a class="hf" href="https://huggingface.co/papers/' + esc(id) + '" title="Hugging Face 点赞 · Upvotes on Hugging Face Daily Papers">▲ ' + esc(u) + ' HF</a>' : '';
  }
  function card(it) {
    if (it.k === 'c') {
      var links = [];
      if (it.a) links.push('<a href="https://arxiv.org/abs/' + esc(it.a) + '">' + (lang() === 'zh' ? '论文' : 'Paper') + '</a>');
      if (it.c) links.push('<a href="' + esc(it.c) + '">' + (lang() === 'zh' ? '代码' : 'Code') + '</a>');
      if (it.p) links.push('<a href="' + esc(it.p) + '">' + (lang() === 'zh' ? '项目页' : 'Project') + '</a>');
      links.push('<a class="perma" href="' + rootUrl('e/' + esc(String(it.id).replace(/\./g, '-')) + '.html') + '">' + (lang() === 'zh' ? '详情' : 'Details') + '</a>');
      if (it.u && it.a) links.push(hfLink(it.a, it.u).slice(3));
      return '<article class="card"' + (it.h ? ' data-r="' + it.h + '"' : '') + '><div class="meta"><span class="badge">' + esc(it.ty) + '</span> ' + esc(it.y) + (it.o ? ' · ' + esc(it.o) : '') + venueBadge(it.v) + (it.h ? ' <span class="rate r' + it.h + '" title="' + (lang() === 'zh' ? ['', '推荐', '强烈推荐', '必读'][it.h] : ['', 'Recommended', 'Highly recommended', 'Must-read'][it.h]) + '">' + '★★★'.slice(0, it.h) + '</span>' : '') +
        '</div><h3><a href="' + esc(it.l || 'https://arxiv.org/abs/' + it.a) + '">' + esc(it.t) + '</a></h3><p class="take">' + esc(lang() === 'zh' ? it.zh : it.en) +
        '</p><div class="links">' + links.join(' · ') + (it.s != null ? ' <span class="gh" title="GitHub stars">★ ' + (it.s >= 1000 ? (it.s / 1000).toFixed(1).replace(/\.0$/, '') + 'k' : it.s) + '</span>' : '') + '</div><div class="chips">' + topicChips(it.tp) + embChips(it.em) + '</div></article>';
    }
    return '<article class="card feed"><div class="meta"><span class="badge">arXiv ' + esc(it.pc) + '</span> ' + esc(it.d) + (it.c ? ' <span class="badge code">code</span>' : '') + venueBadge(it.v) +
      '</div><h3><a href="https://arxiv.org/abs/' + esc(it.id) + '">' + esc(it.t) + '</a></h3><p class="authors">' + esc(it.au) +
      '</p><div class="links"><a href="https://arxiv.org/pdf/' + esc(it.id) + '">PDF</a>' + (it.c ? ' · <a href="' + esc(it.c) + '">' + (lang() === 'zh' ? '代码' : 'Code') + '</a>' + (it.s != null ? ' <span class="gh" title="GitHub stars">★ ' + (it.s >= 1000 ? (it.s / 1000).toFixed(1).replace(/\.0$/, '') + 'k' : it.s) + '</span>' : '') : '') +
      (it.pj ? ' · <a href="' + esc(it.pj) + '">' + (lang() === 'zh' ? '项目页' : 'Project') + '</a>' : '') + hfLink(it.id, it.u) +
      '</div><div class="chips">' + topicChips(it.tp) + embChips(it.em) + '</div></article>';
  }
  function active() { return q.value.trim() || fTopic.value || (fEmb && fEmb.value) || (fVen && fVen.value) || fKind.value || fCode.checked || (fSort && fSort.value); }
  function syncUrl() {
    // Keep the address bar shareable: ?q=…&topic=…&robot=…&src=…&code=1 (lang is kept if present).
    try {
      var u = new URLSearchParams(location.search), set = function (k, v) { if (v) u.set(k, v); else u.delete(k); };
      set('q', q.value.trim()); set('topic', fTopic.value); set('robot', fEmb ? fEmb.value : ''); set('venue', fVen ? fVen.value : '');
      set('src', fKind.value); set('code', fCode.checked ? '1' : ''); set('sort', fSort ? fSort.value : '');
      var s = u.toString();
      history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
    } catch (e) {}
  }
  function render() {
    syncUrl();
    if (!active()) { out.innerHTML = ''; count.textContent = ''; if (home) home.hidden = false; return; }
    load(function () {
      var rawNorm = norm(q.value).trim();
      var compiledGroups = queryGroups(q.value).map(function (g) { return g.map(makeMatcher).filter(Boolean); });
      var scored = [];
      for (var idx = 0; idx < data.items.length; idx++) {
        var it = data.items[idx];
        if (fTopic.value && (it.tp || []).indexOf(fTopic.value) < 0) continue;
        if (fEmb && fEmb.value && (it.em || []).indexOf(fEmb.value) < 0) continue;
        if (fVen && fVen.value && !(it.v && (fVen.value === '*' || it.v === fVen.value || String(it.v).indexOf(fVen.value + ' ') === 0))) continue;
        if (fKind.value && it.k !== fKind.value) continue;
        if (fCode.checked && !it.c) continue;
        var sc = compiledGroups.length ? scoreItem(it, compiledGroups, rawNorm) : 0;
        if (sc < 0) continue;
        scored.push({ it: it, sc: sc });
      }
      var mode = fSort ? fSort.value : '';
      scored.sort(function (x, y) {
        var a = x.it, b = y.it;
        if (mode === 'stars') { var sa = a.s == null ? -1 : a.s, sb = b.s == null ? -1 : b.s; if (sa !== sb) return sb - sa; }
        if (mode === 'hf') { var ua = a.u || 0, ub = b.u || 0; if (ua !== ub) return ub - ua; }
        if (mode === 'new') { var da = a.d || String(a.y), db = b.d || String(b.y); if (da !== db) return da < db ? 1 : -1; }
        if (!mode && compiledGroups.length && x.sc !== y.sc) return y.sc - x.sc;
        if (a.k !== b.k) return a.k === 'c' ? -1 : 1;
        if (a.k === 'c') return ((b.h || 0) - (a.h || 0)) || (b.y - a.y);
        return a.d < b.d ? 1 : -1;
      });
      var res = scored.map(function (x) { return x.it; });
      var shown = res.slice(0, 200);
      var zh = lang() === 'zh';
      count.textContent = (zh ? '找到 ' + res.length + ' 条结果' : res.length + ' results') + (res.length > 200 ? (zh ? '（显示前 200 条）' : ' (showing 200)') : '');
      if (!res.length) {
        var acts = '';
        if (fTopic.value || (fEmb && fEmb.value) || (fVen && fVen.value) || fCode.checked) {
          acts += '<button type="button" class="hb" data-srelax="filters">' + (zh ? '清除筛选条件' : 'Clear filters') + '</button>';
        }
        if (fKind.value) {
          acts += '<button type="button" class="hb" data-srelax="src">' + (zh ? '扩大至精选 + 每日论文' : 'Search curated + daily arXiv') + '</button>';
        }
        acts += '<button type="button" class="hb" data-srelax="reset">' + (zh ? '重置并浏览热门主题' : 'Reset & browse topics') + '</button>';
        out.innerHTML = '<div class="cmdk-empty"><p>' + (zh ? '未找到匹配条目。' : 'No matching entries found.') + '</p><div class="cmdk-acts">' + acts + '</div></div>';
      } else {
        out.innerHTML = '<div class="cards">' + shown.map(card).join('') + '</div>';
      }
      if (home) home.hidden = true;
    });
  }
  out.addEventListener('click', function (ev) {
    var btnRelax = ev.target.closest && ev.target.closest('[data-srelax]');
    if (!btnRelax) return;
    var act = btnRelax.dataset.srelax;
    if (act === 'filters') {
      fTopic.value = ''; if (fEmb) fEmb.value = ''; if (fVen) fVen.value = ''; fCode.checked = false;
    } else if (act === 'src') {
      fKind.value = '';
    } else {
      q.value = ''; fTopic.value = ''; if (fEmb) fEmb.value = ''; if (fVen) fVen.value = ''; fKind.value = ''; fCode.checked = false; if (fSort) fSort.value = '';
    }
    render();
    q.focus();
  });
  window.__radarRender = function () { if (q) render(); };
  var timer;
  q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(render, 120); });
  [fTopic, fEmb, fVen, fKind, fCode, fSort].filter(Boolean).forEach(function (el) { el.addEventListener('change', render); });
  var params = new URLSearchParams(location.search);
  if (params.get('q')) { q.value = params.get('q'); render(); }
  if (params.get('topic')) { fTopic.value = params.get('topic'); render(); }
  if (params.get('robot') && fEmb) { fEmb.value = params.get('robot'); render(); }
  if (params.get('venue') && fVen) { fVen.value = params.get('venue'); render(); }
  if (params.get('src')) { fKind.value = params.get('src'); render(); }
  if (params.get('code') === '1') { fCode.checked = true; render(); }
  if (params.get('sort') && fSort) { fSort.value = params.get('sort'); render(); }
})();

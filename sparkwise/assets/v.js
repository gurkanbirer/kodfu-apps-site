/* Site counter for our own analytics (Vantage). Copied by tools/build.py to <site>/assets/v.js for sites with
   track=True (only Sparkwise since 20/12/2026). No cookie, nothing stored in the browser, no third party: one beacon per
   event to this site's own /v/e, which its nginx passes to Vantage on the same server (page views, presses on links and
   buttons, details opened, practice use, and one reading summary per page view). Sends nothing on other hosts
   (the GitHub Pages copy) or when the browser asks not to be tracked (Global Privacy Control, Do Not Track).
   Events and properties: docs/deployment.md "Site tracking" and ~/Code/vantage/docs/events.md "Sites". */
(function () {
  var s = document.currentScript, n = navigator, w = window;

  // A link to a closed fold opens it (26/12/2026). Chromium and Safari 26 do that by themselves; an older Safari neither
  // opens it nor goes there, so these lines do both, on every host. A fold opened by a link is not a press: not counted.
  var linked;
  function unfold() {
    var t = document.getElementById(location.hash.slice(1)), d = t && t.closest('details.fold');
    linked = d;
    if (d && !d.open) { d.open = true; t.scrollIntoView(); }
  }
  addEventListener('hashchange', unfold);
  unfold();

  if (!s || location.hostname !== s.getAttribute('data-host')) return;
  warm(s.getAttribute('data-web'));
  if (n.globalPrivacyControl || n.doNotTrack === '1' || w.doNotTrack === '1') return;
  var url = '/v/e';
  function send(e, p) {
    p.path = location.pathname;
    if (n.webdriver) p.wd = true;
    if (n.maxTouchPoints > 1) p.tp = true;
    var b = JSON.stringify({ e: e, p: p });
    try { if (n.sendBeacon && n.sendBeacon(url, new Blob([b], { type: 'text/plain' }))) return; } catch (x) {}
    try { fetch(url, { method: 'POST', body: b, keepalive: true, credentials: 'omit' }).catch(function () {}); } catch (x) {}
  }

  // Page view: landing (not from another page of this site), the referring host only, and any utm_* tags.
  var v = {}, ref = '';
  try { if (document.referrer) ref = new URL(document.referrer).hostname; } catch (x) {}
  if (ref !== location.hostname) { v.entry = true; if (ref) v.ref = ref; }
  var q = new URLSearchParams(location.search);
  ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) { if (q.get(k)) v[k] = q.get(k).slice(0, 120); });
  send('pageview', v);

  // Presses (22/12/2026, owner: see where visitors click). A link to the browser version's start page or to Google Play
  // is a cta_click with the link's own position tag (tools/build.py web_link(), play_link()); a browser press also gets
  // a one-time hop id, put on that one link address for this press only (the address is restored at once, nothing is
  // kept) and sent on the cta_click, so the visit can be joined to the app start it led to. Every other link or button
  // is a click: where it sits, where it goes (path, #anchor or outside host), its visible text. Practice options are
  // never sent (their own events below say only that a question was answered).
  var web = s.getAttribute('data-web');
  var AREAS = [['nav.main', 'menu'], ['a.brand', 'logo'], ['a.skip', 'skip'], ['.crumb', 'breadcrumb'], ['.toc', 'contents'],
    ['.tiles,.exam-go', 'exam-chooser'], ['.plan,.plans', 'price-card'], ['.sticky', 'sticky'], ['.appcta', 'app-box'],
    ['.cta', 'closing-card'], ['.nudge', 'nudge'], ['li.q', 'question'], ['form.mm', 'practice'], ['.links', 'link-list'],
    ['.faq-a,.faq-q', 'faq'], ['details', 'details'], ['table', 'table'], ['footer', 'footer'], ['header', 'hero'], ['main', 'body']];
  function area(el) {
    for (var i = 0; i < AREAS.length; i++) if (el.closest(AREAS[i][0])) return AREAS[i][1];
    return 'page';
  }
  function label(el) {
    var b = el.querySelector('strong'), f = el.firstChild, im = el.querySelector('img');
    var t = b ? b.textContent : f && f.nodeType === 3 && el.querySelector('span') ? f.textContent : el.textContent;
    if (!/\w/.test(t || '')) t = el.getAttribute('aria-label') || (im && im.alt) || 'image';
    return t.replace(/[^A-Za-z0-9 ._:\/+@%-]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 60) || 'image';
  }
  function hop() {
    var c = w.crypto, b = new Uint8Array(8), h = '';
    if (!c || !c.getRandomValues) return '';
    c.getRandomValues(b);
    for (var i = 0; i < 8; i++) h += (b[i] + 256).toString(16).slice(1);
    return h;
  }
  function press(ev) {
    if (ev.type === 'auxclick' && ev.button !== 1) return;
    var el = ev.target && ev.target.closest && ev.target.closest('a[href],button,summary');
    if (!el || el.tagName === 'SUMMARY') return; // a details block opened is counted by its toggle
    if (el.tagName !== 'A') {
      if (!el.closest('li.q,form.mm')) send('click', { area: area(el), label: label(el), kind: 'button' });
      return;
    }
    var u, t, route, to;
    try { u = new URL(el.href, location.href); } catch (x) { return; }
    // A link that leaves this page: the reading summary goes now, as the page may not get to say it while unloading.
    if (!(u.pathname === location.pathname && u.hostname === location.hostname && u.hash)) report();
    if (u.hostname === web && u.pathname === '/') { route = 'web'; t = u.searchParams; }
    else if (u.hostname === 'play.google.com') { route = 'play'; t = new URLSearchParams(u.searchParams.get('referrer') || ''); }
    if (route) {
      var p = { route: route };
      if (t.get('utm_content')) p.pos = t.get('utm_content');
      if (t.get('utm_campaign')) p.camp = t.get('utm_campaign');
      var h = route === 'web' && hop();
      if (h) {
        var orig = el.getAttribute('href');
        u.searchParams.set('hop', h);
        el.setAttribute('href', u.href);
        setTimeout(function () { el.setAttribute('href', orig); }, 0);
        p.hop = h;
      }
      send('cta_click', p);
      return;
    }
    if (u.protocol === 'mailto:') to = 'mailto';
    else if (u.hostname !== location.hostname) to = u.hostname;
    else if (u.pathname === location.pathname && u.hash) to = u.hash.slice(0, 81);
    else to = u.pathname;
    send('click', { area: area(el), to: to, label: label(el), kind: 'link' });
  }
  document.addEventListener('click', press, true);
  document.addEventListener('auxclick', press, true);

  // Reading (22/12/2026): the deepest quarter of the page seen and the seconds it was on screen with a scroll, pointer,
  // touch or key in the last 30 s, sent when the page is hidden or left (beacon, so it still arrives); at most three
  // times per page view and only when changed. `act` says the page saw a person at all (robots that run scripts do not).
  var depth = 0, secs = 0, act = false, last = Date.now(), sent = 0, said = '', queued = false;
  function measure() {
    queued = false;
    var h = Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0);
    var f = h ? (w.scrollY + w.innerHeight) / h : 1;
    var d = f >= 0.98 ? 100 : Math.floor(Math.min(f, 1) * 4) * 25;
    if (d > depth) depth = d;
  }
  function busy(ev) {
    last = Date.now();
    if (ev.isTrusted !== false) act = true;
    if (ev.type === 'scroll' && !queued) { queued = true; requestAnimationFrame(measure); }
  }
  ['scroll', 'pointerdown', 'pointermove', 'keydown', 'touchstart', 'wheel'].forEach(function (k) { addEventListener(k, busy, { passive: true, capture: true }); });
  if (document.readyState === 'complete') measure(); else addEventListener('load', measure);
  setInterval(function () { if (document.visibilityState === 'visible' && Date.now() - last < 30000) secs++; }, 1000);
  function report() {
    var k = depth + '|' + secs;
    if (sent >= 3 || k === said) return;
    said = k;
    sent++;
    var p = { depth: depth, secs: Math.min(secs, 3600) };
    if (act) p.act = true;
    send('read', p);
  }
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') report(); });
  addEventListener('pagehide', report);

  // Free practice: an answer opened, a mini mock question answered (never which option), the nudge after question 4 seen.
  var seen = {};
  function once(e, li) {
    var m = li && /q(\d+)$/.exec(li.id || '');
    if (!m || seen[e + li.id]) return;
    seen[e + li.id] = 1;
    send(e, { q: Number(m[1]) });
  }
  var opened = [];
  document.addEventListener('toggle', function (ev) {
    var d = ev.target;
    if (!d || d.tagName !== 'DETAILS' || !d.open) return;
    if (d === linked) { linked = null; return; }
    if (d.closest('li.q')) { once('question_reveal', d.closest('li.q')); return; }
    if (opened.indexOf(d) >= 0) return; // a details block counts once per page view
    opened.push(d);
    var sm = d.querySelector('summary');
    send('click', { area: area(d), label: sm ? label(sm) : 'details', kind: 'open' });
  }, true);
  document.addEventListener('change', function (ev) {
    var i = ev.target;
    if (i && i.type === 'radio' && i.closest('form.mm')) once('mock_answer', i.closest('li.mq'));
    // Sample questions that react (20/12/2026): the answer is shown by choosing an option or by "Show the answer" (both
    // inputs); counted as question_reveal once, when the answer part is actually on screen.
    var li = i && i.closest && i.closest('li.q');
    if (li) {
      var r = li.querySelector('.reveal');
      if (r && getComputedStyle(r).display !== 'none') once('question_reveal', li);
    }
  }, true);
  var nudge = document.querySelector('.nudge');
  if (nudge && w.IntersectionObserver) {
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); send('nudge_view', {}); }
    }, { threshold: 0.5 });
    io.observe(nudge);
  }

  // Instant start (owner 20/12/2026), not counting: after interest a hidden frame opens the browser version's warm.html,
  // which fills the browser's cache with its first-screen files. Rules: docs/deployment.md "Instant start".
  function warm(web) {
    if (!web || !document.querySelector('a[href^="https://' + web + '/"]')) return;
    var c = n.connection;
    if (c && (c.saveData || /(^|-)(2g|3g)$/.test(c.effectiveType || ''))) return;
    var shown = 0, keen = false, done = false, tick;
    function go() {
      if (done) return;
      done = true;
      clearInterval(tick);
      removeEventListener('scroll', onScroll);
      var f = document.createElement('iframe');
      f.hidden = true;
      f.tabIndex = -1;
      f.title = 'Sparkwise';
      f.setAttribute('aria-hidden', 'true');
      f.src = 'https://' + web + '/warm.html';
      document.body.appendChild(f);
    }
    function onScroll() { if (w.scrollY > w.innerHeight / 2) keen = true; }
    function start() {
      addEventListener('scroll', onScroll, { passive: true });
      document.addEventListener('change', function (ev) {
        var i = ev.target;
        if (i && i.closest && i.closest('li.q, form.mm')) keen = true;
      }, true);
      tick = setInterval(function () {
        if (document.visibilityState !== 'visible') return;
        shown += 1;
        if ((shown >= 3 && keen) || shown >= 12) go();
      }, 1000);
    }
    if (document.readyState === 'complete') start(); else addEventListener('load', start);
  }
})();

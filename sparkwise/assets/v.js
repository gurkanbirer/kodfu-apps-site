/* Site counter for Kodfu's own analytics (Vantage). Copied by tools/build.py to <site>/assets/v.js for sites with
   track=True (only Sparkwise since 20/12/2026). No cookie, nothing stored in the browser, no third party: one beacon per
   event to this site's own /v/e, which its nginx passes to Vantage on the same server. Sends nothing on other hosts
   (the GitHub Pages copy) or when the browser asks not to be tracked (Global Privacy Control, Do Not Track).
   Events and properties: docs/deployment.md "Site tracking" and ~/Code/vantage/docs/events.md "Sites". */
(function () {
  var s = document.currentScript, n = navigator, w = window;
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

  // Button presses towards the two routes. The position is the link's own tag: utm_content of a browser link, or of
  // the install referrer of a Play link (tools/build.py web_link(), play_link()).
  function press(ev) {
    if (ev.type === 'auxclick' && ev.button !== 1) return;
    var a = ev.target && ev.target.closest && ev.target.closest('a[href]');
    if (!a) return;
    var u, t, route;
    try { u = new URL(a.href, location.href); } catch (x) { return; }
    if (u.hostname === s.getAttribute('data-web')) { route = 'web'; t = u.searchParams; }
    else if (u.hostname === 'play.google.com') { route = 'play'; t = new URLSearchParams(u.searchParams.get('referrer') || ''); }
    else return;
    var p = { route: route };
    if (t.get('utm_content')) p.pos = t.get('utm_content');
    if (t.get('utm_campaign')) p.camp = t.get('utm_campaign');
    send('cta_click', p);
  }
  document.addEventListener('click', press, true);
  document.addEventListener('auxclick', press, true);

  // Free practice: an answer opened, a mini mock question answered (never which option), the nudge after question 4 seen.
  var seen = {};
  function once(e, li) {
    var m = li && /q(\d+)$/.exec(li.id || '');
    if (!m || seen[e + li.id]) return;
    seen[e + li.id] = 1;
    send(e, { q: Number(m[1]) });
  }
  document.addEventListener('toggle', function (ev) {
    var d = ev.target;
    if (d && d.tagName === 'DETAILS' && d.open && d.closest('li.q')) once('question_reveal', d.closest('li.q'));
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

  // Instant start (owner 20/12/2026: the browser version must come up at once). Not counting: nothing is sent, nothing is
  // stored but the browser's own cache. Once a visitor shows interest, a hidden frame opens the browser version's
  // warm.html (~/Code/sparkwise/app/web/warm.html), which downloads that version's first-screen files (about 4 MB)
  // from its own host, so "Start in your browser" then opens it like a repeat visit. Only on pages with a browser
  // button, after the page has loaded, never when the browser asks to save data or the connection is slow (2G, 3G), and
  // only while the page is on screen. Interest: 3 s on screen and half a screen scrolled or a question answered, or 12 s
  // on screen. Not on a press of the button itself: the press leaves the page, which stops any download that has not
  // finished, so starting then would cost data and save nothing. docs/deployment.md "Site tracking", "Instant start".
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

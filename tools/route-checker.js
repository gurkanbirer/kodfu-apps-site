/* Route checker, /which-electrician-route/ only (26/12/2026). Copied by tools/build.py to assets/route-checker.js.
   The page works without it: every route is there to read, in tables and in full. This shows the questions one after the
   other and copies the route that fits into "Your answer", without the lines that are for somebody else. The rules and
   every word come from the page itself (tools/route_checker.py). It sends nothing, stores nothing and sets no cookie;
   script_guard() in tools/build.py refuses the build if that changes. */
(function () {
  var d = document, form = d.getElementById('route-form'), box = d.getElementById('your-answer');
  if (!form || !box) return;
  var rules = JSON.parse(form.getAttribute('data-rules'));
  var sets = Array.from(form.querySelectorAll('fieldset'));
  var more = form.querySelector('.rc-more'), go = form.querySelector('.rc-go'), slot = d.getElementById('rc-slot');
  var head = box.querySelector('h2'), area = d.getElementById('rc-text'), send = d.getElementById('rc-send'), say = d.createElement('span');
  var a = {}, open = null, byPointer = false;

  // "n=e,w;q=l2" holds when every part does. The same few lines as match() in tools/route_checker.py.
  function match(cond, a) {
    return !cond || cond.split(';').every(function (p) {
      var x = p.split('=');
      return x[1].split(',').indexOf(a[x[0]]) >= 0;
    });
  }

  // Which questions this person is asked: up to the first one without an answer.
  function ask() {
    var before = open;
    a = {};
    open = null;
    sets.forEach(function (f) {
      var on = !open && match(f.getAttribute('data-if'), a), c = on && f.querySelector('input:checked');
      f.hidden = !on;
      if (c) a[f.id.slice(2)] = c.value;
      else if (on) open = f;
    });
    var n = Object.keys(a).length;
    go.hidden = !!open;
    more.textContent = !open ? 'That is all we need to know.' : n ? 'Answer ' + n + ' noted. Pick one here and we go on.' : 'Pick one and the next question appears. There are 6 at most.';
    return before !== open;
  }

  function hide() {
    if (box.hidden) return;
    box.hidden = true;
    slot.textContent = '';
    area.value = '';
  }

  // One route for this person: a copy of it, without the lines that are for others.
  function route(id) {
    var c = d.getElementById(id).cloneNode(true);
    c.removeAttribute('id');
    c.removeAttribute('aria-labelledby');
    c.querySelector('.rc-name').removeAttribute('id');
    c.querySelectorAll('[data-if]').forEach(function (x) { if (!match(x.getAttribute('data-if'), a)) x.remove(); });
    c.querySelectorAll('.who').forEach(function (x) { x.remove(); });
    return c;
  }

  function also(id) {
    var c = route(id), rest = d.createElement('div'), b = d.createElement('button'), one = c.querySelector('.rc-one');
    while (one.nextSibling) rest.appendChild(one.nextSibling);
    c.classList.add('rc-also');
    rest.hidden = true;
    b.type = 'button';
    b.className = 'btn ghost';
    b.textContent = 'Read it in full';
    b.setAttribute('aria-expanded', 'false');
    b.addEventListener('click', function () {
      rest.hidden = !rest.hidden;
      b.setAttribute('aria-expanded', String(!rest.hidden));
    });
    c.append(b, rest);
    return c;
  }

  function words(x) { return x ? x.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function list(c, sel) { return Array.from(c.querySelectorAll(sel)).map(function (x) { return '- ' + words(x); }).join('\n'); }
  function page() { return d.querySelector('link[rel=canonical]').href; }
  // What can be copied: the route, never the list of answers.
  function text(c) {
    var q = c.querySelector('.rc-ask');
    return ['My route to qualified electrician, from the free Sparkwise route checker',
      words(c.querySelector('.rc-name')) + '\n' + words(c.querySelector('.rc-one')),
      'Next step: ' + words(c.querySelector('.rc-next p')),
      q && words(q.querySelector('h5')) + ':\n' + words(q.querySelector('blockquote')),
      'What is missing:\n' + list(c, '.rc-miss li'),
      'Confirm it here:\n' + Array.from(c.querySelectorAll('.rc-src a')).map(function (x) { return '- ' + words(x) + ': ' + x.href; }).join('\n'),
      box.getAttribute('data-note')].filter(Boolean).join('\n\n');
  }

  function show() {
    var ids = (rules.find(function (r) { return match(r[0], a); }) || [])[1], c = ids && route(ids[0]), app, h;
    if (!c) return;
    c.classList.add('rc-main');
    app = box.querySelector('[data-app="' + c.getAttribute('data-exam') + '"]');
    if (app) c.querySelector('.rc-exams').after(app.firstElementChild.cloneNode(true));
    slot.textContent = '';
    slot.appendChild(c);
    if (ids.length > 1) {
      h = d.createElement('h3');
      h.textContent = 'Also possible';
      slot.appendChild(h);
      ids.slice(1).forEach(function (id) { slot.appendChild(also(id)); });
    }
    d.getElementById('rc-said').textContent = 'You said: ' + sets.filter(function (f) { return !f.hidden; }).map(function (f) {
      return words(f.querySelector('input:checked').nextElementSibling);
    }).join('; ') + '.';
    area.value = text(c) + '\n' + page();
    tell('');
    box.hidden = false;
    head.focus({ preventScroll: true });
    box.scrollIntoView();
  }

  function tell(t) {
    say.textContent = '';
    if (t) setTimeout(function () { say.textContent = t; }, 50); // a new text each time, so it is read out each time
  }
  function byHand() {
    var ok = false;
    area.focus();
    area.select();
    try { ok = d.execCommand('copy'); } catch (e) {}
    tell(ok ? 'Copied' : 'Not copied. The text is selected: copy it from there.');
  }
  function copy() {
    if (!navigator.clipboard || !navigator.clipboard.writeText) return byHand();
    navigator.clipboard.writeText(area.value).then(function () { tell('Copied'); }, byHand);
  }
  function share() {
    var u = page();
    navigator.share({ text: area.value.slice(0, area.value.lastIndexOf(u)).trim(), url: u }).catch(function (e) {
      if (e.name !== 'AbortError') copy(); // closing the sheet is not an error
    });
  }
  function button(label, kind, act) {
    var b = d.createElement('button');
    b.type = 'button';
    b.className = 'btn' + kind;
    b.textContent = label;
    b.addEventListener('click', act);
    send.appendChild(b);
  }
  button('Copy this answer', '', copy);
  if (navigator.share) button('Share', ' ghost', share);
  say.setAttribute('role', 'status');
  send.appendChild(say);

  form.addEventListener('pointerdown', function () { byPointer = true; });
  form.addEventListener('keydown', function () { byPointer = false; });
  form.addEventListener('change', function () {
    var moved = ask(), to = open || go;
    hide();
    // After a tap, bring the next question into view. With a keyboard the focus stays where it is, and so does the page.
    if (moved && byPointer) to.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    ask();
    if (!open) show();
  });
  form.addEventListener('reset', function () {
    setTimeout(function () { // the browser clears the answers after this event
      ask();
      hide();
      form.querySelector('input').focus();
    }, 0);
  });
  addEventListener('pageshow', function (e) { if (e.persisted) ask(); });

  d.getElementById('rc-off').hidden = true;
  form.hidden = false;
  ask();
})();

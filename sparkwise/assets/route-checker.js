/* Route checker, /which-electrician-route/ only (26/12/2026). Copied by tools/build.py to assets/route-checker.js.
   The page works without it: every route is there to read, folded, in tables and in full. This shows one question at a time and
   copies the route that fits into "Your route", without the lines that are for somebody else: first the route, the one thing
   missing and the next step, the rest folded. The rules and every word come from the page itself (tools/route_checker.py). It
   sends nothing, stores nothing and sets no cookie; script_guard() in tools/build.py refuses the build if that changes. */
(function () {
  var d = document, form = d.getElementById('route-form'), box = d.getElementById('your-answer');
  if (!form || !box) return;
  var rules = JSON.parse(form.getAttribute('data-rules'));
  var sets = Array.from(form.querySelectorAll('fieldset'));
  var more = form.querySelector('.rc-more'), go = form.querySelector('[type=submit]'), back = d.getElementById('rc-back');
  var slot = d.getElementById('rc-slot'), head = box.querySelector('h2'), area = d.getElementById('rc-text'), send = d.getElementById('rc-send');
  var say = d.createElement('span'), note = d.createElement('p'), a = {}, cur = sets[0], byPointer = false;

  // The same few lines as match() in tools/route_checker.py: "A|B" one of them holds, "x;y" both do, "m!=homes" is anything but homes.
  function match(cond, a) {
    return !cond || cond.split('|').some(function (alt) {
      return alt.split(';').every(function (p) {
        var x = p.split('='), not = x[0].slice(-1) === '!';
        return (x[1].split(',').indexOf(a[x[0].replace('!', '')]) >= 0) !== not;
      });
    });
  }
  function chosen(f) { return f.querySelector('input:checked'); }

  // The questions this person is asked, up to the first one without an answer; `a` gets the answers.
  function path() {
    var list = [];
    a = {};
    sets.every(function (f) {
      if (!match(f.getAttribute('data-if'), a)) return true;
      var c = chosen(f);
      list.push(f);
      if (c) a[f.id.slice(2)] = c.value;
      return !!c;
    });
    return list;
  }

  function draw() {
    var list = path(), i = list.indexOf(cur);
    if (i < 0) cur = list[i = list.length - 1];
    var last = chosen(cur) && i === list.length - 1;
    sets.forEach(function (f) { f.hidden = f !== cur; });
    back.hidden = !i;
    go.hidden = !chosen(cur);
    go.textContent = last ? 'Show my route' : 'Next';
    more.textContent = i ? 'Question ' + (i + 1) + ' of 6 at most' : 'Free. Your answers stay on this page.';
    return last;
  }

  function to(step) {
    var list = path(), next = list[list.indexOf(cur) + step];
    if (!next) return;
    cur = next;
    draw();
    cur.focus({ preventScroll: true });
    if (form.getBoundingClientRect().top < 0) form.scrollIntoView();
  }

  // One route for this person: a copy of it, without the lines that are for others.
  function route(id) {
    var c = d.getElementById(id).cloneNode(true);
    c.removeAttribute('id');
    c.querySelectorAll('[data-if]').forEach(function (x) { if (!match(x.getAttribute('data-if'), a)) x.remove(); });
    c.querySelectorAll('.who').forEach(function (x) { x.remove(); });
    return c;
  }
  function fold(label, kids) {
    var f = d.createElement('details'), s = d.createElement('summary');
    f.className = 'rc-f';
    s.textContent = label;
    f.append(s);
    kids.forEach(function (k) { f.append(k); });
    return f;
  }

  function words(x) { return x ? x.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function page() { return d.querySelector('link[rel=canonical]').href; }
  // What can be copied: the route, never the list of answers.
  function text(c) {
    var q = c.querySelector('.rc-ask');
    return ['My route to qualified electrician, from the free Sparkwise route checker',
      words(c.querySelector('.rc-name')) + '\n' + words(c.querySelector('.rc-one')),
      words(c.querySelector('.rc-gap')) + '\n' + words(c.querySelector('.rc-next')),
      q && words(q.lastElementChild).replace(/\.$/, ':') + '\n' + words(q.firstElementChild),
      'Check it here:\n' + Array.from(c.querySelectorAll('.rc-src a')).map(function (x) { return '- ' + words(x) + ': ' + x.href; }).join('\n'),
      box.getAttribute('data-note') + ' ' + box.getAttribute('data-read')].filter(Boolean).join('\n\n');
  }

  function show() {
    var ids = (rules.find(function (r) { return match(r[0], a); }) || [])[1], c = ids && route(ids[0]), app;
    if (!c) return;
    area.value = text(c) + '\n' + page();
    area.hidden = true;
    c.classList.add('rc-main');
    c.querySelectorAll('.rc-f').forEach(function (x) {
      var h = x.querySelector('h4');
      h.remove();
      x.replaceWith(fold(words(h), Array.from(x.children)));
    });
    // The label is the same for everybody: the counter notes the label of a fold that is opened, and it must not learn the answer.
    if (ids.length > 1) c.append(fold('Another route that may fit', ids.slice(1).map(route)));
    note.textContent = box.getAttribute('data-note');
    note.className = 'rc-note';
    app = box.querySelector('[data-app="' + c.getAttribute('data-exam') + '"]');
    slot.textContent = '';
    slot.append(c, note, send);
    // Nothing is offered under an answer that says "do not pay yet".
    if (app && !c.querySelector('.rc-main > [data-hold]')) slot.append(app.firstElementChild.cloneNode(true));
    tell('');
    form.hidden = true;
    box.hidden = false;
    head.focus({ preventScroll: true });
    if (box.getBoundingClientRect().top < 0 || innerWidth < 760) box.scrollIntoView();
  }
  function again(fresh) {
    box.hidden = true;
    form.hidden = false;
    if (fresh) {
      form.reset();
      cur = sets[0];
    }
    draw();
    cur.focus({ preventScroll: true });
    if (form.getBoundingClientRect().top < 0) form.scrollIntoView();
  }

  function tell(t) {
    say.textContent = '';
    if (t) setTimeout(function () { say.textContent = t; }, 50); // a new text each time, so it is read out each time
  }
  function byHand() {
    var ok = false;
    area.hidden = false;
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
  button('Change an answer', ' ghost', function () { again(false); });
  button('Start again', ' ghost', function () { again(true); });
  say.setAttribute('role', 'status');
  send.appendChild(say);

  // A tap on an answer goes on to the next question. With a keyboard the arrow keys choose too, so there "Next" goes on.
  form.addEventListener('pointerdown', function () { byPointer = true; });
  form.addEventListener('keydown', function () { byPointer = false; });
  form.addEventListener('change', draw);
  form.addEventListener('click', function (e) {
    if (e.target.type !== 'radio' || !byPointer) return;
    if (draw()) go.scrollIntoView({ block: 'nearest' });
    else to(1);
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (draw()) show();
    else to(1);
  });
  back.addEventListener('click', function () { to(-1); });
  addEventListener('pageshow', function (e) { if (e.persisted && !form.hidden) draw(); });

  d.getElementById('rc-off').hidden = true;
  form.hidden = false;
  draw();
})();

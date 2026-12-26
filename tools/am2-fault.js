/* AM2 fault finding trainer, /am2-fault-finding/ only (26/12/2026). Copied by tools/build.py to assets/am2-fault.js.
   The page works without it, as folds and tables. This makes the game out of the same HTML, one step on the screen at a time:
   pick a test, take a reading, name the fault, result. It opens today's fault by itself (UK date, the same one for everybody
   that day) and copies the result, or hands it to the device's own share sheet, at a press.
   It sends nothing, stores nothing and sets no cookie; script_guard() in tools/build.py refuses the build if that changes.
   Keys that take a reading or choose an answer stand in a form.mm, which the counter of the site (assets/v.js) leaves alone. */
(function () {
  var d = document, box = d.getElementById('cases');
  if (!box || !box.querySelector('.case')) return;
  var cases = [].slice.call(box.querySelectorAll('.case')), total = cases.length, games = {}, day = '';
  var link = (d.querySelector('link[rel=canonical]') || location).href.replace(/#.*/, '');
  var ASK = ['What is it?', 'On which conductors?', 'Where?'], PART = ['what it is', 'the conductors', 'the place'];

  function el(tag, cls, kids) {
    var e = d.createElement(tag);
    if (cls) e.className = cls;
    [].concat(kids === undefined ? [] : kids).forEach(function (k) { if (k) e.appendChild(typeof k === 'string' ? d.createTextNode(k) : k); });
    return e;
  }
  function key(cls, kids, act) {
    var b = el('button', cls, kids);
    b.type = 'button';
    b.addEventListener('click', act);
    return b;
  }
  function anchor(cls, text, href) { var a = el('a', cls, text); a.href = href; return a; }
  function text(e) { return e.textContent.trim(); }
  function plural(n) { return n + (n === 1 ? ' test' : ' tests'); }

  function game(c) {
    var n = +c.id.replace(/\D/g, ''), g = JSON.parse(c.getAttribute('data-game')), sol = c.querySelector('.sol'), play = c.querySelector('.play');
    var taken, ans, kind, i = 0;
    var kinds = [].map.call(c.querySelectorAll('.kind'), function (k) {
      return {
        name: text(k.querySelector('summary')).split(': '), note: text(k.querySelector('p')),
        rows: [].map.call(k.querySelectorAll('tr'), function (r) {
          return { at: text(r.querySelector('th')), cells: [].map.call(r.querySelectorAll('td'), function (t) {
            return { i: i++, name: text(t.querySelector('span')), reading: text(t.querySelector('b')) };
          }) };
        })
      };
    });
    var head = el('h3'), form = el('form', 'ft mm'), go = el('div', 'go'), log = el('ol', 'log'), say = el('p', 'sr');
    head.tabIndex = -1;
    head.id = 'game-' + n;
    form.setAttribute('aria-labelledby', head.id);
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    log.setAttribute('aria-label', 'Your readings');
    say.setAttribute('role', 'status');
    play.textContent = '';
    [head, form, go, log, say, sol].forEach(function (x) { play.appendChild(x); });

    function step(name, title, rows, actions, quiet) {
      play.setAttribute('data-step', name);
      head.className = '';
      head.textContent = title;
      form.textContent = '';
      go.textContent = '';
      rows.forEach(function (x) { if (x) form.appendChild(x); });
      actions.forEach(function (x) { if (x) go.appendChild(x); });
      form.hidden = !form.firstChild;
      go.hidden = !go.firstChild;
      log.hidden = !taken.length || name === 'end';
      say.textContent = '';
      if (quiet) return;
      head.focus({ preventScroll: true });
      var top = (log.hidden || name !== 'name' ? head : log).getBoundingClientRect().top;
      if (top < 0 || top > innerHeight * 0.5) (log.hidden || name !== 'name' ? head : log).scrollIntoView({ block: 'start' });
    }
    function busy(on) { c.classList.toggle('playing', on); }
    function used(k) { return k.rows.reduce(function (s, r) { return s + r.cells.filter(function (x) { return taken.indexOf(x) >= 0; }).length; }, 0); }
    function namer() { return key('btn', 'Name the fault', name); }

    // 1. which test
    function tests(quiet) {
      kind = null;
      step('tests', taken.length ? 'Pick the next test' : 'Pick a test', kinds.map(function (k) {
        var u = used(k), sub = [k.name[1], u ? plural(u) + ' taken' : ''].filter(Boolean).join(' · ');
        return key('kind', [el('b', '', k.name[0]), sub ? el('small', '', sub) : null], function () { kind = k; busy(true); points(); });
      }), taken.length ? [namer()] : [], quiet === true);
    }
    // 2. where to measure: a key turns into its reading
    function points() {
      var body = el('tbody'), note = el('details', 'how', [el('summary', '', 'How this test is set up'), el('p', '', kind.note)]);
      kind.rows.forEach(function (r) {
        var th = el('th', '', r.at);
        th.scope = 'row';
        body.appendChild(el('tr', '', [th].concat(r.cells.map(function (x) { return el('td', '', point(r, x)); }))));
      });
      step('points', kind.name[0], [kind.name[1] ? el('p', 'hint', kind.name[1].charAt(0).toUpperCase() + kind.name[1].slice(1) + '.') : null, note, el('table', '', body)], [namer(), key('link', 'Other tests', tests)]);
    }
    function point(r, x) {
      var b = key('pt', el('span', '', x.name), function () {
        if (taken.indexOf(x) >= 0) return;
        taken.push(x);
        var where = r.at + ', ' + x.name;
        log.appendChild(el('li', '', [el('span', '', kind.name[0] + '. ' + where), el('b', '', x.reading)]));
        log.hidden = false;
        shown();
        say.textContent = where + ': ' + x.reading + '. ' + plural(taken.length) + ' used.';
      });
      function shown() {
        b.className = 'pt got';
        b.setAttribute('aria-disabled', 'true');
        b.removeAttribute('aria-label');
        b.appendChild(el('b', '', x.reading));
      }
      b.setAttribute('aria-label', 'Test ' + r.at + ', ' + x.name);
      if (taken.indexOf(x) >= 0) shown();
      return b;
    }
    // 3. the three parts of the answer, one at a time
    function name() {
      busy(true);
      var q = ans.indexOf(null);
      if (q < 0) return sum();
      ask(q);
    }
    function ask(q) {
      var opts = q ? g[q === 1 ? 'cond' : 'where'].map(function (x) { return [x]; }) : g.what;
      var grid = el('div', q ? 'half' : '', opts.map(function (o, j) {
        var b = key('opt' + (ans[q] === j ? ' is' : ''), [el('b', '', o[0]), o[1] ? el('small', '', o[1]) : null], function () { ans[q] = j; name(); });
        if (ans[q] === j) b.setAttribute('aria-pressed', 'true');
        return b;
      }));
      step('name', ASK[q], [q === 2 ? el('p', 'hint', 'A length includes the terminals at both its ends. Choose a single point only when that point is wired the wrong way round.') : null, grid],
        [q ? key('link', 'Back', function () { ans[q] = null; ans[q - 1] = null; name(); }) : null, key('link', 'Take another reading', tests)]);
    }
    function words() { return g.what[ans[0]][0] + ', ' + g.cond[ans[1]].charAt(0).toLowerCase() + g.cond[ans[1]].slice(1) + '. ' + g.where[ans[2]] + '.'; }
    function sum() {
      step('name', 'Your answer', [el('p', 'chosen', words())],
        [key('btn', 'Check my answer to fault ' + n, check), key('link', 'Change it', change)]);
    }
    function change() { ans = [null, null, null]; name(); }
    // 4. the result
    function check() {
      var ok = ans.map(function (a, q) { return a === g.right[q]; }), left;
      if (ok.indexOf(false) >= 0) {
        var ul = el('ul', '', ok.map(function (r, q) {
          return el('li', '', (r ? 'Right: ' : 'Not right: ') + PART[q] + '.' + (!r && q === 2 ? ' A length includes the terminals at both its ends.' : ''));
        }));
        return result('miss', 'Not there yet', [ul], [key('btn', 'Take another reading', tests), key('link', 'Change my answer', change), key('link', 'Show me the answer', give)]);
      }
      // proved when a reading speaks against every other answer that fits the complaint
      left = g.open.filter(function (o) { return !taken.some(function (x) { return o[1].indexOf(x.i) >= 0; }); })[0];
      if (left) {
        return result('', 'Right, but not proved yet', [el('p', '', taken.length
          ? 'This fits your readings so far as well: ' + left[0] + '. Take the reading that tells the two apart.'
          : 'You have not taken a reading, so it is only a guess.')], [key('btn', 'Take another reading', tests), key('link', 'Show me the answer', give)]);
      }
      busy(false);
      result('won', 'Found it in ' + plural(taken.length), [el('p', '', 'The short route below takes ' + g.route + '.')].concat(share()), after());
      sol.hidden = false;
    }
    function result(cls, title, rows, actions) {
      step('end', title, [], actions);
      head.className = cls;
      form.hidden = false;
      form.appendChild(el('div', 'end', rows));
    }
    function give() {
      busy(false);
      result('', 'The answer', [], after());
      form.hidden = true;
      sol.hidden = false;
      sol.open = true;
    }
    function after() {
      return [anchor('btn ghost', 'Next fault', '#fault-' + (n % total + 1)), key('link', 'Start again', function () { reset(); })];
    }
    function share() {
      var line = (c.classList.contains('today') ? 'Sparkwise daily fault' : 'Sparkwise AM2 fault trainer, fault ' + n) + ': found in ' + plural(taken.length) + '. Your turn: ', url = link + '#fault-' + n;
      var p = el('p', 'copy', line + url), said = el('span'), row = el('p', 'go'), t;
      said.setAttribute('role', 'status');
      function tell(s, ok) {
        clearTimeout(t);
        said.textContent = '';
        said.className = ok ? 'yes' : '';
        t = setTimeout(function () { said.textContent = s; }, 50); // a new text each time, so it is read out each time
      }
      function byHand() {
        var ok = false;
        getSelection().selectAllChildren(p);
        try { ok = d.execCommand('copy'); } catch (e) {}
        tell(ok ? 'Copied' : 'Not copied. The line is selected: copy it from there.', ok);
      }
      function copy() {
        if (!navigator.clipboard || !navigator.clipboard.writeText) return byHand();
        navigator.clipboard.writeText(line + url).then(function () { tell('Copied', true); }, byHand);
      }
      row.appendChild(key('btn', 'Copy result', copy));
      if (navigator.share) {
        row.appendChild(key('btn ghost', 'Share', function () {
          navigator.share({ text: line.trim(), url: url }).catch(function (e) { if (e.name !== 'AbortError') copy(); }); // closing the sheet is not an error
        }));
      } else {
        var wa = anchor('btn ghost', 'WhatsApp', 'https://wa.me/?text=' + encodeURIComponent(line + url));
        wa.rel = 'noopener noreferrer';
        row.appendChild(wa);
      }
      row.appendChild(said);
      return [p, row];
    }
    function reset(quiet) {
      taken = [];
      ans = [null, null, null];
      log.textContent = '';
      sol.open = false;
      sol.hidden = true;
      busy(false);
      tests(quiet);
    }
    reset(true);
  }

  // Which fault: the one in the address (#fault-3, or #day-15 of an old link), else today's.
  function today() {
    var p = {};
    try {
      new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', day: 'numeric', month: 'long' })
        .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
    } catch (e) { return; } // no time zones in this browser: fault 1 stays, and the list below it
    if (p.day === day) return;
    if (day && box.querySelector('.playing')) return; // never swap a fault somebody is working on
    day = p.day;
    cases.forEach(function (c, i) {
      var is = i === (day - 1) % total;
      c.classList.toggle('today', is);
      c.querySelector('.tag b').textContent = is ? 'Today\u2019s fault, ' + day + ' ' + p.month : 'Fault ' + (i + 1) + ' of ' + total;
    });
    if (!asked()) show((day - 1) % total + 1);
  }
  function asked() {
    var m = /^#(fault|day)-(\d+)$/.exec(location.hash), n = m && +m[2];
    return !n ? 0 : m[1] === 'day' ? (n < 32 ? (n - 1) % total + 1 : 0) : n <= total ? n : 0;
  }
  function show(n, go) {
    var c = cases[n - 1], h = c.querySelector('h2');
    if (!games[n]) { games[n] = 1; game(c); }
    cases.forEach(function (x) { x.classList.toggle('on', x === c); });
    if (!go) return;
    d.getElementById('pick').open = false;
    h.tabIndex = -1;
    h.focus({ preventScroll: true });
    c.scrollIntoView({ block: 'start' });
  }
  box.classList.add('js');
  show(asked() || 1);
  today();
  if (asked()) show(asked(), true);
  addEventListener('hashchange', function () { if (asked()) show(asked(), true); });
  // The same fault again from the list: the address does not change, so the browser says nothing.
  box.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#fault-"]');
    if (a && a.hash === location.hash) show(asked(), true);
  });
  // A page left open overnight: look at the date again when somebody comes back to it.
  d.addEventListener('visibilitychange', function () { if (!d.hidden) today(); });
  addEventListener('pageshow', today);
})();

/* AM2 fault finding trainer, /am2-fault-finding/ only (26/12/2026). Copied by tools/build.py to assets/am2-fault.js.
   The page works without it. It adds two things: today's fault is open by itself (UK date, the same fault for everybody
   that day), and the result line can be copied or handed to the device's own share sheet at a press.
   It sends nothing, stores nothing and sets no cookie; script_guard() in tools/build.py refuses the build if that changes. */
(function () {
  var d = document, pick = d.getElementById('pick'), day = '';
  if (!pick || !d.querySelector('.def')) return;

  // Today's fault: move the "open by default" mark from fault 1 to the day's fault. The date list on the page says which
  // fault belongs to which day (#day-26 carries the class of its fault). An address with a fault or a day still wins.
  function today() {
    var p = {}, old = d.querySelector('.def'), mark, now;
    try {
      new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', day: 'numeric', month: 'long' })
        .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
    } catch (e) { return; } // no time zones in this browser: the date list stays
    if (p.day === day || (day && old.querySelector('input:checked'))) return; // never swap a fault somebody is working on
    mark = d.getElementById('day-' + p.day);
    now = mark && d.querySelector('.case.c' + mark.className.replace(/\D/g, ''));
    if (!now) return;
    day = p.day;
    old.classList.remove('def', 'today');
    now.classList.add('def', 'today');
    pick.querySelector('.on b').textContent = p.day + ' ' + p.month;
    pick.querySelector('.on a').href = '#day-' + p.day;
    pick.classList.add('js');
  }
  today();
  // A page left open overnight: look at the date again when somebody comes back to it.
  d.addEventListener('visibilitychange', function () { if (!d.hidden) today(); });
  addEventListener('pageshow', today);

  // The result: exactly the line on the page, never more.
  d.querySelectorAll('.case').forEach(function (c) {
    var box = c.querySelector('.share'), line = box.querySelector('.copy'), row = d.createElement('p'), say = d.createElement('span');
    row.className = 'send';
    say.setAttribute('role', 'status');
    function text() { return line.innerText.replace(/\s+/g, ' ').trim(); }
    function tell(t, ok) {
      say.textContent = '';
      say.className = ok ? 'yes' : '';
      if (t) setTimeout(function () { say.textContent = t; }, 50); // a new text each time, so it is read out each time
    }
    function byHand() {
      var s = getSelection(), ok = false;
      s.selectAllChildren(line);
      try { ok = d.execCommand('copy'); } catch (e) {}
      tell(ok ? 'Copied' : 'Not copied. The line is selected: copy it from there.', ok);
    }
    function copy() {
      if (!navigator.clipboard || !navigator.clipboard.writeText) return byHand();
      navigator.clipboard.writeText(text()).then(function () { tell('Copied', true); }, byHand);
    }
    function share() {
      var t = text(), at = t.lastIndexOf('https://');
      navigator.share({ text: t.slice(0, at).trim(), url: t.slice(at) }).catch(function (e) {
        if (e.name !== 'AbortError') copy(); // closing the sheet is not an error
      });
    }
    function button(label, kind, act) {
      var b = d.createElement('button');
      b.type = 'button';
      b.className = 'btn' + kind;
      b.textContent = label;
      b.addEventListener('click', act);
      row.appendChild(b);
    }
    button('Copy result', '', copy);
    if (navigator.share) button('Share', ' ghost', share);
    row.appendChild(say);
    line.after(row);
    box.classList.add('js');
    c.addEventListener('change', function () { tell(''); }); // the line has changed
    c.addEventListener('reset', function () { tell(''); });
  });
})();

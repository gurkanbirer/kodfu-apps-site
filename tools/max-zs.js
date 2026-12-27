/* Maximum Zs calculator, /max-zs/ only (27/12/2026). Copied by tools/build.py to assets/max-zs.js.
   The same sum and the same rounding as the app (max_zs.dart): Zs = U0 x Cmin / Ia to two decimals, half up, and 0.8 x that rounded figure
   for a reading taken cold. The 0.8 is the only temperature step: the reading is never multiplied by 1.2 as well. The page works without
   this script (table and worked example). It sends nothing and stores nothing; script_guard() in tools/build.py checks that. */
(function () {
  var d = document, form = d.getElementById('zs-form'), box = d.getElementById('zs-result'), msg = d.getElementById('zs-msg');
  if (!form || !box) return;
  var K = { B: [5], C: [10], D: [20, 10] }; // Ia = k x In; Type D: 0.4 s first, then 5 s
  var f = form.elements, shown = false;

  function limit(k, rating) { // in hundredths of an ohm, so that nothing is lost in binary
    var ia = k * rating, h = Math.floor((2 * 230 * 95 + ia) / (2 * ia));
    return { k: k, ia: ia, max: h, cold: Math.floor((8 * h + 5) / 10) };
  }
  function ohm(h) { return (h / 100).toFixed(2) + '\u00a0\u03a9'; }
  function reading(u) { return (u / 1e4).toFixed(4).replace(/0{1,2}$/, '') + '\u00a0\u03a9'; } // two to four decimals

  // A typed value in ten-thousandths of an ohm; null when the box is empty; throws what to say when it is not a usable number.
  function num(el, eg) {
    var t = el.value.replace(/\s/g, ''), v;
    function no(text) { throw { el: el, text: text }; }
    if (!t) return null;
    if (/^[1-9]\d{0,2},\d{3}$/.test(t)) no('Is that ' + t.replace(',', '') + ' or ' + t.replace(',', '.') + '? Please type it without the comma.');
    if (/^[-\u2212]/.test(t)) no('A reading has to be more than 0 \u03a9. Please check the number.');
    t = t.replace(',', '.');
    if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) no('Please type a number in ohms, for example ' + eg + '.');
    v = Math.round(Number(t) * 1e4);
    if (!v) no('A reading has to be more than 0 \u03a9. Please check the number.');
    if (v > 1e7) no('More than 1000 \u03a9 looks like a slip. Check the decimal point, and that the reading is in ohms.');
    return v;
  }

  // "Z_s" is written with a real subscript.
  function rich(el, text) {
    text.split(/_(\w+)/).forEach(function (t, i) {
      var s = i % 2 ? d.createElement('sub') : d.createTextNode(t);
      if (i % 2) s.textContent = t;
      el.append(s);
    });
    return el;
  }
  function add(up, tag, text, cls) {
    var el = rich(d.createElement(tag), text);
    if (cls) el.className = cls;
    up.append(el);
    return el;
  }

  function verdict(l, zs, cold) {
    if (zs > l.max * 100) return ['no', 'Too high', reading(zs) + ' is above the maximum of ' + ohm(l.max) + (cold ? ', even before the conductors warm up.' : '.')];
    if (cold && zs > l.cold * 100) return ['ask', 'Above the 80% figure', reading(zs) + ' is above ' + ohm(l.cold) + ', the 80% figure for a cold reading. It is still within the maximum of ' + ohm(l.max) + ', but a reading that only just passes cold could fail warm.'];
    return ['ok', 'Within the limit', reading(zs) + ' is no more than ' + (cold ? ohm(l.cold) + ', the 80% figure for a cold reading.' : 'the maximum of ' + ohm(l.max) + ', if it is the value with the conductors warm.')];
  }

  function work() {
    var type = f.type.value, rating = Number(f.rating.value), cold = f.cold.checked, parts = f.mode.value === 'parts';
    var all = K[type].map(function (k) { return limit(k, rating); }), l = all[0], five = all[1];
    var ze = parts ? num(f.ze, '0.35') : null, r = parts ? num(f.r12, '0.52') : null, zs = parts ? null : num(f.zs, '0.87');
    if (parts && (ze === null) !== (r === null)) throw { el: ze === null ? f.ze : f.r12, text: 'Please type both Ze and R1+R2, or leave both empty to see the limit only.' };
    if (ze !== null) zs = ze + r;
    var v = zs === null ? ['', 'The limit', ''] : verdict(l, zs, cold), name = 'Type ' + type + ', ' + rating + '\u00a0A', big, ol;

    box.textContent = '';
    add(box, 'h3', v[1], v[0]).tabIndex = -1;
    big = d.createElement('p');
    big.className = 'calc-big';
    add(big, 'strong', ohm(l.max));
    big.append(' ', rich(d.createElement('span'), 'max Z_s, ' + name + (five ? ', 0.4\u00a0s' : '')));
    box.append(big);
    if (v[2]) add(box, 'p', v[2]);
    ol = add(box, 'ol', '');
    function step(title, sum) { add(ol, 'li', '').append(rich(d.createElement('b'), title), rich(d.createElement('span'), sum)); }
    if (ze !== null) step('Find Z_s', 'Z_s = Z_e + (R_1+R_2) = ' + reading(ze).slice(0, -2) + ' + ' + reading(r).slice(0, -2) + ' = ' + reading(zs));
    step('Find I_a', 'Type ' + type + ': I_a = ' + l.k + ' \u00d7 I_n = ' + l.k + ' \u00d7 ' + rating + ' = ' + l.ia + '\u00a0A');
    step('Maximum Z_s', 'U_0 \u00d7 C_min \u00f7 I_a = 230 \u00d7 0.95 \u00f7 ' + l.ia + ' = ' + ohm(l.max));
    if (cold) step('80% figure for a cold reading', '0.8 \u00d7 ' + (l.max / 100).toFixed(2) + ' = ' + ohm(l.cold));
    if (zs !== null) step('Compare', reading(zs) + (v[0] === 'ok' ? ' \u2264 ' : ' > ') + ohm(v[0] === 'no' || !cold ? l.max : l.cold));
    if (five) {
      add(box, 'p', 'Where 5\u00a0s is allowed: I_a = 10 \u00d7 ' + rating + ' = ' + five.ia + '\u00a0A, maximum ' + ohm(five.max) + (cold ? ', 80% figure ' + ohm(five.cold) : '') +
        (zs === null ? '.' : '. ' + verdict(five, zs, cold)[1] + '.'));
    }
    if (cold) add(box, 'p', 'The 80% rule is a rule of thumb, not a requirement. It is the only temperature step here: do not multiply the reading by 1.2 as well.');
  }

  function clear() {
    msg.hidden = true;
    form.querySelectorAll('[aria-invalid]').forEach(function (x) { x.removeAttribute('aria-invalid'); });
  }
  function run(pressed) {
    clear();
    try { work(); } catch (e) {
      if (!e.el) throw e;
      box.hidden = true;
      if (!pressed) return; // while somebody types, an unfinished number is no mistake
      msg.textContent = e.text;
      msg.hidden = false;
      e.el.setAttribute('aria-invalid', 'true');
      e.el.focus();
      return;
    }
    box.hidden = false;
    if (!shown) { // the one offer of the page stands after the result
      var offer = d.querySelector('main > .appcta');
      if (offer) box.nextElementSibling.after(offer);
      shown = true;
    }
    if (!pressed) return;
    box.firstElementChild.focus({ preventScroll: true });
    box.scrollIntoView({ block: innerWidth < 760 ? 'start' : 'nearest' });
  }
  function mode() {
    form.querySelectorAll('[data-mode]').forEach(function (x) { x.hidden = x.getAttribute('data-mode') !== f.mode.value; });
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); run(true); });
  form.addEventListener('input', function () { mode(); if (shown) run(false); else clear(); });
  addEventListener('pageshow', mode);
  d.getElementById('zs-off').hidden = true;
  form.hidden = box.nextElementSibling.hidden = false;
  mode();
})();

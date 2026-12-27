/* Voltage drop calculator, /cable-sizing-voltage-drop/ only (27/12/2026). Copied by tools/build.py to assets/voltage-drop.js.
   VD = mV/A/m x Ib x L / 1000, compared with 3% (lighting) or 5% (other uses) of 230 V or 400 V. mV/A/m comes from the visitor's own book:
   no table value is in here. The page works without this script (steps and worked example). It sends nothing and stores nothing;
   script_guard() in tools/build.py checks that. */
(function () {
  var d = document, form = d.getElementById('vd-form'), box = d.getElementById('vd-result'), msg = d.getElementById('vd-msg');
  if (!form || !box) return;
  var f = form.elements, shown = false;

  // A typed value; throws what to say when it is not a usable number.
  function num(el, name, eg) {
    var t = el.value.replace(/\s/g, ''), v;
    function no(text) { throw { el: el, text: text }; }
    if (!t) no('Please type the ' + name + ', for example ' + eg + '.');
    if (/^[1-9]\d{0,2},\d{3}$/.test(t)) no('Is that ' + t.replace(',', '') + ' or ' + t.replace(',', '.') + '? Please type it without the comma.');
    if (/^[-\u2212]/.test(t)) no('The ' + name + ' has to be more than 0. Please check the number.');
    t = t.replace(',', '.');
    if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) no('Please type the ' + name + ' as a number, for example ' + eg + '.');
    v = Number(t);
    if (!(v > 0)) no('The ' + name + ' has to be more than 0. Please check the number.');
    if (v > 1e5) no('The ' + name + ' looks far too high. Please check the number.');
    return v;
  }
  function plain(v) { return String(Number(v.toPrecision(10))); }
  // Half up to two decimals; more when the rounding would hide on which side of the limit it is, or would leave nothing of it.
  function show(v, limit) {
    for (var n = 2, t; n < 7; n++) {
      t = (Math.round(v * Math.pow(10, n) + 1e-6) / Math.pow(10, n)).toFixed(n);
      if (Number(t) > 0 && (Number(t) > limit) === (v > limit + 1e-9)) break;
    }
    return t;
  }

  // "I_b" is written with a real subscript.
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

  function work() {
    var mv = num(f.mv, 'mV/A/m value', '7.3'), ib = num(f.ib, 'design current in amps', '30.4'), len = num(f.len, 'length in metres', '25');
    var u = Number(f.supply.value), pc = Number(f.use.value), use = pc === 3 ? 'lighting' : 'other uses';
    var vd = mv * ib * len / 1000, limit = u * pc / 100, over = vd > limit + 1e-9;
    if (vd >= u) throw { el: f.mv, text: 'These numbers give ' + show(vd, u) + '\u00a0V, as much as the whole supply or more, so one of them must be wrong. Check the decimal points, the length in metres and the mV/A/m value.' };
    if (vd < 0.005) throw { el: f.mv, text: 'These numbers give less than 0.01\u00a0V. Please check the decimal points.' };
    // The percentage comes from the volts as shown, so that the line can be worked again on a calculator.
    var v = show(vd, limit) + '\u00a0V', p = show(Number(show(vd, limit)) * 100 / u, pc) + '%', lim = plain(limit) + '\u00a0V', big = d.createElement('p'), ol;

    box.textContent = '';
    add(box, 'h3', over ? 'Over the ' + pc + '% limit' : 'Within the ' + pc + '% limit', over ? 'no' : 'ok').tabIndex = -1;
    big.className = 'calc-big';
    add(big, 'strong', v);
    big.append(' dropped, ' + p + ' of ' + u + '\u00a0V');
    box.append(big);
    add(box, 'p', 'The limit for ' + use + ' is ' + pc + '%, ' + lim + '.' + (over ? ' A larger cable has a lower mV/A/m value: look it up and try again.' : ''));
    ol = add(box, 'ol', '');
    function step(title, sum) { add(ol, 'li', '').append(rich(d.createElement('b'), title), rich(d.createElement('span'), sum)); }
    step('Volts dropped', 'mV/A/m \u00d7 I_b \u00d7 L \u00f7 1000 = ' + plain(mv) + ' \u00d7 ' + plain(ib) + ' \u00d7 ' + plain(len) + ' \u00f7 1000 = ' + v);
    step('As a percentage', show(vd, limit) + ' \u00f7 ' + u + ' \u00d7 100 = ' + p);
    step('The limit', pc + '% of ' + u + '\u00a0V = ' + pc + ' \u00f7 100 \u00d7 ' + u + ' = ' + lim);
    step('Compare', v + (over ? ' > ' : ' \u2264 ') + lim);
    add(box, 'p', 'The limit counts from the origin of the installation, on a public supply: add any drop before this circuit.' + (u === 400 ? ' For three-phase, mV/A/m has to come from the three-phase column.' : ''));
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

  form.addEventListener('submit', function (e) { e.preventDefault(); run(true); });
  form.addEventListener('input', function () { if (shown) run(false); else clear(); });
  d.getElementById('vd-off').hidden = true;
  form.hidden = box.nextElementSibling.hidden = false;
})();

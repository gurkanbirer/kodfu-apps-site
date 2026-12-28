/* Ohm's law and power calculator, /ohms-law-calculator/ only (28/12/2026). Copied by tools/build.py to assets/ohms-law.js.
   Two of V, I, R and P are typed, the other two are each worked out from the two typed numbers, never from a rounded answer. The page works
   without this script (formula table and examples). It sends nothing and stores nothing; script_guard() in tools/build.py checks that. */
(function () {
  // sums: start (tools/calculators.py runs this part by itself)
  // For each pair: what is worked out, the formula, the sum with the numbers in it, the value.
  var SUMS = {
    VI: [['R', 'V \u00f7 I', '{V} \u00f7 {I}', function (a) { return a.V / a.I; }], ['P', 'V \u00d7 I', '{V} \u00d7 {I}', function (a) { return a.V * a.I; }]],
    VR: [['I', 'V \u00f7 R', '{V} \u00f7 {R}', function (a) { return a.V / a.R; }], ['P', 'V\u00b2 \u00f7 R', '{V}\u00b2 \u00f7 {R}', function (a) { return a.V * a.V / a.R; }]],
    VP: [['I', 'P \u00f7 V', '{P} \u00f7 {V}', function (a) { return a.P / a.V; }], ['R', 'V\u00b2 \u00f7 P', '{V}\u00b2 \u00f7 {P}', function (a) { return a.V * a.V / a.P; }]],
    IR: [['V', 'I \u00d7 R', '{I} \u00d7 {R}', function (a) { return a.I * a.R; }], ['P', 'I\u00b2 \u00d7 R', '{I}\u00b2 \u00d7 {R}', function (a) { return a.I * a.I * a.R; }]],
    IP: [['V', 'P \u00f7 I', '{P} \u00f7 {I}', function (a) { return a.P / a.I; }], ['R', 'P \u00f7 I\u00b2', '{P} \u00f7 {I}\u00b2', function (a) { return a.P / (a.I * a.I); }]],
    RP: [['V', '\u221a(P \u00d7 R)', '\u221a({P} \u00d7 {R})', function (a) { return Math.sqrt(a.P * a.R); }], ['I', '\u221a(P \u00f7 R)', '\u221a({P} \u00f7 {R})', function (a) { return Math.sqrt(a.P / a.R); }]]
  };
  // Two decimals, half up; under 0.1 three figures that count, so that a small answer is not lost.
  function show(v) {
    var n = 2;
    if (v < 0.1) n = 2 - Math.floor(Math.log(v) / Math.LN10 + 1e-9);
    return Number(Math.round(Number((v * Math.pow(10, n)).toPrecision(14))) + 'e-' + n).toFixed(n).replace(/\.?0+$/, '');
  }
  function plain(v) { return Number(v.toPrecision(12)).toFixed(9).replace(/\.?0+$/, ''); }
  // sums: end
  var d = document, form = d.getElementById('ol-form'), box = d.getElementById('ol-result'), msg = d.getElementById('ol-msg');
  if (!form || !box) return;
  var f = form.elements, shown = false, UNIT = { V: 'V', I: 'A', R: '\u03a9', P: 'W' };
  var NAME = { V: 'voltage', I: 'current', R: 'resistance', P: 'power' }, BIG = { V: 'Voltage', I: 'Current', R: 'Resistance', P: 'Power' };

  // A typed value; null when the box is empty; throws what to say when it is not a usable number.
  function num(el, name) {
    var t = el.value.replace(/\s/g, ''), v;
    function no(text) { throw { el: el, text: text }; }
    if (!t) return null;
    if (/^[1-9]\d{0,2},\d{3}$/.test(t)) no('Is that ' + t.replace(',', '') + ' or ' + t.replace(',', '.') + '? Please type it without the comma.');
    if (/^[-\u2212]/.test(t)) no('The ' + name + ' has to be more than 0. Please check the number.');
    t = t.replace(',', '.');
    if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) no('Please type the ' + name + ' as a plain number, for example 13.5.');
    v = Number(t);
    if (!(v > 0)) no('The ' + name + ' has to be more than 0. Please check the number.');
    if (v > 1e6 || v < 1e-6) no('The ' + name + ' looks like a slip. Check the decimal point and the unit.');
    return v;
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
    var a = {}, typed = [], kw = f.unit.value === 'kW', ol, out;
    ['V', 'I', 'R', 'P'].forEach(function (k) {
      var v = num(f[k], NAME[k]);
      if (v !== null) { a[k] = v; typed.push(k); }
    });
    if (typed.length < 2) throw { el: f[typed[0] === 'V' ? 'I' : 'V'], text: 'Please fill in two boxes. The other two are worked out for you.' };
    if (typed.length > 2) throw { el: f[typed[2]], text: 'Please fill in only two boxes and leave the other two empty.' };
    if (kw && a.P) a.P = Number((a.P * 1000).toPrecision(12));
    out = SUMS[typed.join('')].map(function (s) { return [s[0], s[1], s[2].replace(/\{(\w)\}/g, function (m, k) { return plain(a[k]); }), s[3](a)]; });
    out.forEach(function (o) {
      if (o[3] > 1e7 || o[3] < 1e-6) throw { el: f[typed[0]], text: 'These two numbers give an answer that cannot be right for a real circuit. Please check the decimal points and the units.' };
    });

    box.textContent = '';
    add(box, 'h3', out.map(function (o, i) { return i ? NAME[o[0]] : BIG[o[0]]; }).join(' and '), 'ok').tabIndex = -1;
    out.forEach(function (o) {
      var p = add(box, 'p', '', 'calc-big');
      add(p, 'strong', show(o[3]) + '\u00a0' + UNIT[o[0]]);
      p.append(' ' + NAME[o[0]]);
    });
    ol = add(box, 'ol', '');
    function step(title, sum) { add(ol, 'li', '').append(rich(d.createElement('b'), title), rich(d.createElement('span'), sum)); }
    if (kw && a.P) step('Kilowatts to watts', plain(a.P / 1000) + ' \u00d7 1000 = ' + plain(a.P) + '\u00a0W');
    out.forEach(function (o) { step(BIG[o[0]], o[0] + ' = ' + o[1] + ' = ' + o[2] + ' = ' + show(o[3]) + '\u00a0' + UNIT[o[0]]); });
    if (a.V && a.P) add(box, 'p', 'On a circuit this current is the design current, I_b = P \u00f7 V.');
    add(box, 'p', 'For DC, and for AC loads that only heat, such as a kettle, a shower or an immersion heater.');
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
  form.addEventListener('reset', function () { clear(); box.hidden = true; f.V.focus(); });
  d.getElementById('ol-off').hidden = true;
  form.hidden = box.nextElementSibling.hidden = false;
})();

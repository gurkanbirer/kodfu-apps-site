/* Calculation practice, /18th-edition-calculations/ only (28/12/2026). Copied by tools/build.py to assets/calc-practice.js.
   A fresh question each time, with made-up numbers in whole steps, so that nothing is lost in binary. Maximum Zs is rounded as the app rounds it
   (max_zs.dart). The mV/A/m figures are drawn at random and are no table values. The score lives in this page only. The page works without this
   script (seven worked examples). It sends nothing and stores nothing; script_guard() in tools/build.py checks that.
   After any change to the questions: python3 tools/calculators.py practice */
(function () {
  // sums: start (tools/calculators.py runs this part by itself)
  function int(a, b) { return a + Math.floor(Math.random() * (b - a + 1)); }
  function pick(list) { return list[int(0, list.length - 1)]; }
  function dec(n, places) { return (n / Math.pow(10, places)).toFixed(places); } // whole steps to text: dec(76, 1) is "7.6"
  function trim(t) { return t.indexOf('.') < 0 ? t : t.replace(/\.?0+$/, ''); }
  function two(v) { return (Math.round(v * 100 * (1 + 1e-12)) / 100).toFixed(2); } // half up
  // The end of a line of working: the exact answer when it is short, else four decimals and then the rounded one.
  function end(v, unit) {
    var s = two(v), long = (Math.round(v * 1e4 * (1 + 1e-12)) / 1e4).toFixed(4);
    if (unit === 'W') s = trim(s);
    return Number(long) === Number(s) ? s + '\u00a0' + unit : trim(long) + ', so ' + s + '\u00a0' + unit;
  }
  // q: the question; unit; v: the exact answer; steps: [title, sum]; slips: [value, what went wrong]
  var MAKE = {
    ohm: function () {
      var i, r, w, v;
      switch (int(1, 6)) {
        case 1:
          r = int(18, 110); v = 230 / r;
          return { q: 'A heating element has a resistance of ' + r + ' \u03a9 and is connected to 230 V. What current does it take?', unit: 'A', v: v,
            steps: [['Ohm\u2019s law, for current', 'I = V \u00f7 R = 230 \u00f7 ' + r + ' = ' + end(v, 'A')]], slips: [[r / 230, 'You divided the wrong way round: it is V \u00f7 R.']] };
        case 2:
          i = int(10, 130); v = 230 * i / 10;
          return { q: 'A heater takes ' + dec(i, 1) + ' A at 230 V. What is its power, in watts?', unit: 'W', v: v,
            steps: [['Power', 'P = V \u00d7 I = 230 \u00d7 ' + dec(i, 1) + ' = ' + end(v, 'W')]], slips: [[v / 1000, 'That is in kilowatts. The question asks for watts.']] };
        case 3:
          i = int(20, 130); v = 2300 / i;
          return { q: 'A heating element takes ' + dec(i, 1) + ' A at 230 V. What is its resistance?', unit: '\u03a9', v: v,
            steps: [['Ohm\u2019s law, for resistance', 'R = V \u00f7 I = 230 \u00f7 ' + dec(i, 1) + ' = ' + end(v, '\u03a9')]], slips: [[i / 2300, 'You divided the wrong way round: it is V \u00f7 I.']] };
        case 4:
          w = int(10, 60) * 50; v = 52900 / w;
          return { q: 'A heating element is rated ' + w + ' W at 230 V. What is its resistance?', unit: '\u03a9', v: v,
            steps: [['Resistance from power', 'R = V\u00b2 \u00f7 P = 230\u00b2 \u00f7 ' + w + ' = 52900 \u00f7 ' + w + ' = ' + end(v, '\u03a9')]],
            slips: [[230 / w, 'Square the voltage first: 230 \u00d7 230 = 52900.'], [w / 230, 'That is the current. Now divide 230 by it.']] };
        case 5:
          i = int(5, 32); r = int(5, 35); v = i * r / 100;
          return { q: 'The two live conductors of a cable have a total resistance of ' + dec(r, 2) + ' \u03a9 and carry ' + i + ' A. How many volts are lost along them?', unit: 'V', v: v,
            steps: [['Ohm\u2019s law, for voltage', 'V = I \u00d7 R = ' + i + ' \u00d7 ' + dec(r, 2) + ' = ' + end(v, 'V')]], slips: [[i * i * r / 100, 'That is the power lost as heat, I\u00b2 \u00d7 R. The question asks for volts.']] };
        default:
          i = int(5, 32); r = int(5, 35); v = i * i * r / 100;
          return { q: 'The two live conductors of a cable have a total resistance of ' + dec(r, 2) + ' \u03a9 and carry ' + i + ' A. How many watts are lost as heat?', unit: 'W', v: v,
            steps: [['Power lost', 'P = I\u00b2 \u00d7 R = ' + i + '\u00b2 \u00d7 ' + dec(r, 2) + ' = ' + i * i + ' \u00d7 ' + dec(r, 2) + ' = ' + end(v, 'W')]],
            slips: [[i * r / 100, 'That is the voltage lost, I \u00d7 R. For power, square the current.']] };
      }
    },
    ib1: function () {
      var load = pick([['A kettle', 22, 30], ['An electric shower', 75, 105], ['An immersion heater', 27, 30], ['A single oven', 20, 36], ['A convector heater', 10, 30], ['An electric hob', 57, 74]]);
      var kw = int(load[1], load[2]), v = kw * 100 / 230;
      return { q: load[0] + ' is rated ' + dec(kw, 1) + ' kW at 230 V. What is the design current I_b?', unit: 'A', v: v,
        steps: [['Kilowatts to watts', dec(kw, 1) + ' \u00d7 1000 = ' + kw * 100 + '\u00a0W'], ['Design current', 'I_b = P \u00f7 V = ' + kw * 100 + ' \u00f7 230 = ' + end(v, 'A')]],
        slips: [[kw * 100 / 240, 'You divided by 240. The question gives 230 V.'], [kw / 2300, 'Turn kilowatts into watts first: \u00d7 1000.']] };
    },
    ib3: function () {
      var motor = int(0, 1), kw = 5 * int(10, 60), pf = motor ? int(80, 95) : 100, v = kw * 100 / (Math.sqrt(3) * 400 * pf / 100), p = dec(pf, 2);
      return { q: 'A balanced three-phase load takes ' + dec(kw, 1) + ' kW at 400 V, power factor ' + (motor ? p : '1') + '. What is the design current I_b in each line?', unit: 'A', v: v,
        steps: [['Kilowatts to watts', dec(kw, 1) + ' \u00d7 1000 = ' + kw * 100 + '\u00a0W'],
          ['Design current', 'I_b = P \u00f7 (\u221a3 \u00d7 V' + (motor ? ' \u00d7 pf' : '') + ') = ' + kw * 100 + ' \u00f7 (\u221a3 \u00d7 400' + (motor ? ' \u00d7 ' + p : '') + ') = ' + end(v, 'A')]],
        slips: [[kw * 100 / 400 / (pf / 100), 'The \u221a3 (1.732) is missing under the line.'], [kw * 100 / 230 / (pf / 100), 'That puts the whole load on one phase. Use \u221a3 \u00d7 400.']].concat(motor ? [[kw * 100 / (Math.sqrt(3) * 400), 'The power factor is missing under the line.']] : []) };
    },
    vd: function () {
      // [what, lowest and highest Ib, mV/A/m in tenths, length, volts of the supply, limit in %]
      var c = pick([['A lighting circuit', 2, 8, 250, 450, 8, 35, 230, 3], ['A radial circuit for heating', 10, 20, 100, 190, 10, 35, 230, 5], ['A shower circuit', 30, 45, 30, 79, 6, 30, 230, 5], ['A three-phase circuit for a machine', 20, 60, 10, 60, 20, 80, 400, 5]]);
      var ib, mv, len, most = c[7] * c[8] * 120; // at most a fifth over the limit, in tenths of a millivolt
      do { ib = int(c[1], c[2]); mv = int(c[3], c[4]); len = int(c[5], c[6]); } while (mv * ib * len > most);
      var v = mv * ib * len / 1e4, limit = c[7] * c[8] / 100, over = mv * ib * len > c[7] * c[8] * 100;
      return { q: c[0] + ' is ' + len + ' m long and its design current is ' + ib + ' A. Take ' + dec(mv, 1) + ' mV/A/m' + (c[7] === 400 ? ' (three-phase)' : '') + ' for the cable, a made-up figure. What is the voltage drop?', unit: 'V', v: v,
        steps: [['Volts dropped', 'mV/A/m \u00d7 I_b \u00d7 L \u00f7 1000 = ' + dec(mv, 1) + ' \u00d7 ' + ib + ' \u00d7 ' + len + ' \u00f7 1000 = ' + end(v, 'V')],
          ['Against the usual limit', c[8] + '% of ' + c[7] + '\u00a0V is ' + trim(dec(limit * 10, 1)) + '\u00a0V, so this is ' + (over ? 'over it.' : 'within it.')]],
        slips: [[v * 1000, 'That is in millivolts. Divide by 1000 for volts.'], [v * 2, 'You doubled the length. mV/A/m already covers the way there and back.']] };
    },
    zs: function () {
      var s = pick([['TN-C-S', 10, 35], ['TN-S', 30, 80]]), ze = int(s[1], s[2]), r = int(10, 90), v = (ze + r) / 100;
      return { q: 'On a ' + s[0] + ' supply Z_e is ' + dec(ze, 2) + ' \u03a9. The circuit has an R_1+R_2 of ' + dec(r, 2) + ' \u03a9. What is Z_s?', unit: '\u03a9', v: v,
        steps: [['Add the two parts of the loop', 'Z_s = Z_e + (R_1+R_2) = ' + dec(ze, 2) + ' + ' + dec(r, 2) + ' = ' + end(v, '\u03a9')]], slips: [[Math.abs(r - ze) / 100, 'You took one from the other. The two parts are in series, so add them.']] };
    },
    max: function () {
      var t = pick([['B', 5], ['C', 10], ['D', 20]]), n = pick([6, 10, 16, 20, 25, 32, 40, 50, 63]), ia = t[1] * n, h = Math.floor((2 * 230 * 95 + ia) / (2 * ia)), v = 218.5 / ia;
      return { q: 'A circuit has a ' + n + ' A Type ' + t[0] + ' circuit-breaker and has to disconnect within 0.4 s. U_0 is 230 V and C_min is 0.95. What is the maximum Z_s?', unit: '\u03a9', v: v,
        steps: [['Current that trips it at once', 'Type ' + t[0] + ': I_a = ' + t[1] + ' \u00d7 I_n = ' + t[1] + ' \u00d7 ' + n + ' = ' + ia + '\u00a0A'],
          ['Maximum Z_s', 'U_0 \u00d7 C_min \u00f7 I_a = 230 \u00d7 0.95 \u00f7 ' + ia + ' = ' + end(v, '\u03a9')]],
        slips: [[230 / ia, 'C_min is missing: multiply 230 by 0.95 first.'], [218.5 / n, 'You divided by the rating. Divide by I_a, which is ' + t[1] + ' \u00d7 the rating for a Type ' + t[0] + '.'],
          [0.8 * h / 100, 'That is the 80% figure for a cold reading. The question asks for the maximum.']] };
    },
    ring: function () {
      var a = int(20, 90), same = int(0, 3) === 0, b = same ? a : Math.floor((a * 167 + 50) / 100), v = (a + b) / 400;
      return { q: 'A ring final circuit has end-to-end readings of r_1 = ' + dec(a, 2) + ' \u03a9 and r_2 = ' + dec(b, 2) + ' \u03a9. With line and cpc cross-connected, about what R_1+R_2 do you expect at the sockets?', unit: '\u03a9', v: v,
        steps: [['A quarter of the two together', '(r_1 + r_2) \u00f7 4 = (' + dec(a, 2) + ' + ' + dec(b, 2) + ') \u00f7 4 = ' + dec(a + b, 2) + ' \u00f7 4 = ' + end(v, '\u03a9')]],
        slips: [[v * 2, 'You divided by 2. Cross-connecting puts the two halves in parallel, so divide by 4.'], [v * 4, 'That is the sum. Now divide it by 4.']] };
    }
  };
  // Right: less than 0.01 from the exact answer (rounded up or down to two decimals), or within 0.5% of it.
  function near(a, v) { var gap = Math.abs(a - v); return gap < 0.01 - 1e-9 || gap <= v * 0.005 + 1e-9; }
  // sums: end
  var d = document, form = d.getElementById('cp-form'), box = d.getElementById('cp-result'), msg = d.getElementById('cp-msg'), text = d.getElementById('cp-q');
  if (!form || !box) return;
  var f = form.elements, tally = d.getElementById('cp-score'), kinds = Object.keys(MAKE), score = {}, now, kind, last;

  // A typed answer; throws what to say when it is not a usable number. The unit may stand behind it.
  function num(el) {
    var t = el.value.replace(/\s/g, ''), v;
    function no(what) { throw { el: el, text: what }; }
    if (!t) no('Please type your answer first, or press "Show the working".');
    t = t.replace(/(ohms?|amps?|volts?|watts?|[avw\u03a9\u2126])$/i, '');
    if (/^[1-9]\d{0,2},\d{3}$/.test(t)) no('Is that ' + t.replace(',', '') + ' or ' + t.replace(',', '.') + '? Please type it without the comma.');
    if (/^[-\u2212]/.test(t)) no('The answer is more than 0. Please check the number.');
    t = t.replace(',', '.');
    if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) no('Please type a plain number in ' + now.unit + ', for example 12.34.');
    v = Number(t);
    if (!(v > 0)) no('The answer is more than 0. Please check the number.');
    return v;
  }

  // "Z_s" is written with a real subscript.
  function rich(el, t) {
    t.split(/_(\w+)/).forEach(function (x, i) {
      var s = i % 2 ? d.createElement('sub') : d.createTextNode(x);
      if (i % 2) s.textContent = x;
      el.append(s);
    });
    return el;
  }
  function add(up, tag, t, cls) {
    var el = rich(d.createElement(tag), t);
    if (cls) el.className = cls;
    up.append(el);
    return el;
  }
  function name(k) { return f.kind.querySelector('[value=' + k + ']').textContent; }
  function clear() {
    msg.hidden = true;
    f.answer.removeAttribute('aria-invalid');
  }

  function ask(focus) {
    var q;
    do {
      kind = f.kind.value === 'all' ? pick(kinds.filter(function (k) { return k !== kind; })) : f.kind.value;
      q = MAKE[kind]();
    } while (q.q === last);
    now = q;
    last = q.q;
    text.textContent = '';
    rich(text, q.q);
    d.getElementById('cp-unit').textContent = q.unit;
    f.answer.value = '';
    f.answer.disabled = false;
    d.getElementById('cp-do').hidden = false;
    box.hidden = true;
    clear();
    if (!focus) return;
    text.focus({ preventScroll: true });
    form.scrollIntoView({ block: 'nearest' });
  }

  function reveal(a) { // a: the typed number, or null when somebody only wants to see the working
    var right = a !== null && near(a, now.v), slip, p, ol, link, b;
    if (a !== null) {
      score[kind] = score[kind] || [0, 0];
      score[kind][1]++;
      if (right) score[kind][0]++; else slip = now.slips.filter(function (s) { return near(a, s[0]); })[0];
    }
    box.textContent = '';
    add(box, 'h3', a === null ? 'The working' : right ? 'Right' : 'Not this time', a === null ? '' : right ? 'ok' : 'no').tabIndex = -1;
    p = add(box, 'p', '', 'calc-big');
    add(p, 'strong', (now.unit === 'W' ? trim(two(now.v)) : two(now.v)) + '\u00a0' + now.unit);
    if (a !== null && !right) p.append(' you typed ' + f.answer.value.trim());
    if (slip) add(box, 'p', slip[1]);
    ol = add(box, 'ol', '');
    now.steps.forEach(function (s) { add(ol, 'li', '').append(rich(d.createElement('b'), s[0]), rich(d.createElement('span'), s[1])); });
    link = d.querySelector('[data-kind=' + kind + '] a'); // the same link as in the table of worked examples
    if (link) { p = add(box, 'p', 'More on this sum: '); p.append(link.cloneNode(true)); }
    b = add(box, 'button', 'Next question', 'btn');
    b.type = 'button';
    b.addEventListener('click', function () { ask(true); });
    f.answer.disabled = true;
    d.getElementById('cp-do').hidden = true;
    box.hidden = false;
    count();
    box.firstElementChild.focus({ preventScroll: true });
    box.scrollIntoView({ block: innerWidth < 760 ? 'start' : 'nearest' });
  }

  function count() {
    var done = kinds.filter(function (k) { return score[k]; }), sum = [0, 0];
    if (!done.length) return;
    done.forEach(function (k) { sum[0] += score[k][0]; sum[1] += score[k][1]; });
    tally.textContent = '';
    add(tally, 'strong', 'Your score this visit: ' + sum[0] + ' of ' + sum[1]);
    var ul = add(tally, 'ul', '');
    done.forEach(function (k) { add(ul, 'li', name(k) + ': ' + score[k][0] + ' of ' + score[k][1]); });
    tally.hidden = false;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (f.answer.disabled) return;
    clear();
    var a;
    try { a = num(f.answer); } catch (err) {
      if (!err.el) throw err;
      msg.textContent = err.text;
      msg.hidden = false;
      f.answer.setAttribute('aria-invalid', 'true');
      f.answer.focus();
      return;
    }
    reveal(a);
  });
  f.answer.addEventListener('input', clear);
  f.kind.addEventListener('change', function () { ask(false); });
  d.getElementById('cp-show').addEventListener('click', function () { clear(); reveal(null); });
  d.getElementById('cp-off').hidden = true;
  form.hidden = d.getElementById('cp-note').hidden = false;
  ask(false);
})();

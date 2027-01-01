// Acceptance figures for the wallet strategies, from direct calls to the frozen engine. The expected numbers are fixtures only.
//     node app/tests/wallet-figures.cjs
'use strict';
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const root = path.resolve(__dirname, '..', '..');
const engine = require(path.join(root, 'simulator/model.js'));
const M = require(path.join(root, 'app/src/wallet/core.js'))(engine);
const { sim, START, CENT } = engine;
let count = 0, failed = 0;
const ok = (name, good, note = '') => { count++; if (!good) failed++; console.log(`  ${good ? 'pass' : 'FAIL'}  ${name}${note ? `  [${note}]` : ''}`); };

console.log('Engine identity');
const listed = Object.fromEntries(fs.readFileSync(path.join(root, 'simulator/test-results/SHA256.txt'), 'utf8').trim().split('\n').map(l => l.split(/\s+/).map(x => x.replace(/^\.\//, ''))).map(([h, n]) => [n, h]));
const sha = t => crypto.createHash('sha256').update(t).digest('hex');
for (const [id, name] of [['model', 'model.js'], ['state', 'state.js'], ['checks-code', 'checks.js']]) {
  const bytes = fs.readFileSync(path.join(root, 'simulator', name));
  const copies = [bytes, fs.readFileSync(path.join(root, 'baseline/v3.2.5', name))];
  for (const page of ['index.html', 'original/index.html', 'app/index.html'])
    copies.push(Buffer.from(fs.readFileSync(path.join(root, page), 'utf8').split(`<script id="${id}">\n`)[1].split('</script>')[0]));
  ok(`${name}: simulator, baseline and all three built pages match SHA256.txt`, copies.every(c => sha(c) === listed[name]), listed[name].slice(0, 12));
}

console.log('December 2030 at reset: old, migrated bare, k1 path, slow, impaired, fast');
const F = r => [r.legB, r.bareB, r.pathB, r.slowB, r.stuckB, r.slowB + r.stuckB];
const direct = (option, extra, T = 48, k = 1) => sim({ ...START, ...extra }, option, T, undefined, k)[T];
const WANT = {
  A: [1794869, 2840864, 4635732, 920851, 1665987, 2586838], B: [1794869, 1574320, 3369188, 669262, 1564492, 2233754],
  C: [1794869, 2371986, 4166855, 827712, 1628413, 2456125], 'B+1': [1938565, 1568701, 3507266, 696690, 1679194, 2375884],
  'B+2': [2093766, 1561818, 3655585, 726152, 1803014, 2529166], 'B+3': [2261393, 1553564, 3814957, 757810, 1936681, 2694492]
};
const CALL = { A: ['H', { xH: 0, defStart: 0 }], B: ['HX', { xH: 0, defStart: 0 }], C: ['HX', { xH: 0, defStart: 12 }], 'B+1': ['HX', { xH: 1 }], 'B+2': ['HX', { xH: 2 }], 'B+3': ['HX', { xH: 3 }] };
for (const [name, want] of Object.entries(WANT)) {
  const got = F(direct(...CALL[name])), page = F(M.run({ ...M.DEFAULTS, extra: name.includes('+') ? +name.at(-1) : 0 })[name[0]]);
  ok(`${name}: engine and page code give ${want.join(' / ')}`, got.every((v, i) => Math.round(v) === want[i]) && page.every((v, i) => v === got[i]), got.map(Math.round).join(' / '));
}

console.log('Cross-checks');
const D = M.DEFAULTS, fast = r => r.slowB + r.stuckB, run = (x = {}, k = 1) => M.run({ ...D, ...x }, k);
const same = (a, b) => F(a).every((v, i) => Math.abs(v - F(b)[i]) < CENT);
{ const r = run({ extra: 3 }), d = [r.B.pathB - r.A.pathB, r.B.slowB - r.A.slowB, fast(r.B) - fast(r.A), r.B.stuckB - r.A.stuckB];
  ok('B 3 months late against A: path −821k, public −163k, fast +108k, impaired +271k', JSON.stringify(d.map(x => Math.round(x / 1000))) === '[-821,-163,108,271]', d.map(Math.round).join(', ')); }
for (const k of [1, 16]) {
  const r = run({ extra: 2 }, k), a = fast(r.A) - fast(r.B), c = fast(r.B) - fast(r.C);
  ok(`B 2 months late, ${k} step(s): B ahead of A outside the tie band, B above C`, a > M.TIE && c > M.TIE, `A−B ${Math.round(a)}, B−C ${Math.round(c)}`);
  if (k === 1) ok('…about 57,672 and 73,041 BTC', Math.abs(a - 57672) <= 1 && Math.abs(c - 73041) <= 1);
}
{ const d = fast(run({ cover: 40 }).B) - fast(run({ cover: 65 }).B); ok('40% to 65% coverage lowers B fast exposure by about 135,802', Math.abs(d - 135802) <= 1, String(Math.round(d))); }
ok('Reset coverage is 65% and equals an explicit 65% for both groups', engine.coverage(M.settings(D, 'B')) === 0.65);
for (const x of [{ cover: 0 }, { accept: 0 }]) for (const delay of [0, 12]) {
  const all = M.STRATEGIES.map(s => M.series({ ...D, ...x, delay }, s.id));
  ok(`${Object.keys(x)[0]} 0, C delay ${delay}: A, B and C equal in every month`, all[0].every((r, t) => same(r, all[1][t]) && same(r, all[2][t])));
}
for (const x of [{}, { bare: 70, hold: 60, later: 0 }, { block: 3 }]) {
  const b = M.series({ ...D, ...x, delay: 0 }, 'B'), c = M.series({ ...D, ...x, delay: 0 }, 'C');
  ok(`Both delays zero: B equals C in every month ${JSON.stringify(x)}`, b.every((r, t) => same(r, c[t])));
}
const unchanged = (k, ids) => ids.every(id => { const a = M.series(D, id), b = M.series({ ...D, [k]: 7 }, id); return a.every((r, t) => same(r, b[t])); });
ok('Changing only B’s delay leaves A and C unchanged', unchanged('extra', ['A', 'C']) && !unchanged('extra', ['B']));
ok('Changing only C’s delay leaves A and B unchanged', unchanged('delay', ['A', 'B']) && !unchanged('delay', ['C']));
ok('The two timing controls map to xH and defStart separately', JSON.stringify(['A', 'B', 'C'].map(id => { const s = M.settings({ ...D, extra: 4, delay: 9 }, id); return [s.xH, s.defStart]; })) === '[[0,0],[4,0],[0,9]]' && START.xH === 0 && START.defStart === 0);

console.log('Common readiness and dates');
for (const ready of [0, 6, 30]) {
  const w = { ...D, ready }, t = ['A', 'B', 'C'].map(id => M.timing(w, id)), first = t[0].wallets, def = t[2].defaults;
  ok(`Ready ${ready}: all strategies share activation and wallet months; C's default 12 months later`, t.every(x => x.activation === D.act && x.wallets === D.act + ready) && def === first + 12);
  const all = Object.fromEntries(M.STRATEGIES.map(s => [s.id, M.series(w, s.id)]));
  ok(`Ready ${ready}: nothing moves through the wallet month, then it does`, ['A', 'B', 'C'].every(id => all[id].slice(0, first + 1).every(r => r.movB === 0) && all[id][first + 1].movB > 0));
  ok(`Ready ${ready}: C equals A through its default month and differs after; B differs from A after launch`, all.C.slice(0, def + 1).every((r, i) => same(r, all.A[i])) && !same(all.C[def + 1], all.A[def + 1]) && !same(all.B[first + 1], all.A[first + 1]));
}

console.log('Accounting before rounding');
const CASES = [{}, { block: 2 }, { block: 3, extra: 3 }, { backup: 0 }, { backup: 100 }, { T: 1 }, { T: 120 }, { bare: 0 }, { bare: 100, hold: 100, later: 0 }, { half: 1, act: 3, ready: 0 }, { half: 36, act: 48, ready: 30, delay: 24, extra: 24 }, { bareX: 3 }, { bareX: 0 }];
let worst = 0, finite = true;
for (const x of CASES) for (const s of M.STRATEGIES) for (const r of M.series({ ...D, ...x }, s.id)) {
  worst = Math.max(worst, Math.abs(r.legB + r.bareB + r.strongB - r.allB), Math.abs(r.pathB - r.legB - r.bareB), Math.abs(r.movB - r.bareB - r.strongB));
  finite &&= Object.values(M.METRICS).every(m => Number.isFinite(m.value(r)) && m.value(r) >= -CENT);
}
ok(`old + bare + strong = all, path = old + bare, moved = bare + strong in ${CASES.length} cases, all months`, worst < CENT && finite, `largest residual ${worst.toExponential(1)} BTC`);
ok('Full fallback cover leaves the k1-only path intact and lowers impairment', ['A', 'B', 'C'].every(id => Math.abs(run({ backup: 100 })[id].pathB - run({ backup: 0 })[id].pathB) < CENT && run({ backup: 100 })[id].stuckB < run({ backup: 0 })[id].stuckB));
ok('Excluded never-move BTC is outside every balance', Math.abs(run().A.allB / 1e6 - engine.pool(START).V / 1e6) < 1e-6 && START.dorm === 2.02);
ok('With the 2.02M added: about 6.66M, 5.39M, 6.19M', ['A', 'B', 'C'].map(id => ((run()[id].pathB + START.dorm * 1e6) / 1e6).toFixed(2)).join() === '6.66,5.39,6.19');
ok('People preferring stronger keys at reset: 80%', Math.abs(1 - engine.people(M.settings(D, 'A')).pref / engine.pool(M.settings(D, 'A')).V - 0.8) < 1e-9);

console.log('Tie band and finer steps');
ok('Tie band is inclusive; equality is separate', M.classify(0) === 'equal' && M.classify(50000) === 'tie-more' && M.classify(-50000) === 'tie-less' && M.classify(50000.01) === 'more' && M.classify(-1) === 'tie-less');
let flagged = null;
for (let hold = 0; hold <= 100 && !flagged; hold++) for (let block = 2; block <= 30 && !flagged; block += 2) { const z = M.stepCheck({ ...D, hold, block, extra: 2 }); if (z.length) flagged = { hold, block, z }; }
const warnings = [['reset', D], ['extra 2', { ...D, extra: 2 }], ['extra 3', { ...D, extra: 3 }]].map(([n, w]) => `${n}: ${M.stepCheck(w).length}`);
ok('Every warning compares monthly with 16 steps for the three real strategies', !flagged || flagged.z.every(z => { const w = { ...D, hold: flagged.hold, block: flagged.block, extra: 2 }, a = M.run(w), b = M.run(w, 16), v = M.METRICS[z.metric].value;
  return z.monthly.difference === v(a[z.compare]) - v(a[z.against]) && z.steps_16.difference === v(b[z.compare]) - v(b[z.against]) && z.monthly.class !== z.steps_16.class; }), `${warnings.join('; ')}; example found: ${flagged ? `resistance ${flagged.hold}, block ${flagged.block}` : 'none'}`);

console.log('Links');
const w = { ...D, T: 60, cover: 40, extra: 3, delay: 0, bareX: 1.5, hold: 14.01 };
ok('A link restores every setting exactly', JSON.stringify(M.unpack('#' + M.pack(w)).state) === JSON.stringify(M.clean(w)), M.pack(w));
ok('Reset is #wallet-v1 with 65% coverage', M.pack(D) === 'wallet-v1' && M.unpack('#wallet-v1').state.cover === 65);
ok('Bad values and unknown names are reported, not used', (u => u.rejected.length === 3 && u.state.T === 48 && u.state.half === 9 && u.state.cover === 40)(M.unpack('#wallet-v1-T-500-half-x-nope-1-cover-40')));
ok('A later format is named, and old links are not ours', M.unpack('#wallet-v2-T-3').version === '2' && M.unpack('#s323-T-24') === null);


console.log('One coverage setting against the previous mapping: six presets, three strategies, 121 months, 1 and 16 steps');
{
  // The mapping before this change: unless a preset set coverage, the engine's own 80% and 50% groups were left in place.
  const prior = (p, id) => ({ ...START, ...(p.cover === undefined ? {} : { covS: p.cover, covO: p.cover }),
    ...(p.half ? { half: p.half } : {}), ...(p.backup ? { backup: p.backup, backupPub: p.backup, backupPerm: p.backup } : {}),
    ...(p.bare === undefined ? {} : { bL: p.bare, bM: p.bare, bS: p.bare }), ...(p.barePct === undefined ? {} : { bareX: p.barePct / 100 / engine.pool(START).rate }),
    xH: id === 'B' ? p.extra ?? 0 : 0, defStart: id === 'C' ? 12 : 0 });
  for (const [preset, , , p] of M.PRESETS) for (const k of [1, 16]) {
    let largest = 0, months = 0;
    for (const s of M.STRATEGIES) {
      const now = M.series({ ...D, ...p }, s.id, k), old = sim(prior(p, s.id), s.option, 120, undefined, k);
      now.forEach((r, t) => { months++; for (const [key, v] of Object.entries(r)) largest = Math.max(largest, Math.abs(v - old[t][key])); });
    }
    ok(`${preset}, ${k} step(s): every balance matches in ${months} strategy-months`, months === 363 && largest < CENT, `largest difference ${largest.toExponential(1)}`);
  }
}

console.log('Coverage, precision and the two boundary examples');
ok('Omitted and explicit 65 restore the same setting; zero is kept', M.pack(M.unpack('#wallet-v1-cover-65').state) === 'wallet-v1' && M.unpack('#wallet-v1').state.cover === 65 && M.unpack('#wallet-v1-cover-0').state.cover === 0 && M.pack({ ...D, cover: 0 }) === 'wallet-v1-cover-0');
ok('65 to 40 and back packs to the starting link', M.pack(M.clean({ ...D, cover: 40 })) === 'wallet-v1-cover-40' && M.pack(M.clean({ ...M.clean({ ...D, cover: 40 }), cover: 65 })) === 'wallet-v1');
ok('Typed precision', ['0', '0.01', '65.25', '65.250', '100'].every(M.typedPlaces) && ['0.0000001', '1e-7', '0.001', '65.255'].every(v => !M.typedPlaces(v)));
for (const k of M.PLACES) {
  const v = k === 'block' ? 2.25 : 1.25, good = M.unpack(`#wallet-v1-${k}-${String(v).replace('.', 'p')}`), bad = M.unpack(`#wallet-v1-${k}-2p001`);
  ok(`${k}: two places open, three are refused with a message`, good.state[k] === v && !good.rejected.length && bad.state[k] === D[k] && /two decimal places/.test(bad.rejected[0] || ''));
}
ok('A fractional half-life still opens; month settings stay whole', M.unpack('#wallet-v1-half-9p5').state.half === 9.5 && M.unpack('#wallet-v1-delay-1p5').rejected.length === 1);
for (const [x, extra, monthly, finer] of [[{ accept: 49 }, 1, -50486, -49297], [{ bare: 26 }, 3, -7, 2833]]) {
  const w = { ...D, ...x }, one = M.sensitivity(w)[extra].vsA, fine = M.sensitivity(w, 16)[extra].vsA;
  ok(`${JSON.stringify(x)}, ${extra} month row against A: ${monthly} monthly, ${finer} finer, tie class changes`, Math.round(one) === monthly && Math.round(fine) === finer && M.classify(one) !== M.classify(fine), `${one.toFixed(2)}, ${fine.toFixed(2)}`);
}

console.log('Result comparison, pace and key-exposure acceptance figures (B minus A, fast break)');
{
  const rate = engine.pool(START).rate, gap = (x = {}, k = 1) => { const r = run(x, k); return fast(r.B) - fast(r.A); };
  const is = (name, got, want) => ok(`${name}: ${want.toLocaleString('en')}`, Math.abs(got - want) <= 1, String(Math.round(got)));
  is('Reset', gap(), -353084); is('B 3 months late', gap({ extra: 3 }), 107654); is('Initial preference 5%', gap({ bare: 5 }), -88271); is('Coverage 40%', gap({ cover: 40 }), -217283);
  for (const [half, want, cls] of [[9.8, 9792, 'tie-more'], [10, 101300, 'more']]) for (const k of [1, 16]) {
    const d = fast(run({ half }, k).B) - fast(run({}, k).A);
    ok(`A at 9 months, B at ${half}, ${k} step(s): ${cls}`, M.classify(d) === cls && (k > 1 || Math.abs(d - want) <= 1), String(Math.round(d)));
  }
  is('100% exposure', gap({ barePct: 100 }), -1266544); is('100% exposure, B late', gap({ barePct: 100, extra: 3 }), -820775); is('0% exposure', gap({ barePct: 0 }), -126654);
  [[24, 2547416], [36, 608659], [48, -125634]].forEach(([T, want]) => is(`40% exposure, B late, month ${T}`, gap({ barePct: 40, extra: 3, T }), want));
  const one = gap({ barePct: 25, extra: 3 }), many = gap({ barePct: 25, extra: 3 }, 16);
  ok('25% exposure, B late: a tie monthly, outside the band at 16 steps', Math.abs(one - 48152) <= 1 && Math.abs(many - 50699) <= 1 && M.classify(one) === 'tie-more' && M.classify(many) === 'more' && M.stepCheck({ ...D, barePct: 25, extra: 3 }).some(z => z.metric === 'fast'), `${Math.round(one)}, ${Math.round(many)}`);
  const full = run({ barePct: 100 }); is('100% exposure, A fast break', fast(full.A), 4635732); is('100% exposure, B fast break', fast(full.B), 3369188);
  const all = x => ['A', 'B', 'C'].flatMap(id => Object.values(M.METRICS).map(m => m.value(run(x)[id])));
  const agree = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < 1e-6);
  ok('At 100% the fallback setting changes no displayed measure; below it it does', agree(all({ barePct: 100, backup: 0 }), all({ barePct: 100, backup: 100 })) && !agree(all({ barePct: 99, backup: 0 }), all({ barePct: 99, backup: 100 })));
  ok('The starting exposure rate is about 19.86% and a reset uses a multiplier of exactly 1', Math.abs(100 * rate - 19.864190065757) < 1e-9 && M.settings(D, 'A').bareX === 1 && D.barePct === null);
  for (const v of [0, 0.01, 19.86, 40, 99.99, 100]) {
    const u = M.unpack(`#wallet-v1-barePct-${String(v).replace('.', 'p')}`), x = M.settings(u.state, 'B').bareX;
    ok(`Explicit ${v}%: kept, converted at full precision`, u.state.barePct === v && !u.rejected.length && x === v / 100 / rate && x !== 1, String(x));
  }
  const old = M.unpack('#wallet-v1-bareX-2').state;
  ok('A legacy multiplier keeps its exact value (about 39.73%)', old.bareX === 2 && old.barePct === null && M.settings(old, 'A').bareX === 2 && Math.abs(200 * rate - 39.72838) < 1e-4 && M.pack({ ...old, hold: 9 }).includes('bareX-2'));
  ok('Invalid or conflicting exposure values are rejected', ['barePct-101', 'barePct-1p005', 'barePct-x', 'bareX-3p01'].every(t => M.unpack(`#wallet-v1-${t}`).rejected.length === 1) && (u => u.rejected.length === 1 && u.state.bareX === 1 && u.state.barePct === null)(M.unpack('#wallet-v1-bareX-2-barePct-40')));
  ok('Six presets, each a single change from the start', M.PRESETS.length === 6 && M.PRESETS.every(p => Object.keys(p[3]).length === (p[0] === 'start' ? 0 : 1)), M.PRESETS.map(p => p[0]).join());
}

console.log('B migration-speed sensitivity (A held at the current settings; only B’s half-life changes)');
{
  const pace = (x = {}, times = 1, k = 1) => { const w = { ...D, ...x }, a = run(x, k).A, b = M.series({ ...w, half: w.half * times }, 'B', k)[w.T]; return { fast: fast(b) - fast(a), slow: b.slowB - a.slowB }; };
  const near = (got, want) => Math.abs(got - want) <= 1;
  for (const [times, f, s] of [[1, -353084, -251589], [1.05, -149753, -213984], [1.1, 55523, -176030], [1.2, 468026, -99789]]) {
    const r = pace({}, times); ok(`Reset, half-life × ${times}: fast ${f}, slow ${s}`, near(r.fast, f) && near(r.slow, s), `${Math.round(r.fast)}, ${Math.round(r.slow)}`);
  }
  ok('9.90 months at 16 steps: +57,692', near(pace({}, 1.1, 16).fast, 57692));
  ok('One month late at 9.45 months: +884, a tie; +3,060 at 16 steps', near(pace({ extra: 1 }, 1.05).fast, 884) && near(pace({ extra: 1 }, 1.05, 16).fast, 3060) && M.classify(pace({ extra: 1 }, 1.05).fast) === 'tie-more');
  ok('December 2033 at 9.90 months: −229,235', near(pace({ T: 84 }, 1.1).fast, -229235));
  ok('36-month base, +20% (43.2 months): +817,659', near(pace({ half: 36 }, 1.2).fast, 817659));
  ok('A 9.5-month base gives 9.975 months exactly', 9.5 * (100 + 5) / 100 === 9.975);
}

console.log(`\n${count - failed} of ${count} passed`);
process.exit(failed ? 1 : 0);

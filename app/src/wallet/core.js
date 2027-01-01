// Wallet-strategy comparison, simulator v5.0.0. No DOM here: the page and tests/wallet-figures.cjs both use this file.
// Every balance comes from sim() in the frozen v3.2.5 engine. H and HX are the engine's internal names; the page never shows them.
const WALLET = (engine => {
  'use strict';
  const { sim, START, pool, people, dates, coverage, CENT } = engine;
  const VERSION = '5.0.0', ENGINE = '3.2.5', CODE = 'wallet-v1', HORIZON = 120, TIE = 50000;
  // [smallest, largest, slider step, start, whole numbers only]
  const FIELDS = {
    T: [1, 120, 1, 48, true], half: [1, 36, .5, 9], bare: [0, 100, 1, 20], cover: [0, 100, 1, 65], accept: [0, 100, 1, 90], backup: [0, 100, 1, 90],
    extra: [0, 24, 1, 0, true], delay: [0, 24, 1, 12, true],
    act: [3, 48, 1, 12, true], ready: [0, 30, 1, 6, true], hold: [0, 100, 1, 25], later: [0, 50, 1, 10], bareX: [0, 3, .1, 1], barePct:[0,100,1,null], block: [2, 100, 1, 30]
  };
  const DEFAULTS = Object.fromEntries(Object.entries(FIELDS).map(([k, f]) => [k, f[3]]));
  // Percentages and the multiplier take at most two decimal places. Nothing is rounded: a value with more is refused.
  const PLACES = ['barePct','bare', 'cover', 'accept', 'backup', 'hold', 'later', 'bareX', 'block'];
  const twoPlaces = v => Number(v.toFixed(2)) === v;
  const allowed = (k, v) => { const [lo, hi, , , whole] = FIELDS[k]; return typeof v === 'number' && v >= lo && v <= hi && (!whole || Number.isInteger(v)) && (!PLACES.includes(k) || twoPlaces(v)); };
  // What was typed, as text: "65.250" is fine, "0.0000001" and "1e-7" are not
  const typedPlaces = text => twoPlaces(Number(text)) && !/\.\d\d\d*[1-9]/.test(text);
  const MAIN = ['ready', 'T', 'half', 'cover', 'backup'], TIMING = ['extra', 'delay'], MORE = ['bare', 'accept', 'act', 'hold', 'later', 'barePct', 'block'];
  const STRATEGIES = [
    { id: 'A', option: 'H', name: 'No strong defaults', short: 'No defaults' },
    { id: 'B', option: 'HX', name: 'Strong defaults from launch', short: 'From launch' },
    { id: 'C', option: 'HX', name: 'Strong defaults introduced later', short: 'Introduced later' }
  ];
  const METRICS = {
    path: { label: 'BTC still spendable with k1 alone', short: 'k1-only path', value: r => r.pathB },
    slow: { label: 'Slow break: public exposure', short: 'Slow break', value: r => r.slowB },
    fast: { label: 'Fast break: public exposure plus impaired spending', short: 'Fast break', value: r => r.slowB + r.stuckB }
  };
  const PRESETS = [
    ['start', 'Starting assumptions', 'Every setting at its starting value.', {}],
    ['few', 'Low bare-k1 preference (5%)', 'Owners of 5% of BTC initially prefer bare k1.', { bare: 5 }],
    ['known', 'All new bare-k1 keys exposed', 'Extreme case. Every moved coin retaining bare k1 has an exposed key.', {barePct:100}],
    ['slip3', 'B launches 3 months late', 'B’s whole release arrives 3 months late. A and C are unchanged.', { extra: 3 }],
    ['fallback60', '60% usable fallbacks', 'A usable fallback covers 60% of eligible bare-k1 BTC instead of 90%.', { backup: 60 }],
    ['slow18', 'Slower migration · 18 months', 'Half of the remaining willing BTC moves in 18 months instead of 9.', { half: 18 }]
  ];

  const clean = state => {
    const out = { ...DEFAULTS };
    for (const k of Object.keys(FIELDS)) if (allowed(k, state?.[k])) out[k] = state[k];
    return out;
  };

  // Assumptions shared by all three runs. Each call returns a new object, so no run can change another.
  const common = w => ({
    ...START, T: w.T, half: w.half, bL: w.bare, bM: w.bare, bS: w.bare,
    covS: w.cover, covO: w.cover,     // one coverage figure for both wallet groups
    accept: w.accept, backup: w.backup, backupPub: w.backup, backupPerm: w.backup,
    act: w.act, rK: w.ready, rP: w.ready, hold: w.hold, later: w.later, bareX: w.barePct==null?w.bareX:(w.barePct/100)/pool(START).rate, block: w.block
  });
  // The two timing controls are mapped separately: "extra" slips B's whole release, "delay" holds back only C's default.
  const settings = (w, id) => ({ ...common(w), ...(id === 'A' ? { xH: 0, defStart: 0 } : id === 'B' ? { xH: w.extra, defStart: 0 } : { xH: 0, defStart: w.delay }) });
  const series = (w, id, steps = 1) => sim(settings(w, id), STRATEGIES.find(s => s.id === id).option, HORIZON, undefined, steps);
  const atDate = (w, id, steps = 1) => sim(settings(w, id), STRATEGIES.find(s => s.id === id).option, w.T, undefined, steps)[w.T];
  const run = (w, steps = 1) => Object.fromEntries(STRATEGIES.map(s => [s.id, atDate(w, s.id, steps)]));
  const timing = (w, id) => {
    const d = dates(settings(w, id), STRATEGIES.find(s => s.id === id).option);
    return { activation: d.act, wallets: d.first, defaults: id === 'A' ? null : d.def };
  };

  // d is "value minus reference", on full-precision balances
  const classify = d => Math.abs(d) < CENT ? 'equal' : `${Math.abs(d) <= TIE ? 'tie-' : ''}${d > 0 ? 'more' : 'less'}`;
  const PAIRS = [['B', 'A'], ['C', 'A'], ['B', 'C']];
  // The same three strategy runs again at 16 steps a month. Lists every comparison whose direction or tie class changes.
  function stepCheck(w, monthly = run(w), fine = run(w, 16)) {
    const out = [];
    for (const [metric, m] of Object.entries(METRICS)) for (const [a, b] of PAIRS) {
      const one = m.value(monthly[a]) - m.value(monthly[b]), sixteen = m.value(fine[a]) - m.value(fine[b]);
      if (classify(one) !== classify(sixteen)) out.push({ metric, compare: a, against: b, monthly: { difference: one, class: classify(one) }, steps_16: { difference: sixteen, class: classify(sixteen) } });
    }
    return out;
  }
  // B's fast-break difference against A and C with its release 0 to 3 months late, on the current settings.
  // A and C don't depend on B's delay, so their runs (base) can be passed in and are used for every row.
  function sensitivity(w, steps = 1, base = { A: atDate(w, 'A', steps), C: atDate(w, 'C', steps) }) {
    const fast = METRICS.fast.value;
    return [0, 1, 2, 3].map(extra => { const b = fast(atDate({ ...w, extra }, 'B', steps)); return { extra, vsA: b - fast(base.A), vsC: b - fast(base.C) }; });
  }
  // Near the edge of the tie band, rounded figures would hide which side a difference is on
  const nearTie = d => Math.abs(Math.abs(d) - TIE) <= 5000;

  /* ---------- what the results say ---------- */
  const fastOf = METRICS.fast.value;
  const whole = x => Math.round(x).toLocaleString('en');
  // A BTC amount in words: whole near the tie boundary, otherwise rounded. d is a size, never negative.
  const size = d => d < CENT ? '0' : d < 1 ? 'under 1' : nearTie(d) || d < 1000 ? whole(d) : d < 999500 ? `${Math.round(d / 1000)}k` : `${(d / 1e6).toFixed(2)}M`;
  const portion = (part, total) => {
    if (total < CENT) return '';
    if (part < CENT) return '0%';
    if (total - part < CENT) return '100%';
    const f = 100 * part / total;
    return f < .5 ? 'less than 1%' : f >= 99.5 ? 'over 99%' : `${Math.round(f)}%`;
  };
  const months = n => `${n} month${n === 1 ? '' : 's'}`;
  // B's remaining fast-break exposure: old addresses, and the exposed part of what moved and kept bare k1
  const split = r => { const total = fastOf(r); return { total, old: r.legB, moved: Math.max(0, total - r.legB) }; };
  function where(r) {
    const { total, old, moved } = split(r);
    if (total < CENT) return 'No fast-break exposure remains in the modelled pool under B.';
    if (Math.abs(old - moved) < CENT) return 'The remaining exposure is split equally between old and moved bitcoin.';
    const part = old > moved ? old : moved, share = portion(part, total), text = share.charAt(0).toUpperCase() + share.slice(1);
    return `<b>${text}</b> of the remaining exposure is ${old > moved ? 'on old addresses' : 'on bitcoin that moved and kept bare k1'}.`;
  }
  // The headline and its supporting sentence, from unrounded balances at the chosen date. It is always about the fast break.
  // records = {A,B,C} monthly, fine = the same at 16 steps (or null while that is being run).
  function story(w, records, fine) {
    const { A, B, C } = records, base = fastOf(A), d = fastOf(B) - base, slow = B.slowB - A.slowB;
    const launch = timing(w, 'A').wallets, late = w.extra > 0, kind = classify(d);
    const out = (name, head, sub) => ({ kind: name, head, sub });
    if (w.T <= launch) return out('pre-launch', 'Wallet defaults have had no effect yet.',
      w.T === launch ? 'Wallets launch this month, and the first moves count next month. The strategies start with the same balances.' : 'The strategies match because no bitcoin has moved by this date.');
    if (fine && classify(fastOf(fine.B) - fastOf(fine.A)) !== kind) return out('rough', 'The comparison changes with finer time steps.',
      `The fast-break difference between B and A is ${d < 0 ? '' : '+'}${d < 0 ? '−' : ''}${whole(Math.abs(d))} BTC monthly. At 16 steps a month its direction or tie result changes, so treat it as approximate.`);
    const slowToo = () => classify(slow) === 'less' && d > -CENT ? ` In a slow break B leaves <b>${size(-slow)} BTC less</b> exposed than with no strong defaults.`
      : classify(slow) === 'more' && d < CENT ? ` In a slow break B leaves <b>${size(slow)} BTC more</b> exposed than with no strong defaults.` : '';
    const lateness = late ? ` B launches ${months(w.extra)} later than A.` : '';
    if (kind === 'equal') return out('equal', Math.abs(fastOf(C) - base) < CENT ? 'All three strategies give the same fast-break exposure.' : 'Strong defaults at launch and no defaults give the same fast-break exposure.',
      (base < CENT ? 'No fast-break exposure remains in the modelled pool.' : where(B)) + lateness + slowToo());
    if (kind.startsWith('tie-')) return out('tie', 'Strong defaults at launch and no defaults are a practical tie in a fast break.',
      `The difference is ${whole(Math.abs(d)) === '0' ? 'under 1' : whole(Math.abs(d))} BTC ${d < 0 ? 'less' : 'more'} under B, within the 50,000 BTC tie band.` + lateness + slowToo());
    if (late) {
      const totals = `B launches ${months(w.extra)} late: <b>${size(fastOf(B))} BTC</b> is exposed under B and ${size(base)} BTC with no strong defaults.`;
      return d > 0 ? out('late-more', `With a ${w.extra}-month delay, strong defaults leave <strong>${size(d)} BTC</strong> more exposed in a fast break.`, totals + slowToo())
        : out('late-less', `Even with a ${w.extra}-month delay, strong defaults leave <strong>${size(-d)} BTC</strong> less exposed in a fast break.`, totals + ' ' + where(B) + slowToo());
    }
    if (d < 0) return out('cut', `Strong defaults from launch cut fast-break exposure by <strong>${portion(-d, base)}</strong>.`,
      `That’s ${size(-d)} BTC less than with no strong defaults. ${where(B)}${slowToo()}`);
    return out('more', `Strong defaults at launch leave <strong>${size(d)} BTC</strong> more exposed in a fast break.`, `That compares B with no strong defaults. ${where(B)}${slowToo()}`);
  }

  // How fast would bitcoin have to move? B's balances at the chosen date for a range of half-lives, at its own coverage and at 100%.
  const SPEEDS = [5, 6, 7, 9, 18];
  const speeds = (w, steps = 1) => [...new Set([...SPEEDS, w.half])].sort((a, b) => a - b).map(half => {
    const at = cover => atDate({ ...w, half, cover }, 'B', steps), now = at(w.cover);
    return { half, old: now.legB, now: fastOf(now), full: w.cover === 100 ? fastOf(now) : fastOf(at(100)) };
  });

  // Peak and crossings of a delayed B against A, from the monthly differences. null if B never trails A by more than the tie band.
  function crossings(diff) {
    const high = Math.max(...diff), peak = diff.indexOf(high);
    if (high <= TIE) return null;
    const after = test => { const i = diff.findIndex((v, t) => t > peak && test(v)); return i < 0 ? null : i; };
    const tie = after(v => Math.abs(v) <= TIE), below = after(v => v < -CENT), clear = after(v => v < -TIE);
    let tieEnd = null;
    if (tie !== null) { tieEnd = tie; while (tieEnd + 1 < diff.length && Math.abs(diff[tieEnd + 1]) <= TIE) tieEnd++; }
    const again = clear === null ? null : diff.findIndex((v, t) => t > clear && v >= -TIE);
    return { high, peak, tie, tieEnd, below, clear, again: again === null || again < 0 ? null : again };
  }

  /* ---------- links: #wallet-v1-name-value… "p" is a decimal point ---------- */
  const word = v => String(v).replace('.', 'p');
  const pack = w => [CODE, ...Object.keys(FIELDS).filter(k => w[k] !== DEFAULTS[k]).flatMap(k => [k, word(w[k])])].join('-');
  // null: not a wallet link. {version}: another format. Otherwise {state, rejected}. A wallet fragment that can't be read is
  // rejected as a whole, and a setting given more than once is rejected altogether.
  function unpack(hash) {
    const text = (hash || '').replace(/^#/, ''), m = /^wallet-v(\d+)(?:-(.*))?$/.exec(text);
    if (!m || m[2] === '') return /^wallet/i.test(text) ? { state: clean(), rejected: ['the link is malformed'] } : null;
    if (m[1] !== '1') return { version: m[1] };
    const parts = m[2] ? m[2].split('-') : [], got = {}, rejected = [];
    const names = parts.filter((_, i) => i % 2 === 0), twice = new Set(names.filter((k, i) => Object.hasOwn(FIELDS, k) && names.indexOf(k) !== i));
    for (const k of twice) rejected.push(`${k} is set more than once`);
    for (let i = 0; i < parts.length; i += 2) {
      const k = parts[i], raw = parts[i + 1];
      if (twice.has(k)) continue;
      if (!Object.hasOwn(FIELDS, k)) { rejected.push(`unknown setting “${k}”`); continue; }
      const [lo, hi, , , whole] = FIELDS[k], v = /^\d+(p\d+)?$/.test(raw ?? '') ? Number(raw.replace('p', '.')) : NaN;
      if (allowed(k, v) && (!PLACES.includes(k) || typedPlaces(raw.replace('p', '.')))) got[k] = v;
      else rejected.push(`${k} = ${raw ?? '(missing)'} (allowed ${lo} to ${hi}${whole ? ', whole numbers' : PLACES.includes(k) ? ', at most two decimal places' : ''})`);
    }
    if (got.barePct!=null && got.bareX!=null){rejected.push('conflicting key exposure values');delete got.bareX;delete got.barePct;}
    return { state: clean(got), rejected };
  }

  return { size, portion, split, story, speeds, crossings, SPEEDS, MAIN, TIMING, VERSION, ENGINE, CODE, HORIZON, TIE, CENT, FIELDS, DEFAULTS, MORE, STRATEGIES, METRICS, PRESETS, PAIRS,
    PLACES, typedPlaces, clean, settings, series, run, timing, classify, nearTie, stepCheck, sensitivity, pack, unpack, pool, people, coverage };
});
if (typeof module !== 'undefined' && module.exports) module.exports = WALLET;

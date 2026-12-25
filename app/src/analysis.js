/* ---------- the analytical sections. app/build.py places this inside home.js. Nothing here runs while a section is closed ---------- */
// Every figure is the reviewed engine's, from sim() records.
const HORIZON = 120;
const NAME = { W: 'Waystone', H: 'Hashstone', HX: 'Hashstone, strict defaults', D: 'DoubleStone', DX: 'DoubleStone, strict defaults' };
const whole = x => Math.round(x).toLocaleString('en');
const signed = x => Math.abs(x) < CENT ? '0' : `${x > 0 ? '+' : '−'}${Math.round(Math.abs(x)) ? whole(Math.abs(x)) : '<1'}`;

/* ----- reversal examples ----- */
const exact = x => `${tidy(x)}%`, ofPool = x => `${+x.toFixed(2)}%`;
const readyWords = v => v === 0 ? 'same time' : `${v > 0 ? 'Waystone' : 'Hashstone & DoubleStone'} ${mo(Math.abs(v))} later`;
const paceWords = v => v === 0 ? 'same as the others' : `${tidy(Math.abs(v))}% ${v > 0 ? 'longer' : 'shorter'}`;
// One entry per control: the input it sets, its current value, its limits, and the words for a change to v
function reversalControls(s) {
  const linkedRule = linked(s), plain = (id, key, label, lo, hi, text) => ({ id, key, cur: s[key], lo, hi, text: v => `${label}: ${text(s[key], v)}` });
  return [
    simple(s) && plain('wallet', 'wallet', 'Wallet readiness', -12, 12, () => ''),
    plain('rP', 'rP', 'Stronger-key wallets ready', 0, 30, (a, b) => `${a} → ${b} months after activation`),
    plain('rK', 'rK', 'Standalone-k1 wallets ready', 0, 30, (a, b) => `${a} → ${b} months after activation`),
    plain('paceW', 'paceW', 'Migration time under Waystone', -50, 100, (a, b) => `${paceWords(a)} → ${paceWords(b)}`),
    { id: 'refuse', key: linkedRule ? 'hold' : 'holdFix', cur: linkedRule ? s.hold : s.holdFix, lo: 0, hi: linkedRule ? 100 : Math.min(60, prefShare(s)),
      text: v => linkedRule ? `Initial Waystone refusal: ${ofPool(refusing(s))} → ${ofPool(refusing({ ...s, hold: v }))} of modelled BTC (${exact(s.hold)} → ${exact(v)} of those preferring standalone k1)`
        : `Initial Waystone refusal: ${exact(s.holdFix)} → ${exact(v)} of modelled BTC (fixed share)` },
    plain('accept', 'accept', 'Strict default acceptance', 0, 100, (a, b) => `${exact(a)} → ${exact(b)}`),
    s.backup === s.backupPerm && plain('backup', 'backup', 'Usable backup coverage', 0, 100, (a, b) => `${exact(a)} → ${exact(b)}`)
  ].filter(Boolean).map(c => c.id === 'wallet' ? { ...c, cur: walletValue(s), text: v => `Wallet readiness: ${readyWords(walletValue(s))} → ${readyWords(v)}` } : c);
}
const resultAt = (s, k, step) => compare(s, k, ORDER, step);
// Why there is nothing to reverse, or '' if the current lead is clear and the same at both step sizes
function noLead(s, k) {
  const c = resultAt(s, k, 1);
  if (c.all) return 'All five options are equal here, so there is no lead to reverse.';
  if (sig(c) !== sig(resultAt(s, k, 16))) return 'The current result differs between monthly and 16-step calculation, so no clear reversal is shown.';
  return c.tie ? 'This is already too close to call, so no clear reversal is shown.' : '';
}
// The nearest qualifying change in each direction of each control, for both breaks at once. A generator, so it can pause.
function* search(s) {
  const found = { slow: [], fast: [] }, why = {}, now = {};
  for (const k of KINDS) { why[k] = noLead(s, k); now[k] = resultAt(s, k, 1); yield; }
  for (const c of reversalControls(s)) for (const dir of [-1, 1]) {
    let open = KINDS.filter(k => !why[k]);
    for (let n = 1; open.length; n++) {
      const v = tidy(c.cur + dir * n); if (v < c.lo - 1e-9 || v > c.hi + 1e-9) break;
      const q = changed(s, c.key, v);
      if (!people(q).ok || pack(q) === pack(s) || unusable(q).length) continue;
      for (const k of open) {
        const to = resultAt(q, k, 1); yield;
        if (to.set.some(o => now[k].set.includes(o)) || sig(to) !== sig(resultAt(q, k, 16))) continue;   // 16 steps only for candidates
        found[k].push({ id: c.id, key: c.key, v, to, text: c.text(v) }); open = open.filter(x => x !== k); yield;
      }
    }
  }
  return { found, why };
}
const omitted = s => [simple(s) ? '' : 'Wallet readiness isn’t tested: these settings have custom wallet delays.',
  s.backup === s.backupPerm ? '' : 'Usable backup coverage isn’t tested: ordinary and permanent coverage differ.'].filter(Boolean).join(' ');
function reversalHTML(k, out) {
  if (out.why[k]) return `<p>${out.why[k]}</p>`;
  if (!out.found[k].length) return '<p>None of the tested one-at-a-time changes gives a different result at both time steps. Other changes may still reverse it.</p>';
  const groups = new Map();
  for (const x of out.found[k]) { const t = outcomeText(x.to); groups.set(t, [...(groups.get(t) || []), x]); }
  return [...groups].map(([t, list]) => `<div class="s-ex"><p>${t}:</p>${list.map(x => `<button class="s-try" data-xtry="${x.key}:${x.v}" data-xk="${k}" data-c="${x.id}" data-set="${x.to.set}">${x.text}</button>`).join('')}</div>`).join('');
}
let job = 0, jobTimer = 0, lastFound = null;
const cancelSearch = () => { job++; clearTimeout(jobTimer); };
function drawReversals(done) {
  cancelSearch();
  const mine = job, s = SIMUI.settings(), key = pack(s), steps = search(s);
  for (const k of KINDS) $('s-rev-' + k).innerHTML = (undo && undo.k === k ? undoHTML : '') + '<div class="s-found"><p>Looking for changes…</p></div>';
  $('s-rev-omit').textContent = omitted(s);
  const run = () => {
    if (mine !== job || pack(SIMUI.settings()) !== key) return;                  // outdated: never shown
    const until = performance.now() + 20; let r;
    do r = steps.next(); while (!r.done && performance.now() < until);
    if (!r.done) return void (jobTimer = setTimeout(run));
    lastFound = r.value;
    for (const k of KINDS) $('s-rev-' + k).querySelector('.s-found').innerHTML = reversalHTML(k, r.value);
    done();
  };
  jobTimer = setTimeout(run);
}

/* ----- change over time ----- */
let trajKey = '', traj = null, inspect = null, inspectT = 0, charts = {};
function trajectories() {
  const key = pack(S);
  if (key !== trajKey) { trajKey = key; traj = Object.fromEntries(ORDER.map(o => [o, sim(S, o, HORIZON)])); }   // one run per option per settings
  return traj;
}
// One entry per distinct trajectory, compared over every month. The tolerance only absorbs floating-point noise, never a real gap.
function distinct(values) {
  const out = [];
  for (const o of ORDER) {
    const g = out.find(g => g.values.every((v, i) => Math.abs(v - values[o][i]) < CENT));
    g ? g.set.push(o) : out.push({ set: [o], values: values[o] });
  }
  return out;
}
function setName(set) {
  if (set.length === 5) return 'All five options';
  const rest = set.filter(o => o !== 'W'), k = rest.join();
  const words = { 'H,D': 'Hashstone and DoubleStone', 'HX,DX': 'Hashstone and DoubleStone, with strict defaults', 'H,HX,D,DX': 'Hashstone and DoubleStone, with or without strict defaults', 'H,HX': 'Hashstone, with or without strict defaults', 'D,DX': 'DoubleStone, with or without strict defaults' }[k]
    ?? and(rest.map(o => NAME[o]));
  return set.includes('W') ? (rest.length ? `Waystone and ${words}` : 'Waystone') : words;
}
const DASH = { W: '', H: '7 4', HX: '', D: '2 3', DX: '10 3 2 3' };
const sample = o => `<svg class="s-key" viewBox="0 0 28 8" aria-hidden="true"><line x1="0" x2="28" y1="4" y2="4" style="stroke:var(--c${o})" stroke-width="${o === 'W' ? 3.5 : 2.5}" stroke-dasharray="${DASH[o]}"/></svg>`;
function niceTicks(lo, hi, n) {
  const raw = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map(m => m * p).find(s => s >= raw);
  const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + step / 1e6; v += step) out.push(+v.toFixed(6));
  return out;
}
function drawChart(id) {
  const c = charts[id], box = $(id), w = box.clientWidth; if (!w) return;
  const h = w < 500 ? 230 : 270, l = 46, r = 8, t = 8, b = 24;
  const x = m => l + (w - l - r) * m / HORIZON, y = v => t + (h - t - b) * (c.hi - v) / (c.hi - c.lo);
  const line = (a, b2, cls) => `<line x1="${a[0]}" y1="${a[1]}" x2="${b2[0]}" y2="${b2[1]}" class="${cls}"/>`;
  const text = (tx, ty, s, anchor = 'start', cls = '') => `<text x="${tx}" y="${ty}" text-anchor="${anchor}" class="${cls}">${s}</text>`;
  let s = c.band ? `<rect class="s-tiefill" x="${l}" width="${w - l - r}" y="${y(Math.min(c.hi, c.band))}" height="${y(-c.band) - y(Math.min(c.hi, c.band))}" data-band="${c.band}"/>` : '';
  for (const v of niceTicks(c.lo, c.hi, 5)) s += line([l, y(v)], [w - r, y(v)], 's-grid-line') + text(l - 5, y(v) + 4, c.tick(v), 'end');
  for (let m = 1; m <= HORIZON; m += 24) s += text(x(m), h - 6, 2026 + Math.floor((11 + m) / 12), m === 1 ? 'start' : 'middle');
  if (c.signed) s += line([l, y(0)], [w - r, y(0)], 's-zeroline');
  const sides = !c.signed ? '' : text(l + 6, t + 11, 'More at risk than Waystone', 'start', 's-side') + text(l + 6, h - b - 6, 'Less at risk than Waystone', 'start', 's-side');
  // the reference line is drawn first and thickest, so a line lying on it stays visible
  for (const g of c.groups) s += `<path class="s-path" data-set="${g.set}" style="stroke:var(--c${g.set[0]})" stroke-width="${g.set[0] === 'W' ? 3.5 : 2.25}" stroke-dasharray="${DASH[g.set[0]]}" d="${g.values.map((v, m) => `${m ? 'L' : 'M'}${x(m).toFixed(1)} ${y(v).toFixed(1)}`).join('')}"/>`;
  s += sides + line([x(S.T), t], [x(S.T), h - b], 's-selected');
  if (inspect !== S.T) s += line([x(inspect), t], [x(inspect), h - b], 's-inspected');
  box.innerHTML = `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${c.title}. Values for ${month(inspect)} are listed below.">${s}</svg>`;
  box.onpointerdown = box.onpointermove = e => {
    if (e.type === 'pointermove' && e.pointerType !== 'mouse' && !e.buttons) return;
    const m = Math.round((e.clientX - box.getBoundingClientRect().left - l) / (w - l - r) * HORIZON);
    look(Math.max(0, Math.min(HORIZON, m)));
  };
}
function readout(id) {
  const c = charts[id];
  $(id + '-read').innerHTML = c.groups.map(g => `<li data-set="${g.set}" data-v="${g.values[inspect]}">${sample(g.set[0])}<span>${setName(g.set)}${c.signed && g.set.includes('W') ? ' (zero line)' : ''}</span><b>${c.value(g.values[inspect])}</b></li>`).join('');
}
function look(m) {
  inspect = m; $('s-inspect').value = m;
  const when = `${month(m)}${m === S.T ? ', the selected date' : ''}`;
  $('s-inspect').setAttribute('aria-valuetext', when); $('s-inspect-when').textContent = when;
  for (const id in charts) { drawChart(id); readout(id); }
}
function drawTime() {
  const R = trajectories(), kind = $('s-time-kind').value, series = f => Object.fromEntries(ORDER.map(o => [o, R[o].map((r, m) => f(r, m, o))]));
  const diff = series((r, m) => KIND[kind](r) - KIND[kind](R.W[m])), band = S.tie * 1000, all = Object.values(diff).flat();
  const pad = v => v * 1.3, floor = Math.max(band * 2, 1e4);
  const share = f => ({ groups: distinct(series(f)).map(g => ({ set: g.set, values: g.values.map(v => 100 * v / R.W[0].allB) })), lo: 0, hi: 100, tick: v => `${v}%`, value: v => `${v.toFixed(1)}%` });
  charts = {
    's-chart-diff': { groups: distinct(diff), lo: pad(Math.min(-floor, ...all)), hi: pad(Math.max(floor, ...all)), band, signed: true, title: `Difference from Waystone in BTC at risk, ${kind} break`,
      tick: v => v === 0 ? '0' : `${v > 0 ? '+' : '−'}${Math.abs(v) >= 1e6 ? +(Math.abs(v) / 1e6).toFixed(2) + 'M' : +(Math.abs(v) / 1e3).toFixed(1) + 'k'}`, value: v => `${signed(v)} BTC` },
    's-chart-moved': { ...share(r => r.movB), title: 'Share of modelled BTC moved to new addresses' },
    's-chart-strong': { ...share(r => r.strongB), title: 'Share of modelled BTC with no standalone-k1 spending path' }
  };
  if (inspect === null || inspectT !== S.T) inspect = inspectT = S.T;
  $('s-band-note').textContent = band ? `Shaded: practical tie band, ±${whole(band)} BTC. The line at 0 is exact equality.` : 'The line at 0 is exact equality. No practical tie band is set.';
  look(inspect);
  const rows = ORDER.map(o => [o, result(S, o)]);
  $('s-exposure').innerHTML = `<table><thead><tr><th>Option</th><th>Public key exposed</th><th>Hidden, no safe spend</th><th>Fast-break total</th></tr></thead><tbody>${rows.map(([o, r]) => `<tr data-o="${o}"><td>${NAME[o]}</td><td>${whole(r.slowB)}</td><td>${whole(r.stuckB)}</td><td>${whole(r.slowB + r.stuckB)}</td></tr>`).join('')}</tbody></table>`;
  $('s-exposure-note').textContent = `Whole BTC in ${month(S.T)}. Each figure is rounded separately. The public-key column is the slow-break result. Exposure is not theft.${S.minBand ? ` Only coins of ${BANDS[S.minBand][0] / SAT} BTC or more are counted.` : ''}`;
  $('s-breakdown').innerHTML = `<table><thead><tr><th>Fast break</th><th>Not migrated</th><th>Migrated, still exposed</th><th>Total</th></tr></thead><tbody>${rows.map(([o, r]) => `<tr><td>${NAME[o]}</td>${S.minBand === 0 ? `<td>${fmt(r.legB)}</td><td>${fmt(Math.max(0, r.bareB - r.safeB))}</td>` : '<td>–</td><td>–</td>'}<td>${fmt(r.slowB + r.stuckB)}</td></tr>`).join('')}</tbody></table>`;
}

/* ----- work is done only for open sections, and only when the settings on screen have changed ----- */
const SECTIONS = { 's-revs': drawReversals, 's-time': done => { drawTime(); done(); } };
const sectionKey = id => pack(S) + (id === 's-revs' ? `|${undo ? undo.k : ''}` : `|${$('s-time-kind').value}`);
// Anything on screen or still being searched for other settings is dropped at once
function discardReversals() {
  cancelSearch(); delete $('s-revs').dataset.key; $('s-revs').dataset.state = 'stale';
  for (const k of KINDS) $('s-rev-' + k).innerHTML = ''; $('s-rev-omit').textContent = '';
}
function staleSections() {
  for (const id in SECTIONS) {
    const d = $(id); if (d.dataset.key === sectionKey(id)) continue;
    if (id === 's-revs' && d.dataset.key) discardReversals(); else d.dataset.state = d.dataset.key ? 'stale' : 'unbuilt';
  }
}
function sections() {
  S = SIMUI.settings();
  for (const id in SECTIONS) {
    const d = $(id); if (!d.open) continue;
    const key = sectionKey(id);
    if (d.dataset.key === key) continue;
    d.dataset.key = key; d.dataset.state = 'working';
    SECTIONS[id](() => d.dataset.state = 'done');
  }
}
for (const id in SECTIONS) $(id).addEventListener('toggle', () => {
  if (id === 's-revs' && !$(id).open && $(id).dataset.state === 'working') discardReversals(); else sections();
});
$('s-time-kind').addEventListener('change', sections);

/* ----- desktop: with More assumptions open, the result cards stay in view if the window is tall enough for them ----- */
const results = document.querySelector('#home .s-results');
function stick() { results.closest('.s-grid').classList.toggle('s-stick', !$('s-adv').hidden && results.offsetHeight <= innerHeight - 16); }
new ResizeObserver(stick).observe(results); addEventListener('resize', stick);
$('s-inspect').addEventListener('input', e => look(+e.target.value));
let chartWidth = 0;
new ResizeObserver(() => { const w = $('s-chart-diff').clientWidth; if (w && w !== chartWidth) { chartWidth = w; for (const id in charts) drawChart(id); } }).observe($('s-time'));

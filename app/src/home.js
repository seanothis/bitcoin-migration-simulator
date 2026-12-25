// Simple mode, the mode selector, and the two sections added to Advanced mode. It holds no model and no settings of its own:
// every figure is sim() and KIND from the reviewed v3.2.5 engine, on the one settings object the reviewed code holds (window.SIMUI).
(() => {
const INTERFACE = '4.0-rc.5';
const $ = id => document.getElementById(id), all = s => [...document.querySelectorAll(s)], home = $('home');
const ORDER = ['W', 'H', 'HX', 'D', 'DX'], KINDS = ['slow', 'fast'];
const LABEL = { W: 'Waystone', H: 'Hashstone', HX: 'Hashstone + strict defaults', D: 'DoubleStone / flag', DX: 'DoubleStone / flag + strict defaults' };
const SHORT = { W: 'Waystone', H: 'Hashstone', HX: '+ strict defaults', D: 'DoubleStone / flag', DX: '+ strict defaults' };
const WHO = { W: 'Waystone', H: 'Hashstone', HX: 'Hashstone', D: 'DoubleStone', DX: 'DoubleStone' };
let S = SIMUI.settings(), view = 'home', undo = null, picked = null, drawn = '', lastValues = null, note = null, cleared = null;
// With no link in the address, anything but the start can only be the last visit's settings, restored by the reviewed code.
let restored = !location.hash && pack(S) !== pack(START) ? pack(S) : '';

/* ---------- comparison: one rule for everything ---------- */
const memo = new Map();
// One run per settings, option and step size. step = 1 is the model's month; 16 is the reviewed check's finer step.
function result(s, o, step = 1) {
  const key = `${pack(s)}|${o}|${step}`; let r = memo.get(key);
  if (!r) { if (memo.size > 6000) memo.clear(); r = sim(s, o, s.T, undefined, step)[s.T]; memo.set(key, r); }
  return r;
}
function compare(s, k, os = ORDER, step = 1) {
  const v = Object.fromEntries(os.map(o => [o, KIND[k](result(s, o, step))]));
  const min = Math.min(...Object.values(v));
  const set = os.filter(o => v[o] - min < CENT || v[o] - min <= s.tie * 1000);
  const groups = []; for (const o of set) { const g = groups.find(g => Math.abs(v[g[0]] - v[o]) < CENT); g ? g.push(o) : groups.push([o]); }   // identical results count once
  const rest = os.filter(o => !set.includes(o)), next = rest.length ? Math.min(...rest.map(o => v[o])) : null;
  return { v, min, set, groups, tie: groups.length > 1, next, nextSet: next === null ? [] : rest.filter(o => Math.abs(v[o] - next) < CENT), all: os.length === 5 && set.length === 5 && groups.length === 1 };
}

/* ---------- words ---------- */
const MON = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const month = m => `${MON[(11 + m) % 12]} ${2026 + Math.floor((11 + m) / 12)}`;
const mo = n => `${n} month${n === 1 ? '' : 's'}`;
const fmt = x => x === 0 ? '0' : x < 5000 ? '<0.01M' : (x / 1e6).toFixed(2) + 'M';
// A gap to about two figures: 190k, 9.5k, 400, 1.2M. It is rounded only after subtracting.
const about = x => { if (x < .5) return 'under 1'; const r = +x.toPrecision(2); return r >= 1e6 ? `${+(r / 1e6).toPrecision(2)}M` : r >= 1000 ? `${+(r / 1000).toPrecision(2)}k` : `${Math.round(r)}`; };
// Never let rounding make a clear gap look like the tie band
const gapText = (x, tie) => tie && x > tie && +x.toPrecision(2) <= tie ? `just over ${about(tie)} BTC` : `≈ ${about(x)} BTC`;
const amp = a => a.length < 2 ? a[0] : a.slice(0, -1).join(', ') + ' & ' + a[a.length - 1];
const and = a => a.length < 2 ? a[0] : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
const strict = o => o === 'HX' || o === 'DX';
const same = (set, ...w) => set.length === w.length && w.every(o => set.includes(o));
// Who the rows in a set are, and under which wallet setting
function naming(set) {
  const who = [...new Set(set.map(o => WHO[o]))];
  if (set.every(strict)) return { title: amp(who), cond: 'with strict defaults' };
  if (set.every(o => o === 'H' || o === 'D')) return { title: amp(who), cond: 'without strict defaults' };
  // Waystone alongside strict-default options: name the upgrades and say which rows are strict in the line below
  if (set.includes('W') && set.some(strict) && set.every(o => o === 'W' || strict(o))) return { title: amp(who), cond: '', note: `${and(set.filter(strict).map(o => WHO[o]))} with strict defaults. ` };
  const whole = ['H', 'D'].every(p => set.includes(p) === set.includes(p + 'X'));
  return { title: amp(who), cond: '', mixed: !whole };              // which rows are strict is said by condition(), and shown in the rows
}
const rival = set => same(set, 'HX', 'DX') ? 'either strict-default option' : same(set, 'H', 'D') ? 'either option without strict defaults'
  : phrase(set).replace(' & ', ' and ');
const exposure = c => { const v = c.set.map(o => c.v[o]), lo = fmt(Math.min(...v)), hi = fmt(Math.max(...v)); return `${lo === hi ? lo : `${lo}–${hi}`} BTC at risk`; };
// Which wallet setting a result depends on. Shown on its own, so it can't be mistaken for the plain option.
function condition(c) {
  if (c.all) return '';
  const has = o => c.set.includes(o), only = (a, b) => ['H', 'D'].filter(p => has(p + a) && !has(p + b)).map(p => WHO[p]);
  if (c.set.every(strict)) return 'With strict wallet defaults';
  const st = only('X', ''), plain = only('', 'X');
  const parts = [st.length ? `${and(st)} with strict defaults` : '', plain.length ? `${and(plain)} without strict defaults` : ''].filter(Boolean);
  if (parts.length) return parts.join('; ');
  return c.set.some(strict) ? 'With or without strict defaults' : '';
}
// Upgrade names with their wallet-default condition, for sentences: predicted results keep the qualifier
const phrase = set => { const n = naming(set), cond = condition({ set }); return !cond ? n.title : /^With (strict|or)/.test(cond) ? `${n.title} ${cond[0].toLowerCase()}${cond.slice(1)}` : `${n.title} (${cond})`; };
function conclusion(c) {
  if (c.all) return { eyebrow: 'No difference', title: 'All five are equal', cond: '', at: exposure(c), margin: 'All five options have the same exposure.' };
  const n = naming(c.set), cond = condition(c);
  if (c.tie) return { tie: true, eyebrow: 'Practical tie', title: n.title, cond, at: exposure(c), margin: `Too close to call (within ${(S.tie * 1000).toLocaleString('en')} BTC)` };
  const eyebrow = new Set(c.set.map(o => WHO[o])).size > 1 ? 'Joint lowest' : 'Lowest exposure';
  if (c.next === null) return { eyebrow, title: n.title, cond, at: exposure(c), margin: 'Every other option is equal to it.' };
  return { eyebrow, title: n.title, cond, at: exposure(c), margin: `${gapText(c.next - c.min, S.tie * 1000)} less than the next lowest` };
}
const condClass = x => / with strict|^With strict/.test(x) ? 's-cond strict' : 's-cond';

/* ---------- holdouts. Linked or fixed is a setting of its own: editing a value never changes which one is in force ---------- */
const linked = s => s.holdMode === 'linked';
const prefShare = s => 100 * people(s).pref / pool(s).V;                        // of all modelled BTC: the limit on refusal
const willingPref = s => 100 * people(s).pref / (pool(s).V * (1 - s.stay / 100)); // of willing BTC: what "preference" means in both modes
const refusing = s => linked(s) ? 100 * people(s).hold / pool(s).V : s.holdFix;
const effective = s => 100 * people(s).hold / pool(s).V;
const tidy = x => Math.abs(x - +x.toFixed(9)) < 1e-9 ? +x.toFixed(9) : x;
const canSeparate = s => effective(s) <= 60 + 1e-9;                             // the reviewed limit on a fixed share
const toFixedMode = s => !linked(s) || !canSeparate(s) ? s : { ...s, holdMode: 'fixed', holdFix: Math.min(60, tidy(effective(s))) };
// Limits on the two inputs that depend on each other
const refuseMax = s => linked(s) ? prefShare(s) : Math.min(60, prefShare(s));
function prefMin(s) {
  if (linked(s) || s.holdFix > prefShare(s) + 1e-9) return 0;
  let x = s.holdFix / (1 - s.stay / 100);
  while (x < 100 && !people({ ...s, bL: x, bM: x, bS: x }).ok) x += 1e-12;      // round up if arithmetic falls just short
  return x;
}
// Every value this page emits must come back unchanged through the reviewed decoder
const KEYS = () => [...Object.keys(RANGE), ...Object.keys(MODES)];
const unusable = s => { const back = unpack(pack(s)).S; return KEYS().filter(k => back[k] !== s[k]); };

/* ---------- wallet timing. The slider adds delay to one proposal ---------- */
const walletValue = s => s.xH === 0 ? s.xW : s.xW === 0 ? -s.xH : null;
// Simple = one extra delay of up to 12 months. Anything else is shown, locked, so that one step can't jump several months.
const simple = s => s.xW >= 0 && s.xH >= 0 && !(s.xW && s.xH) && s.xW <= 12 && s.xH <= 12;
const gapMonths = s => dates(s, 'W').first - dates(s, 'H').first;
const otherDates = s => gapMonths(s) !== s.xW - s.xH;                       // advanced settings move the dates too
const readyText = s => `Waystone wallets ready ${month(dates(s, 'W').first)}, Hashstone ${month(dates(s, 'H').first)}`;
const oneSide = (x, who) => `${who} ${mo(Math.abs(x))} ${x > 0 ? 'later' : 'earlier'}`;
const addedText = s => s.xW === 0 && s.xH === 0 ? 'none' : [s.xW ? oneSide(s.xW, 'Waystone') : '', s.xH ? oneSide(s.xH, 'Hashstone') : ''].filter(Boolean).join(', ');
const withWallet = (s, v) => ({ ...s, xW: Math.max(v, 0), xH: Math.max(-v, 0) });
const walletWords = v => v === 0 ? 'Same time' : `${v > 0 ? 'Waystone' : 'Hashstone'} ${mo(Math.abs(v))} later`;
const delayWords = v => v === 0 ? 'No delay' : v > 0 ? `${mo(v)} later` : `${mo(-v)} earlier`;

/* ---------- one change to one input ---------- */
function changed(s, k, v) {
  if (k === 'wallet') return withWallet(s, v);
  if (k === 'backup') return { ...s, backup: v, backupPerm: v };
  if (k === 'backupOrdinary') return { ...s, backup: v };
  if (k === 'refuse') {
    const max = refuseMax(s), r = Math.min(v, max);
    if (!linked(s)) return { ...s, holdFix: tidy(r) };
    const pref = prefShare(s); return pref > 0 ? { ...s, hold: Math.min(100, tidy(100 * r / pref)) } : s;
  }
  if (k === 'bar') { const x = Math.max(v, prefMin(s)); return { ...s, bL: x, bM: x, bS: x }; }
  return { ...s, [k]: v };
}

/* ---------- scenarios: complete configurations of existing inputs ---------- */
const PRESETS = [
  ['start', 'Starting assumptions', 'The simulator’s starting point.', {}],
  ['waylate', 'Waystone wallets 7 months later', 'Waystone’s wallets take 7 extra months. Everything else is at the start.', { xW: 7 }],
  ['hashlate', 'Hashstone wallets 7 months later', 'Hashstone’s wallets (and DoubleStone’s) take 7 extra months.', { xH: 7 }],
  ['defaults', 'Strict defaults accepted by 35%', 'Fewer owners keep a strict default when offered: 35% instead of 90%.', { accept: 35 }],
  ['defaultslate', 'Strict defaults 12 months later', 'Wallets start offering strict defaults 12 months later. Everything else is at the start.', { defStart: 12 }],
  ['backups', 'Backup coverage 50%', 'Half of k1-only BTC with a hidden key has a usable backup, instead of 90%.', { backup: 50, backupPerm: 50 }],
  ['labels', 'DoubleStone labels persuade 30%', 'Public labels persuade 30% of eligible remaining BTC to choose stronger keys. No extra delay.', { vis: 30 }]
];
// Everything that can change a result counts, including the refusal rule. Fee rate and milestone target only change cost and
// milestone reports, and the share belonging to the rule that isn't in force has no effect.
function canon(s) {
  const q = { ...s, fee: START.fee, target: START.target };
  if (linked(q)) q.holdFix = START.holdFix; else q.hold = START.hold;
  return pack(q);
}
const PRESET_KEY = new Map(PRESETS.map(p => [canon({ ...START, ...p[3] }), p[0]]));
const presetState = (id, s) => ({ ...START, ...PRESETS.find(p => p[0] === id)[3], fee: s.fee, target: s.target });
const HOME_KEYS = ['T', 'xW', 'xH', 'bL', 'bM', 'bS', 'hold', 'holdFix', 'holdMode', 'accept', 'backup', 'backupPerm'];
const hiddenChanges = s => Object.keys(START).filter(k => !HOME_KEYS.includes(k) && k !== 'fee' && k !== 'target' && s[k] !== START[k]);

/* ---------- time-step check over all five options ---------- */
// The reviewed check compares each option with Waystone. This page compares all five, so it also asks whether the lowest set or
// the practical tie changes at 16 steps a month. Neither step size is the true answer.
// The DoubleStone table shows one pair, so its marker compares that pair alone, with the same equality and tie rules
function pairClass(s, step) { const d = KIND.fast(result(s, 'HX', step)) - KIND.fast(result(s, 'DX', step)); return Math.abs(d) < CENT ? 'equal' : Math.abs(d) <= s.tie * 1000 ? 'tie' : d > 0 ? 'DX' : 'HX'; }
const sig = c => c.set.join('=') + (c.tie ? ' tie' : '');
const named = names => names.length === 1 ? LABEL[names[0]] : `${LABEL[names[0]]} (identical to ${and(names.slice(1).map(o => LABEL[o]))})`;
const say = c => c.tie ? `too close to call between ${and(c.groups.map(named))}` : `${named(c.groups[0])} lowest`;
function sensitive(s, k) {
  const m = compare(s, k), f = compare(s, k, ORDER, 16);
  if (sig(m) !== sig(f)) return { break: k, compared: 'all five options', monthly: m, fine: f };
  if (!m.set.every(strict)) return null;
  const pm = compare(s, k, ['W', 'H', 'D']), pf = compare(s, k, ['W', 'H', 'D'], 16);
  return sig(pm) !== sig(pf) ? { break: k, compared: 'options without strict defaults', monthly: pm, fine: pf } : null;
}
function warnings(s = S) {
  return KINDS.map(k => sensitive(s, k)).filter(Boolean).map(z => ({
    break: z.break, compared: z.compared, monthly: { lowest: z.monthly.set, tie: z.monthly.tie }, steps_16: { lowest: z.fine.set, tie: z.fine.tie },
    text: `Treat the ${z.break}-break comparison as rough: it depends on the model’s time step. With monthly steps, ${say(z.monthly)}${z.compared === 'all five options' ? '' : ' (without strict defaults)'}. With 16 steps a month, ${say(z.fine)}.`
  }));
}
function standing() {
  const notes = [], H = people(S);
  if (!H.ok) notes.push(`This isn’t a possible scenario. Only ${+(100 * H.max).toFixed(6)}% of modelled BTC prefers k1-only, below the fixed refusal of ${S.holdFix}%. The figures use the largest holdout group that is possible.`);
  if (relabelled(S)) notes.push('DoubleStone’s figures for these settings can differ from versions 3.2 to 3.2.2. In those, owners persuaded by the label took the first wallet to arrive. Here they act like owners who prefer stronger keys. The Waystone and Hashstone figures are the same in all of them.');
  if (S.minBand) notes.push('At-risk figures count only the larger coins set in Advanced mode.');
  return notes;
}

/* ---------- reversals: a different result must take over, the same at both step sizes ---------- */
const VARY = {
  wallet: { lo: -12, hi: 12, cur: s => walletValue(s) ?? 0 }, accept: { lo: 0, hi: 100, cur: s => s.accept }, bar: { lo: 0, hi: 100, cur: s => s.bM },
  refuse: { lo: 0, hi: 100, cur: refusing }, backup: { lo: 0, hi: 100, cur: s => s.backup }, backupOrdinary: { lo: 0, hi: 100, cur: s => s.backup },
  backupPerm: { lo: 0, hi: 100, cur: s => s.backupPerm }, T: { lo: 1, hi: 120, cur: s => s.T }, vis: { lo: 0, hi: 100, cur: s => s.vis }, actD: { lo: -24, hi: 24, cur: s => s.actD }
};
function nearest(key, k, now) {
  const V = VARY[key], cur = Math.round(V.cur(S)), far = Math.max(Math.abs(V.hi - cur), Math.abs(cur - V.lo));
  for (let n = 1; n <= far; n++) for (const v of [cur - n, cur + n]) {
    if (v < V.lo || v > V.hi || (key === 'refuse' && v > refuseMax(S) + 1e-9) || (key === 'bar' && v < prefMin(S))) continue;
    const q = changed(S, key, v); if (!people(q).ok || pack(q) === pack(S) || unusable(q).length) continue;
    const c = compare(q, k);
    // no current leader is left among the lowest, even if those overtaking are too close to separate
    if (!c.set.some(o => now.set.includes(o)) && !sensitive(q, k)) return { v, to: c, q };
  }
  return null;
}
const outcomeText = c => c.tie ? `${phrase(c.set)} would be ahead, too close to call between them` : `${phrase(c.set)} would be lowest`;
const pc = x => `${+x.toFixed(2)}%`;
// Every setting that the button would change, each with its old and new value
function differences(a, b) {
  const out = [], add = (name, x, y) => out.push(`${name} ${x} → ${y}`);
  if (a.xW !== b.xW) add('Waystone wallet delay', mo(a.xW), mo(b.xW));
  if (a.xH !== b.xH) add('Hashstone wallet delay', mo(a.xH), mo(b.xH));
  if (a.bL !== b.bL || a.bM !== b.bM || a.bS !== b.bS) add('standalone-k1 preference', a.bL === a.bM && a.bM === a.bS ? pc(a.bM) : `${a.bL}/${a.bM}/${a.bS}% by coin size`, b.bL === b.bM && b.bM === b.bS ? pc(b.bM) : `${b.bL}/${b.bM}/${b.bS}%`);
  if (Math.abs(refusing(a) - refusing(b)) > 1e-9) add('Waystone refusal', pc(refusing(a)), pc(refusing(b)) + (linked(b) ? ' (linked)' : ''));
  if (a.backup !== b.backup) add('ordinary backup coverage', pc(a.backup), pc(b.backup));
  if (a.backupPerm !== b.backupPerm) add('permanent holdouts’ backup coverage', pc(a.backupPerm), pc(b.backupPerm));
  if (a.accept !== b.accept) add('strict-default acceptance', pc(a.accept), pc(b.accept));
  if (a.T !== b.T) add('k1 break date', month(a.T), month(b.T));
  if (a.vis !== b.vis) add('DoubleStone extra uptake', pc(a.vis), pc(b.vis));
  if (a.actD !== b.actD) add('DoubleStone activation', delayWords(a.actD).toLowerCase(), delayWords(b.actD).toLowerCase());
  return out;
}
function action(q) { const d = differences(S, q); return d.length === 1 ? `Change ${d[0]}` : `Combined change: ${d.join('; ')}`; }
const example = (key, x, k) => `<div class="s-ex"><p>${outcomeText(x.to)}.</p><button class="s-try" data-xtry="${key}:${x.v}" data-xk="${k}">${action(x.q)}</button></div>`;
const undoHTML = '<div class="s-ex"><p>Change applied.</p><button class="s-try" data-xundo>Undo</button></div>';
function reversal(k) {
  const c = compare(S, k);
  if (c.tie) return '<p>This is already too close to call, so there is no clear lead to reverse.</p>';
  if (c.all) return '<p>All five are equal, so there is no lead to reverse.</p>';
  const w = nearest('wallet', k, c), tryAccept = c.set.some(strict), a = tryAccept ? nearest('accept', k, c) : null;
  return [w ? example('wallet', w, k) : '', a ? example('accept', a, k) : ''].join('')
    || `<p>No change to wallet timing (up to 12 months either way)${tryAccept ? ' or strict-default acceptance' : ''} alone gives a different result that holds at both time-step sizes. Other assumptions are checked in Advanced mode.</p>`;
}

/* ---------- controls ---------- */
const CTL = {
  T: ['When k1 breaks', 1, 120, 0], wallet: ['Wallet readiness', -12, 12, 0],
  bar: ['Standalone k1 preference', 0, 100, 1], refuse: ['Initial Waystone refusal', 0, 100, 1],
  accept: ['Strict default acceptance', 0, 100, 1], backup: ['Usable backup coverage', 0, 100, 1],
  vis: ['DoubleStone: extra uptake from visibility', 0, 100, 1], actD: ['DoubleStone: activation delay', -24, 24, 0],
  temp: ['Refusers who later reconsider', 0, 100, 1], covS: ['Wallet coverage: single-signer', 0, 100, 1], covO: ['Wallet coverage: other wallets', 0, 100, 1]
};
const MAIN = ['T', 'wallet', 'bar', 'refuse', 'accept', 'backup'], MORE = ['vis', 'actD', 'temp', 'covS', 'covO'];
function help(k) {
  const V = (pool(S).V / 1e6).toFixed(2);
  return {
    T: 'The assumed event date applies to both cards. Nobody knows if or when k1 will break. Timing matters because owners need time to move.',
    wallet: `When each design’s wallets are ready, which is separate from when it activates. This adds delay to one side only; DoubleStone follows Hashstone’s wallet timing. ${readyText(S)}.${!simple(S) ? ` Now: ${addedText(S)}.` : ''}`,
    bar: `Share of willing BTC whose owners would choose k1 alone if offered, before strict defaults. “Willing” means BTC whose owners will ever move.${S.bL === S.bM && S.bM === S.bS ? '' : ` Now mixed by coin size: ${S.bL}%, ${S.bM}%, ${S.bS}%. Moving this sets all three.`}`,
    refuse: `Share of the full ${V}M modelled BTC whose owners at first decline every Waystone-compatible policy. ${linked(S) ? `The rule in force is linked: refusal is ${+S.hold.toFixed(2)}% of the BTC preferring k1, so it moves with preference. It can’t exceed preference (now ${+prefShare(S).toFixed(2)}%).` : `The rule in force is a fixed share: it stays put when preference changes. It can’t exceed preference (now ${+prefShare(S).toFixed(2)}%) or the model’s limit of 60%.`} ${S.temp}% reconsider over time, half of them within ${S.come} months. The rest refuse permanently.`,
    accept: `Eligible BTC is what wallets offer a strict default and whose owners can be persuaded (holdouts can’t). This is the share of it keeping the default. Wallet coverage is separate, now ${+(100 * coverage(S)).toFixed(1)}%, so ${+(100 * winOver(S)).toFixed(1)}% of persuadable BTC switches.${defaultsWait(S) ? ` By the chosen date, strict defaults are not yet offered (${defaultsWait(S).who}, from ${defaultsWait(S).from}). The rate applies only once they are.` : ''}`,
    backup: `Share of k1-only BTC with a second, stronger way to spend that the owner can really use: the key stays hidden until then, and the owner has what’s needed to use it. It helps in a fast break, not a slow one. ${S.backup === S.backupPerm ? 'It applies to ordinary holders and permanent holdouts alike.' : `They differ now: ${S.backup}% for ordinary holders, ${S.backupPerm}% for permanent holdouts. Moving this sets both.`} The 90% start is illustrative and unverified.${backupsWait(S) ? ` By the chosen date, backups cannot yet be used (${backupsWait(S).who}, from ${backupsWait(S).from}). The rate applies only once they can.` : ''}`,
    vis: 'Share of eligible remaining BTC persuaded by the public label to choose stronger keys. An assumption; nobody has measured it.',
    actD: 'DoubleStone’s planned activation compared with Hashstone’s. Dates can’t fall before today.',
    temp: 'The share of initial refusers who eventually accept Waystone’s key types. The rest refuse permanently.',
    covS: 'Share of single-signer wallet BTC whose wallet offers k1 + P-521 as the default.',
    covO: 'The same for multisig and custom scripts.',
    'def-slow': 'Slow break: counts BTC that k1 alone can spend where the key is already public, so there is time to attack it before its owner acts.',
    'def-fast': 'Adds BTC whose k1 key is already public to BTC whose key is hidden but whose owner has no safe way to spend. Both count equally. Each BTC counts once. Exposure does not mean theft.'
  }[k] ?? (k.startsWith('warn-') ? $('s-notes-' + k.slice(5)).textContent : '');
}
const infoButton = (k, name) => `<button type="button" class="s-q" data-xhelp="${k}" aria-expanded="false" aria-haspopup="dialog" aria-label="About ${name}">i</button>`;
function ctl(k) {
  const [label, lo, hi, pct] = CTL[k];
  const box = pct ? `<input type="number" id="s-n-${k}" data-xs="${k}" min="${lo}" max="${hi}" step="any" aria-label="${label}, percent"><span aria-hidden="true">%</span>`
    : `<select id="s-n-${k}" data-xs="${k}" aria-label="${label}, value"></select>`;
  return `<div class="s-ctl" id="s-c-${k}"><div class="s-top"><span class="s-lab"><label for="s-r-${k}">${label}</label>${infoButton(k, label)}</span><span class="s-val">${box}</span></div>
  <input type="range" id="s-r-${k}" data-xs="${k}" min="${lo}" max="${hi}" step="1" ${MAIN.includes(k) ? `aria-describedby="s-s-${k}"` : ''}>${MAIN.includes(k) ? `<div class="s-line"><p class="s-hint s-status" id="s-s-${k}"></p>${k === 'wallet' ? '<button class="s-link" id="s-simple" hidden>Use simple timing</button>' : k === 'refuse' ? '<button class="s-link" id="s-separate" hidden>Set separately</button>' : ''}</div>` : ''}</div>`;
}
$('s-controls').innerHTML = MAIN.map(ctl).join('');
$('s-adv').innerHTML = `<h3>DoubleStone / flag</h3>${ctl('vis')}${ctl('actD')}<h3>Holdouts and wallet coverage</h3>${ctl('temp')}${ctl('covS')}${ctl('covO')}<button class="s-link" data-x-view="analysis" data-x-target="x-settings">All settings, in Advanced mode</button>`;
$('s-scenario').innerHTML = PRESETS.map(p => `<option value="${p[0]}">${p[1]}</option>`).join('') + '<option value="custom" disabled>Custom settings</option>';
function options(k, list) { const e = $('s-n-' + k), key = list.join(); if (e.dataset.key !== key) { e.dataset.key = key; e.innerHTML = list.map(([v, t]) => `<option value="${v}">${t}</option>`).join(''); } }
const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
// The common preference may be a feasibility bound. Shortening it, even by
// one digit, can make a manually reproduced setting impossible. Only a
// weighted summary of *different* rates should be rounded.
const inputPercent = (k, v, mixed) => k === 'bar' && !mixed ? v : +v.toFixed(4);
const values = () => ({ T: S.T, wallet: `${S.xW}/${S.xH}`, refuse: +refusing(S).toFixed(3), bar: `${S.bL}/${S.bM}/${S.bS}`, accept: S.accept, backup: `${S.backup}/${S.backupPerm}`, vis: S.vis, actD: S.actD, temp: S.temp, covS: S.covS, covO: S.covO });
// Which wallets the chosen date is too early for, from the model's own dates for each option
function availability(s) {
  const first = o => dates(s, o).first, names = { W: 'Waystone', H: 'Hashstone', D: 'DoubleStone' }, late = ['W', 'H', 'D'].filter(o => s.T < first(o));
  if (late.length === 3) return { text: 'No upgrade wallets are available yet in this scenario.', short: 'No upgrade wallets are ready yet.' };
  if (late.length) { const who = and(late.map(o => names[o])); return { text: `Wallets for ${who} aren’t ready by this date.`, short: `Not ready yet: ${who}.` }; }
  const equal = KINDS.every(k => compare(s, k).all);
  if (equal && s.T <= Math.min(...['W', 'H', 'D'].map(first))) return { text: 'Wallets are only just ready, so nothing has moved yet.', short: 'Wallets are only just ready.' };
  return null;
}

// Options whose strict default, or backup spending, starts after the chosen date, from the model's own dates
function waiting(s, key, options) {
  const names = { W: 'Waystone', H: 'Hashstone', HX: 'Hashstone', D: 'DoubleStone', DX: 'DoubleStone' }, late = options.filter(o => s.T < dates(s, o)[key]);
  if (!late.length) return null;
  return { all: late.length === options.length, from: month(Math.min(...late.map(o => dates(s, o)[key]))), who: and(late.map(o => names[o])) };
}
const defaultsWait = s => waiting(s, 'def', ['HX', 'DX']), backupsWait = s => waiting(s, 'use', ['W', 'H', 'D']);
function controls() {
  options('T', range(1, 120).map(m => [m, month(m)]));
  const locked = !simple(S), wv = walletValue(S);
  options('wallet', locked ? [['x', 'Custom delays']] : range(-12, 12).map(v => [v, walletWords(v)]));
  options('actD', range(-24, 24).map(v => [v, delayWords(v)]));
  const pref = prefShare(S), ref = refusing(S), mixedBar = !(S.bL === S.bM && S.bM === S.bS), mixedBackup = S.backup !== S.backupPerm, over = !linked(S) && S.holdFix > pref + 1e-9;
  const vals = { T: S.T, wallet: locked ? 0 : wv, refuse: ref, bar: mixedBar ? willingPref(S) : S.bM, accept: S.accept, backup: S.backup, vis: S.vis, actD: S.actD, temp: S.temp, covS: S.covS, covO: S.covO };
  $('s-r-refuse').max = $('s-n-refuse').max = linked(S) ? 100 : 60;
  for (const k in CTL) {
    const r = $('s-r-' + k), n = $('s-n-' + k), v = vals[k];
    r.step = Number.isInteger(k === 'refuse' ? v * 2 : v) ? (k === 'refuse' ? .5 : 1) : 'any';    // a value from a link is never snapped
    r.value = v;
    if (n !== document.activeElement || n.tagName === 'SELECT') n.value = k === 'wallet' && locked ? 'x' : CTL[k][3] ? inputPercent(k, v, mixedBar) : v;
    if (k === 'bar') {
      const shown = String(inputPercent(k, v, mixedBar));
      $('s-c-bar').classList.toggle('exact-rate', shown.length > 5);
      n.title = mixedBar ? 'Weighted average across coin sizes' : shown + '% of willing BTC';
    }
    r.setAttribute('aria-valuetext', k === 'T' ? month(v) : k === 'wallet' ? (locked ? 'custom delays' : walletWords(wv)) : k === 'actD' ? delayWords(v) : inputPercent(k, v, mixedBar) + '%');
  }
  if (mixedBackup) { $('s-n-backup').value = ''; $('s-n-backup').placeholder = 'Mixed'; }
  $('s-r-wallet').disabled = $('s-n-wallet').disabled = locked; $('s-simple').hidden = !locked;
  const sep = $('s-separate'); sep.hidden = !linked(S); sep.disabled = !canSeparate(S);
  sep.title = canSeparate(S) ? 'Keep this refusal share fixed when preference changes' : `A fixed share can’t exceed 60%, and this linked setting gives ${+effective(S).toFixed(2)}%`;
  const avail = availability(S);
  // One short line each, always present, so nothing moves. Anything longer goes into the control's info box.
  const status = {
    T: avail ? avail.short : 'Same date for both cards.',
    wallet: locked ? 'Custom delays.' : otherDates(S) ? 'Other settings move dates too.' : 'Readiness, not activation.',
    bar: mixedBar ? 'Mixed by coin size; moving sets all.' : !linked(S) && prefMin(S) > 0 && S.bM <= prefMin(S) + 1e-6 ? 'Held up by the fixed refusal.' : 'Share of willing BTC, before defaults.',
    refuse: linked(S) ? (canSeparate(S) ? `Linked: ${+S.hold.toFixed(4)}% of preference.` : 'Linked. Over 60%: can’t separate.') : over ? `Fixed. Preference allows ${+pref.toFixed(2)}%.` : 'Fixed share of all modelled BTC.',
    accept: `${+(100 * winOver(S)).toFixed(1)}% of persuadable BTC switches.`,
    backup: mixedBackup ? `Ordinary ${S.backup}%, permanent ${S.backupPerm}%.` : 'Ordinary and permanent holders.'
  };
  const dw = defaultsWait(S), bw = backupsWait(S), rates = mixedBackup ? `${S.backup}% and ${S.backupPerm}%` : `${S.backup}%`;
  if (dw) status.accept = dw.all ? `Not offered until ${dw.from}; then ${+(100 * winOver(S)).toFixed(1)}% switch.` : `Not yet offered: ${dw.who}. Assumed rate kept.`;
  if (bw) status.backup = bw.all ? `Not usable until ${bw.from}. Assumed: ${rates}.` : `Not usable yet: ${bw.who}. Assumed: ${rates}.`;
  if (note && note.at !== pack(S)) note = null;
  if (note) status[note.k] = note.text;
  for (const k of MAIN) { const e = $('s-s-' + k); e.textContent = status[k]; e.classList.toggle('s-noted', note?.k === k); }
  const now = values();
  if (lastValues) for (const k in now) if (now[k] !== lastValues.v[k] && lastValues.flash) { const e = $('s-c-' + k); e.classList.remove('s-flash'); void e.offsetWidth; e.classList.add('s-flash'); }
  lastValues = { v: now, flash: false };

  const id = PRESET_KEY.get(canon(S));
  if (id) picked = id;
  $('s-scenario').value = id || 'custom';
  const hidden = hiddenChanges(S), based = !id && !!picked;
  if (restored && (restored !== pack(S) || id)) restored = '';
  $('s-desc').hidden = based;
  $('s-desc').textContent = restored ? 'Restored your last custom settings.' : id ? PRESETS.find(p => p[0] === id)[2] : 'Your own combination of assumptions.';
  $('s-based').hidden = !based;
  if (based) $('s-basedon').textContent = `Based on ${PRESETS.find(p => p[0] === picked)[1]}.`;
  $('s-hidden').hidden = !hidden.length;
  $('s-hidden').textContent = `${hidden.length} changed`;
  $('s-more').title = hidden.length ? `Advanced assumptions are active (${hidden.length} ${hidden.length === 1 ? 'differs' : 'differ'} from the start).` : '';
  $('s-showing').textContent = restored ? 'Restored your last custom settings' : `Showing: ${id ? PRESETS.find(p => p[0] === id)[1] : 'Custom settings'}${hidden.length && !id ? ' (advanced too)' : ''}`;
  $('s-avail').textContent = avail ? avail.text : '';
  $('s-reset').disabled = SIMUI.share() === START_CODE;
}

/* ---------- cards ---------- */
const ICON = { slow: 'M4 17a9 9 0 1 1 16 0M12 14 7.5 9.500', fast: 'M4 17a9 9 0 1 1 16 0M12 14l4.500-4.500' };
const icon = k => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="${ICON[k]}"/><circle cx="12" cy="14" r="1.6" fill="currentColor" stroke="none"/></svg>`;
const HEAD = { slow: ['Slow break', 'BTC spendable by k1 alone with its key already public.'],
  fast: ['Fast break', 'Also counts BTC with no safe way to spend without revealing the key.'] };
$('s-cards').innerHTML = KINDS.map(k => `<article class="s-card ${k}" data-sk="${k}" aria-labelledby="s-card-${k}">
  <div><div class="s-chead"><h3 id="s-card-${k}">${icon(k)}${HEAD[k][0]}</h3><p>${HEAD[k][1]}</p>${infoButton('def-' + k, `the ${k} break`)}</div></div>
  <div class="s-concl" id="s-c${k}"></div>
  <ul class="s-rows">${ORDER.map(o => `<li class="s-row" data-so="${o}"><div class="s-l"><span class="s-n" data-label="${LABEL[o]}"><span>${LABEL[o]}</span></span><em class="s-tag"></em><span class="s-v"></span></div><div class="s-plot" aria-hidden="true"><div class="s-fill"></div></div></li>`).join('')}</ul><div class="s-notes" id="s-notes-${k}" hidden></div></article>`).join('');

/* ---------- render ---------- */
const STEPS = [3e6, 6e6, 12e6, 24e6];
const stepFor = cs => STEPS.find(s => Math.max(...cs.flatMap(c => Object.values(c.v))) <= s) || STEPS[3];
const START_SCALE = stepFor(KINDS.map(k => compare(START, k)));
function explain(cs) {
  const equal = cs.every(c => Math.abs(c.v.D - c.v.H) < CENT && Math.abs(c.v.DX - c.v.HX) < CENT);
  const why = [S.vis ? `${S.vis}% extra uptake` : '', S.actD ? `activation ${delayWords(S.actD)} than Hashstone` : ''].filter(Boolean).join(' and ');
  const now = !why ? (equal ? 'DoubleStone matches Hashstone here because we assume no additional uptake or delay.' : 'DoubleStone differs from Hashstone here.')
    : equal ? `We assume ${why}, but at these settings DoubleStone still matches Hashstone.` : `DoubleStone differs from Hashstone here because we assume ${why}.`;
  return `${now} The address flag uses DoubleStone’s results as a proxy.`;
}
const START_CODE = pack(START);
let timer = 0, lastScale = START_SCALE, announce = '';
// The finer-step check takes a moment. Until it has run for the settings on screen, no lead is shown as settled.
const checked = new Map();                                            // settings -> { five, slow, fast }
function check() {
  const key = pack(S); let r = checked.get(key); if (r) return r;
  const five = warnings(), step = timeStep(S); r = { five, shown: [], unsettled: {}, scope: {} };
  for (const k of KINDS) {
    const own = five.filter(z => z.break === k), flips = step.filter(z => z.changes && z.k === k);
    r.unsettled[k] = own.some(z => z.compared === 'all five options');           // the headline itself changes
    const notes = own.map(z => r.unsettled[k] ? z.text
      : z.text.replace(`${k}-break comparison as rough`, `${k}-break comparison without strict defaults as rough`).replace(' (without strict defaults)', ''));
    if (flips.length && !notes.length) notes.push(`Treat as rough: with 16 steps a month, the answer changes for Waystone against ${and(flips.map(z => LABEL[z.o]))}.`);
    r.shown.push(...(own.length ? notes : []));
    r.scope[k] = own.length || flips.every(z => !strict(z.o)) ? 'Rough without strict defaults' : 'A side comparison is rough';
    r[k] = notes.join(' ') + (notes.length && !r.unsettled[k] ? ' The lowest result shown does not change.' : '');
  }
  if (checked.size > 300) checked.clear(); checked.set(key, r); return r;
}
function flagHTML(k, state, label) {
  if (state === null) return '<span>Checking finer steps…</span>';
  return state ? `<span>${label}</span>${infoButton('warn-' + k, `the ${k}-break warning`)}` : '';
}
// Puts the outcome of the check beside the figures, in space that is always there
function mark(said) {
  const r = checked.get(pack(S)), cs = KINDS.map(k => compare(S, k));
  cs.forEach((c, i) => {
    const k = KINDS[i], state = r ? r[k] : null, x = conclusion(c), rough = !!r && r.unsettled[k], scoped = !!state && !rough;
    const short = !state ? '' : rough ? 'Not settled' : r.scope[k].startsWith('Rough') ? 'Rough w/o strict' : 'Side rough';
    home.querySelectorAll(`[data-xflag=${k}]`).forEach(e => { e.innerHTML = e.tagName === 'I' ? (state === null ? 'Checking' : short) : flagHTML(k, state, rough ? 'Not a settled result' : r?.scope[k]); });
    $('s-notes-' + k).textContent = state || '';
    home.querySelectorAll(`[data-xstate=${k}],.s-card.${k}`).forEach(e => { e.classList.toggle('rough', rough); e.classList.toggle('scoped', scoped); e.classList.toggle('pending', state === null); });
    home.querySelectorAll(`[data-xstate=${k}] .s-eyebrow,.s-card.${k} .s-eyebrow`).forEach(e => e.textContent = rough && !c.all ? (c.tie ? 'Practical tie, not settled' : 'Not settled') : x.eyebrow);
    home.querySelectorAll(`.s-card.${k} .s-row`).forEach(li => { const inSet = c.set.includes(li.dataset.so) && !c.all; li.querySelector('.s-tag').textContent = !inSet ? '' : rough ? 'Rough' : c.tie ? 'Too close' : state === null ? '' : 'Lowest'; });
    const b = $('s-pin').querySelector(`th.${k} b`); if (b) b.textContent = rough ? 'Not settled' : c.tie ? 'Too close to call' : c.all ? 'All equal' : (state === null ? 'Checking: ' : 'Lowest: ') + amp([...new Set(c.set.map(o => WHO[o]))]);
  });
  if (popKey && popKey.startsWith('warn-') && !$('s-notes-' + popKey.slice(5)).textContent) closeHelp();
}
function render() {
  S = SIMUI.settings();
  // Undo only lasts while nothing else has changed, wherever the change was made. The fee is kept either way.
  if (undo && undo.after && pack({ ...S, fee: START.fee }) !== undo.after) undo = null;
  if (cleared && cleared.after !== SIMUI.share()) dropUndo();
  refreshShare();
  $('s-reset').disabled = SIMUI.share() === START_CODE;                 // the view choice counts too
  const now = pack(S) + picked + (undo ? undo.k : '') + (note ? note.k + note.text : ''); if (now === drawn) return; drawn = now;
  document.documentElement.dataset.x = 'working';
  const cs = KINDS.map(k => compare(S, k)), scale = stepFor(cs);
  $('s-when').textContent = month(S.T);
  const sn = $('s-scale');
  sn.textContent = `Bars 0–${scale / 1e6}M BTC`;
  if (scale !== lastScale) { sn.classList.remove('s-flash'); void sn.offsetWidth; sn.classList.add('s-flash'); lastScale = scale; }
  const xs = cs.map(conclusion), sums = [];
  cs.forEach((c, i) => {
    const k = KINDS[i], x = xs[i], cls = x.tie ? ' tie' : c.all ? ' equal' : '';
    $('s-c' + k).className = 's-concl' + cls;
    $('s-c' + k).innerHTML = `<p class="s-eyebrow">${x.eyebrow}</p><p class="s-title${x.title.length > 28 ? ' long' : ''}">${x.title}</p><p class="${condClass(x.cond)}"><span>${x.cond}</span></p><p class="s-at">${x.at}</p><p class="s-margin">${x.margin}</p><p class="s-flag" data-xflag="${k}"></p>`;
    sums.push(`<div class="s-sum ${k}${cls}" data-xstate="${k}"><h3>${icon(k)}${HEAD[k][0]}</h3><div><p class="s-defn">${HEAD[k][1]}</p><p class="s-eyebrow">${x.eyebrow}</p><p class="s-title${x.title.length > 24 ? ' long' : ''}">${x.title}</p><p class="${condClass(x.cond)}"><span>${x.cond}</span></p><p class="s-at">${x.at}</p><p class="s-m">${x.margin}</p><p class="s-flag" data-xflag="${k}"></p></div></div>`);
    for (const li of home.querySelectorAll(`.s-card.${k} .s-row`)) {
      const o = li.dataset.so, inSet = c.set.includes(o) && !c.all;
      li.className = 's-row' + (inSet ? (c.tie ? ' close' : ' lead') : '');
      li.querySelector('.s-v').textContent = fmt(c.v[o]); li.dataset.v = c.v[o];
      li.querySelector('.s-fill').style.width = (100 * c.v[o] / scale) + '%';
    }
    $('s-rev-' + k).innerHTML = '';
  });
  $('s-sums').innerHTML = sums.join('');
  const pinHead = (c, i) => { const k = KINDS[i], cond = condition(c);
    return `<th scope="col" class="${k}"><span>${HEAD[k][0]}</span><b></b><em class="${condClass(cond)}"><span>${!cond ? '' : /^With strict/.test(cond) ? 'strict defaults' : /^With or without/.test(cond) ? 'with or without strict' : /^Without/.test(cond) ? 'no strict defaults' : / with strict/.test(cond) ? 'some strict defaults' : 'some without strict'}</span></em><i data-xflag="${k}"></i></th>`; };
  $('s-pin').innerHTML = `<table><thead><tr><th scope="col">${month(S.T)}<b>BTC at risk</b></th>${cs.map(pinHead).join('')}</tr></thead><tbody>${ORDER.map(o => `<tr><th scope="row">${strict(o) ? '&nbsp;&nbsp;' + SHORT[o] : SHORT[o]}</th>${cs.map((c, i) => `<td data-xstate="${KINDS[i]}" class="${c.set.includes(o) && !c.all ? (c.tie ? 'close' : 'lead') : ''}"><b>${fmt(c.v[o])}</b></td>`).join('')}</tr>`).join('')}</tbody></table>`;
  $('s-explain').textContent = explain(cs);
  const page = standing(); $('s-warn').hidden = !page.length; $('s-warn').textContent = page.join(' ');
  $('s-breakdown').innerHTML = `<div class="s-scroll"><table><thead><tr><th>Fast break</th><th>Not migrated</th><th>Migrated, still exposed</th><th>Total</th></tr></thead><tbody>${ORDER.map(o => { const r = result(S, o); return `<tr><td>${LABEL[o]}</td>${S.minBand === 0 ? `<td>${fmt(r.legB)}</td><td>${fmt(Math.max(0, r.bareB - r.safeB))}</td>` : '<td>–</td><td>–</td>'}<td>${fmt(cs[1].v[o])}</td></tr>`; }).join('')}</tbody></table></div>`;
  controls(); mark(); refreshHelp();
  const said = xs.map((x, i) => `${HEAD[KINDS[i]][0]}: ${x.eyebrow}, ${x.title}${x.cond ? ', ' + x.cond : ''}, ${x.at}. ${x.margin}`).join(' ');
  clearTimeout(timer); timer = setTimeout(() => later(said), 160);
}
// Finer-step warnings and reversal examples, once the slider rests
function later(said) {
  clearTimeout(timer);
  const r = check(); mark(); refreshShare(); refreshHelp();
  showReversals();
  advancedWarnings(r.shown);
  $('s-live').textContent = [announce, said, ...KINDS.map(k => r[k])].filter(Boolean).join(' ');   // a reset is announced first
  announce = '';
  document.documentElement.dataset.x = 'done';
}
function showReversals() {
  if (!$('s-revs').open) return;
  for (const k of KINDS) $('s-rev-' + k).innerHTML = (undo && undo.k === k ? undoHTML : '') + reversal(k);
}
$('s-revs').addEventListener('toggle', showReversals);
const advancedWarnings = texts => { $('x-warn').hidden = !texts.length; $('x-warn').innerHTML = texts.map(t => `<p>${t}</p>`).join(''); };

/* ---------- changes ---------- */
// Every change reads the shared settings first, so nothing changed elsewhere (a fee, say) is ever written back over.
function apply(fn, keepUndo, flash) { if (!keepUndo) undo = null; if (flash && lastValues) lastValues.flash = true; SIMUI.set(fn(SIMUI.settings())); drawn = ''; render(); }
// One committed input. If a limit applies, the value that was really set is shown with the reason.
function input(k, v) {
  const c = CTL[k], asked = v; let why = '';
  S = SIMUI.settings();
  const lo = k === 'bar' ? prefMin(S) : c[1], hi = k === 'refuse' ? refuseMax(S) : c[2];
  v = Math.max(lo, Math.min(hi, v));
  if (Math.abs(v - asked) > 1e-9) why = k === 'refuse' ? (asked > hi ? (!linked(S) && hi === 60 ? '60% is the fixed limit.' : `Above preference. Set to ${+v.toFixed(2)}%.`) : `Set to ${+v.toFixed(2)}%.`)
    : k === 'bar' && asked < lo ? (Number.isInteger(v) ? `Fixed refusal needs ${v}%.` : 'Fixed refusal sets this minimum.') : `Out of range. Set to ${+v.toFixed(2)}.`;
  note = null;
  apply(s => changed(s, k, v));
  if (why) { note = { k, text: why, at: pack(S) }; drawn = ''; render(); }
  return why;
}
function more(open) { $('s-adv').hidden = !open; $('s-more').setAttribute('aria-expanded', open); $('s-sign').textContent = open ? '−' : '+'; }
function fresh() { restored = ''; undo = null; note = null; drawn = ''; lastValues = null; }

/* Reset everything, with a short chance to take it back. The button and Undo sit in places that never move. */
let undoTimer = 0;
function dropUndo() { cleared = null; clearTimeout(undoTimer); const b = $('s-undo'); if (b) b.classList.remove('on'); }
function expireUndo() { if (document.activeElement === $('s-undo') || $('s-undo').matches(':hover')) undoTimer = setTimeout(expireUndo, 3000); else dropUndo(); }
function resetAll() {
  const before = { snap: SIMUI.snapshot(), picked, url: location.hash };
  fresh(); picked = 'start'; dropUndo(); $('reset').click(); $('msg').textContent = ''; try { if (location.hash.length > 1) location.hash = ''; } catch {} badLink([]); render();
  cleared = { ...before, after: SIMUI.share() }; $('s-undo').classList.add('on'); $('s-undo').focus({ preventScroll: true });
  announce = 'All assumptions reset. Undo is available.'; $('s-live').textContent = announce; undoTimer = setTimeout(expireUndo, 15000);
}
function undoReset() {
  const c = cleared; if (!c) return; dropUndo(); fresh(); picked = c.picked;
  SIMUI.restore(c.snap); try { history.replaceState(null, '', location.pathname + location.search + c.url); } catch {}
  render(); $('s-reset').focus({ preventScroll: true }); announce = 'Reset undone.'; $('s-live').textContent = announce;
}

/* ---------- info boxes. They float above the page, so opening one moves nothing ---------- */
const pop = document.createElement('div');
pop.id = 's-pop'; pop.hidden = true; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-modal', 'false');
pop.innerHTML = '<p id="s-poptext"></p><button type="button" id="s-popclose" aria-label="Close">×</button>';
home.append(pop);
let popKey = '', popButton = null, pinned = false, hoverTimer = 0;
const fine = matchMedia('(hover:hover) and (pointer:fine)');
function openHelp(b, pin) {
  clearTimeout(hoverTimer);
  if (popButton && popButton !== b) popButton.setAttribute('aria-expanded', 'false');
  popButton = b; popKey = b.dataset.xhelp; pinned = pin;
  (b.closest('dialog') || home).append(pop);
  $('s-poptext').textContent = help(popKey); pop.setAttribute('aria-label', b.getAttribute('aria-label'));
  pop.hidden = false; b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-controls', 's-pop'); place();
}
function closeHelp(refocus) {
  clearTimeout(hoverTimer); if (!popButton) return;
  const b = popButton; popButton = null; popKey = ''; pinned = false; pop.hidden = true; b.setAttribute('aria-expanded', 'false');
  if (refocus && b.isConnected) { quiet = true; b.focus({ preventScroll: true }); quiet = false; }
}
let quiet = false;
function place() {
  if (!popButton) return;
  if (!popButton.isConnected) { const again = home.querySelector(`[data-xhelp="${popKey}"]`); if (!again) return closeHelp(); popButton = again; again.setAttribute('aria-expanded', 'true'); }
  const b = popButton.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = innerHeight;
  if (!b.width || b.bottom < 0 || b.top > vh) return closeHelp();
  pop.style.width = Math.min(290, vw - 16) + 'px'; pop.style.maxHeight = '';
  const w = pop.offsetWidth, h = pop.offsetHeight, clampX = x => Math.max(8, Math.min(x, vw - w - 8));
  let left, top;
  if (phone.matches) {
    // above the label if that clears the pinned figures, otherwise below the control, so its slider stays free
    const inSheet = popButton.closest('dialog'), min = inSheet ? $('s-pin').getBoundingClientRect().bottom + 4 : 8, ctl = popButton.closest('.s-ctl');
    left = clampX(b.left - w / 2); top = b.top - h - 10;
    if (top < min) top = (ctl ? ctl.getBoundingClientRect().bottom : b.bottom) + 6;
    if (top + h > vh - 8) top = Math.max(min, vh - h - 8);
    pop.style.maxHeight = (vh - top - 8) + 'px';
  } else if (popButton.closest('#s-panel')) {
    left = clampX(panel.getBoundingClientRect().right + 8); top = Math.max(8, Math.min(b.top - 12, vh - h - 8));
  } else {
    left = clampX(b.right - w); top = b.bottom + 8; if (top + h > vh - 8) top = Math.max(8, b.top - h - 8);
  }
  pop.style.left = left + 'px'; pop.style.top = top + 'px';
}
function refreshHelp() { if (popButton) { $('s-poptext').textContent = help(popKey); place(); } }
const leave = () => { if (!pinned) { clearTimeout(hoverTimer); hoverTimer = setTimeout(() => closeHelp(), 220); } };
document.addEventListener('pointerover', e => {
  if (e.pointerType !== 'mouse' || !fine.matches) return;
  if (pop.contains(e.target)) return clearTimeout(hoverTimer);
  const b = e.target.closest('[data-xhelp]'); if (!b || (pinned && popButton !== b)) return;
  clearTimeout(hoverTimer); if (popButton !== b) openHelp(b, false);
});
document.addEventListener('pointerout', e => { if (e.pointerType === 'mouse' && (e.target.closest('[data-xhelp]') || pop.contains(e.target)) && !pop.contains(e.relatedTarget) && !(popButton && popButton.contains(e.relatedTarget))) leave(); });
document.addEventListener('focusin', e => { const b = e.target.closest?.('[data-xhelp]'); if (!quiet && b && b.matches(':focus-visible') && !pinned) openHelp(b, false); });
document.addEventListener('focusout', e => { if (!pinned && popButton && !pop.contains(e.relatedTarget) && e.relatedTarget !== popButton) leave(); });
document.addEventListener('pointerdown', e => { if (popButton && !pop.contains(e.target) && !e.target.closest('[data-xhelp]')) closeHelp(); }, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && popButton) { e.preventDefault(); e.stopImmediatePropagation(); closeHelp(true); } }, true);
document.addEventListener('scroll', e => { if (popButton && e.target !== pop) place(); }, true);
addEventListener('resize', place);

/* ---------- phones: the assumptions open in a bottom panel ---------- */
const phone = matchMedia('(max-width:860px)'), sheet = $('s-sheet'), panel = $('s-panel');
function openSheet() { closeHelp(); $('s-sheetbody').append(panel); sheet.showModal(); document.documentElement.classList.add('s-locked'); $('s-done').focus(); }
function closeSheet() { if (sheet.open) sheet.close(); }
sheet.addEventListener('close', () => { closeHelp(); $('s-slot').append(panel); document.documentElement.classList.remove('s-locked'); if (phone.matches && view === 'home') $('s-adjust').focus({ preventScroll: true }); });
sheet.addEventListener('click', e => { if (e.target === sheet) closeSheet(); });
phone.addEventListener('change', closeSheet);

/* ---------- views ---------- */
function show(v, target) {
  closeHelp(); closeSheet(); view = v; document.body.dataset.mode = v;
  all('[data-view]').forEach(e => e.hidden = e.dataset.view !== v);
  all('.x-modes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.xView === v));
  if (v !== 'home') SIMUI.rebuild();
  if (v === 'analysis') extras();
  else if ($('x-examples').dataset.state === 'working') { clearTimeout(extraTimer); extraSeen = ''; }   // drop a half-done sweep
  if (target === 'x-licences') $(target).open = true;
  requestAnimationFrame(() => {
    if (v === 'home') { scrollTo(0, 0); return; }
    const t = target ? $(target) : document.querySelector(`[data-view=${v}] h1`);
    target ? t.scrollIntoView() : scrollTo(0, 0); t.setAttribute('tabindex', '-1'); t.focus({ preventScroll: true });
  });
}

/* ---------- the two sections this interface adds to Advanced mode ---------- */
const EXAMPLE = { wallet: 'Wallet delay', bar: 'k1-only preference', refuse: 'Refusal of Waystone', hold: 'Refusal of Waystone', accept: 'Acceptance of strict defaults', backup: 'Usable backups', backupOrdinary: 'Usable backups, ordinary holders', backupPerm: 'Usable backups, permanent holdouts', T: 'Break date', vis: 'DoubleStone visibility', actD: 'DoubleStone activation' };
let extraTimer = 0, extraSeen = '';
function extras() {
  S = SIMUI.settings();
  const now = pack(S) + (undo ? undo.k : ''); if (now === extraSeen) return; extraSeen = now; clearTimeout(extraTimer);
  doubleStone();
  const box = $('x-examples'); box.dataset.state = 'working';
  const cs = KINDS.map(k => Object.assign(compare(S, k), { kind: k }));
  box.innerHTML = cs.map(c => `<div><h3>${c.kind === 'slow' ? 'Slow' : 'Fast'} break</h3><p class="soft sm">Now: ${say(c)}.</p>${undo && undo.k === c.kind ? undoHTML : ''}<ul id="x-ex-${c.kind}">${c.tie ? '<li class="soft">The result is too close to call, so there is no single lead to reverse.</li>' : ''}</ul></div>`).join('');
  // where the two backup rates differ each is tried on its own, so no example moves them together unannounced
  const keys = ['wallet', 'accept', 'T', 'vis', 'actD', 'refuse', 'bar', ...(S.backup === S.backupPerm ? ['backup'] : ['backupOrdinary', 'backupPerm'])];
  const jobs = cs.flatMap(c => c.tie || c.all ? [] : keys.map(key => [c, key]));
  const next = () => {                                               // one assumption per turn, so the page stays responsive
    const job = jobs.shift();
    if (!job) { for (const c of cs) { const u = $('x-ex-' + c.kind); if (!u.children.length) u.innerHTML = '<li class="soft">No single change to these assumptions reverses it.</li>'; } box.dataset.state = 'done'; return; }
    const [c, key] = job, x = nearest(key, c.kind, c);
    if (x) $('x-ex-' + c.kind).insertAdjacentHTML('beforeend', `<li><b>${EXAMPLE[key]}.</b> ${outcomeText(x.to)}. <button class="x-try" data-xtry="${key}:${x.v}" data-xk="${c.kind}">${action(x.q)}</button></li>`);
    extraTimer = setTimeout(next, 10);
  };
  extraTimer = setTimeout(next, 30);
}
function doubleStone() {
  const c = KINDS.map(k => compare(S, k));
  $('x-dbl-now').innerHTML = `<thead><tr><th>Option</th><th>Slow break</th><th>Fast break</th></tr></thead><tbody>${ORDER.map(o => `<tr><td>${LABEL[o]}</td>${c.map(x => `<td>${fmt(x.v[o])}</td>`).join('')}</tr>`).join('')}</tbody>`;
  const acts = [-3, -1, 0, 1, 3];
  $('x-dbl-grid').innerHTML = `<thead><tr><th>Visibility persuades</th>${acts.map(a => `<th>${a === 0 ? 'Same activation' : mo(Math.abs(a)) + (a > 0 ? ' later' : ' earlier')}</th>`).join('')}</tr></thead><tbody>${[0, 10, 20, 30, 50].map(v => `<tr><td>${v}%</td>${acts.map(a => {
    const q = { ...S, vis: v, actD: a }, d = result(q, 'HX').slowB + result(q, 'HX').stuckB - result(q, 'DX').slowB - result(q, 'DX').stuckB;
    return `<td>${Math.abs(d) < CENT ? 'Equal' : Math.abs(d) <= S.tie * 1000 ? `Tie, ${fmt(Math.abs(d))}` : `${d > 0 ? 'DoubleStone' : 'Hashstone'} ${fmt(Math.abs(d))} less`}${pairClass(q, 1) !== pairClass(q, 16) ? ' <span class="roughnote">(rough)</span>' : ''}</td>`; }).join('')}</tr>`).join('')}</tbody>`;
}

/* ---------- sharing. Works even where the address bar or clipboard can't be written ---------- */
const shareBox = $('x-sharebox'), shareBtn = $('x-share');
// The public address of the published simulator, set in app/src/config.json. A private development address is never used in a post.
function publicURL() {
  try {
    const u = new URL(document.querySelector('meta[name=public-url]').content);
    return u.protocol === 'https:' && !/(^|\.)(replit\.dev|repl\.co|replit\.com|localhost)$|^[\d.]+$|^\[/.test(u.hostname) ? u.href.split('#')[0] : '';
  } catch { return ''; }
}
// X counts most Latin text and punctuation as 1, other characters and emoji as 2, and any link as 23
const weight = t => [...t].reduce((n, ch) => { const c = ch.codePointAt(0); return n + (c <= 4351 || (c >= 8192 && c <= 8205) || (c >= 8208 && c <= 8223) || (c >= 8242 && c <= 8247) ? 1 : 2); }, 0);
const roughBreaks = s => new Set(warnings(s).filter(z => z.compared === 'all five options').map(z => z.break));
function postResult(c) {
  if (c.all) return 'all five options equal';
  const cond = condition(c).replace(' wallet defaults', ' defaults'), own = /^With (strict|or)/.test(cond);
  return `${c.tie ? 'too close to call: ' : ''}${naming(c.set).title}${!cond ? '' : own ? ' ' + cond[0].toLowerCase() + cond.slice(1) : ` (${cond})`}`;
}
function postText(s, link) {
  const rough = roughBreaks(s), res = KINDS.map(k => postResult(compare(s, k)));
  const lines = KINDS.map((k, i) => `${HEAD[k][0]} — ${res[i]}${rough.has(k) ? ' (rough)' : ''}`);
  if (rough.size) lines.push('Rough: depends on the model’s time step.');
  if (!people(s).ok) lines.push('Note: not a possible scenario.');
  if (s.minBand) lines.push('Larger coins only.');
  const make = (ask, when, call, ls) => [ask, when, ls.join('\n'), link ? `${call}${link}` : ''].filter(Boolean).join('\n\n');
  const Q = 'Which Bitcoin upgrade leaves the least BTC at risk?', long = `If k1 breaks in ${month(s.T)}, under my assumptions:`, short = `k1 breaks ${month(s.T)}, my assumptions:`;
  const compact = lines.map(l => l.replace(/Hashstone & DoubleStone/g, 'Hashstone/DoubleStone').replace(/with strict defaults/g, '+ strict').replace(/with or without strict defaults/g, '± strict'));
  const tries = [[Q, long, 'Change my assumptions and see what happens 👇\n\n', lines], [Q, long, 'Try your own 👇\n', lines], [Q, short, '', lines], [Q, short, '', compact], ['Least BTC at risk?', short, '', compact]];
  const fits = t => weight(link ? t.replace(link, 'x'.repeat(23)) : t) <= 280;
  for (const x of tries) { const t = make(...x); if (fits(t)) return t; }
  return make('Least BTC at risk?', short, '', KINDS.map((k, i) => `${HEAD[k][0]} — ${res[i].startsWith('too close') ? 'too close to call' : res[i]}${rough.has(k) ? ' (rough)' : ''}`));
}
// The link to what is on screen now. Null if the reviewed decoder wouldn't give these settings back.
function buildLink() {
  SIMUI.flush();
  const s = SIMUI.settings(), lost = unusable(s);
  if (lost.length) return { lost };
  const code = SIMUI.share(), pub = publicURL();
  return { code, pub, url: (pub || location.href.split('#')[0]) + '#' + code };
}
const lostText = lost => `These settings can’t be saved in a link: ${lost.join(', ')} is outside what this version can read.`;
const composer = link => 'https://x.com/intent/post?text=' + encodeURIComponent(postText(SIMUI.settings(), link));
let shown = '';
// Opening or updating the panel only fills it in: no clipboard, no navigation, no request
function refreshShare() {
  if (shareBox.hidden) return;
  const l = buildLink(), url = l.url || '';
  if (url !== shown) { $('x-shared').textContent = ''; shown = url; }
  $('x-url').value = url; $('x-copyurl').disabled = !url;
  if (l.lost) $('x-shared').textContent = lostText(l.lost);
  $('x-private').hidden = !!l.pub;
  $('x-post').disabled = !(l.pub && url); $('x-nolink').hidden = !$('x-post').disabled;
}
async function copyURL() {
  const l = buildLink(); refreshShare();
  if (!l.url) return;
  try { await navigator.clipboard.writeText(l.url); $('x-shared').textContent = 'Link copied.'; }
  catch { $('x-url').focus(); $('x-url').select(); $('x-shared').textContent = 'Copying was blocked. Select the link above and copy it.'; }
}
function postX() {
  const l = buildLink(); if (!l.pub || !l.url) return refreshShare();
  window.open(composer(l.url), '_blank', 'noopener,noreferrer');
}
function share(open) {
  shareBox.hidden = !open; shareBtn.setAttribute('aria-expanded', open);
  if (!open) return;
  shown = ''; $('x-shared').textContent = ''; refreshShare(); $('x-url').focus(); $('x-url').select();
}
addEventListener('input', () => setTimeout(refreshShare));

/* A link holding something this version can't use is never presented as if it had opened faithfully */
function linkProblems(hash) {
  const parts = hash.replace(/^#/, '').split('-'), u = unpack(hash); if (!u?.S) return [];
  const out = [];
  for (let i = 1; i < parts.length; i += 2) {
    const k = parts[i], raw = parts[i + 1];
    if (k === 'dbl') continue;                                            // a retired setting that older links carry
    if (k in RANGE) { const v = unword(raw ?? ''); if (u.S[k] !== v) out.push(`${k} = ${typeof v === 'number' ? v : raw ?? '(missing)'} (allowed ${RANGE[k][0]} to ${RANGE[k][1]})`); }
    else if (k in MODES) { if (u.S[k] !== raw) out.push(`${k} = ${raw}`); }
    else if (!(k in VIEW)) out.push(`unknown setting “${k}”`);
  }
  return out;
}
function badLink(list) {
  $('x-badlink').hidden = !list.length;
  $('x-badtext').textContent = list.length ? `This link could not be opened as sent. Rejected: ${list.join('; ')}. The starting value is used instead, so these are not the sender’s results.` : '';
}
// Fees outside the reviewed range are refused instead of being saved as zero
const fee = $('fee'), feeOK = () => { const v = parseFloat(fee.value); return v >= 0 && v <= 5000; };
let feeBefore = null;
const feeNote = document.createElement('p'); feeNote.id = 'x-feenote'; feeNote.setAttribute('role', 'status'); (fee.closest('label') || fee).after(feeNote);
fee.addEventListener('focus', () => feeBefore = SIMUI.settings().fee);
fee.addEventListener('input', e => { if (!feeOK()) e.stopPropagation(); else feeNote.textContent = ''; });
fee.addEventListener('change', () => {
  if (feeOK()) return;
  const keep = feeBefore ?? SIMUI.settings().fee;
  feeNote.textContent = `${fee.value ? `${fee.value} isn’t` : 'That isn’t'} a fee from 0 to 5000 sat/vB. It stays at ${keep}.`;
  fee.value = keep; SIMUI.set({ ...SIMUI.settings(), fee: keep });
});
// Exports are refused, with the reason, if the settings in them couldn't be read back
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || !(['csv', 'json', 'copy', 'link'].includes(b.id) || b.dataset.xRun)) return;
  SIMUI.flush(); const lost = unusable(SIMUI.settings());
  if (lost.length) { e.stopImmediatePropagation(); $('msg').textContent = lostText(lost); }
}, true);
// The five-option summary added to "Copy a summary", after the reviewed comparison
function summary() {
  S = SIMUI.settings(); const r = check(), out = ['', `All five options if k1 breaks in ${month(S.T)}, BTC at risk (interface ${INTERFACE}). Illustrative assumptions, not a forecast.`];
  for (const k of KINDS) {
    const c = compare(S, k), x = conclusion(c);
    out.push(`${HEAD[k][0]}: ${r.unsettled[k] && !c.all ? 'Not settled. ' : ''}${x.eyebrow}: ${x.title}${x.cond ? `, ${x.cond[0].toLowerCase()}${x.cond.slice(1)}` : ''}, ${x.at}. ${x.margin}`);
    for (const o of ORDER) out.push(`  ${LABEL[o]}: ${fmt(c.v[o])}`);
    if (r[k]) out.push(`  Warning: ${r[k]}`);
  }
  out.push('The address flag uses DoubleStone’s results as a proxy.');
  return out;
}

/* ---------- events. The reviewed code's own click handler runs first ---------- */
addEventListener('hashchange', () => { if (location.hash.length > 1) badLink(linkProblems(location.hash)); if (SIMUI.share() === location.hash.slice(1) && pack(SIMUI.settings()) === pack(S)) return; fresh(); picked = null; render(); });
home.addEventListener('input', e => { const k = e.target.dataset.xs; if (k && e.target.type === 'range') input(k, +e.target.value); });
home.addEventListener('change', e => {
  if (e.target.id === 's-scenario') { const id = e.target.value; fresh(); lastValues = { v: values(), flash: true }; picked = id; if (id === 'labels') more(true); apply(s => presetState(id, s)); return; }
  const k = e.target.dataset.xs; if (!k || e.target.type === 'range') return;
  const v = parseFloat(e.target.value);
  if (Number.isFinite(v)) input(k, CTL[k][3] ? v : Math.round(v)); else { drawn = ''; e.target.blur(); render(); return; }
  if (e.target.type === 'number') {
    const applied = k === 'refuse' ? refusing(S) : k === 'bar' ? S.bM : Math.max(0, Math.min(100, v));
    e.target.value = inputPercent(k, applied, false);
  }
});
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !shareBox.hidden) { share(false); shareBtn.focus(); } });
document.addEventListener('click', e => {
  if (!shareBox.hidden && !e.target.closest('.x-top') && !e.target.closest('#s-controls, #s-scenario, .s-scen')) share(false);
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.sc !== undefined) { fresh(); picked = null; render(); }                                       // a named scenario, already loaded by the reviewed code
  else if (d.xView) { show(d.xView, d.xTarget); render(); }
  else if (b.id === 'reset') { fresh(); picked = 'start'; badLink([]); setTimeout(render); }           // Reset everything, in Advanced mode
  else if (b.id === 's-reset') resetAll();
  else if (b.id === 's-undo') undoReset();
  else if (b.id === 's-popclose') closeHelp(true);
  else if (b.id === 'x-dismiss') badLink([]);
  else if (b.id === 'x-post') postX();
  else if (b.id === 's-restore') { const id = picked; fresh(); lastValues = { v: values(), flash: true }; picked = id; apply(s => presetState(id, s)); }
  else if (b.id === 's-more') more($('s-adv').hidden);
  else if (b.id === 's-adjust') openSheet();
  else if (b.id === 's-done') closeSheet();
  else if (b.id === 's-simple') { apply(s => ({ ...s, xW: 0, xH: 0 })); $('s-r-wallet').focus({ preventScroll: true }); }
  else if (b.id === 's-separate') { apply(toFixedMode); $('s-r-refuse').focus({ preventScroll: true }); }
  else if (d.xhelp) { if (popButton === b && pinned) closeHelp(e.detail === 0); else { openHelp(b, true); if (e.detail === 0) $('s-popclose').focus({ preventScroll: true }); } }
  else if (d.xRun) $(d.xRun).click();
  else if (b === shareBtn) share(shareBox.hidden);
  else if (b.id === 'x-copyurl') copyURL();
  else if (b.id === 'x-closeshare') { share(false); shareBtn.focus(); }
  else if (d.xtry) {
    const [key, v] = d.xtry.split(':'), k = d.xk; S = SIMUI.settings(); undo = { S, k };
    apply(s => changed(s, key, +v), true, true); undo.after = pack({ ...SIMUI.settings(), fee: START.fee }); drawn = ''; render(); later('Change applied.');
    if (view === 'analysis') { extraSeen = ''; extras(); }
    (view === 'analysis' ? $('x-examples') : $('s-rev-' + k)).querySelector('[data-xundo]')?.focus({ preventScroll: true });
  }
  else if (d.xundo !== undefined && undo) { const back = undo.S, k = undo.k; apply(s => ({ ...back, fee: s.fee }), false, true); later('Change undone.'); if (view === 'analysis') { extraSeen = ''; extras(); } else $('s-rev-' + k).querySelector('button')?.focus({ preventScroll: true }); }
  else if (d.xJump) $(d.xJump).scrollIntoView();
  else if (d.xRead) {
    const doc = $('x-doc'), open = b.getAttribute('aria-expanded') !== 'true';
    all('[data-x-read]').forEach(x => x.setAttribute('aria-expanded', 'false'));
    b.setAttribute('aria-expanded', open); doc.hidden = !open; doc.textContent = open ? $(d.xRead).textContent : '';
  }
  else if (d.xSave) {
    // The builder adds exactly one line break before each executable payload.
    // The downloadable sources must match the reviewed files byte for byte.
    const raw = $(d.xSave).textContent;
    const payload = ['model', 'state', 'checks-code'].includes(d.xSave) ? raw.slice(1) : raw;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([payload], { type: 'text/plain' }));
    a.download = d.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }
});

/* messages from the reviewed code (copied, saved, older link), shown wherever you are */
let toastTimer = 0;
const toast = () => { const t = $('msg').textContent; if (!t) return; $('x-toast').textContent = t; clearTimeout(toastTimer); toastTimer = setTimeout(() => { $('x-toast').textContent = ''; $('msg').textContent = ''; }, 6000); };
new MutationObserver(toast).observe($('msg'), { childList: true, characterData: true, subtree: true });

window.SIMHOME = { version: INTERFACE, summary, post: link => postText(SIMUI.settings(), link), weight, warnings: () => warnings(SIMUI.settings()), copyWarnings: () => { S = SIMUI.settings(); return check().shown; }, presets: PRESETS.map(p => [p[0], p[1], p[3]]) };
window.SIMHOOK = () => { render(); if (view === 'analysis') extras(); };                             // the reviewed page redrew
if (hiddenChanges(S).some(k => ['vis', 'actD'].includes(k))) more(true);
badLink(location.hash.length > 1 ? linkProblems(location.hash) : []);
document.body.dataset.mode = 'home'; all('.x-modes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.xView === 'home'));
render(); toast();
})();

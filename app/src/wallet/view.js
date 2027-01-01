// The wallet-strategy page. It draws what core.js calculates and holds the only settings object of this page.
(() => {
'use strict';
if (window.LEGACY_LINK) return;                       // an old link is on its way to the original comparison: write and count nothing
const M = WALLET({ sim, START, pool, people, dates, coverage, CENT });
const { FIELDS, DEFAULTS, STRATEGIES, METRICS, PRESETS } = M;
const STORE = 'bitcoin-migration-wallet-v1';
const $ = id => document.getElementById(id), all = s => [...document.querySelectorAll(s)], home = $('home');
const IDS = STRATEGIES.map(s => s.id);

/* ---------- words and numbers ---------- */
const MON = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const month = m => `${MON[(11 + m) % 12]} ${2026 + Math.floor((11 + m) / 12)}`;
const mo = n => `${n} month${n === 1 ? '' : 's'}`;
const whole = x => (Math.round(x) || 0).toLocaleString('en');     // never “-0”
const fmt = x => Math.abs(x) < 1e-8 ? '0' : x < 5000 ? '<0.01M' : (x / 1e6).toFixed(2) + 'M';
const about = x => x >= 999500 ? `${(x / 1e6).toFixed(2)}M` : x >= 1000 ? `${Math.round(x / 1000)}k` : whole(x);
const pct = x => `${+x.toFixed(1)}%`;
// (unit is left off where the sentence says BTC itself)
const figure = (x, unit = ' BTC') => `<span title="${whole(x)} BTC"><span aria-hidden="true">${fmt(x)}</span><span class="s-sr">${whole(x)}${unit}</span></span>`;
const size = M.size;

/* ---------- state ---------- */
let state = { ...DEFAULTS }, cleared = null, runs = null, finer = null, fineRuns = null, finerKey = '', finerTimer = 0, undoTimer = 0, preset = 'start';
const presetOf = w => PRESETS.find(p => M.pack({ ...DEFAULTS, ...p[3] }) === M.pack(w))?.[0];
function badLink(text) { $('x-badlink').hidden = !text; $('x-badtext').textContent = text || ''; }
// Applies a wallet link. False if the address holds no wallet link.
function openLink() {
  const u = M.unpack(location.hash);
  if (!u) return false;
  if (u.version) { badLink(`This link uses settings format wallet-v${u.version}, which this page can’t read. The settings shown are not the sender’s.`); return false; }
  badLink(u.rejected.length ? `This link could not be opened as sent. Rejected: ${u.rejected.join('; ')}. The starting value is used instead, so these are not the sender’s results.` : '');
  state = u.state; return true;
}
function restore() {
  if (openLink()) return;
  try {
    const u = M.unpack(localStorage.getItem(STORE));
    if (u?.state) { state = u.state; if (u.rejected.length) badLink(`Some saved settings could not be restored: ${u.rejected.join('; ')}. The starting value is used instead.`); }
  } catch {}
}
const remember = () => { try { localStorage.setItem(STORE, M.pack(state)); } catch {} };
// A change made here replaces whatever link is in the address, so a refresh keeps the change
function dropLink() { if (/^#wallet-/.test(location.hash)) try { history.replaceState(history.state, '', location.pathname + location.search); } catch {} }
function set(next, keepUndo) {
  state = M.clean(next); if(state.barePct!=null) state.bareX=1; if (!keepUndo) dropUndo();
  dropLink(); badLink(''); remember(); render();
}

/* ---------- controls ---------- */
const CTL = {
  ready: ['Wallet launch', 'select'], T: ['If k1 fails in', 'month'], half: ['Migration speed', 'select'],
  cover: ['Strong default coverage', '%'], backup: ['Usable fallback coverage', '%'],
  extra: ['B · Extra release delay', 'select'], delay: ['C · Wait for defaults', 'select'],
  bare: ['Initial bare-k1 preference', '%'], accept: ['Default acceptance', '%'], act: ['Upgrade activation', 'select'],
  hold: ['Initial resistance', '%'], later: ['Later upgrades per year', '%'], barePct: ['New bare-k1 key exposure', '%'], block: ['Available block space', '%']
};
const OPTION = {
  ready: v => month(state.act + v), T: v => month(v), half: v => `Half in ${mo(v)}`, extra: v => v === 0 ? 'No delay' : mo(v), delay: v => v === 0 ? 'At launch' : mo(v), act: v => month(v)
};
const HELP = {
  ready: 'A hypothetical date: nobody knows when compatible wallets will launch. It is activation plus 0 to 30 months, and wallets for both kinds of key arrive together. If activation moves, the launch moves with it. B can also delay its whole release.',
  T: 'A hypothetical date on which k1 becomes insecure. Nobody knows whether or when this will happen. Month 0 is December 2026.',
  half: 'Once suitable wallets exist, half of the remaining willing and able BTC seeks to move in this many months. Fewer months means faster. It is an assumption, not a measurement of past upgrades.',
  cover: 'The share of eligible BTC whose wallet offers stronger keys as the default. It is not a count of wallet products. It starts at 65% and applies to B and C.',
  backup: 'Of the BTC that moved and kept a bare-k1 path with a hidden key, what share has a stronger spending path the owner can use at the chosen date? The starting 90% is illustrative. Try the ‘60% usable fallbacks’ scenario. This is a second spending path, not ordinary seed recovery. It cannot remove exposure from a bare-k1 key that is already public.',
  extra: 'Applies to B only. Additional testing or agreement on defaults could hold up the whole release, including support for both kinds of key, which launch together. This is a hypothetical cost.',
  delay: 'Applies to C only. Both kinds of key launch together on the common schedule. Only the default is delayed, not the release.',
  bare: 'The share of BTC whose owners would initially choose bare k1, before any default influences them. A lets owners choose. It does not preselect bare k1.',
  accept: 'Among those eligible and reached by a default, the share who keep it. At the starting settings 90% of those reached accept, equivalent to 58.5% (65% × 90%) of the flexible group initially preferring bare k1. That group starts at 15% of the pool, so this is not 58.5% of all users.',
  act: 'A hypothetical date on which Bitcoin’s network rules change. The same in all three strategies. Changing it shifts every launch by the same number of months.',
  hold: 'The share of BTC preferring bare k1 whose owners resist stronger keys, so a default does not move them. Half later reconsider.',
  later: 'An annual rate, applied to eligible flexible bare-k1 balances: those whose owners prefer bare k1 but are open to stronger keys, including resisters who have reconsidered.',
  barePct: 'Of the BTC that moved and kept bare k1, what percentage has its k1 public key exposed? This may include disclosure outside the blockchain. The starting estimate uses the rate on older addresses as a proxy.',
  block: 'The share of Bitcoin’s block space available for moving coins.'
};
// The one explanation with a heading and emphasis. Fixed text, so it is safe to set as markup.
const POOL_HELP = '<strong>Why 18.09M BTC?</strong>\n\nBitcoin’s maximum supply is <b>21M BTC</b>. At our 6 December 2026 snapshot, approximately <b>20.12M BTC</b> had been mined, with <b>0.88M</b> still to come.\n\nWe exclude <b>0.01M BTC</b> in very small outputs and <b>2.02M BTC</b> assumed never to move, leaving <b>18.09M BTC</b> to model.\n\nThe excluded <b>2.02M BTC</b> remains exposed under every strategy.';
const infoButton = (k, name) => `<button type="button" class="s-q" data-xhelp="${k}" aria-expanded="false" aria-haspopup="dialog" aria-label="About ${name}">i</button>`;
function control(k) {
  const [label, kind] = CTL[k], [lo, hi, step] = FIELDS[k];
  const values = Array.from({ length: Math.round((hi - lo) / (kind === 'select' && k === 'half' ? step : 1)) + 1 }, (_, i) => lo + i * (k === 'half' ? step : 1));
  const box = kind === 'month' || kind === 'select'
    ? `<select id="s-n-${k}" data-xs="${k}" aria-label="${label}, value">${values.map(v => `<option value="${v}">${k === 'ready' ? v : OPTION[k](v)}</option>`).join('')}</select>`
    : `<input type="number" id="s-n-${k}" data-xs="${k}" min="${lo}" max="${hi}" step="any" aria-label="${label}, ${kind === '×' ? 'multiplier' : 'percent'}"><span aria-hidden="true">${kind}</span>`;
  return `<div class="s-ctl${kind === 'select' || kind === 'month' ? ' w-pick' : ''}" id="s-c-${k}"><div class="s-top"><span class="s-lab"><label for="s-r-${k}">${label}</label>${infoButton(k, label)}</span><span class="s-val">${box}</span></div>
  <input type="range" id="s-r-${k}" data-xs="${k}" min="${lo}" max="${hi}" step="${step}" autocomplete="off" aria-describedby="s-s-${k}"><p class="s-hint s-status" id="s-s-${k}"></p><p class="v-err" id="v-err-${k}" role="alert" hidden></p></div>`;
}
$('s-controls').innerHTML = M.MAIN.map(control).join('');
$('v-timing').innerHTML = M.TIMING.map(control).join('');
$('s-adv').innerHTML = M.MORE.map(control).join('') + '<p class="s-hint s-advfoot">The other fixed assumptions are listed under How it works.</p>';
$('s-scenario').innerHTML = PRESETS.map(p => `<option value="${p[0]}">${p[1]}</option>`).join('') + '<option value="custom" disabled>Custom settings</option>';

const launches = () => { const a = M.timing(state, 'A'), b = M.timing(state, 'B'), c = M.timing(state, 'C'); return { act: a.activation, a: a.wallets, b: b.wallets, c: c.defaults }; };
function windowText() {
  const L = launches(), left = state.T - L.a;
  if (left < 0) return 'Before wallets launch.';
  if (left === 0) return 'Same month as launch. The first moves count next month.';
  if (!state.extra) return `${mo(left)} to migrate.`;
  const b = state.T - L.b;
  return `Time to migrate: A and C ${mo(left)}, B ${b > 0 ? mo(b) : 'none'}.`;
}
const displaySetting=k=>k==='barePct'&&state.barePct==null ? +(100*pool(START).rate*state.bareX).toFixed(2):state[k];
function controls() {
  const L = launches();
  for (const o of $('s-n-ready').options) o.textContent = OPTION.ready(+o.value);
  for (const k in CTL) {
    const v = displaySetting(k), r = $('s-r-' + k), n = $('s-n-' + k);
    r.step = Math.abs(v / FIELDS[k][2] - Math.round(v / FIELDS[k][2])) < 1e-9 ? FIELDS[k][2] : 'any';    // a value from a link is never snapped
    r.value = v;
    if (n.tagName === 'SELECT') {
      // a half-life from a link that isn't a half month gets its own option, so the field is never blank
      const extra = n.querySelector('[data-added]'); if (extra && +extra.value !== v) extra.remove();
      if (![...n.options].some(o => +o.value === v)) { const o = new Option(OPTION[k](v), v); o.dataset.added = ''; n.insertBefore(o, [...n.options].find(x => +x.value > v) || null); }
      n.value = v;
    } else if (n !== document.activeElement) n.value = v;
    r.setAttribute('aria-valuetext', OPTION[k] ? OPTION[k](v) : CTL[k][1] === '×' ? `${+v.toFixed(2)} times` : `${+v.toFixed(2)}%`);
  }
  const S = M.settings(state, 'A'), strong = +(100 - 100 * people(S).pref / pool(S).V).toFixed(2);
  const status = {
    ready: `${state.ready ? `${mo(state.ready)} after activation` : 'At activation'} in ${month(L.act)}.${state.extra ? ` B launches in ${month(L.b)}.` : ''}`,
    T: windowText(), half: 'Fewer months means faster. Limited block space can slow the move.',
    cover: `Wallets preselect stronger keys for ${state.cover}% of eligible BTC. At ${state.accept}% acceptance, ${+(state.cover * state.accept / 100).toFixed(2)}% of the flexible group initially preferring bare k1 switches.`,
    backup: state.barePct===100?'All new bare-k1 keys are exposed. A fallback cannot reduce the exposure shown while that path remains available.':'Only affects fast exposure on moved bare-k1 BTC with hidden keys.',
    extra: `B’s launch: ${month(L.b)}.`, delay: `C’s default: ${month(L.c)}.`,
    bare: `Owners of ${strong}% of modelled BTC initially prefer stronger keys.`,
    accept: 'Share of those reached who accept the stronger default.', act: 'Changing this shifts every launch by the same number of months.',
    hold: 'Among those initially preferring bare k1. Half later reconsider.', later: 'Share of eligible flexible bare-k1 balances upgrading each year.',
    barePct: state.barePct==null ? (state.bareX===1?'About 19.86%, based on older addresses.':'Imported rate, shown rounded.') : 'Applies to migrated BTC that kept bare k1.', block: ''
  };
  for (const k in CTL) $('s-s-' + k).textContent = status[k];
  const id = presetOf(state), changed = list => list.filter(k => state[k] !== DEFAULTS[k]||(k==='barePct'&&state.bareX!==1)).length;
  if (id) preset = id;
  $('s-scenario').value = id || 'custom';
  $('s-desc').textContent = id ? PRESETS.find(p => p[0] === id)[2] : 'Your own combination of assumptions.';
  for (const [list, e] of [[M.MORE, $('s-hidden')], [M.TIMING, $('v-tm-changed')]]) { const n = changed(list); e.hidden = !n; e.textContent = `${n} changed`; }
  $('v-tmini').textContent = `B launches ${state.extra ? `${mo(state.extra)} late` : 'on time'}. C adds defaults ${state.delay ? `after ${mo(state.delay)}` : 'at launch'}.`;
  $('s-reset').disabled = M.pack(state) === M.pack(DEFAULTS);
}

/* ---------- results ---------- */
const record = id => runs[id][state.T];
const records = () => Object.fromEntries(IDS.map(id => [id, record(id)]));
const fineNow = () => finerKey === M.pack(state) ? fineRuns : null;
const sharePct = (x, y) => { const v = 100 * x / y; return v > 99.95 && y - x > M.CENT ? '>99.9%' : v < .05 && x > M.CENT ? '<0.1%' : `${+v.toFixed(1)}%`; };
const set_ = (id, text) => { $(id).textContent = text; };

let activeResult = null;
const lessMore = (v) => v < 0 ? 'less' : 'more';
const count = x => size(Math.abs(x)).replace(/^under 1$/, '<1');
function summaryResult() {
  const fine = fineNow(), {A,B,C} = records();
  const s = M.story(state,{A,B,C},fine);
  const F=METRICS.fast.value, a=F(A), b=F(B), d=b-a, delay=state.extra;
  const late=delay?' · '+mo(delay)+' later':'';
  const display = (tone,num,direction,label,why,extra='') => ({tone,num,direction,label,why,extra});
  const focus = delay ? '<strong>Strong defaults (B)</strong> vs <strong>no strong defaults (A)</strong>. B launches <b>'+mo(delay)+' later</b>.' :
    '<strong>Strong defaults from launch</strong> (B) vs <strong>no strong defaults</strong> (A)';
  const where=()=>{
    if (b<M.CENT) return 'No fast-break exposure remains under B.';
    const split=M.split(B), old=split.old>=split.moved, q=old?split.old:split.moved;
    if(Math.abs(split.old-split.moved)<M.CENT)return 'Exposure under B is split equally between old and moved bitcoin.';
    const p=M.portion(q,b);
    return '<b>'+p[0].toUpperCase()+p.slice(1)+'</b> of B’s remaining exposure '+(old?'is on old addresses.':'is on bitcoin that moved but kept bare k1.');
  };
  // A slow-break sentence is shown only once the finer calculation gives the same result
  const slow=B.slowB-A.slowB;
  const slowChecked=sentence=>!fine?'Checking the slow-break comparison at finer time steps…':
    M.classify(fine.B.slowB-fine.A.slowB)!==M.classify(slow)?'The slow-break comparison changes at finer time steps. See the table below.':sentence;
  const sub=s.sub.replace(/In a slow break B leaves .*$/,slowChecked);
  if(s.kind==='pre-launch')return display('idle','No moves','By this date','Wallet defaults have had no effect yet.',s.sub);
  if(s.kind==='rough'){
    const fineD=F(fine.B)-F(fine.A);
    const v=n=>Math.abs(n)<M.CENT?'same amount':(Math.abs(n)<1?'under 1':whole(Math.abs(n)))+' BTC '+lessMore(n);
    return display('check','Check','Time steps','The comparison changes at finer time steps.',
      'B vs A'+late+' · '+v(d)+' with monthly steps, '+v(fineD)+' at 16 steps per month.');
  }
  if(s.kind==='tie') return display('tie','≈ Tie','Within 50k BTC','Fast-break exposure is similar under B and A.',sub);
  if(s.kind==='equal') return display('idle','Equal','0 BTC difference',s.head,sub);
  const pct=a>M.CENT?100*Math.abs(d)/a:null;
  let amount=pct===null?'':pct<.5?'<1%':pct>=99.5&&pct<100&&b>=M.CENT?'>99%':Math.round(pct).toLocaleString('en')+'%';
  if(d>0&&pct>999.49)amount='';
  const opposite=Math.sign(d)!==Math.sign(slow)&&Math.abs(slow)>M.TIE;
  const why=opposite ? slowChecked('In a slow break, B leaves <b>'+size(Math.abs(slow))+' BTC '+lessMore(slow)+'</b> exposed than A.') : where();
  return display(d<0?'less':'more',amount||count(d),(amount?count(d)+' BTC ':'BTC ')+lessMore(d),focus,why);
}
function badge(r){
 const arrow=r.tone==='less'?'↓':r.tone==='more'?'↑':'';
 const main=r.num.replace('<','&lt;').replace('>','&gt;');
 const dense=!arrow||r.num.length>4;
 return '<div class="res-stat'+(dense?' compact':'')+'" data-tone="'+r.tone+'"><b>'+(arrow?'<span class="arr" aria-hidden="true">'+arrow+'</span>':'')+main+'</b><span>'+r.direction.replace('<','&lt;')+'</span></div>';
}
function paceQuestion(){
 const el=$('sp-jump');
 if(!el)return;
 const q=activeResult?.tone==='less'?'Could slower migration erase B’s advantage?':'What if people migrate more slowly under B?';
 if(el.textContent!==q)el.textContent=q;
}
function takeaway(){
 const box=$('v-take'), r=summaryResult(); activeResult=r;
 set_('v-snapshot',month(state.T)+' · '+fmt(record('A').allB)+' BTC pool');
 const str=badge(r)+'<div class="res-words"><p id="v-line">'+r.label+'</p><p id="v-sub">'+r.why+'</p></div>';
 if(box.dataset.key!==str) {box.dataset.key=str; box.innerHTML=str;}
 box.dataset.kind=r.tone; paceQuestion();
}
function moveLine(r, label) {
  return `<div class="w-pace">${label ? `<p class="w-group">${label}</p>` : ''}<div class="w-scale" aria-hidden="true"><i style="width:${Math.min(100, 100 * r.movB / r.allB)}%"></i></div>
    <p class="w-between" data-moved="${r.movB}" data-old="${r.legB}"><span><strong>${sharePct(r.movB, r.allB)} <span class="w-label">moved</span></strong><span class="w-wide"> · ${figure(r.movB, '')} BTC</span></span><span><b>${figure(r.legB, '')} BTC</b> on old addresses</span></p></div>`;
}
function progress() {
  const L = launches(), T = state.T, b = record('B');
  const congested = IDS.some(id => record(id).peak >= state.block / 100 - 1e-8);
  const pace = `Half the remaining eligible BTC ${congested ? 'seeks to move' : 'moves'} every <b>${mo(state.half)}</b>.${congested ? ' Block space limits how much moves.' : ''}`;
  const before = T < L.a ? `Wallet launch is ${month(L.a)}. Failure comes first, so no BTC has moved.` : `Wallets launch this month, ${month(L.a)}. The first moves count next month.`;
  const budget = m => T < m ? 'not launched by then' : T === m ? 'just launched, first moves count next month' : `${mo(T - m)} to migrate`;
  $('v-timeframe').innerHTML = T <= L.a ? `${before} ${pace}` : state.extra ? pace : `<strong>${mo(T - L.a)}</strong> to migrate from <b>${month(L.a)}</b>. ${pace}`;
  $('v-progress').innerHTML = state.extra
    ? moveLine(record('A'), `A and C · ${month(L.a)} · ${budget(L.a)}`) + moveLine(b, `B · ${month(L.b)} · ${budget(L.b)}`)
    : moveLine(record('A'), '');
  $('v-timeframe').insertAdjacentHTML('beforeend',' <span class="shared-pace">The main comparison assumes the same pace after launch. <a id="sp-jump" href="#s-revs">What if people migrate more slowly under B?</a></span>'); paceQuestion();
  const e = $('v-bridge');
  e.hidden = b.movB < M.CENT;
  e.innerHTML = b.bareB < M.CENT ? 'Under B, the BTC that moved has no k1-only path left.' : b.strongB < M.CENT ? 'Under B, every moved coin still has a k1-only spending path.'
    : `Under B, <b>${sharePct(b.strongB, b.allB)}</b> of the pool has no k1-only path left. <b>${figure(b.bareB, '')} BTC</b> moved but kept that option.`;
}
const ROWS = [['path', 'Spendable with k1 alone', 'Any k1-only spending path'], ['slow', 'Slow break', 'Key already public'], ['fast', 'Fast break', 'Public plus impaired spending']];
function change(metric, id) {
  const value = METRICS[metric].value, d = value(record(id)) - value(record('A')), kind = M.classify(d), fine = fineNow();
  const rough = fine && M.classify(value(fine[id]) - value(fine.A)) !== kind;
  const words = Math.abs(d) < M.CENT ? 'Same as A' : `${Math.abs(d) < 1 ? 'Under 1' : whole(Math.abs(d))} BTC ${d < 0 ? 'less' : 'more'} than A${kind.startsWith('tie-') ? ', practical tie' : ''}`;
  const sign = d < 0 ? '−' : '+';
  const chip = (cls, shown) => `<span class="w-delta ${cls}" data-change="${kind}" title="${words}${rough ? '. Changes at finer steps' : ''}"><span aria-hidden="true">${shown}</span><span class="s-sr">${words}${rough ? '. Changes at finer steps' : ''}</span></span>`;
  if (rough) return chip('step-warning', `${kind.startsWith('tie-')?'≈ ':''}${Math.abs(d) < M.CENT ? 'Same' : sign + whole(Math.abs(d))} *`);
  if (kind === 'equal') return chip('equal', 'Same');
  if (kind.startsWith('tie-')) return chip('tie', `≈ ${sign}${size(Math.abs(d))} · tie`);
  return chip(kind, `${d < 0 ? '↓' : '↑'} ${size(Math.abs(d))} ${kind}`);
}
function matrix() {
  set_('v-caption', `Modelled BTC in ${month(state.T)} and changes from A`);
  set_('v-late', state.extra ? `${mo(state.extra)} late` : '');
  set_('v-later', state.delay ? `after ${state.delay === 1 ? '1 month' : `${state.delay} months`}` : 'at launch');
  $('v-matrix').innerHTML = ROWS.map(([k, label, about_]) => `<tr data-metric="${k}"><th scope="row">${label}<span class="w-desc">${about_}</span></th>${IDS.map(id => `<td data-strategy="${id}" data-v="${METRICS[k].value(record(id))}"><b>${figure(METRICS[k].value(record(id)))}</b>${id === 'A' ? '<span class="w-ref">Baseline</span>' : change(k, id)}</td>`).join('')}</tr>`).join('');
  const S = M.settings(state, 'A');
  set_('v-base', `With no strong defaults, owners of ${+(100 - 100 * people(S).pref / pool(S).V).toFixed(2)}% of BTC already prefer stronger keys.`);
}
function remains() {
  const b = record('B'), x = M.split(b), some = x.total >= M.CENT, share = some ? Math.max(0, 100 * x.old / x.total) : 0;
  const shares = share > 99 && share < 100 || share < 1 && share > 0 ? [+share.toFixed(1), +(100 - share).toFixed(1)] : [Math.round(share), 100 - Math.round(share)];
  set_('v-captionB',state.extra?'Fast break · B '+mo(state.extra)+' late':'Fast break · Strong at launch');
  set_('v-total', `${fmt(x.total)} BTC`);
  $('v-track').hidden = !some; $('v-oldbar').style.width = share + '%';
  $('v-left').innerHTML = `${figure(x.old, '')} BTC${some ? ` · ${shares[0]}%` : ''}`; $('v-left').dataset.v = x.old;
  $('v-right').innerHTML = `${figure(x.moved, '')} BTC${some ? ` · ${shares[1]}%` : ''}`; $('v-right').dataset.v = x.moved;
  set_('v-source', !some ? 'No fast-break exposure remains in the modelled pool under B.' : b.bareB < M.CENT ? 'B has no moved BTC keeping bare k1 at this date.'
    : `Of ${whole(b.bareB)} BTC that moved and kept bare k1, ${whole(x.moved)} count here. ${b.bareB - x.moved > .5 ? 'The rest have hidden keys and a working fallback.' : 'Every one of them counts here.'}`);
  const S = M.settings(state, 'A');
  set_('v-scope', `These figures cover the ${(pool(S).V / 1e6).toFixed(2)}M BTC modelled pool. A further ${S.dorm.toFixed(2)}M BTC assumed never to move remains publicly exposed under every strategy. Including it increases each strategy’s exposure by the same amount.`);
}
// Why strategies show the same balances at this date
function why() {
  const L = launches(), T = state.T, out = [];
  if (T <= L.a) out.push('The three strategies start with the same balances.');
  else {
    if (state.delay > 0 && T <= L.c) out.push(`C’s default starts in ${month(L.c)}. It has changed nothing by ${month(T)}, so C matches A.`);
    if (state.extra > 0 && T <= L.b) out.push(`B launches in ${month(L.b)} and has moved nothing by ${month(T)}.`);
    if (state.delay === 0 && state.extra === 0) out.push('With both delays at zero, B and C are the same policy and give the same balances.');
    if (state.cover * state.accept === 0) out.push('With no coverage or no acceptance, a default persuades nobody.');
  }
  if (ROWS.some(([k]) => ['B', 'C'].some(id => M.classify(METRICS[k].value(record(id)) - METRICS[k].value(record('A'))).startsWith('tie-')))) out.push('≈ marks a practical tie within 50,000 BTC.');
  $('v-why').hidden = !out.length; set_('v-why', out.join(' '));
}
const words = d => Math.abs(d) < M.CENT ? 'same' : `${whole(Math.abs(d))} BTC ${d < 0 ? 'less' : 'more'}`;
const CLASS = { equal: 'equal', 'tie-more': 'a tie (more)', 'tie-less': 'a tie (less)', more: 'more', less: 'less' };
function rough() {
  const ready = finerKey === M.pack(state);
  for (const k in METRICS) {
    const list = ready ? finer.filter(z => z.metric === k) : [], e = $('v-rough-' + k);
    e.classList.toggle('on', list.length > 0);
    e.textContent = list.length ? `* ${METRICS[k].short}: with 16 steps a month, ${list.map(z => `${z.compare} against ${z.against} changes from ${CLASS[z.monthly.class]} to ${CLASS[z.steps_16.class]} (${words(z.monthly.difference)}, then ${words(z.steps_16.difference)})`).join('; ')}. Monthly figures are shown.` : '';
  }
}
// What raising coverage from 40% to 65% would change, on the current settings. 40% is an illustration, not a measurement.
function guide() {
  const lift = steps => METRICS.fast.value(M.run({ ...state, cover: 65 }, steps).B) - METRICS.fast.value(M.run({ ...state, cover: 40 }, steps).B);
  const one = lift(1), differs = M.classify(one) !== M.classify(lift(16));
  set_('v-guide', `If wallets would reach 40% coverage anyway, raising it to 65% ${Math.abs(one) < M.CENT ? 'leaves B’s fast-break exposure unchanged.' : `${one < 0 ? 'reduces' : 'increases'} B’s fast-break exposure by ${size(Math.abs(one))} BTC${Math.abs(one) <= M.TIE ? ' (a practical tie).' : '.'}`}${differs ? ' Finer steps change this comparison.' : ''}`);
}
function check() {
  clearTimeout(finerTimer);
  const key = M.pack(state);
  if (finerKey !== key) { fineRuns = M.run(state, 16); finer = M.stepCheck(state, records(), fineRuns); finerKey = key; }
  takeaway(); matrix(); pin(); rough(); guide(); tableCheck(); annotate(true); syncTimeline(); announce(); markFigures(); document.documentElement.dataset.x = 'done';
}
// One short sentence, the same comparison as the result box; unchanged text is not announced again
function announce() {
  const r = activeResult, text = `${month(state.T)}. Fast break, B against A: ${r.num}, ${r.direction}.`;
  if ($('s-live').textContent !== text) $('s-live').textContent = text;
}
function pin() {
  const b = record('B');
  const r=activeResult, dir=r.tone==='less'?'↓ ':r.tone==='more'?'↑ ':'';
  $('s-pin').innerHTML = `<div class="w-pinline"><span>Fast break · B vs A<br><span style="font-weight:500">B · ${sharePct(b.movB,b.allB)} moved</span></span><span class="mini-answer" data-tone="${r.tone}"><b>${dir}${r.num.replace('<','&lt;')}</b><span> · ${r.direction.replace('<','&lt;')}</span></span></div><table><thead><tr><th scope="col">${month(state.T)}</th>${IDS.map(id => `<th scope="col"><b class="v-key v-${id}">${id}</b></th>`).join('')}</tr></thead><tbody>${Object.entries(METRICS).map(([k, m]) => `<tr><th scope="row">${m.short}</th>${IDS.map(id => `<td><b>${fmt(m.value(record(id)))}</b></td>`).join('')}</tr>`).join('')}</tbody></table>`;
}
const table = (head, body, attrs = '') => `<table class="w-table"${attrs}><thead><tr>${head.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${body.map(r => `<tr><th scope="row">${r[0]}</th>${r.slice(1).map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
const signed = d => Math.abs(d) < M.CENT ? 'Same' : Math.abs(d) < 1 ? `Under 1 ${lessMore(d)}` : `${d < 0 ? '−' : '+'}${whole(Math.abs(d))}`;
function breakdown() {
  if (!$('v-brk').open) return;
  const L = launches(), S = M.settings(state, 'A');
  const items = [['Old addresses', r => r.legB], ['Moved with bare k1', r => r.bareB], ['Spendable with k1 alone', r => r.pathB], ['Public (slow)', r => r.slowB], ['Impaired', r => r.stuckB],
    ['Fast break', r => r.slowB + r.stuckB], ['Fast on old addresses', r => r.legB], ['Fast on moved BTC', r => M.split(r).moved]];
  const share = f => IDS.map(id => `${+(100 * record(id)[f] / record(id).allB).toFixed(2)}%`);
  $('v-breakdown').innerHTML = `<p class="w-note">Activation is ${month(L.act)}. A and C launch in ${month(L.a)} and B in ${month(L.b)}. B’s default starts at its launch and C’s in ${month(L.c)}. A has no strong default. Owners of ${+(100 - 100 * people(S).pref / pool(S).V).toFixed(2)}% of BTC already prefer stronger keys.</p>`
    + table(['BTC', 'A', 'B', 'C'], [...items.map(([label, f]) => [label, ...IDS.map(id => whole(f(record(id))))]), ['Share moved', ...share('movB')], ['No k1-only path', ...share('strongB')]])
    + table(['Change in BTC', 'B − A', 'C − A'], ROWS.map(([k, label]) => [label, ...['B', 'C'].map(id => signed(METRICS[k].value(record(id)) - METRICS[k].value(record('A'))))]))
    + '<p class="w-note">Sums and differences use unrounded values. Each figure rounds separately.</p>';
}
// Hypothetical delay rows: nothing is run until the table is open, and its own finer-step check follows the one for the results.
// Rows are tied to the settings they came from, so a quick run of changes can never leave old marks on new figures.
let delays = { key: '' }, tableTimer = 0;
// This local sensitivity changes only the half-life in B's separate scenario.
function paceRows(steps, a, b) {
  return [0,5,10,20].map(extra=>{
    const half=state.half*(100+extra)/100;
    const run=extra===0?b:M.series({...state,half},'B',steps)[state.T];
    return {extra,half,fast:METRICS.fast.value(run)-METRICS.fast.value(a),slow:METRICS.slow.value(run)-METRICS.slow.value(a)};
  });
}
function timingDelta(x, full=false){
  if(Math.abs(x)<M.CENT)return 'Same';
  const n=full&&Math.abs(x)>=1?whole(Math.abs(x)):size(Math.abs(x));
  return n+' '+(x<0?'less':'more')+(Math.abs(x)<=M.TIE?' · tie':'');
}
const stepWarning=(d,f)=>`${timingDelta(d,true)} *<small>${timingDelta(f,true)} at 16 steps per month</small>`;
function timingNote(checked,flags){
  if(!checked)return 'Checking finer steps…';
  return flags?'* The direction or tie status changes at 16 steps per month. The monthly result is shown first.':'No row here changes direction or tie status at 16 steps per month.';
}
function pacePanel(){
  const data=delays.paceRows, fine=delays.finePace, timing=launches();
  const after=state.extra?mo(state.extra)+' after A':'alongside A';
  const rounded=x=>Number(x.toFixed(5)).toLocaleString('en',{maximumFractionDigits:5});
  const text=timingDelta;
  let flags=0;
  const cell=(i,k)=>{
    const x=data[i][k], y=fine?.[i][k];
    const flag=y!=null&&M.classify(x)!==M.classify(y);
    if(flag)flags++;
    const tone=flag?'warn':Math.abs(x)<=M.TIE?'tie':x<0?'less':'more';
    return `<td class="sp-${tone}" data-delta="${x}" title="${text(x,true)} BTC">${flag?stepWarning(x,y):text(x,false)}</td>`;
  };
  const rows=data.map((r,i)=>`<tr data-pace="${r.extra}"><th scope="row">${rounded(r.half)} mo <span>${r.extra?'(+'+r.extra+'%)':'(current)'}</span></th>${cell(i,'fast')}${cell(i,'slow')}</tr>`).join('');
  const note=timingNote(fine,flags);
  const skipped=state.T<=timing.b?'B has no time to migrate by this date, so the rows match each other. ':'';
  const range=data[3].half>36?'This test extends beyond the 36-month control. ':'';
  $('sp-result').innerHTML=`<p>A’s migration half-life stays at <b>${mo(state.half)}</b>. B launches in <b>${month(timing.b)}</b>, ${after}. Only B’s half-life changes.</p>
    <table class="s-ref" data-ready="${!!fine}">
    <caption>${month(state.T)} · BTC exposed under B compared with A</caption>
    <thead><tr><th scope="col">B’s half-life</th><th scope="col">Fast break</th><th scope="col">Slow break</th></tr></thead><tbody>${rows}</tbody></table>
    <p class="s-hint">${skipped}${range}The longer half-life applies to all eligible BTC under B, even where defaults have no effect. We don’t know whether defaults would slow migration.</p>
    <p class="s-hint" role="status">${note}</p>`;
}

home.addEventListener('click',event=>{if(!event.target.closest('#sp-jump'))return;
  event.preventDefault();
  $('s-revs').open=true;sensitivity();
  $('sp-title').tabIndex=-1;
  $('sp-title').focus({preventScroll:true});
  $('sp-card').scrollIntoView({block:'center'});
});
function sensitivity() {
  if (!$('s-revs').open) return;
  const key = M.pack(state);
  if (delays.key !== key) delays = { key, rows: M.sensitivity(state, 1, { A: record('A'), C: record('C') }), fine: null, paceRows:paceRows(1,record('A'),record('B')), finePace:null };
  pacePanel();
  const text=timingDelta;
  let flagged = 0;
  const cell = (row, against) => {
    const d = row[against], f = delays.fine?.find(z => z.extra === row.extra)[against];
    if (f === undefined || M.classify(d) === M.classify(f)) {
      const cls = Math.abs(d)<=M.TIE ? 'tie' : d<0 ? 'less':'more';
      return `<td class="sp-${cls}">${text(d)}</td>`;
    }
    flagged++; return `<td class="v-flag">${stepWarning(d,f)}</td>`;
  };
  const body = delays.rows.map(r => `<tr data-extra="${r.extra}" data-a="${r.vsA}" data-c="${r.vsC}"><th scope="row">${mo(r.extra)}${r.extra === state.extra ? ' (current)' : ''}</th>${cell(r, 'vsA')}${cell(r, 'vsC')}</tr>`).join('');
  const note=timingNote(delays.fine,flagged);
  $('v-sens').innerHTML = `<table class="s-ref" data-checked="${!!delays.fine}"><caption>Fast break, ${month(state.T)}, BTC</caption><thead><tr><th scope="col">B’s release delay</th><th scope="col">B against A</th><th scope="col">B against C</th></tr></thead><tbody>${body}</tbody></table><p class="s-hint" role="status">${note}</p>`;
}
function tableCheck() {
  const key = M.pack(state);
  if (!$('s-revs').open || finerKey !== key) return;
  sensitivity();
  if (!delays.fine) { delays.fine = M.sensitivity(state, 16, fineRuns); delays.finePace=paceRows(16,fineRuns.A,fineRuns.B); sensitivity(); }
}

/* ---------- how fast would bitcoin have to move? A target of its own: not a setting, a link, a preset or an event ---------- */
let target = 1000000, targetReady = true, targetTimer = 0;
const poolSize = pool(M.settings(DEFAULTS, 'A')).V;
function queueTarget(wait = 130) {
  clearTimeout(targetTimer);
  if (!$('v-target').open) return;
  $('v-gout').innerHTML = ''; $('v-gout').dataset.checked = 'false';
  set_('v-gtitle', `B · Fast-break exposure in ${month(state.T)}. Each row changes the time to move half the remaining eligible BTC. Both totals include old addresses.`);
  set_('v-gnote', `The target is illustrative and covers the ${(poolSize / 1e6).toFixed(2)}M BTC pool only. The separate ${M.settings(state, 'A').dorm.toFixed(2)}M BTC stays exposed.`);
  if (!targetReady) return;
  set_('v-gstatus', 'Comparing speeds…');
  const key = M.pack(state);
  targetTimer = setTimeout(() => { if (M.pack(state) === key) targets(); }, wait);
}
function targets() {
  const rows = M.speeds(state), fine = M.speeds(state, 16), same = state.cover === 100, b = record('B');
  let rough_ = false;
  const cell = (v, f) => {
    const met = v < target, differs = met !== f < target, gap = Math.abs(v - target);
    rough_ ||= differs;
    let shown = gap < 5000 ? gap < 1 ? v.toLocaleString('en', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : whole(v) : fmt(v);
    if (gap < .005 && v !== target) shown = (met ? '<' : '>') + whole(target);
    return `<span class="w-mark${differs ? ' tie' : met ? ' less' : ''}" data-v="${v}" data-met="${met}" title="${whole(v)} BTC, ${met ? 'below' : 'at or above'} the target">${differs ? '* ' : met ? '✓ ' : ''}${shown.replace('<', '&lt;').replace('>', '&gt;')}<span class="s-sr">${met ? ', below target' : ', at or above target'}</span></span>`;
  };
  const head = ['Half in', 'On old addresses', `Total at ${state.cover}%${same ? ' coverage' : ''}`, ...(same ? [] : ['Total at 100%'])];
  const body = rows.map((r, i) => [mo(r.half) + (r.half === state.half ? '<span class="s-sr"> (current)</span>' : ''), cell(r.old, fine[i].old), cell(r.now, fine[i].now), ...(same ? [] : [cell(r.full, fine[i].full)])]);
  $('v-gout').innerHTML = `<p class="w-note">The percentages show strong default coverage. A tick (✓) means that amount is strictly below the target.</p>${table(head, body)}<p class="w-note">The outlined row uses the current speed.${rough_ ? ' * Finer steps change which side of the target the figure falls on.' : ''}</p>`;
  $('v-gout').querySelectorAll('tbody tr')[rows.findIndex(r => r.half === state.half)].classList.add('w-current');
  $('v-gout').dataset.checked = 'true';
  // what limits further improvement
  const total = METRICS.fast.value(b), need = Math.max(0, 1 - target / b.allB) * 100, finer_ = METRICS.fast.value(M.run(state, 16).B);
  const floor = need > 99.95 ? 'more than 99.9%' : need < .05 ? 'more than 0%' : `about ${need.toFixed(1)}%`;
  set_('v-gstatus', `For old addresses alone to fall below ${whole(target)} BTC, ${floor} of the pool must move. ` + (
    b.legB >= target ? `At your pace (half in ${mo(state.half)}), old addresses alone reach or exceed the target, so changing defaults alone cannot get B below it.`
    : (total < target) !== (finer_ < target) ? 'B is close enough to the target that finer time steps change the result.'
    : total >= target ? `The old balance is below the target, but exposure on moved BTC takes B to ${whole(total)} BTC.`
    : `At your settings B’s combined exposure is ${whole(total)} BTC, below your target.`));
}
function submitTarget() {
  const text = $('v-goal').value, v = Number(text), max = Math.floor(poolSize);
  if (text === '' || !Number.isInteger(v) || v < 1 || v > max) {
    targetReady = false; clearTimeout(targetTimer); $('v-gout').innerHTML = ''; $('v-goal').setAttribute('aria-invalid', 'true');
    set_('v-gstatus', `Enter a whole number from 1 to ${whole(max)} BTC. ${text ? `“${text}” was not used.` : ''}`);
    return;
  }
  target = v; targetReady = true; $('v-goal').removeAttribute('aria-invalid'); queueTarget(1);
}

/* ---------- time chart ---------- */
const STYLE={A:{dash:'',width:1.75},B:{dash:'',width:2.9},C:{dash:'6 4',width:2.6}};
const line=id=>`<svg class="s-key v-${id}" viewBox="0 0 24 8" aria-hidden="true"><line x1="0" x2="24" y1="4" y2="4" stroke="currentColor" stroke-width="${STYLE[id].width}" stroke-dasharray="${STYLE[id].dash}"/></svg>`;
const nice=x=>{const p=10**Math.floor(Math.log10(Math.max(1,x)));return [1,1.5,2,2.5,3,4,5,6,8,10].find(u=>u*p>=x)*p;};
const shortMonth=t=>month(t).slice(0,3)+' '+month(t).slice(-4);
const exactBTC=n=>Math.abs(n)<M.CENT?'0':Math.abs(n)<1?'under 1':whole(Math.abs(n));
const chartBox=$('v-chart');
let timePlot=null, fineChart=null, gesture=null, displayMode='idle';
function makeStory(c){
 const vals=c.vals, lag=state.extra, diff=vals.B.map((v,i)=>v-vals.A[i]), min=Math.min(...diff),max=Math.max(...diff), best=diff.indexOf(min), worst=diff.indexOf(max), end=M.HORIZON;
 const kind=c.k==='path'?'spendable with k1 alone':c.k==='fast'?'exposed in a fast break':'publicly exposed in a slow break';
 const r=t=>'<b>'+month(t)+'</b>';
 const ever=diff.some(n=>Math.abs(n)>=M.CENT), gapC=vals.C.map((v,i)=>v-vals.A[i]);
 let t='',points=[];
 const co=diff.every((v,i)=>Math.abs(v-gapC[i])<M.CENT);
 if(!ever&&gapC.every(v=>Math.abs(v)<M.CENT))t='All three strategies give the same result for every month shown.';
 else if(max>M.TIE){
   const clear=diff.findIndex((v,i)=>i>worst&&v< -M.TIE), narrows=diff[end]<max-M.CENT, tieAt=diff.findIndex((v,i)=>i>worst&&Math.abs(v)<=M.TIE);
   points=['high',worst,clear,null];
   t=`${lag?'Launching '+mo(lag)+' late, B':'B'} leaves up to <b>${size(max)} BTC more</b> ${c.k==='path'?kind:'exposed'} than A in ${r(worst)}. `;
   if(clear>0&&tieAt>0&&tieAt<clear-1&&diff.slice(tieAt,clear).every(v=>Math.abs(v)<=M.TIE)){
     points[3]=tieAt;
     const start=month(tieAt),finish=month(clear-1);
     t+=`They are roughly tied from ${start.slice(-4)===finish.slice(-4)?start.split(' ')[0]:start} to ${finish}. B first leads by over 50k BTC in ${r(clear)}.`;
   }else if(clear>0)t+=`After that, B first falls more than 50k BTC below A in ${r(clear)}.`;
   else if(worst===end)t+='That is the end of the period shown.';
   else if(narrows)t+='The gap then narrows, but B does not fall more than 50k BTC below A after that.';
   else t+='The gap is still above 50k BTC at the end of the chart.';
 }else if(min < -M.TIE){
   const bothFall=IDS.slice(0,2).every(id=>vals[id][end]<vals[id][best]-1 && vals[id].slice(best+1).every((v,i)=>v<=vals[id][i+best]+M.CENT));
   const actor=co?'B and C':'B';
   points=['low',best];
   const first=diff.findIndex(x=>x< -M.CENT),later=gapC.findIndex(x=>x< -M.CENT),lead=later-first;
   const earlier=lead>0 && max<M.CENT && Math.max(...gapC)<M.CENT && Math.min(...gapC)<-M.TIE;
   t=earlier?`B drops below A ${lead===12?'a year':mo(lead)} before C does. B’s advantage over A peaks at <b>${size(-min)} BTC</b> in ${r(best)}.`:
     `${actor} ${co?'leave':'leaves'} up to <b>${size(-min)} BTC less</b> ${c.k==='path'?kind:'exposed'} than A in ${r(best)}.`;
   if(best<end&&diff[end]>min+1000&&bothFall)t+=c.k==='path'?' The gap then narrows as the k1-only amounts fall under both A and B.':' The gap then narrows even as both totals fall.';
   else if(best===end)t+=' The gap is widest at the end of the chart.';
   else if(best<end&&diff[end]>min+1000)t+=' The gap is smaller by the end of the chart.';
 }else if(!ever)t='B and A coincide throughout. Compare C with A below.';
 else t='B stays within 50,000 BTC of A throughout the period shown.';
 if(!c.diff){
   const by=vals.A[end], orig=vals.A[0];
   if(IDS.every(id=>Math.abs(vals[id][0]-orig)<M.CENT)&&by<orig-M.CENT){
     points=[];
     const score=IDS.map(id=>vals[id][end]);
     t=`All three start with <b>${size(orig)} BTC</b> ${kind}. By December 2036, A has <b>${size(by)} BTC</b>, B has <b>${size(score[1])} BTC</b> and C has <b>${size(score[2])} BTC</b>.`;
   }
 }
 if(fineChart?.ref===runs&&points.length){
    const metric=METRICS[c.k].value, fine=fineChart.fine, delta=fine.B.map((v,i)=>metric(v)-metric(fine.A[i]));
    const other=points[0]==='low'?delta.indexOf(Math.min(...delta)):delta.indexOf(Math.max(...delta));
    const tied=points[3]??null;     // set only where the narrative quotes a tie interval
    const tieMoved=tied!==null&&(delta.findIndex((v,i)=>i>other&&Math.abs(v)<=M.TIE)!==tied||!delta.slice(tied,points[2]).every(v=>Math.abs(v)<=M.TIE));
    if(other!==points[1]||tieMoved||(points[0]==='high'&&delta.findIndex((v,i)=>i>other&&v< -M.TIE)!==points[2])) t+=' <span class="warning">The timing changes at finer time steps.</span>';
 }
 if($('v-story').innerHTML!==t)$('v-story').innerHTML=t;
}
function chart(){
 const k=$('v-measure').value,diff=$('v-view').value==='diff',metric=METRICS[k].value,w=Math.max(200,chartBox.clientWidth||640),small=w<500, h=small?222:252;
 const shown=diff?['B','C']:IDS, vals=Object.fromEntries(IDS.map(id=>[id,runs[id].map(metric)]));
 const at=(id,t)=>vals[id][t]-(diff?vals.A[t]:0);
 const data=shown.flatMap(id=>vals[id].map((_,t)=>at(id,t)));
 const min=Math.min(diff?-M.TIE:0,...data),max=Math.max(diff?M.TIE:0,...data);
 const step=nice((max-min)/4.7||1);
 const low=Math.floor(min/step)*step,high=Math.ceil(max/step)*step||step;
 const left=diff?(small?68:82):(small?40:48),right=w-10,top=36,bottom=h-28;
 const x=t=>left+(right-left)*t/M.HORIZON, y=v=>top+(bottom-top)*(high-v)/(high-low);
 const tshort=n=>n>=1e6?+(n/1e6).toFixed(2)+'M':n>=1000?+(n/1000).toFixed(1)+'k':whole(n);
 const axis=v=>!v?(diff?'A  ·  0':'0'):tshort(Math.abs(v))+(diff?(v>0?' more':' less'):'');
 const before=timePlot, mode=displayMode;
 timePlot={k,diff,vals,w,h,small,x,y,top,bottom,left,right,at,shown,t:state.T,ref:runs};
 const fresh=before?.ref!==runs;
 let out='';
 if(diff)out+=`<rect class="w-band" x="${left}" y="${y(M.TIE)}" width="${right-left}" height="${y(-M.TIE)-y(M.TIE)}"/>`;
 for(let j=Math.round(low/step);j<=Math.round(high/step);j++){
   const v=j*step;
   out+=`<line x1="${left}" x2="${right}" y1="${y(v)}" y2="${y(v)}" class="${v?'s-grid-line':'w-zero'}"/><text class="t-y ${v?'':'t-z'}" text-anchor="end" x="${left-8}" y="${y(v)+4}">${axis(v)}</text>`;
 }
 const inc=w<410?60:w<660?30:24;
 for(let t=0;t<=M.HORIZON;t+=inc)out+=`<text class="t-x" x="${x(t)}" y="${h-6}" text-anchor="${t===0?'start':t===M.HORIZON?'end':'middle'}">${shortMonth(t)}</text>`;
 for(const id of shown)out+=`<path class="v-${id}" data-series="${id}" d="M${vals[id].map((_,t)=>x(t).toFixed(2)+','+y(at(id,t)).toFixed(2)).join('L')}" stroke="currentColor" stroke-width="${STYLE[id].width}" stroke-dasharray="${STYLE[id].dash}" />`;
 out+=`<line class="s-selected" data-month="${state.T}" x1="${x(state.T)}" x2="${x(state.T)}" y1="${top-4}" y2="${bottom}"/><g id="t-active"></g>`;
 chartBox.innerHTML=`<svg aria-hidden="true" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${out}</svg><div class="t-pop" id="v-popup" aria-hidden="true" hidden></div>`;
 chartBox.setAttribute('aria-label',(k==='path'?'Spendable with k1 alone':k==='slow'?'Slow-break exposure':'Fast-break exposure')+' in BTC, '+(diff?'difference from A':'totals')+'. Inspect month');
 const raw=k==='path'?'k1-only BTC':'BTC exposed';
 $('v-metric').textContent=small?(k==='path'?'k1 only':'BTC'):raw;
 const intro=k==='path'?'BTC still spendable with k1 alone.':'Each month is a possible failure date.';
 $('v-explain').innerHTML=`${intro} <b>${diff?(k==='path'?'Below zero means less than A.':'Below zero means less exposure than A.'):'Lower totals mean '+(k==='path'?'less reliance on k1.':'less exposure.')}</b>`;
 const hasMouse=matchMedia('(hover:hover) and (pointer:fine)').matches;
 $('v-how').innerHTML=small||!hasMouse?'Tap or drag':`<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M2 2l13 6-5 1 4 5-2 2-4-5-2 4z"/></svg>Hover or use ← →`;
 const labels={A:'No strong defaults',B:state.extra?(small?`Strong · ${state.extra} mo late`:`Strong at launch · ${mo(state.extra)} late`):(small?'Strong at launch':'Strong defaults from launch'),C:state.delay?(small?`Strong after ${state.delay} mo`:`Strong defaults after ${mo(state.delay)}`):(small?'Strong at launch':'Strong defaults from launch')};
 $('v-rows').innerHTML=IDS.map(id=>`<tr data-strategy="${id}"><th scope="row"><div class="t-label">${line(id)}<strong class="v-${id}">${id}</strong> <span>${labels[id]}</span></div></th><td id="t-${id}"></td><td id="td-${id}"></td></tr>`).join('');
 makeStory(timePlot);
 $('v-overlap').textContent=[['A','B'],['A','C'],['B','C']].map(([p,q])=>{const first=vals[p].findIndex((v,i)=>Math.abs(v-vals[q][i])>=M.CENT);return first<0?`${p} and ${q} match throughout.`:first===0?'':`${p} and ${q} match through ${month(first-1)}.`;}).join(' ');
 if(fresh){fineChart=null;gesture=null;}
 annotate(!fresh);chartData();
 const keep=!fresh && ['key','touch'].includes(mode);
 showTime(keep?before.t:state.T,keep?mode:'idle');
}
function syncTimeline(){
 if(!timePlot||timePlot.ref!==runs)return;
 if(fineChart?.ref!==runs){
   const fine={};for(const id of IDS)fine[id]=M.series(state,id,16);
   fineChart={ref:runs,fine};
 }
 makeStory(timePlot);showTime(timePlot.t,displayMode);
}
function showTime(t,mode){
 const c=timePlot;if(!c)return;
 t=Math.max(0,Math.min(M.HORIZON,Math.round(t)));c.t=t;displayMode=mode;
 const {vals,x,y,top,bottom,shown,at,k,diff,small,w}=c;
 const v=id=>vals[id][t], gap=id=>v(id)-v('A'), near=d=>Math.abs(d)<=M.TIE, same=d=>Math.abs(d)<M.CENT;
 const words=d=>same(d)?'same as A':exactBTC(d)+' BTC '+lessMore(d);
 const fine=fineChart?.ref===runs?fineChart.fine:null, metric=METRICS[k].value;
 const flag=id=>id!=='A'&&fine&&M.classify(gap(id))!==M.classify(metric(fine[id][t])-metric(fine.A[t]));
 const xx=x(t), floating=(mode==='mouse'||mode==='key')&&w>=500;
 $('v-when').textContent=month(t);
 const precise=!floating&&mode!=='idle';
 $('v-legend').classList.toggle('precise',precise);
 const oldTime=chartBox.querySelector('.s-selected');
 oldTime.classList.toggle('away',t!==state.T);
 oldTime.style.visibility=t===state.T?'hidden':'visible';
 const cx=Math.max(41,Math.min(w-41,xx));
 let active=`<line class="t-guide" x1="${xx}" x2="${xx}" y1="${top-8}" y2="${bottom}"/>`;
 if(!floating)active+=`<rect x="${cx-41}" y="2" width="82" height="22" rx="6" class="t-bubble"/><text x="${cx}" y="17" text-anchor="middle" class="t-time">${shortMonth(t)}</text>`;
 for(let i=0;i<shown.length;i++){
   const id=shown[i],yy=y(at(id,t)),inRow=shown.slice(i+1).filter(j=>Math.abs(yy-y(at(j,t)))<5).length;
   active+=`<circle class="w-dot v-${id}" data-strategy="${id}" cx="${xx}" cy="${yy}" r="${4.7+inRow*2.35}" />`;
 }
 $('t-active').innerHTML=active;
 const units='<span class="unit"> BTC</span>';
 let warnings=[];
 for(const id of IDS){
   const el=$('td-'+id),d=gap(id),ss=same(d),test=flag(id);
   if(test)warnings.push(id);
   const tag=id==='A'?'base':test?'rough':ss?'equal':near(d)?'tie':lessMore(d);
   const total=$('t-'+id);
   total.innerHTML=(precise?exactBTC(v(id)):size(v(id)))+units;
   total.title=exactBTC(v(id))+' BTC';
   el.dataset.msg=tag;
   const dir=d<0?'↓':'↑',short=precise?exactBTC(d):size(Math.abs(d));
   el.innerHTML=id==='A'?'Baseline':test?(precise?short+'*':'Check*'):ss?'Same':near(d)?short+' · tie':(small?'':dir+' ')+short+units+' '+lessMore(d);
   el.title=id==='A'?'No strong defaults':words(d)+(test?' · changes at finer time steps':!ss&&near(d)?' · practical tie':'');
 }
 const tied=shown.filter(id=>id!=='A'&&!same(gap(id))&&near(gap(id))&&!flag(id));
 $('v-disclaim').innerHTML=(diff?'<span class="swatch"></span>Grey band':'Practical tie')+' · within 50,000 BTC of A.'+(warnings.length?` <strong class="warning">* ${warnings.join(' and ')} vs A changes at finer time steps.</strong>`:'');
 const pop=$('v-popup');
 pop.hidden=!floating;
 if(floating){
   const items=shown.map(id=>`<div class="t-tip-row"><span><i class="v-${id}"></i>${id}</span><span>${diff?words(gap(id)):exactBTC(v(id))+' BTC'}${flag(id)?'*':''}</span></div>`);
   pop.innerHTML=`<b>${month(t)}${diff?' · vs A':''}</b>${items.join('')}${diff&&tied.length?'<div class="t-tie">'+tied.join(' and ')+' within tie range</div>':''}`;
   const pad=14,width=pop.offsetWidth;
   let px=xx+width+pad<=w-3?xx+pad:xx-width-pad;
   px=Math.max(3,Math.min(w-width-3,px));pop.style.left=px+'px';
   const mid=shown.reduce((acc,id)=>acc+y(at(id,t)),0)/shown.length;
   pop.style.top=(mid<(top+bottom)/2?bottom-pop.offsetHeight-9:6)+'px';
 }
 chartBox.setAttribute('aria-valuenow',t);
 chartBox.setAttribute('aria-valuetext',month(t)+'. '+IDS.map(id=>id+' '+exactBTC(v(id))+' BTC'+(id==='A'?'':', '+words(gap(id))+(flag(id)?', check finer steps':!same(gap(id))&&near(gap(id))?', practical tie':''))).join('. '));
 $('v-prev').disabled=t===0;$('v-next').disabled=t===M.HORIZON;
 $('v-back').textContent=t===state.T?'Selected · '+shortMonth(state.T):'Back to '+shortMonth(state.T);
 $('v-back').setAttribute('aria-label','Return chart to '+month(state.T));
}
function explore(e,mode){
 const {w,left,right}=timePlot,box=chartBox.getBoundingClientRect();
 const t=Math.max(0,Math.min(M.HORIZON,Math.round(((e.clientX-box.left)*w/box.width-left)*M.HORIZON/(right-left))));
 if(timePlot.t!==t||mode!==displayMode)showTime(t,mode);
}
function homeTime(){gesture=null;showTime(state.T,'idle')}
chartBox.addEventListener('pointermove',e=>{
 if(e.pointerType==='mouse')explore(e,'mouse');
 else if(gesture?.id===e.pointerId){
   const dx=Math.abs(e.clientX-gesture.x),dy=Math.abs(e.clientY-gesture.y);
   if(!gesture.drag && dy>dx&&dy>6){gesture=null;return;}
   if(dx>=4||gesture.drag){gesture.drag=true;explore(e,'touch');}
 }
});
chartBox.addEventListener('pointerdown',e=>{
 if(e.pointerType==='mouse')explore(e,'mouse');
 else if(e.isPrimary){gesture={id:e.pointerId,x:e.clientX,y:e.clientY,drag:false};chartBox.setPointerCapture?.(e.pointerId);}
});
chartBox.addEventListener('pointerup',e=>{if(gesture?.id===e.pointerId){explore(e,'touch');gesture=null;}});
chartBox.addEventListener('pointercancel',()=>gesture=null);
chartBox.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&displayMode==='mouse')homeTime()});
chartBox.addEventListener('blur',()=>{if(displayMode==='key')homeTime()});
chartBox.addEventListener('keydown',e=>{
 const t=timePlot.t, n=({ArrowLeft:t-1,ArrowRight:t+1,ArrowDown:t-1,ArrowUp:t+1,PageDown:t-12,PageUp:t+12,Home:0,End:M.HORIZON})[e.key];
 if(n!==undefined){e.preventDefault();showTime(n,'key');}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&displayMode!=='idle')homeTime()});
document.addEventListener('pointerdown',e=>{if(displayMode==='touch'&&!e.target.closest('#timeline'))homeTime()});
$('v-prev').addEventListener('click',()=>showTime(timePlot.t-1,'touch'));
$('v-next').addEventListener('click',()=>showTime(timePlot.t+1,'touch'));
$('v-back').addEventListener('click',homeTime);

function chartData() {
  if (!$('v-data').open) return;
  const k = $('v-measure').value, diff = $('v-view').value === 'diff', value = METRICS[k].value;
  $('v-table').innerHTML = table(diff ? ['Month', 'B − A', 'C − A'] : ['Month', ...IDS], runs.A.map((r, t) => [`${month(t)}${t === state.T ? ' (selected)' : ''}`, ...(diff ? ['B', 'C'].map(id => signed(value(runs[id][t]) - value(r))) : IDS.map(id => whole(value(runs[id][t]))))]))
    .replace('<table class="w-table">', `<table class="w-table"><caption class="s-sr">${METRICS[k].label}, BTC</caption>`);
  $('v-table').querySelectorAll('tbody tr')[state.T].classList.add('w-current');
}
// When a delayed B falls behind A and catches up again, read from the monthly differences; checked again at finer steps
let peakFine = { key: '' };
function annotate(finerToo) {
  const e = $('v-peak');
  e.hidden = true; e.textContent = '';
  if ($('v-measure').value !== 'fast' || !state.extra) return;
  const fast = METRICS.fast.value, diff = (a, b) => b.map((r, t) => fast(r) - fast(a[t])), x = M.crossings(diff(runs.A, runs.B));
  if (!x) return;
  let note = `B’s extra fast-break exposure compared with A peaks at ${size(x.high)} BTC (${whole(x.high)}) in ${month(x.peak)}.`;
  if (x.below !== null) note += ` After the peak, B first falls below A in ${month(x.below)}.`;
  if (x.tie !== null && x.clear !== null && x.clear > x.tie && x.tieEnd === x.clear - 1) note += x.tie === x.tieEnd ? ` They are within 50,000 BTC in ${month(x.tie)}.` : ` They are within 50,000 BTC from ${month(x.tie)} to ${month(x.tieEnd)}.`;
  else if (x.tie !== null) note += ` The gap first comes within 50,000 BTC in ${month(x.tie)}.`;
  note += x.clear === null ? ' Within the ten years shown, B never leads A by more than 50,000 BTC.' : ` B first leads by more than 50,000 BTC in ${month(x.clear)}${x.again === null ? ' and stays ahead by more than that through December 2036.' : `, and that lead is lost again in ${month(x.again)}.`}`;
  const key = M.pack(state);
  if (peakFine.key !== key && finerToo) peakFine = { key, x: M.crossings(diff(M.series(state, 'A', 16), M.series(state, 'B', 16))) };
  if (peakFine.key === key && ['peak', 'tie', 'tieEnd', 'below', 'clear', 'again'].some(f => peakFine.x?.[f] !== x[f])) note += ' These timings change at finer resolution.';
  e.textContent = note; e.hidden = false; e.dataset.checked = String(peakFine.key === key);
}

let shownFigures=new Map();
function markFigures(){
 const items=[...document.querySelectorAll('.w-matrix td b>span,.w-pace .w-between strong,.w-pace .w-between b,#v-total,.w-buckets b,.w-bridge#v-bridge b,#v-timeframe b')];
 const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const now=new Map();
 items.forEach((item,i)=>{
   const key=item.closest('[data-metric]')?item.closest('[data-metric]').dataset.metric+item.closest('[data-strategy]').dataset.strategy:(item.closest('[id]').id+'_'+i);
   const v=item.getAttribute("aria-label")||item.textContent;
   if(!reduce&&shownFigures.has(key)&&shownFigures.get(key)!==v&&item.animate){
    item.getAnimations().forEach(a=>a.cancel());
    item.animate([{backgroundColor:'rgba(142,168,190,.28)'},{backgroundColor:'rgba(142,168,190,0)'}],{duration:480,easing:'ease-out'});
   }
   now.set(key,v)
 });
 shownFigures=now;
}
function render() {
  document.documentElement.dataset.x = 'working';
  all('.v-err').forEach(e => { e.hidden = true; e.textContent = ''; });
  all('[aria-invalid]').forEach(e => { if (e.id !== 'v-goal') e.removeAttribute('aria-invalid'); });
  runs = Object.fromEntries(IDS.map(id => [id, M.series(state, id)]));
  controls(); takeaway(); progress(); matrix(); remains(); why(); pin(); chart(); breakdown(); sensitivity(); queueTarget(); rough(); refreshShare(); refreshHelp();
  set_('v-guide', 'Checking the coverage example…');
  clearTimeout(finerTimer); finerTimer = setTimeout(check, 160);
}

/* ---------- reset and undo ---------- */
function dropUndo() { cleared = null; clearTimeout(undoTimer); $('s-undo').classList.remove('on'); }
function reset() {
  const before = state; set({ ...DEFAULTS });
  cleared = before; $('s-undo').classList.add('on'); $('s-undo').focus({ preventScroll: true });
  $('s-live').textContent = 'All assumptions reset. Undo is available.';
  undoTimer = setTimeout(dropUndo, 15000);
}
function undo() { const back = cleared; if (!back) return; set(back); $('s-reset').focus({ preventScroll: true }); }

/* ---------- info boxes ---------- */
const pop = document.createElement('div');
pop.id = 's-pop'; pop.hidden = true; pop.setAttribute('role', 'dialog');
pop.innerHTML = '<p id="s-poptext"></p><button type="button" id="s-popclose" aria-label="Close">×</button>';
home.append(pop);
let popButton = null;
function openHelp(b) {
  closeHelp(); popButton = b; (b.closest('dialog') || home).append(pop);
  if (b.dataset.xhelp === 'pool') $('s-poptext').innerHTML = POOL_HELP; else $('s-poptext').textContent = HELP[b.dataset.xhelp];
  pop.setAttribute('aria-label', b.getAttribute('aria-label'));
  pop.hidden = false; b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-controls', 's-pop'); place();
}
function closeHelp(refocus) {
  if (!popButton) return;
  clearTimeout(hoverTimer); hoverHelp = false;
  const b = popButton; popButton = null; pop.hidden = true; b.setAttribute('aria-expanded', 'false');
  if (refocus) b.focus({ preventScroll: true });
}
function place() {
  if (!popButton) return;
  const b = popButton.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = innerHeight;
  if (b.bottom < 0 || b.top > vh) return closeHelp();
  pop.style.width = Math.min(290, vw - 16) + 'px'; pop.style.maxHeight = (vh - 16) + 'px';
  const w = pop.offsetWidth, h = pop.offsetHeight;
  let left = Math.max(8, Math.min(b.left - w / 2, vw - w - 8)), top = b.bottom + 8;
  if (top + h > vh - 8) top = Math.max(8, b.top - h - 8);
  pop.style.left = left + 'px'; pop.style.top = top + 'px';
}
function refreshHelp() { place(); }
// The pool icon also opens under a mouse. A click or key press keeps it open after the pointer leaves.
let hoverHelp = false, hoverTimer;
const poolButton = $('v-poolq');
for (const el of [poolButton, pop]) {
  el.addEventListener('pointerenter', e => {
    if (e.pointerType !== 'mouse') return;
    clearTimeout(hoverTimer);
    if (el === poolButton && popButton !== poolButton) { openHelp(poolButton); hoverHelp = true; }
  });
  el.addEventListener('pointerleave', e => {
    if (e.pointerType === 'mouse' && hoverHelp) hoverTimer = setTimeout(() => { if (hoverHelp) closeHelp(); }, 150);
  });
}
document.addEventListener('scroll', e => { if (popButton && e.target !== pop) place(); }, true);
addEventListener('resize', () => { place(); clearTimeout(resizing); resizing = setTimeout(chart, 100); });
let resizing = 0;

/* ---------- phones: the assumptions open in a bottom panel ---------- */
const phone = matchMedia('(max-width:860px)'), sheet = $('s-sheet'), panel = $('s-panel');
function openSheet() { closeHelp(); $('s-sheetbody').append(panel); sheet.showModal(); document.documentElement.classList.add('s-locked'); $('s-done').focus(); }
sheet.addEventListener('close', () => { closeHelp(); $('s-slot').append(panel); document.documentElement.classList.remove('s-locked'); if (phone.matches) $('s-adjust').focus({ preventScroll: true }); });
sheet.addEventListener('click', e => { if (e.target === sheet) sheet.close(); });
phone.addEventListener('change', () => { if (sheet.open) sheet.close(); });

/* ---------- sharing ---------- */
const shareBox = $('x-sharebox'), shareBtn = $('x-share');
const publicURL = () => document.querySelector('meta[name=public-url]').content;
// A preview or local copy gets a link to itself, for trying out. It is never offered to X.
const preview = () => /\.(replit\.dev|repl\.co)$|^localhost$|^127\./.test(location.hostname);
const shareURL = () => (preview() ? location.origin + location.pathname : publicURL()) + '#' + M.pack(state);
const weight = t => [...t].reduce((n, ch) => { const c = ch.codePointAt(0); return n + (c <= 4351 || (c >= 8192 && c <= 8205) || (c >= 8208 && c <= 8223) || (c >= 8242 && c <= 8247) ? 1 : 2); }, 0);
// What each strategy does on these settings. B’s delay holds up its whole release; C’s holds up only its default.
const cDefault = () => state.delay ? `${mo(state.delay)} after launch` : 'at launch';
function postText(link) {
  const r = M.run(state), list = k => IDS.map(id => `${id} ${fmt(METRICS[k].value(r[id]))}`).join(' · ');
  const figures_ = `k1-only path: ${list('path')}\nFast-break exposure: ${list('fast')}`;
  const b = `at launch${state.extra ? ` (wallets ${mo(state.extra)} late)` : ''}`;
  const full = `If k1 fails in ${month(state.T)}, my scenario in BTC\n\n${figures_}\n\nStrong defaults\nA none\nB ${b}\nC ${cDefault()}\n\n${link}`;
  return weight(full.replace(link, 'x'.repeat(23))) <= 280 ? full
    : `If k1 fails ${month(state.T)}, in BTC\n${figures_}\nStrong defaults: A none; B ${b}; C ${cDefault()}\n${link}`;
}
let shown = '';
function refreshShare() {
  if (shareBox.hidden) return;
  const url = shareURL(), pre = preview();
  if (url !== shown) { $('x-shared').textContent = ''; shown = url; }
  $('x-url').value = url;
  $('x-private').textContent = pre ? 'Preview link: it works only in this preview.' : '';
  $('x-private').hidden = !pre; $('x-post').disabled = pre; $('x-nolink').hidden = !pre;
}
function share(open) {
  shareBox.hidden = !open; shareBtn.setAttribute('aria-expanded', open);
  if (!open) return;
  shown = ''; $('x-shared').textContent = ''; refreshShare(); $('x-url').focus(); $('x-url').select();
}
async function copyURL() {
  refreshShare();
  try { await navigator.clipboard.writeText(shareURL()); $('x-shared').textContent = 'Link copied.'; }
  catch { $('x-url').focus(); $('x-url').select(); $('x-shared').textContent = 'Copying was blocked. Select the link above and copy it.'; }
}
const postX = () => { if (!preview()) window.open('https://x.com/intent/post?text=' + encodeURIComponent(postText(shareURL())), '_blank', 'noopener,noreferrer'); };

/* ---------- downloads ---------- */
const COLUMNS = { old: r => r.legB, migrated_bare: r => r.bareB, k1_only_path: r => r.pathB, slow_break: r => r.slowB, impaired: r => r.stuckB,
  fast_break: r => r.slowB + r.stuckB, migrated: r => r.movB, no_k1_only_path: r => r.strongB };
function strategyInfo(id) {
  const s = STRATEGIES.find(x => x.id === id), S = M.settings(state, id), t = M.timing(state, id);
  const name = id === 'B' && state.extra ? `${s.name} (wallets ${mo(state.extra)} late)` : id === 'C' ? `Strong defaults ${state.delay ? cDefault() : 'from launch'}` : s.name;
  return { id, name, engine_option: s.option, xH: S.xH, defStart: S.defStart,
    activation: month(t.activation), wallets: month(t.wallets), strong_default: t.defaults === null ? null : month(t.defaults) };
}
function exportData() {
  const series = Object.fromEntries(IDS.map(id => [id, M.series(state, id)])), at = Object.fromEntries(IDS.map(id => [id, series[id][state.T]]));
  return {
    simulator: 'Bitcoin Migration Simulator', version: M.VERSION, model: M.ENGINE, code: M.pack(state),
    units: 'BTC, unrounded. Shares are percentages of the modelled pool.', selected_month: state.T, selected_date: month(state.T),
    horizon_months: M.HORIZON, modelled_btc: pool(M.settings(state, 'A')).V, excluded_never_move_btc: M.settings(state, 'A').dorm * 1e6,
    tie_band_btc: M.TIE, settings: { ...state, coverage_override: state.cover !== DEFAULTS.cover },
    new_bare_k1_key_exposure_percent: state.barePct ?? pool(START).rate * state.bareX * 100, engine_exposure_multiplier: M.settings(state, 'A').bareX, release_delay_b_months: state.extra, default_delay_c_months: state.delay,
    engine_settings: Object.fromEntries(IDS.map(id => [id, M.settings(state, id)])), strategies: IDS.map(strategyInfo),
    numerical_warnings: M.stepCheck(state, at),
    monthly: Object.fromEntries(IDS.map(id => [id, series[id].map((r, t) => ({ month: t, date: month(t), ...Object.fromEntries(Object.entries(COLUMNS).map(([k, f]) => [k, f(r)])) }))]))
  };
}
const quote = v => /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v);
function csv() {
  const d = exportData(), rows = [
    ['simulator', d.simulator], ['version', d.version], ['model', d.model], ['code', d.code], ['units', d.units], ['selected_month', d.selected_month], ['selected_date', d.selected_date],
    ['modelled_btc', d.modelled_btc], ['excluded_never_move_btc', d.excluded_never_move_btc],
    ['new_bare_k1_key_exposure_percent', d.new_bare_k1_key_exposure_percent], ['engine_exposure_multiplier', d.engine_exposure_multiplier],
    ...Object.entries(d.settings).filter(([, v]) => v !== null).map(([k, v]) => ['setting', k, v]),
    ...d.strategies.map(s => ['strategy', s.id, s.name, `activation ${s.activation}`, `wallets ${s.wallets}`, `strong default ${s.strong_default ?? 'none'}`, `release delay ${s.xH}`, `default delay ${s.defStart}`]),
    ...d.numerical_warnings.map(w => ['warning', `${w.metric}: ${w.compare} against ${w.against} is ${w.monthly.class} monthly and ${w.steps_16.class} at 16 steps a month`]),
    [], ['month', 'date', 'strategy', ...Object.keys(COLUMNS)],
    ...IDS.flatMap(id => d.monthly[id].map(r => [r.month, r.date, id, ...Object.keys(COLUMNS).map(k => r[k])]))
  ];
  return rows.map(r => r.map(quote).join(',')).join('\n') + '\n';
}
function save(name, text, type) {
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type }));
  a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

/* ---------- how it works ---------- */
const howDialog = $('x-how-dialog'), howButton = $('x-how'), howBody = howDialog.querySelector('.x-how-body');
let howScroll = 0;
function overview(on) {
  if (on) howScroll = howBody.scrollTop;
  $('x-how-main').hidden = on; $('x-overview').hidden = !on; $('x-ov-back').hidden = !on;
  howBody.scrollTop = on ? 0 : howScroll;
}
function howFigures() {
  const fast = w => METRICS.fast.value(M.run(w).B), low = fast({ ...DEFAULTS, cover: 40 }), usual = fast(DEFAULTS), S = M.settings(DEFAULTS, 'A'), r = M.run(DEFAULTS);
  $('v-how-40').textContent = `${fmt(low)} BTC`; $('v-how-65').textContent = `${fmt(usual)} BTC`; $('v-how-gap').textContent = `about ${about(low - usual)}`;
  $('v-how-never').textContent = `Adding the fixed ${S.dorm.toFixed(2)}M to the k1-only totals at the starting settings gives about ${IDS.map(id => `${((r[id].pathB + S.dorm * 1e6) / 1e6).toFixed(2)}M for ${id}`).join(', ')}, still excluding small outputs.`;
  const rows = [['Old addresses', x => x.legB], ['Moved, bare-k1 path', x => x.bareB], ['k1-only path', x => x.pathB], ['Slow break', x => x.slowB], ['Impaired', x => x.stuckB], ['Fast break', x => x.slowB + x.stuckB]];
  $('v-worked').innerHTML = rows.map(([label, f]) => `<tr><th scope="row">${label}</th>${IDS.map(id => `<td>${whole(f(r[id]))}</td>`).join('')}</tr>`).join('');
}
howButton.addEventListener('click', () => { howFigures(); overview(false); howDialog.showModal(); howBody.scrollTop = 0; });
$('x-ov-open').addEventListener('click', () => { overview(true); $('x-ov-title').focus({ preventScroll: true }); });
$('x-ov-back').addEventListener('click', () => { overview(false); $('x-ov-open').focus({ preventScroll: true }); });
$('x-how-close').addEventListener('click', () => howDialog.close());
howDialog.addEventListener('click', e => { if (e.target === howDialog) howDialog.close(); });
howDialog.addEventListener('close', () => howButton.focus({ preventScroll: true }));

/* ---------- events ---------- */
function input(k, v) {
  const [lo, hi, , , wholeOnly] = FIELDS[k];
  if (!Number.isFinite(v)) return render();
  v = Math.max(lo, Math.min(hi, wholeOnly ? Math.round(v) : v));
  set({ ...state, [k]: v });
}
// A slider goes to its own steps, even when it started from a finer value out of a link
// Number fields whose unfinished edit an incoming link replaced. Typing in one again clears its mark.
const replaced = new WeakSet(), typedIn = new WeakSet();
home.addEventListener('input', e => {
  const k = e.target.dataset.xs; if (!k) return;
  // typing again is the start of a correction: the old message goes
  if (e.target.type === 'number') { replaced.delete(e.target); typedIn.add(e.target); $('v-err-' + k).hidden = true; e.target.removeAttribute('aria-invalid'); return; }
  if (e.target.type !== 'range') return;
  const step = FIELDS[k][2];
  input(k, Number((Math.round(+e.target.value / step) * step).toFixed(2)));
});
// A typed value that can't be used changes nothing: no result, saved setting, link or event. The message says why.
function refuse(k, field, reason) {
  render(); field.value = displaySetting(k); field.setAttribute('aria-invalid', 'true');
  const e = $('v-err-' + k), unit = CTL[k][1];
  e.textContent = `${reason} It was not applied or saved. The setting is still ${displaySetting(k)}${unit}.`;
  e.hidden = false; $('s-reset').disabled = false;      // Reset also clears the message
}
function problem(k, text) {
  const [lo, hi] = FIELDS[k], range = `${lo} to ${hi}${CTL[k][1]}`, v = Number(text);
  if (text === '' || !Number.isFinite(v)) return `Enter a number from ${range}.`;
  if (!M.typedPlaces(text)) return `Use at most two decimal places: “${text}” has more.`;
  if (v < lo || v > hi) return `“${text}” is outside the allowed range, ${range}.`;
  return '';
}
home.addEventListener('change', e => {
  if (e.target.id === 's-scenario') return set({ ...DEFAULTS, ...PRESETS.find(p => p[0] === e.target.value)[3] });
  if (e.target.id === 'v-measure' || e.target.id === 'v-view') return chart();
  const k = e.target.dataset.xs; if (!k || e.target.type === 'range') return;
  if (replaced.has(e.target)) return;    // the browser's late event for a discarded edit; the field only shows a rounded value
  typedIn.delete(e.target);
  const typed = e.target.value;
  if (e.target.type !== 'number') return input(k, Number(typed));
  const reason = problem(k, typed);
  if (reason) return refuse(k, e.target, reason);
  set({ ...state, [k]: Number(typed) });
  e.target.value = displaySetting(k);
});
// The starting exposure rate is shown rounded. Typing exactly that figure is a real edit, but the browser sees no change and
// sends no event, so it is applied on Enter or on leaving the field.
function typedShownRate(e) {
  const n = e.target;
  if (n.id !== 's-n-barePct' || !typedIn.has(n) || state.barePct != null || n.value === '' || Number(n.value) !== displaySetting('barePct')) return;
  typedIn.delete(n); set({ ...state, barePct: Number(n.value) });
}
home.addEventListener('focusout', typedShownRate);
home.addEventListener('keydown', e => { if (e.key === 'Enter') typedShownRate(e); });
$('s-revs').addEventListener('toggle', () => { sensitivity(); clearTimeout(tableTimer); tableTimer = setTimeout(tableCheck, 60); });
$('v-brk').addEventListener('toggle', breakdown);
$('v-data').addEventListener('toggle', chartData);
$('v-target').addEventListener('toggle', () => queueTarget(10));
$('v-gform').addEventListener('submit', e => { e.preventDefault(); submitTarget(); });
$('v-goal').addEventListener('input', () => { targetReady = false; clearTimeout(targetTimer); $('v-gout').innerHTML = ''; $('v-goal').removeAttribute('aria-invalid'); set_('v-gstatus', 'Select Compare to apply the new target.'); });
document.addEventListener('click', e => {
  if (!shareBox.hidden && !e.target.closest('.x-top')) share(false);
  if (popButton && !pop.contains(e.target) && !e.target.closest('[data-xhelp]')) closeHelp();
  const b = e.target.closest('button'); if (!b) return;
  if (b.id === 's-reset') reset();
  else if (b.id === 's-undo') undo();
  else if (b.id === 's-popclose') closeHelp(true);
  else if (b.id === 'x-dismiss') badLink('');
  else if (b.id === 's-more' || b.id === 's-tm') { const panel_ = $(b.getAttribute('aria-controls')), open = panel_.hidden; panel_.hidden = !open; b.setAttribute('aria-expanded', open); b.lastElementChild.textContent = open ? '−' : '+'; }
  else if (b.id === 's-adjust') openSheet();
  else if (b.id === 's-done') sheet.close();
  else if (b.dataset.xhelp) { if (popButton === b && hoverHelp) { clearTimeout(hoverTimer); hoverHelp = false; } else if (popButton === b) closeHelp(); else { openHelp(b); if (e.detail === 0) $('s-popclose').focus({ preventScroll: true }); } }
  else if (b.dataset.xRun === 'csv') save('wallet-strategies-results.csv', csv(), 'text/csv');
  else if (b.dataset.xRun === 'json') save('wallet-strategies-settings.json', JSON.stringify(exportData(), null, 1), 'application/json');
  else if (b === shareBtn) share(shareBox.hidden);
  else if (b.id === 'x-copyurl') copyURL();
  else if (b.id === 'x-closeshare') { share(false); shareBtn.focus(); }
  else if (b.id === 'x-post') postX();
});
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (popButton) { e.preventDefault(); e.stopImmediatePropagation(); closeHelp(true); }
  else if (!shareBox.hidden) { share(false); shareBtn.focus(); }
}, true);
addEventListener('hashchange', () => {
  if (window.LEGACY_LINK) return;
  if (!openLink()) return;
  dropUndo(); remember(); render();
  // The link replaces any unfinished entry, including in the field in use. Emptying first redraws text the browser can't read.
  for (const n of all('input[type=number][data-xs]')) { if (n === document.activeElement) replaced.add(n); typedIn.delete(n); n.value = ''; n.value = displaySetting(n.dataset.xs); }
});
if (location.protocol === 'file:') for (const id of ['x-other', 'ex-original']) $(id).href = 'original/index.html';
window.SIMUI = { share: () => M.pack(state), settings: () => ({ ...state }) };
window.WALLETPAGE = { data: exportData, csv, post: postText, url: shareURL, core: M };
document.body.dataset.mode = 'home';
restore(); remember(); render();
})();

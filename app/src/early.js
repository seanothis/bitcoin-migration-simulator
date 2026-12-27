/* ---------- early migration without a soft fork. app/build.py places this inside home.js ---------- */
// An example of its own: it starts from START, not from the settings on screen, and changes none of them.
// Four monthly runs on first use and after a delay or pace change. Nothing runs while the section is closed.
let earlyScores = null, earlyExact = null;
function earlyNotice() { if ($('s-early').open) $('s-e-notice').hidden = pack(SIMUI.settings()) === pack(START); }
function earlyRuns(half, delay) {
  if (earlyScores && earlyScores.half === half && earlyScores.delay === delay) return earlyScores;
  const pair = extra => ['W', 'HX'].map(o => KIND.fast(sim({ ...START, half, act: START.act + extra }, o, 48)[48]));
  return earlyScores = { half, delay, on: pair(0), late: pair(delay) };
}
const earlyPct = x => `${Math.round(x * 1000) / 10}%`;
const earlyShort = n => n >= 999500 ? `${(n / 1e6).toFixed(2)}M` : n >= 10000 ? `${Math.round(n / 1000)}k` : whole(n);
const earlyCell = n => `<td title="${whole(n)} BTC"><span aria-hidden="true">${earlyShort(n)}</span><span class="s-sr">${whole(n)} BTC</span></td>`;
function drawEarly() {
  const V = pool(START).V, q = $('s-e-q'), delay = +$('s-e-delay').value;
  const f = earlyExact === null ? +q.value / 100 : earlyExact / V;
  const { on, late } = earlyRuns(+$('s-e-pace').value, delay), totals = [on, late, [V, V]];
  const rate = (earlyExact === null ? '' : '≈ ') + earlyPct(f), months = mo(delay);
  $('s-e-rate').textContent = rate;
  q.setAttribute('aria-valuetext', `${rate}, ${whole(f * V)} BTC`);
  $('s-e-amount').textContent = `${whole(f * V)} of ${(V / 1e6).toFixed(2)} million modelled BTC`;
  for (const [id, x] of [['s-e-none', 0], ['s-e-five', .05], ['s-e-fivem', 5e6 / V]]) $(id).setAttribute('aria-pressed', String(Math.abs(f - x) < 1e-10));
  $('s-e-dates').textContent = `On time: activation ${month(START.act)}, wallets ${month(START.act + 6)}. ${months} late: activation ${month(START.act + delay)}, wallets ${month(START.act + delay + 6)}.`;
  const lo = f * Math.min(...on), hi = f * Math.max(...on), rounded = x => whole(x >= 10000 ? 1000 * Math.round(x / 1000) : x);
  $('s-e-story').textContent = f === 0 ? 'With no early moves, there is no reduction. Increase the early share to see how much it could help on each schedule.'
    : `Without an upgrade, early moves reduce the amount at risk by about ${rounded(f * V)} BTC. With an on-time upgrade the reduction is about ${rounded(lo) === rounded(hi) ? rounded(lo) : `${rounded(lo)}–${rounded(hi)}`} BTC. ${hi < V * f / 2 ? 'Most' : 'Some'} of the BTC moved early would have been protected by the upgrade anyway.`;
  $('s-e-with').textContent = `${rate} early`;
  const lag = `${months} late`;
  const row = (name, label, t, i) => `<tr><th scope="row">${name}<small>${label}</small></th>${earlyCell(totals[t][i])}${earlyCell((1 - f) * totals[t][i])}${earlyCell(f * totals[t][i])}</tr>`;
  $('s-e-rows').innerHTML = row('Waystone', 'On time', 0, 0) + row('Hashstone', 'On time', 0, 1) + row('Waystone', lag, 1, 0) + row('Hashstone', lag, 1, 1) + row('No upgrade', 'by December 2030', 2, 0);
  const cost = on.map((n, i) => (1 - f) * (late[i] - n)), limits = on.map((n, i) => 1 - n / late[i]), versus = on.map((n, i) => (1 - f) * late[i] - n);
  $('s-e-cost').textContent = f === 1 ? 'At 100% effective protection, all schedules leave zero BTC at risk by assumption.'
    : `With the same early share on both schedules, the ${delay}-month delay adds ${whole(cost[0])} BTC at risk under Waystone and ${whole(cost[1])} BTC under strict Hashstone.`;
  $('s-e-threshold').textContent = `Now suppose only the delayed upgrade benefits from early moves. To match an on-time upgrade without them, ${earlyPct(limits[0])} of all modelled BTC must be protected early under Waystone and ${earlyPct(limits[1])} under strict Hashstone.`;
  const gap = x => Math.abs(x) < .5 ? 'the same amount' : `${whole(Math.abs(x))} BTC ${x > 0 ? 'more' : 'less'}`;
  $('s-e-result').textContent = `On that comparison, your delayed scenario leaves ${gap(versus[0])} at risk under Waystone and ${gap(versus[1])} under strict Hashstone.`;
}
function setEarly(value, btc = null) { earlyExact = btc; $('s-e-q').value = value; drawEarly(); }
$('s-early').addEventListener('toggle', () => { if ($('s-early').open) { earlyNotice(); drawEarly(); } });
$('s-e-q').addEventListener('input', () => { earlyExact = null; drawEarly(); });
for (const id of ['s-e-delay', 's-e-pace']) $(id).addEventListener('change', drawEarly);
$('s-e-none').addEventListener('click', () => setEarly(0));
$('s-e-five').addEventListener('click', () => setEarly(5));
$('s-e-fivem').addEventListener('click', () => setEarly((5e8 / pool(START).V).toFixed(1), 5e6));
$('s-e-reset').addEventListener('click', () => { $('s-e-delay').value = '6'; $('s-e-pace').value = '9'; setEarly(5); });
// The shortcut under More assumptions is navigation only. On a phone the panel closes first, by its normal route.
$('s-early-go').addEventListener('click', () => {
  const go = () => { const d = $('s-early'), s = d.querySelector('summary'); d.open = true; s.focus({ preventScroll: true }); s.scrollIntoView({ block: 'start' }); };
  if (sheet.open) { sheet.addEventListener('close', go, { once: true }); closeSheet(); } else go();
});

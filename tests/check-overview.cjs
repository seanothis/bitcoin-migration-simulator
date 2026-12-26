#!/usr/bin/env node
// Bitcoin Migration Simulator | Read-only check of the mathematical overview
// Reference: MODEL.md in the same release, "Mathematical overview" and "Check the overview"
// Node 20+. No installed packages, writes or network requests.
//   node tests/check-overview.cjs                          # calculate from the documented rules
//   node tests/check-overview.cjs ./simulator/model.js     # compare with the reviewed v3.2.5 engine
//
// This second calculation uses the documented inputs and rules from MODEL.md.
// Instead of carrying balances forward, calculate each month independently by summing
// over possible first-move dates and reconsideration dates. The engine is only used
// in the comparison step. Raw comparisons use unrounded values.
//
// Scope: the four headline scenarios and a separate stress test with unequal inputs.
// Equal size-group behaviour, spare block space, equal wallet dates within each policy,
// immediate backup support, all sizes counted, no paid key hiding. This does not test
// other settings, the interface, empirical inputs, technical security or forecasts.

'use strict';
const pool = 20121519.84183232 - 10378.66921557 - 2020000;
const exposed = (5617017.06 - 2020000) / (20128047.94 - 2020000);
const preferred = 0.20, refusing = preferred * 0.25;
const flexible = preferred - refusing;

// Monthly shares that still have not moved, reconsidered, or upgraded, respectively.
const wait = 2 ** (-1 / 9), resist = 2 ** (-1 / 18), remainBare = 0.90 ** (1 / 12);
const reconsiderAt = j => (1 - resist) * resist ** (j - 1);

function reference(option, month, changes) {
  // Reference defaults are independent of engine.START. Only the listed overrides vary.
  const {temp = 50, single = 50, backup = 90, backupPerm = 90,
         bareX = 1, vis = 0, actD = 0} = changes;
  const temporary = refusing * (temp / 100), permanent = refusing - temporary;
  const strictTakeUp = (single / 100 * 0.80 + (1 - single / 100) * 0.50) * 0.90;
  const waystone = option === 'W', labelled = option.startsWith('D');
  const strict = option.endsWith('X');
  const ready = 12 + 6 + (labelled ? actD : 0);
  const n = Math.max(0, month - ready);  // first full migration month ends at ready + 1
  const keepBare = (1 - (labelled ? vis / 100 : 0)) * (1 - (strict ? strictTakeUp : 0));
  let old = 0, bare = 0;  // shares of the initial pool

  if (waystone) {
    // Owners who have never agreed, plus those who agreed but have yet to move.
    old = permanent + temporary * resist ** n + (1 - refusing) * wait ** n;
    for (let j = 1; j <= n; ++j)
      old += temporary * reconsiderAt(j) * wait ** (n - j + 1);
  } else {
    old = wait ** n;
    for (let j = 1; j <= n; ++j) {
      const firstAtJ = (1 - wait) * wait ** (j - 1);
      const openAtJ = flexible + temporary * (1 - resist ** j);
      // A new bare output can first upgrade in the following month.
      const openStillBare = openAtJ * keepBare * remainBare ** (n - j);
      // Someone who reconsiders after moving bare can upgrade in that same month.
      let late = 0;
      for (let k = j + 1; k <= n; ++k)
        late += temporary * reconsiderAt(k) * remainBare ** (n - k + 1);
      bare += firstAtJ * (permanent + temporary * resist ** n + openStillBare + late);
    }
  }

  // Only permanent holdouts keep their own backup rate after moving.
  const permanentBare = waystone ? 0 : permanent * (1 - old);
  const noBackup = (bare - permanentBare) * (1 - backup / 100)
                 + permanentBare * (1 - backupPerm / 100);
  const barePublic = Math.min(1, exposed * bareX);
  const publicBTC = pool * (exposed * old + barePublic * bare);
  const hiddenBTC = pool * ((1 - exposed) * old + (1 - barePublic) * noBackup);
  return {
    legB: pool * old, bareB: pool * bare, strongB: pool * (1 - old - bare),
    slowB: publicBTC, stuckB: hiddenBTC, slow: publicBTC, fast: publicBTC + hiddenBTC
  };
}

const allOptions = ['W', 'H', 'HX', 'D', 'DX'];
const cases = [
  ['Reset',                allOptions,  {}],
  ['60% usable backups',   ['W','HX'],  {backup: 60, backupPerm: 60}],
  ['30% label effect',     ['HX','DX'], {vis: 30}],
  ['30% + 1 month delay',  ['HX','DX'], {vis: 30, actD: 1}]
];
// Exercise otherwise equal inputs and 50:50 splits without changing wallet dates.
const stress = {temp: 70, single: 30, backupPerm: 40, bareX: 1.5};
function run(label, option, changes) {
  const expected = Array.from({length: 49}, (_, month) => reference(option, month, changes));
  return {label, option, changes, expected};
}
const rows = [], differences = [];
for (const [label, options, changes] of cases) {
  const group = options.map(option => run(label, option, changes));
  rows.push(...group);
  const base = group[0];
  for (const {option, expected} of group.slice(1)) {
    const gap = key => Math.round(expected[48][key] - base.expected[48][key]);
    differences.push({scenario: label, minus: option + ' - ' + base.option,
      publicBTC: gap('slowB'), hiddenBTC: gap('stuckB'), fastBTC: gap('fast')});
  }
}
const stressRows = allOptions.map(o => run('Uneven inputs', o, stress));
function show(group) {
  console.table(group.map(({label, option, expected}) => ({
    scenario: label, option, slowBTC: Math.round(expected[48].slowB),
    hiddenBTC: Math.round(expected[48].stuckB), fastBTC: Math.round(expected[48].fast)
  })));
}
show(rows);
console.log('Month 48 differences in BTC, rounded after subtraction. Negative means less for the first option.');
console.table(differences);
console.log('Separate stress test at month 48. Settings changed from Reset:', stress);
show(stressRows);

if (!process.argv[2]) {
  console.log('Reference calculation only. Pass the path to simulator/model.js to compare.');
  process.exit(0);
}
const file = require('node:path').resolve(process.argv[2]);
const digest = require('node:crypto').createHash('sha256')
  .update(require('node:fs').readFileSync(file)).digest('hex');
if (digest !== '63ef33a76d8fe91a032d9f30f8b160d48f6dc4764922dc1b1888480fbc50366c')
  throw Error('The engine file differs from the reviewed v3.2.5 source. Comparison skipped.');

const engine = require(file);
const toleranceBTC = 0.000001; // 100 satoshis. Report actual error separately.
function check(name, group, expectedRuns) {
  let largest = 0, snapshots = 0;
  for (const {label, option, changes, expected} of group) {
    const actual = engine.sim({...engine.START, ...changes}, option, 48);
    for (const [month, values] of expected.entries()) {
      const row = actual[month];
      if (!row || row.t !== month) throw Error('Missing month ' + month);
      // Exercise both public score functions in addition to the raw monthly fields.
      const results = {...row, slow: engine.KIND.slow(row), fast: engine.KIND.fast(row)};
      for (const [key, target] of Object.entries(values)) {
        const result = results[key], error = Math.abs(result - target);
        if (!Number.isFinite(error) || error > toleranceBTC)
          throw Error([label, option, 'month', month, key, 'expected', target, 'received', result].join(' '));
        largest = Math.max(largest, error);
      }
      ++snapshots;
    }
  }
  if (snapshots !== expectedRuns * 49) throw Error(name + ': incomplete month or option coverage.');
  console.log(name, 'PASS:', snapshots, 'monthly snapshots including month 0.');
  console.log('Largest absolute difference:', largest, 'BTC. Allowed:', toleranceBTC, 'BTC.');
}
check('Headline', rows, 11);
check('Uneven inputs', stressRows, 5);

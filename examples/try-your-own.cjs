// Change the numbers in "mine", then run:
// node examples/try-your-own.cjs
//
// See MODEL.md for parameter meanings and assumptions.
// Requires Node.js 20 or later. No third-party packages.

const m = require('../simulator/model.js');

const mine = {
  ...m.START,

  T: 48,                       // Months from December 2026

  bL: 20, bM: 20, bS: 20,      // Bare k1 preference by BTC size group

  hold: 25,                    // % of bare-preferring BTC initially refusing Waystone

  accept: 90,                  // % accepting strict defaults when offered

  backup: 60,                  // Usable ordinary backup coverage (%)
  backupPerm: 60,              // Usable permanent holdout backup coverage (%)
};

const names = {
  W: 'Waystone',
  H: 'Hashstone',
  HX: 'Hashstone, strict defaults',
  D: 'DoubleStone',
  DX: 'DoubleStone, strict defaults'
};

const btc = x => Math.round(x).toLocaleString('en').padStart(12);

for (const [title, s] of [
  ['Starting settings', m.START],
  ['Your settings', mine]
]) {
  console.log(
    `\n${title}: BTC at risk`.padEnd(32),
    'Slow break'.padStart(11),
    'Fast break'.padStart(12)
  );

  for (const o in names) {
    const r = m.sim(s, o, s.T)[s.T];

    console.log(
      names[o].padEnd(30),
      btc(r.slowB),
      btc(r.slowB + r.stuckB)
    );
  }
}

# Wallet-strategy model · simulator 5.0.0

Engine [v3.2.5](simulator/model.js) · settings code `wallet-v1` · page source [app/src/wallet/](app/src/wallet/)

This document describes the wallet-strategy page, [index.html](index.html). [MODEL.md](MODEL.md) documents the engine and the historical [Original Comparison](original/index.html), and is unchanged.

## The question

A [revised Waystone draft](https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-waystone.md) permits bare k1 on new addresses: bitcoin that can be spent with secp256k1 (k1) signatures alone. It recommends stronger signatures on every spending path. Under rules that permit bare k1, how much does it matter whether, and when, wallets make stronger keys the default?

The page does not predict activation, theft or losses, measure actual wallet adoption, or rank combinations of stronger signatures.

## Three strategies

| | Strategy | Wallet launch | Strong default starts | Engine run |
|---|---|---|---|---|
| **A** | No strong defaults | Common schedule | Never. Owners can still choose stronger keys. | `H`, no delays |
| **B** | Strong defaults from launch | Common schedule, plus any B release delay | At B’s launch | `HX`, `xH` = release delay |
| **C** | Choose when strong defaults begin | Common schedule | At launch, or a chosen number of months later (starting value 12) | `HX`, `defStart` = default delay |

`H` and `HX` are the engine’s internal names for “bare k1 permitted” without and with a strong wallet default. All other inputs are identical in the three runs. A is a hypothetical baseline, not a description of current wallet policy.

- **B’s release delay** (0 to 24 months, starting value 0) holds back B’s whole release, including support for both kinds of key.
- **C’s default delay** (0 to 24 months, starting value 12) holds back only the default. C can first differ from A in the month after the default starts. If coverage is zero, for example, they stay identical.
- Changing a default does not change the spending conditions of outputs that already exist.

## What is modelled

The blockchain snapshot is block 978,959, 6 December 2026. Month 0 is December 2026.

| | BTC |
|---|---:|
| Maximum supply | 21.00M |
| Yet to be mined at the snapshot | −0.88M |
| Existing supply | 20.12M |
| Outputs below 0.001 BTC | −0.01M |
| Assumed permanently inactive | −2.02M |
| **Modelled pool** | **18.09M** |

- **Very small outputs.** About 76% of unspent outputs but 0.05% of their value. Excluded as a modelling simplification.
- **Assumed inactive BTC.** A 21 December 2026 public-key census reported about 2.02M BTC in publicly exposed outputs at least ten years old. The model assumes these never move. Age alone does not show that they are lost.
- The excluded 2.02M BTC remains publicly exposed under every strategy. Adding it back raises each strategy’s absolute exposure by the same amount. Differences in BTC are unchanged; percentages are not. At the starting settings the k1-only totals would be about 6.66M (A), 5.39M (B) and 6.19M (C).
- BTC mined after the snapshot is outside the model.

Sources, block heights and reuse terms are in [simulator/data/inputs.json](simulator/data/inputs.json).

## Inputs and assumptions

Only the blockchain figures are measured. Dates, wallet behaviour and owner behaviour are assumptions.

| Control | Starting value | Range | Meaning |
|---|---|---|---|
| Upgrade activation | December 2027 (month 12) | months 3–48 | Bitcoin’s rules change. The same in all strategies. |
| Wallet launch | 6 months after activation | 0–30 | First wallets supporting both kinds of key. |
| If k1 fails in | December 2030 (month 48) | months 1–120 | The date examined. A supplied assumption, not a forecast. |
| Migration speed | half in 9 months | 1–36 | See below. |
| Initial bare-k1 preference | 20% of BTC | 0–100% | Owners who would choose bare k1 before any default. |
| Strong default coverage | 65% of eligible BTC | 0–100% | BTC whose wallet preselects stronger keys (B and C). |
| Default acceptance | 90% | 0–100% | Share of those reached who keep the default. |
| Usable fallback coverage | 90% | 0–100% | Among moved BTC with a bare-k1 path and a hidden k1 key, the share with a stronger path the owner can use. A fallback cannot reduce exposure once the key is public. |
| Initial resistance | 25% | 0–100% | Share of those preferring bare k1 whom a default does not move at first. |
| Later upgrades per year | 10% | 0–50% | Eligible flexible bare-k1 balances that later upgrade. |
| New bare-k1 key exposure | about 19.86% | 0–100% | Share of moved bare-k1 BTC whose public key is exposed. Old-address rate used as a proxy. |
| Available block space | 30% | 2–100% | Share of block space available for migration. |

Fixed: half of initial resisters later reconsider, and half of those do so within 18 months. A first move takes 146 vB and a later one 128 vB. When space is scarce, the group with the highest BTC value per output has priority. First moves take priority over later upgrades. Nobody hides an exposed key, nothing moves before the upgrade, and no BTC inside the pool is set never to move.

With 65% coverage and 90% acceptance, a default reaches and keeps 58.5% of the flexible group that initially prefers bare k1. That group starts at 15% of the pool.

The starting rate of about 19.86% comes from the [older-output census](simulator/data/inputs.json). The simulator uses the full ratio internally. Entering 19.86% explicitly gives a slightly different result. Older links may use a multiplier of the old-address rate (`bareX`, 0 to 3).

## Migration speed

The **half-life** is the time for half the remaining willing and able BTC to move once compatible wallets exist. The share of a waiting group that decides to move in `x` months is `1 − 2^(−x / H)`, subject to block space. It applies to all three strategies and all output sizes in the main comparison.

A separate table asks what happens if only B migrates more slowly (half-life +5%, +10% and +20%). This is a sensitivity test, not an estimate of behaviour.

## Exposure measures

| Measure | Counts |
|---|---|
| **k1 alone** | BTC still on old addresses, plus BTC moved to new addresses that keeps a bare-k1 path |
| **Slow break** | Of that BTC, the part whose public key is already exposed |
| **Fast break** | Slow break, plus *impaired* BTC: the key is hidden but the owner has no usable safe way to spend |

The fast-break measure gives both kinds of harm equal weight and counts no BTC twice. The rows overlap, so they should not be added together.

**Exposure is not loss.** These figures describe which spending paths would be available or unsafe if k1 failed on the chosen date. They do not estimate how much would be stolen, frozen or lost. Only a failure of k1 is considered; P-521 and SHRINCS are assumed to remain secure.

## Ties and time steps

- A difference of at most **50,000 BTC** either way (inclusive) is a **practical tie**.
- A difference below 0.001 BTC is treated as equal. Differences below 1 BTC are shown as “Under 1”.
- Balances are calculated monthly. Comparisons are repeated at 16 steps a month, and the page flags those whose direction or tie status changes.
- Sums and differences use unrounded values. Each displayed figure is rounded separately.

## Uncertainty

No probability or confidence interval is attached to any figure. The behavioural inputs have not been measured, and several could reasonably be quite different. Public-key exposure on new paths is a proxy. The census and size-specific data are a few weeks later than the size distribution they are applied to. A finer time step can move a close result across the tie boundary. The model does not represent how owners would respond if a wallet removed the bare-k1 option, or different migration speeds for large and small holders.

## Reproducible examples: December 2030, starting settings

| BTC | A | B | C |
|---|---:|---:|---:|
| Old addresses | 1,794,869 | 1,794,869 | 1,794,869 |
| Moved, bare-k1 path | 2,840,864 | 1,574,320 | 2,371,986 |
| k1 alone | 4,635,732 | 3,369,188 | 4,166,855 |
| Slow break | 920,851 | 669,262 | 827,712 |
| Impaired | 1,665,987 | 1,564,492 | 1,628,413 |
| **Fast break** | **2,586,838** | **2,233,754** | **2,456,125** |

B has 353,084 BTC less fast-break exposure than A. One change at a time, fast break:

| Change | A | B | C |
|---|---:|---:|---:|
| 25% default coverage | 2,586,838 | 2,451,036 | 2,536,564 |
| 10% default coverage | 2,586,838 | 2,532,517 | 2,566,728 |
| B launches 3 months late | 2,586,838 | 2,694,492 | 2,456,125 |
| 60% usable fallbacks | 3,269,803 | 2,612,232 | 3,026,369 |

If only B migrates more slowly, B minus A is −353,084 BTC at a 9-month half-life, −149,753 at 9.45, +55,523 at 9.9 and +468,026 at 10.8.

Reproduce the starting table with Node.js 20 or later, from the repository root:

```sh
node -e "
const M = require('./app/src/wallet/core.js')(require('./simulator/model.js'));
const r = M.run(M.DEFAULTS);
for (const id of ['A','B','C']) { const x = r[id];
  console.log(id, [x.legB, x.bareB, x.pathB, x.slowB, x.stuckB, x.slowB + x.stuckB].map(Math.round).join('  ')); }
"
```

To test 25% coverage, replace the line defining `r` with `const r = M.run({ ...M.DEFAULTS, cover: 25 });`. The [figure tests](app/tests/wallet-figures.cjs) check the starting totals and the examples for launch timing and migration speed. The [browser tests](app/tests/wallet.py) check the fast-break differences between A and B at 25% and 10% coverage.

### Ship first or wait for the default?

In the [two-month delay example](https://bitcoinmigration.org/#wallet-v1-extra-2), C launches in June 2028 and switches its default in June 2029. B waits until August 2028 and launches with the stronger default. At December 2030, C has **73,041 BTC less** fast-break exposure and **101,560 BTC more** slow-break exposure than B.

To reproduce this comparison offline, set B’s extra release delay to two months and leave the other inputs at their starting values. Open **Breakdown and whole BTC figures**. Subtract B from C in the **Fast break** and **Public (slow)** rows. The headline compares B with A.

## Links, exports and offline use

A link holds only the settings that differ from the starting values, as `#wallet-v1-name-value…`, with `p` for a decimal point: `#wallet-v1-extra-3`, `#wallet-v1-cover-25`. Unreadable, repeated or out-of-range settings are refused with a warning. CSV and JSON exports carry unrounded monthly values from month 0 to 120.

To use the simulator offline, download the repository ZIP, extract it and open the top-level `index.html`, keeping the `original/` folder beside it so the Original Comparison link works. No server, installation or network connection is needed. Share links made offline use the public address.

## The historical Original Comparison

[original/index.html](original/index.html) is the five-option comparison of the earlier proposals, including the 17 December 2026 Waystone draft that excluded bare k1. It is kept so that published links and figures remain checkable. Its `#s323-…` links are forwarded to it from the root page. It is not a description of the revised Waystone draft.

## Attribution

Prepared by Doc Block with AI assistance. The [MIT licence](LICENSE) applies to the code; data and fonts keep their own licences, listed in the [README](README.md#attribution-and-licences).

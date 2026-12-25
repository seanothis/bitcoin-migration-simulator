# How the Bitcoin Migration Simulator works

**Engine v3.2.5 · Interface 4.0-rc.8 · 25 December 2026**

[Using the simulator](README.md) · [Comparisons with published data](COMPARISONS.md) · [Change history](CHANGELOG.md)

If Bitcoin allows a new address to be spent with secp256k1 alone, how much faster would owners need to migrate for the extra uptake to outweigh the remaining reliance on that key?

The simulator follows the same starting bitcoin under different rules. It tracks **how much BTC moves to new addresses**, **how much loses its last standalone secp256k1 spending path**, and **how much remains exposed under a chosen scenario**. These measures can move in different directions.

The model is deterministic. A date for a hypothetical failure of secp256k1 is an input. The model assigns no probability to that event, to adoption rates or to losses. All results below use the v3.2.5 starting settings, which are the same as in v3.2 to v3.2.4, unless a change is specified. Results use monthly steps unless they say otherwise.

In the [worked example](#worked-example), Hashstone with strict wallet defaults moves about 599,000 BTC more than Waystone by month 48. It also leaves about 975,000 BTC more with a standalone secp256k1 path. Which policy leaves less BTC exposed depends on how exposure is defined and what share of BTC has a usable backup.

In a fast break, the result can go either way. It turns largely on how many owners who prefer bare k1 would refuse every Waystone-compatible option, and on their backups. Neither has been measured. See [refusal sensitivity](#refusal-sensitivity).

[Failure assumption](#the-failure-assumption) · [Policy choices](#policy-choices) · [Evidence and assumptions](#evidence-and-assumptions) · [Worked example](#worked-example) · [Monthly calculation](#monthly-calculation) · [Timing and sensitivity](#timing-and-sensitivity) · [Refusal sensitivity](#refusal-sensitivity) · [Reproduction](#reproduction)

## The failure assumption

The model assumes that only secp256k1 fails and that P-521 and SHRINCS remain secure. This assumption could favour Waystone if its greater reliance on alternative cryptography introduced additional risks. Hashstone and DoubleStone also rely on these protections through hybrid keys and recovery paths. The simulator does not establish the direction or magnitude of this potential bias.

Independent or correlated failures of the alternative cryptography, and implementation defects in those primitives, are outside scope. No probability of cryptographic failure is estimated. The model does capture selected implementation delays, migration costs and behavioural effects.

## Reading the interface

The page ranks all five options. Start with **Reset**. It has six main controls and seven presets, including the starting settings. The delayed-defaults preset changes only the rollout delay to 12 months. A preset preserves the fee rate and milestone target. Reset restores both.

**More assumptions** holds eight further controls: wallet availability (`rP`, `rK`), migration behaviour (`paceW`, `temp`), wallet defaults (`covS`, `covO`) and DoubleStone or address flag (`vis`, `actD`). A badge counts how many differ from the start. `rP` and `rK` set underlying availability; the main **Wallet readiness** control adds delay for one design on top. A negative `paceW` means a shorter migration time under Waystone. When standalone-k1 wallets arrive before stronger-key ones, the page says whether early outputs can carry a backup, which depends on `commit`.

**Settings without a control.** A link, a restored browser setting or a preset can carry other values. Every one stays in force and is listed above the results with its value. **Also changed** can alter exposure, **Reporting only** cannot, and **Stored but not in force** is kept for the rule that isn’t selected. Editing a control leaves them alone. Reset clears them.

**The headline margin.** The lowest rows are classified across all five options. The margin under a leader is then measured against the lowest row of a different proposal (Waystone; Hashstone with or without strict defaults; DoubleStone with or without strict defaults), so it never compares two wallet policies of one proposal. It is omitted if every proposal is among the leaders. Practical ties and unsettled results show no margin of this kind.

**Without strict defaults.** When only strict-default rows are lowest, a second line compares Waystone, Hashstone and DoubleStone without strict defaults, using the same tie band. If that comparison differs between monthly and 16-step calculation, the line says it isn’t settled. It is not shown when the headline itself is unsettled or all five options are equal.

**What would change the result?** Interactive examples that change one assumption at a time, for each kind of break: relative wallet readiness, `rP`, `rK`, `paceW`, initial Waystone refusal, strict-default acceptance and usable backup coverage. Each direction is searched from the exact current setting, in steps of one month or one percentage point (linked refusal steps `hold`, fixed refusal steps `holdFix`), and the nearest qualifying value is shown. An example qualifies when the current result is clear and the same at monthly and 16-step resolution, none of the current lowest options stays among the lowest, and the new result agrees at both resolutions. Nothing is shown for a practical tie, five equal options or a numerically unsettled start. Wallet readiness is left out when imported delays don’t fit the control, and backup coverage when ordinary and permanent coverage differ.

**Tested values are not thresholds.** An example is the first whole step that qualifies, not the point where two options are exactly equal, and it is usually past it because the new leader must clear the tie band. The equality points in [refusal sensitivity](#refusal-sensitivity) and the [worked example](#worked-example) are a different calculation. The list is not a forecast or a full sensitivity analysis, and finding nothing does not mean the result can’t be reversed. The archived [technical interface](simulator/index.html) keeps the broader sensitivity analysis.

**How does exposure change over time?** The first chart is the alternative’s BTC at risk minus Waystone’s by break date: above zero is more at risk than Waystone, below is less. The shaded strip is the practical tie band at the configured threshold, and the zero line is exact equality. The other charts show the share of the modelled pool moved to new addresses (`movB`) and no longer relying on standalone k1 (`strongB`). A backup does not remove a standalone path. Options whose whole displayed series are identical share one line with a combined label. Closeness within the tie band never merges lines. The detailed table splits exposure into public-key exposure and hidden BTC with no safe spend.

A consensus flag is represented by the same visibility and delay settings as DoubleStone. The model cannot compare their technical or political effects. The archived [technical interface](simulator/index.html) uses the same engine and has more controls, 22 named scenarios and further analyses. Its headline compares Waystone with the two Hashstone policies only.

### Translating the controls

| Quantity | This page | Model setting |
|---|---|---|
| Standalone preference | Share of willing BTC that prefers bare k1 | `bL`, `bM`, `bS` by size. Changing the common preference sets all three. A mixed value summarises the different rates. |
| Initial Waystone refusal | Share of all modelled BTC | In linked mode `hold` is a percentage of the bare-preferring group. In fixed mode `holdFix` is a percentage of the entire modelled pool. |
| Usable backup coverage | Changes ordinary and permanent coverage together | `backup` and `backupPerm`. The separate public-key rate `backupPub` does not change exposure. |
| Acceptance of strict defaults | Share accepting when actually offered | `accept` is applied after wallet reach, among eligible owners, and from the offer date. At the start 90% acceptance times 65% reach gives 58.5% of persuadable BTC. |
| Timing | Event date and relative wallet delay | Month 0 is December 2026. Activation, wallet support, default offers and backup use have separate dates. A configured rate can be inactive at the chosen date. |

At uniform preference, the **linked refusal shown on the page** is the willing fraction of the pool times the bare preference fraction times the linked refusal rate. At the start, 100% × 20% × 25% gives 5%. Half can reconsider. The monthly equality point against strict Hashstone, 16.624% as a linked rate, is about **3.325% of the pool** at the starting preference. A 14% linked rate maps to 2.8% on the page. A 14.01% rate maps to 2.802%. These conditional thresholds describe BTC, not surveyed people.

In fixed mode, preference cannot support a larger refusal than the entire group that prefers bare k1. If 2% never move and 5% of all modelled BTC initially refuse, the common preference must reach 5% ÷ 0.98. The page keeps the feasible limit **5.1020408163265305%**. That many digits let an entry survive a round trip. They imply no empirical accuracy. Entering 5% instead creates a different, infeasible case. Use the settings code or JSON to reproduce any scenario exactly.

## Policy choices

**Bare k1** means that at least one spending path accepts secp256k1 alone. A second, stronger path can give the owner a recovery option while leaving the bare path in place. A design that requires k1 **and** another key on the same path can still qualify as having no bare path.

| Code | Option in the simulator | Rule for new outputs |
|---|---|---|
| `W` | Waystone | Rules out bare k1. Owners unwilling to use any permitted key type stay on old addresses until they reconsider. |
| `H` | Plain Hashstone | Permits bare k1. Owners can also choose a policy with no bare path. |
| `HX` | Hashstone with strict wallet defaults | Same permission as H. Participating wallets offer k1 + P-521 first. Eligible owners can decline. |
| `D`, `DX` | DoubleStone, without or with strict defaults | Illustrates separate address types with visible rules. The model can vary the effect of a public label and the activation date. |

These are the behaviours v3.2.5 assigns to the [Waystone draft](https://delvingbitcoin.org/t/waystone-bitcoin-cryptography-upgrade-proposal/3789) and the [Hashstone draft at 621d3bb](https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md). Strict defaults are a wallet policy. DoubleStone is a stylised modelling scenario illustrating aspects of Stonecover and a consensus-enforced address flag. It does not establish technical, political or privacy equivalence. The simulator treats all paths that require stronger keys as effective throughout the scenario. It does not evaluate their security or implementation quality.

### What counts as exposure?

The model treats all BTC left on old addresses as spendable by k1 alone. The following table shows how each balance contributes to each score. A tick means its full BTC value counts, subject to the selected minimum output size for the two risk scores.

| Balance at the chosen date | K1 alone can spend | K1 is the owner's only usable path | Slow break | Fast break |
|---|:---:|:---:|:---:|:---:|
| Old address, key public | ✓ | ✓ | ✓ | ✓ |
| Old address, key hidden | ✓ | ✓ | | ✓ |
| New bare path, key public, no usable backup | ✓ | ✓ | ✓ | ✓ |
| New bare path, key public, usable backup | ✓ | | ✓ | ✓ |
| New bare path, key hidden, no usable backup | ✓ | ✓ | | ✓ |
| New bare path, key hidden, usable backup | ✓ | | | |
| New address with no bare path | | | | |

In the **slow** scenario only already-public k1 keys count towards exposure. The **fast** scenario also counts hidden-key BTC whose owners have no safe alternative when spending. It gives one BTC that may be stuck the same weight as one BTC with a public key. Neither score estimates BTC stolen.

**What changes if the two harms carry different weights?** At month 48, HX minus W is approximately +193,760 BTC public and −353,770 BTC hidden with no safe spend. Assigning the latter a weight of about 0.548 relative to the former gives equality. At equal weights, HX has 160,009 BTC less fast exposure. At weight zero, W has 193,760 BTC less. The numbers round independently. Weighting is an interpretation outside the engine. Neither score values confidence shocks, selective restrictions, privacy, fungibility or the freedom to choose a spending policy.

## Evidence and assumptions

The source package records snapshot figures, references and reuse terms in [simulator/data/inputs.json](simulator/data/inputs.json). The running page uses constants in `simulator/model.js`, so opening it does not refresh the data. The figures below come from those records. The calculations can be reproduced without downloading the original snapshots.

### Snapshot data and derived inputs

| Basis | Quantity | How the model uses it |
|---|---|---|
| Reported by [Bitview via the archived size bands](https://github.com/FF-GardenFn/shrincs-plus-research/blob/af713c381eda214ea861f114a5da7fe3c2096b6e/proposal/background/spend-affordability/data/bands.json), block 978,959, 6 Dec 2026 | 20,121,519.84183232 BTC in 161,904,457 unspent transaction outputs (UTXOs) | Starting distribution by output size. An output is neither an owner nor a wallet. |
| Reported by the [public-key census](https://delvingbitcoin.org/t/3834/29), block 981,048, 21 Dec 2026 | 5,617,017.06 of 20,128,047.94 BTC exposed. Of the exposed BTC, 2,024,170 was at least ten years old. | Basis for the default public-key rate. Age alone cannot establish that an output will never move. |
| Reported by [Written in Bitcoin](https://writteninbitcoin.com/en/quantum), block 980,871, 20 Dec 2026 | Public-key exposure by output size | Optional size-specific rates. The simulator combines these with the 6 December distribution. |
| Derived from [input weights by address type](https://gist.github.com/anlan666/711de4b0dc6e3a93bcb83ff3dc5cd5c3) | `(367.93 + 214) / 4 ≈ 145.5` virtual bytes (vB), rounded up to 146 | First move, one input and one output. The weighting includes small outputs excluded from the simulation. Later upgrades use a fixed 128 vB estimate. |

**Constructing the common pool.** The model excludes 123,177,979 outputs below 0.001 BTC, holding 10,378.66921557 BTC. The amounts come from the snapshot. Choosing the cutoff is a modelling decision. The model then removes an assumed 2.02 million BTC (`dorm`) as permanently inactive.

```text
Starting pool = 20,121,519.84183232 − 10,378.66921557 − 2,020,000
              = 18,091,141.17261675 BTC
```

The excluded 2.02 million is allocated 90% to the 10–100 BTC band at 50 BTC per output, 6% to 100–1,000 BTC and 4% to 0.1–1 BTC at their respective band means. This assumed split leaves approximately **38.42 million outputs**. Fractional counts are expected because the model works with shares of groups. A separate setting, `stay`, leaves BTC **inside** the pool on old addresses under every option.

**Deriving public exposure.** The census mode treats removed BTC as exposed up to the census's 2,024,170 BTC old-and-exposed total. It removes the entire dormant amount from the denominator. At the starting settings,

```text
e = (5,617,017.06 − 2,020,000) / (20,128,047.94 − 2,020,000)
  = 0.1986419007 ≈ 19.86%
```

This applies a 21 December rate to a 6 December population. It also uses the BTC rate as a proxy for the share of **outputs** exposed. Both choices introduce uncertainty. The recent-output figure of about 25% mentioned in the interface is context only.

- The starting `expMode` is `census`, which uses the calculation above. The stored value of 20% for `exp` takes effect only in manual mode (`free`).
- `expMode = size` uses separate BTC and output rates. For counts in the 0.001–0.01 BTC band it borrows the next band's rate, affecting about 56% of included outputs. The function `fitN` adjusts count shares to keep average exposed and hidden output sizes within each band.
- `bareX` multiplies the old-address public rate for new bare paths, capped at 100%. The default multiplier of one is an assumption about reuse. Paid moves to hide keys can subsequently reduce exposure.

### Behaviour and policy settings

None of the following starting values is a measured adoption forecast. Percentages describe shares of BTC in the relevant group. The same behavioural fractions are applied to that group's output count.

| Question | Starting choice | Parameters |
|---|---|---|
| When does migration begin? | Month 0 is December 2026. Activation in month 12, both wallet types ready six months later. No design-specific offsets. | `act`, `actW`, `actH`, `actD`, `rP`, `rK`, `xW`, `xH` |
| How quickly do people move? | Nine-month adoption half-life. Same pace under Waystone. Nobody takes an earlier, less preferred wallet or stays put under all options. | `half`, `paceW`, `interim`, `stay` |
| Who prefers bare k1? | 20% of potentially mobile BTC in each size group. | `bL`, `bM`, `bS` |
| Who refuses Waystone? | 25% of bare-preferring BTC. Half of these holdouts can reconsider, with an 18-month half-life. | `holdMode`, `hold`, `holdFix`, `temp`, `come` |
| Who accepts a strict default? | 50% of eligible BTC in single-signer wallets. Reach of 80% there and 50% elsewhere. Acceptance of 90% when offered, with no extra rollout delay. | `single`, `covS`, `covO`, `accept`, `defStart` |
| What happens after a move? | Flexible bare-k1 users upgrade at 10% per year. No paid key hiding. | `later`, `rot` |
| Can owners use backups? | 90% coverage for each eligible class. Commitment and use start with stronger wallets. **The 90% assumption is unverified**, including for permanent holdouts. | `backup`, `backupPub`, `backupPerm`, `commit`, `use` |
| What does a DoubleStone label do? | It persuades nobody at the start. **What persuaded owners would do next is also an assumption**, described under [population and wallet availability](#population-and-wallet-availability). | `vis`, `strictUse` |
| What constrains migration? | 30% of block space, large outputs first, 2 sat/vB. | `block`, `order`, `fee` |
| What comparison is shown? | Hypothetical event in month 48, all included sizes counted, 90% adoption target and a 50,000 BTC practical tie band. | `T`, `minBand`, `target`, `tie` |

## Worked example

Choose **Reset** or open the page with `#s323`. The question is why strict defaults can leave **more** BTC with a bare path than Waystone while leaving **less** BTC exposed in the fast scenario.

### 1. Follow the first month of migration

Of the starting pool, 20% prefer bare k1. Of those, 25% initially refuse Waystone. That gives **5% of the pool** as holdouts, split into 2.5% permanent and 2.5% temporary. The other 15% prefer bare k1 but are flexible.

```text
Wallet reach       = 0.50 × 0.80 + 0.50 × 0.50 = 0.65
Effective take-up  = 0.65 × 0.90 = 0.585
```

The 58.5% applies to **BTC whose owners prefer bare k1 but are willing to use a stronger wallet**. Applied to the initial 15%, it represents 8.775% of the pool. Actual moves depend on timing.

At month 18 the first wallets have just become available. The first full interval ends at month 19. Let `V` be the starting BTC pool, `g` the share of eligible waiting BTC that requests a move this month, and `u` the share of the whole pool that reconsiders before those requests.

```text
g = 1 − 2^(−1/9)            ≈ 0.07412529
u = 0.025 × (1 − 2^(−1/18)) ≈ 0.00094440
```

There is enough block space for every request in this interval. Both Hashstone variants can move all willing groups. Waystone can move the initial 95% willing to use it plus those who just reconsidered.

| Month 19 balance | Calculation | BTC |
|---|---|---:|
| Moved under Waystone | `V × g × (0.95 + u)` | 1,275,227 |
| Moved under either Hashstone policy | `V × g` | 1,341,011 |
| Of which bare under plain Hashstone | `V × g × 0.20` | 268,202 |
| Of which bare under strict defaults | `V × g × [0.20 − 0.585 × (0.15 + u)]` | 149,788 |

### 2. Compare the balances at month 48

After 30 monthly intervals, the simulator produces the balances below. BTC figures are rounded separately. The last two columns are calculated from unrounded values.

| Policy | On old addresses | New, bare path | New, no bare path | Slow exposure | Fast exposure |
|---|---:|---:|---:|---:|---:|
| Waystone | 2,393,763 | 0 | 15,697,378 | 475,502 | 2,393,763 |
| Plain Hashstone | 1,794,869 | 2,840,864 | 13,455,409 | 920,851 | 2,586,838 |
| Strict defaults | 1,794,869 | 1,574,320 | 14,721,953 | 669,262 | 2,233,754 |

Under these settings, both address types have the same public rate `e`, nobody pays to hide a key, all sizes count, and all new bare outputs were created when backup support was available. Write `L` for BTC on old addresses and `B` for BTC on new addresses with a bare path.

```text
Slow exposure = e × (L + B)
Fast exposure = L + B × [e + (1 − e) × (1 − 0.90)]
```

For strict defaults, public bare keys account for **312,725.87 BTC**. Hidden bare keys without a usable backup add **126,159.39 BTC**. That gives **438,885.26 BTC** of fast exposure on new addresses.

Compared with Waystone, strict defaults leave **598,894.54 BTC less on old addresses**. Subtract the 438,885.26 BTC still exposed on new addresses and the net reduction is **160,009.28 BTC**. Plain Hashstone leaves the same amount on old addresses as strict Hashstone and adds 791,969.43 BTC of fast exposure on new ones, leaving **193,074.89 BTC more** exposed than Waystone.

### 3. Change one assumption

Keep everything else fixed and let `b` be usable backup coverage among permanent holdouts, expressed from zero to one. The model counts 326,478.75 BTC of their hidden bare balance in this calculation.

```text
Strict fast exposure − Waystone fast exposure
    = 133,821.59 − 326,478.75 × b   BTC
```

At zero coverage, Waystone leaves 133,822 BTC less exposed. At 90%, strict Hashstone leaves 160,009 BTC less exposed. Equality occurs at **about 41%**. With the chosen ±50,000 BTC band, **26% through 56%** on the whole-percent slider is too close to call. The threshold depends on the other inputs. In particular, a permanent holdout is someone who refuses to give up a bare path. Whether that owner would also set up and maintain a usable backup is an open question.

### 4. Compare the two backup thresholds

At month 48, with the other starting assumptions fixed, the same comparison gives two different answers depending on who can recover.

| Coverage varied | Monthly equality, HX versus W | Whole percentages within the 50,000 BTC band |
|---|---:|---:|
| Permanent holdouts alone, ordinary coverage 90% | 40.99% | 26–56% |
| Page control, ordinary and permanent together | 77.32% | 74–81% |

For the page’s control, the continuous tie interval is approximately 73.35%–81.28%. At exactly 73%, W leads by 54,462 BTC, just outside the band. Above each equality point HX has the smaller fast score. Below it W does. A lower score can still fall within the practical tie band. At 50% on the page’s control W leads by about 345,000 BTC. A backup means a usable, available spending path including the necessary keys, hardware and procedures. The model takes effective coverage as an input.

## Monthly calculation

### Population and wallet availability

`pool()` retains nine output-size bands for exposure and cutoff calculations. For behaviour and block space the simulation groups **individual outputs** into small (0.001 to below 1 BTC), medium (1 to below 100 BTC) and large (100 BTC or more). One owner can have outputs in several groups.

`people()` first removes the common `stay` fraction from those who might move. It then applies each group's bare preference. In linked mode, the holdout share of mobile BTC equals the bare preference multiplied by the refusal rate (`hold`). In fixed mode, `holdFix` requests a share of the whole pool, initially 5%, distributed in proportion to bare-preferring BTC. The code caps an impossible request at the available amount and flags it. Check `holdouts.possible` in JSON.

`dates()` keeps activation and wallet readiness separate. Each design starts at the first month it has a wallet capable of creating, signing and recovering with an allowed key type.

| Date | Calculation |
|---|---|
| Activation | Common `act` plus `actW` for W or `actH` for H and HX. D and DX add `actD` to Hashstone's planned date, `act + actH`. Each result is then limited to month zero or later. |
| Stronger wallet | Activation plus `max(0, rP + x)`, where `x` is `xW` for W and `xH` for H, HX, D and DX. |
| Bare wallet | Activation plus `max(0, rK + xH)` where permitted. |
| Strict offer | Stronger wallet date plus `defStart`, for HX and DX. |
| Backup commitment | Stronger wallet date plus `commit`, bounded below by activation. |
| Backup use | Stronger wallet date plus `use`, bounded below by commitment. |

A shared delay in `rP` affects every stronger wallet. It can leave a period when only bare wallets are available under Hashstone. A delay in `xW` affects Waystone alone. A delay in `xH` affects both Hashstone and DoubleStone options. These changes therefore answer different questions.

The activation offsets describe **planned** dates, so the real gap can be smaller. With `act = 3`, `actH = −5` and `actD = 4`, Hashstone is planned for month −2 and DoubleStone for month 2. Hashstone's date is limited to month 0, so they activate two months apart, not four.

Owners normally wait for the wallet they prefer. Among owners willing to use either type, the `interim` fraction takes the first available type. Holdouts wait for bare k1 unless they reconsider. Before a strict offer exists, those who would accept it behave like other bare-preferring owners. The offer does not retroactively upgrade existing outputs. The model assumes no extra adoption friction from making an option the default.

**How a DoubleStone label works here.** `vis` is the share of flexible bare-preferring BTC whose owners a public label persuades. From activation, those owners follow every rule for owners who prefer stronger keys. They wait for a stronger wallet, except for the `interim` fraction, which takes whichever wallet comes first. Anyone who took bare k1 that way upgrades at the normal pace and pays for a second move. Defaults act on the flexible owners the label did not persuade. Holdouts ignore the label unless they reconsider. Those who had not yet moved then respond like other flexible owners. Those already on bare k1 stay there until they upgrade at the `later` rate.

**This is an assumption about behaviour.** No measurement was found of how many owners a label would persuade, or of what they would do before a stronger wallet exists. Another reading is that a label works only at the moment of choice. Owners would then take bare k1 if it came first and upgrade slowly. Versions 3.2 to 3.2.2 gave that result, without documenting it. The two readings differ only when `vis` is above zero and bare wallets come first. `BEFORE-AND-AFTER.md` compares them.

At `vis = 0` and `actD = 0`, D matches H and DX matches HX. The separate `strictUse` setting (80%) affects the displayed address split only. A permissive address can contain no bare path.

### Order of events in `sim()`

For an eligible interval of `d` months, a half-life of `h` months gives a transition fraction of `1 − 2^(−d/h)`. An annual fraction `a` gives `1 − (1 − a)^(d/12)`. The normal step is one month. Dates inside a step use the available fraction of that step.

1. **Reconsider.** Once stronger wallets exist, temporary holdouts move into the flexible group at the `come` rate. This can affect owners waiting, already queued or already on bare k1.
2. **Calculate upgrade demand from existing balances.** Flexible bare users follow `later`. Users who wanted stronger keys but took bare k1 in the meantime, including those a DoubleStone label persuaded, catch up using the normal adoption half-life. New bare outputs cannot upgrade in this same step.
3. **Queue and serve first moves.** Apply the adoption fraction to eligible BTC still waiting. Waystone's half-life is `half × (1 + paceW/100)`. A first move ends on a stronger or a bare path according to the policy and wallet availability when served.
4. **Serve upgrades.** Spend remaining capacity on second moves from bare to stronger paths. Unserved first moves and upgrades stay queued.
5. **Hide keys.** If `rot` is positive, owners can pay to move public-key coins to fresh addresses of the same type using spare capacity. This can occur even before activation. A later migration retains the reduction in public exposure. The common `stay` group never rotates.
6. **Record balances.** The month-end record reflects all preceding steps. Backup usability counts at the deadline itself. An early bare output can acquire a backup only if spent again after commitment support begins. Eligibility, assumed coverage and usability are separate conditions.

The `backup` rate applies to eligible hidden bare keys, `backupPub` to public ones. For permanent holdouts, `backupPerm` overrides both. A backup on a public key can lower the amount with no alternative spending path while leaving both exposure scores unchanged.

### Capacity and cost

Each month allows `30.4 × 144 × 1,000,000 × block/100` vB. The starting 30% supplies 1,313,280,000 vB. Month 19 requires about 416 million vB under either Hashstone policy. When demand exceeds capacity, `large` serves large, then medium, then small groups. `shared` fulfils the same fraction of each group's requested vB. The rule applies separately within each priority stage.

First moves and old-address rotations use `vb` (146 initially). Later upgrades and bare-path rotations use 128 vB. For cumulative totals through the selected month,

```text
fees in BTC = (vFirst + vLater + vRot) × fee in sat/vB ÷ 100,000,000
```

At month 48 and 2 sat/vB, fees total **97.34 BTC for W, 103.33 for H and 102.05 for HX**. The options moved different amounts. The fee rate does not change demand or reduce recorded balances. The separate everyday-payment examples in the interface do not enter these totals. The model omits fee bidding, batching, ongoing spending and wider economic effects.

### Balance checks

Paired fields use the suffix `B` for BTC and `N` for output counts. Within floating-point tolerance,

```text
allB   = legB + bareB + strongB
movB   = bareB + strongB
pathB  = legB + bareB
allB   = strongB + safeB + hidB + pubB
```

The field `onlyB` subtracts all bare BTC with usable backups from `pathB`, including BTC with public keys. In the last identity, `safeB` is hidden bare BTC with a usable backup, `hidB` is hidden BTC with no safe alternative, and `pubB` is public-key exposure. The ledger adds the two excluded populations back separately to reconcile the original snapshot.

The risk scores are `slowB` and `slowB + stuckB`. With every included size counted, `slowB = pubB` and `stuckB = hidB`. Raising `minBand` filters only the risk scores. The smaller included outputs still consume capacity and contribute to fees and adoption.

## Timing and sensitivity

### Which start dates qualify?

`outcome()` reports **alternative exposure minus Waystone exposure**. A positive gap means Waystone leaves less exposed. For the timing search, `match()` subtracts the moving option's exposure from the fixed option's. A nonnegative result qualifies the moving option.

The search changes activation while preserving the moving design's implementation delays. The earliest possible wallet date assumes activation in month 0. The search checks every whole wallet month from that date through the event date. Each column below keeps the other option's first wallet fixed at month 18.

| Comparison at month 48 | Gap in BTC | Latest Waystone wallet month | Latest alternative wallet month |
|---|---:|---:|---:|
| Plain, slow | +445,349 | 28 | None |
| Plain, fast | +193,075 | 19 | 16 |
| Strict defaults, slow | +193,760 | 23 | 7 |
| Strict defaults, fast | −160,009 | 16 | 19 |

**A qualifying month, an equal result and a practical tie are different.** The code uses a tolerance of 0.001 BTC for numerical equality. The practical band is a user choice in thousands of BTC. For plain Hashstone in the slow scenario, Waystone leaves 36,272 BTC less at month 28 and 24,024 BTC more at month 29. Both are practical ties. Only month 28 of those two qualifies. Rounding the estimated equality date of 28.61 to 29 would give the wrong answer.

JSON lists all qualifying runs in `whole`, exact whole-month matches in `wholeLevel` and practical ties in `wholeTie`. Check the intervals if there is more than one. The solver samples between whole months, checks turning points and verifies candidate equalities. A backup deadline can cause a jump across zero without an equal result. In `#s323-T-24-use-6`, moving HX against fixed W in the fast case gives 109,230 BTC less exposure at month 18 and 417,101 more immediately afterwards.

### Milestones and uncertainty

| First month reaching 90% of the starting BTC pool | W | H | HX |
|---|---:|---:|---:|
| On new addresses | 54 | 48 | 48 |
| No bare path | 54 | 132 | 72 |

These are hypothetical trajectories even beyond the selected event date. The code does not simulate a response to that event. `milestone()` checks the 120 months shown and can search to month 3,000. `ceiling()` gives the most that could ever qualify. A target above that limit is reported as never reached. A target equal to it is usually only approached: some of the remaining owners move each month, so the gap shrinks but never closes. It counts as reached only if nobody left could add to it.

`settles()` decides that from the groups of owners, not from the share. Moving to a new address is always only approached, because a fraction of the willing owners is always still deciding. The same is true of losing the bare path under Waystone, or if `later` is above zero. Otherwise it depends on whether anyone could still choose a stronger wallet: owners who prefer stronger keys, or flexible owners whom a strict default or a label wins over. If nobody could, the share stops growing in the month bare wallets arrive. Comparing shares cannot settle this. When blocks are nearly full, the queue can hold moves back until the owners still deciding hold far less than one satoshi, and rounding then hides them.

Here is a limit that is really reached. In `#s323-target-75-act-3-rP-0-rK-2-interim-100-half-1-block-100-bL-100-bM-100-bS-100-hold-0-later-0`, stronger wallets have the first two months to themselves and 75% of BTC takes them. Bare wallets then arrive, everyone still waiting uses those, and nobody upgrades. The share with no bare path is 75% from month 5 onwards. The separate *willing BTC* measure excludes the common stayers for all options and also excludes permanent holdouts for Waystone. Its target therefore covers less BTC for Waystone at the starting settings. If less than one satoshi is willing, the share is undefined. The page then shows N/A, and JSON gives a null month with the reason `no_willing_btc`.

- **Time resolution.** The archived technical interface reruns eight comparisons at 16 steps per month: both Hashstone and both DoubleStone options against Waystone, in each kind of break. It warns when a result category changes and names the option. One warning covers both DoubleStone and Hashstone only if their balances agree and both fall in the same category at both step sizes. Neither step size is the true answer. A change means that the result is sensitive to the method. The check covers the chosen dates, not every alternative start. In `#s323-T-24-block-3-rot-30-order-shared`, moving HX in the slow case produces several estimated crossings. Only months 21–24 qualify at 1, 16, 64 and 256 steps. Give priority to whole months.
- **Sensitivity ranges.** The technical interface’s chart varies one setting at a time over up to five distinct points per hand-chosen range. The headline range excludes the event month. Range widths influence the ranking. The bars have no statistical confidence interpretation.
- **Different thresholds.** `holdoutBackups()` varies permanent-holdout backup coverage. `reachNeeded()` varies effective take-up of wallet defaults among flexible users. The starting fast comparison reaches equality at about 41% for the former and 32% for the latter. They refer to different populations. The page applies `reachNeeded()` to Hashstone. Called with `'D'`, it answers the same question for DoubleStone with strict defaults.

**This page compares the five-way result** at one and 16 steps per month. If only a comparison without strict defaults is sensitive, its warning is scoped to that comparison. For example, `#s323-hold-31` keeps the same strict leaders. At `#s323-vis-20` the overall result is sensitive. The copied summary and, where applicable, the additional JSON field `five_option_time_step` identify the scope. The compact share text flags an unsettled overall result only.

**The warning is a diagnostic.** Set refusal on the page to 10% and backup coverage to 47%, starting from Reset. The monthly gap favouring W over HX is 54,801 BTC. At 16 steps it is 50,105 BTC. Both sit just outside the tie band. At 256 steps the gap is 49,806 BTC, inside that band. Do not infer convergence from the absence of a warning.

### Refusal sensitivity

**Refusal** is the share of bare-k1-preferring BTC whose owners initially refuse every Waystone-compatible option (`hold`). The starting setting is 25%, and half of that BTC can reconsider. Both figures are illustrative assumptions. No public survey of either was found.

This table changes refusal alone, one whole percentage at a time. It uses the simulator's normal monthly steps.

| Refusal, fast break in month 48 | Strict defaults | Plain Hashstone |
|---|---:|---:|
| Waystone leaves less exposed | 0% to 14% | 0% to 31% |
| Practical tie, 50,000 BTC or less | 15% to 19% | 32% to 35% |
| Hashstone leaves less exposed | 20% to 100% | 36% to 100% |
| Mathematically equal | 16.6% | 33.4% |

So at the starting settings, a number nobody has measured decides who leads in a fast break. **In a slow break, Waystone leaves less exposed at every refusal share from 0% to 100%**, against both forms of Hashstone and at both step sizes below.

**Numerical resolution.** Finer steps change two of these classifications. Both sit at the edge of the tie band, so treat 14% and 31% as borderline. No other whole percentage changes. The points of mathematical equality move by about 0.3 percentage points at most.

| Result that depends on the time step | 1 step a month | 256 steps a month |
|---|---:|---:|
| Strict defaults, 14% refusal | Waystone by 50,135 BTC | Tie, 47,363 BTC |
| Plain Hashstone, 31% refusal | Waystone by 55,746 BTC | Tie, 48,914 BTC |
| Strict defaults, equality | 16.6% | 16.5% |
| Plain Hashstone, equality | 33.4% | 33.1% |

**Linked and fixed holdouts.** The two modes describe the same thing in different units. The code turns a fixed holdout share into a refusal share by dividing it by the share of the pool that prefers bare k1. Holdouts of 5% of the pool mean 25% refusal when 20% prefer bare k1, but 12.5% when 40% do.

| Prefer bare k1 | Holdout mode | Refusal | Strict defaults, fast break |
|---:|---|---:|---:|
| 20% | Linked, 25% | 25% | Hashstone by 160,009 BTC |
| 20% | Fixed, 5% of the pool | 25% | Hashstone by 160,009 BTC |
| 40% | Linked, 25% | 25% | Hashstone by 320,019 BTC |
| 40% | Fixed, 5% of the pool | 12.5% | Waystone by 157,582 BTC |
| 40% | Linked, 12.5% | 12.5% | Waystone by 157,582 BTC |

In linked mode, raising the bare-k1 preference makes each gap bigger in proportion. It doesn't change which design leaves less exposed, as long as block space isn't short. In fixed mode it also lowers refusal, and that is what reverses the result.

**No backup for permanent holdouts.** Set `backupPerm` to 0% and leave the other backup rates at 90%. In a fast break, Waystone then leaves 133,822 BTC less exposed than strict defaults and 486,906 less than plain Hashstone. At 256 steps a month those are 129,974 and 480,742. At the starting 90%, strict defaults leave 160,009 less than Waystone.

**Break-even refusal and backups.** This table sets `backup`, `backupPub` and `backupPerm` to the same rate. It shows the refusal share at which the two designs are mathematically equal in a fast break, at 256 steps a month, with the simulator's monthly figure in brackets. Below it Waystone leaves less exposed. Above it Hashstone does.

| Usable backups, all owners | Strict defaults | Plain Hashstone | Strict ÷ plain |
|---:|---:|---:|---:|
| 90% | 16.5% (16.6%) | 33.1% (33.4%) | 0.50 |
| 50% | 50.1% (50.5%) | 75.4% (76.0%) | 0.66 |
| 40% | 63.4% (63.8%) | 86.7% (87.3%) | 0.73 |

At 90% coverage, strict defaults roughly halve the break-even refusal share. At 40% they lower it by only about a quarter. So how much defaults help depends heavily on backups. At 20% coverage, neither form of Hashstone reaches equality, even if every owner who prefers bare k1 refuses. `backupPub` is included for consistency and doesn't affect the fast score. No backup rate affects the slow score.

These tables show which assumptions decide the result. They are not evidence of what owners will do. The question for wallet developers is: of the users who would choose bare k1, how many would stay on old addresses rather than use any Waystone-compatible option, and how many of those would keep a working backup?

`node simulator/tests/refusal.js` prints all four tables from the model.

### Assumptions worth challenging

Change only the listed values from the starting settings. The entries show **HX minus W** in the fast scenario. The comparisons isolate specific policy questions.

| Question | Settings | Difference in BTC |
|---|---|---:|
| Stronger wallets take 12 months after activation. Can early bare outputs include a backup? | `rP=12`, commitment at stronger-wallet readiness | +598,817 |
| Same delay, commitment available six months earlier | `rP=12, commit=-6` | −220,728 |
| Strict defaults offered 12 months after stronger wallets | `defStart=12` | +62,362 |
| With only 3% of block space available, who moves first? | `block=3, order=large` | −64,489 |
| Same capacity, proportional allocation | `block=3, order=shared` | +375,974 |

The first pair shows why wallet readiness and recovery capability should be estimated separately. The delayed-defaults row isolates the effect of when wallets start offering the policy. The final pair shows how the same number of available bytes can move very different BTC values. Neither pair establishes which combination is likely.

## Reproduction

**In the browser**, reset the page and export JSON for settings, timing intervals and warnings. The CSV contains months 0–120 for all five options. Its values are rounded and it carries no warnings. For current bare BTC without a usable backup, subtract `old_address_btc` from `k1_only_usable_way_btc`. The column `bare_k1_created_before_backups_btc` records creation history. It can include outputs subsequently re-spent. Settings saved here use the prefix `s323`. Links from v3.2, v3.2.1 and v3.2.2 use `s32`. They still open and give the same Waystone and Hashstone numbers. DoubleStone's numbers can differ if `vis` is above zero and bare wallets come first, and the page says so.

**From the repository root**, use Node.js 20 or newer. The quick check runs against the displayed page. The next example uses the frozen source to print the four signed differences and latest qualifying dates, followed by the refusal tables. The last line is an optional longer test of the reference release and requires Python 3. The current browser check is described in the [README](README.md).

```sh
node tests/quick-check.cjs index.html
node - <<'JS'
const m = require('./simulator/model.js')
const s = m.START
for (const option of ['H', 'HX']) {
  for (const kind of ['slow', 'fast']) {
    const gap = m.outcome(s, option, kind).d
    const latest = dir => m.match(s, option, kind, dir).latest
    console.log(option, kind, Math.round(gap), latest('W'), latest('O'))
  }
}
JS
node simulator/tests/refusal.js
(cd simulator && node tests/run.js --python)
```

<details>
<summary>Independent calculation of the worked example in 30 monthly steps</summary>

This shorter calculation uses the starting assumptions only. It needs no simulator files. It works because all groups have the same preferences, capacity never binds, wallets arrive together and nobody rotates. All running quantities are fractions of the starting pool. The flexible bare balance can upgrade only after a first move. Temporary holdouts who reconsider join the flexible group before that month's upgrades.

```js
const V = 20121519.84183232 - 10378.66921557 - 2020000
const e = (5617017.06 - 2020000) / (20128047.94 - 2020000)
const g = 1 - 2 ** (-1 / 9)       // first moves
const r = 1 - 2 ** (-1 / 18)      // reconsideration
const upgrade = 1 - 0.90 ** (1 / 12)

for (const [option, takeUp] of [['H', 0], ['HX', 0.585]]) {
  let wayMoved = 0, hashWaiting = 1
  let temporary = 0.025, temporaryBare = 0, flexibleBare = 0
  for (let month = 19; month <= 48; month++) {
    temporary *= 1 - r
    wayMoved += g * (1 - 0.025 - temporary - wayMoved)
    const first = g * hashWaiting
    // Of the 20% preferring bare k1, exclude both kinds of holdout.
    const flexibleFirst = first * (0.20 - 0.025 - temporary)
    flexibleBare = (flexibleBare + r * temporaryBare) * (1 - upgrade)
                 + flexibleFirst * (1 - takeUp)
    temporaryBare = temporaryBare * (1 - r) + first * temporary
    hashWaiting -= first
  }
  const permanentBare = 0.025 * (1 - hashWaiting)
  const bare = V * (flexibleBare + temporaryBare + permanentBare)
  const old = V * hashWaiting
  const wayOld = V * (1 - wayMoved)
  const slowGap = e * (old + bare - wayOld)
  const fastGap = old + bare * (e + (1 - e) * 0.10) - wayOld
  console.log(option, Math.round(slowGap), Math.round(fastGap))
}
// H   445349   193075
// HX  193760  -160009
```

</details>

### Source map

The root `index.html` is the standalone release. The build writes the same bytes to `app/index.html`. The current guide is embedded in Methodology and sources and available under Downloads. The reference page in `simulator/` retains the historical guide.

| Path from the repository root | Contents |
|---|---|
| `simulator/model.js` | `START`, `pool`, `people`, `dates`, `sim`, `outcome`, `timeStep`, thresholds and milestones |
| `simulator/state.js` | Ranges, 22 named scenarios, saved-link encoding and sensitivity ranges |
| `simulator/checks.js` and `simulator/tests/` | Original in-page checks, regression and Python tests |
| `simulator/data/inputs.json` | Input provenance, blocks, units, transformations and reuse notes |
| `simulator/shell.html`, `simulator/ui.js` | Reference page sections, original analysis, CSV and JSON |
| `app/build.py` and `app/src/` | Single-file assembly, display adaptations, controls, charts, warnings and exports |
| `tests/quick-check.cjs` and `app/tests/quick.py` | Selected engine results and focused interface regression checks |
| `baseline/v3.2.5/` | Reference HTML, three scripts and original release manifest for comparison |

The Python implementation checks a subset of BTC balances and timing cases under the same assumptions. It uses monthly steps only. Its scope excludes congestion, paid hiding, size-specific exposure, size cutoffs, fixed holdouts, output counts, fees, milestones, DoubleStone and multiple crossings within one month. A second script, `simulator/tests/doublestone_check.py`, covers DoubleStone's balances, block space and conversion thresholds in 14 cases, with the same limits otherwise. It does not check DoubleStone's start dates or milestones. Agreement checks arithmetic. Evidence about production wallet support, user choices and recovery practices must come from outside the simulator.

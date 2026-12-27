# How the Bitcoin Migration Simulator works

**Engine v3.2.5 · Interface 4.1.0 · 27 December 2026**

[Using the simulator](README.md) · [Comparisons with published data](COMPARISONS.md) · [Change history](CHANGELOG.md)

[Mathematical overview](#mathematical-overview) · [Worked example](#worked-example) · [Equation and test guide](#equations-code-and-tests) · [Reproduce the results](#check-the-overview)

## Mathematical overview

**BTC can stay exposed on old addresses or after moving to new ones.** If k1 (secp256k1) signatures alone can authorise a spend, the simulator calls this **bare k1** (standalone k1). An address can allow bare k1 and also offer a stronger backup path.

Choose a hypothetical date when k1 fails. The model assumes P-521 (another elliptic curve) and SHRINCS (hash-based signatures) remain secure. It estimates exposure under your assumptions. It makes no forecast of theft.

### What do the two cards count?

- **Slow break = P.** P counts BTC spendable by k1 alone whose public key is already exposed. A backup cannot remove this exposure.
- **Fast break = P + U.** U counts BTC with a hidden k1 key whose owner has no safe alternative way to spend. Revealing the key during a spend now matters too.

The sum weights the two harms equally. Each BTC counts once.

### What changes between proposals?

- **Waystone** excludes bare k1 on new addresses. At Reset, owners of 20% of modelled BTC prefer bare k1. A quarter of that group initially refuses Waystone (5% of the pool). Half of those refusals are permanent. The rest have an 18-month reconsideration half-life.
- **Hashstone** permits bare k1. Strict defaults offer k1 + P-521 with an opt-out. At Reset, 65% wallet coverage × 90% acceptance gives 58.5% take-up among BTC whose owners prefer bare k1 but are open to switching.
- **DoubleStone** uses two visibly different address types. One permits bare k1 and one excludes it. The model varies how the label affects choices and when DoubleStone activates. Strict defaults can also apply.
- **A consensus-enforced address flag** could make the same distinction visible. The model uses DoubleStone as a proxy for visibility and timing. It gives the flag no separate score and cannot compare privacy, fungibility or implementation costs.

### What happens at Reset?

The starting pool is 18.09 million BTC (18,091,141.17 BTC rounded to two decimals). It excludes outputs below 0.001 BTC and 2.02 million BTC assumed never to move. The model treats the keys for those 2.02 million BTC as already public. Adding it back as a fixed exposure would raise every score equally.

The rules activate in month 12. Wallets and usable backups become available in month 18. The first full month of moves ends in month 19. At Reset there is enough block space for every request.

- **First moves.** Each month, owners request a move for `1 − 2^(−1/h)` of eligible BTC still waiting. A nine-month half-life (`h = 9`) gives 7.41%.
- **Later upgrades.** Flexible bare k1 holders request upgrades at an assumed annual rate of 10%. The monthly rate is `1 − 0.90^(1/12)`, about 0.87%.

### Why do the cards disagree?

The model treats old addresses as k1-only with no usable backup. The census and assumed exclusions give an estimated public-key share `e` of 19.86419%. At Reset, new bare paths have the same assumed public share and 90% of the hidden BTC on those paths has a usable backup.

| Month 48, BTC | Old addresses | New with a bare path |
|---|---:|---:|
| Waystone | 2,393,763.08 | 0 |
| Hashstone or DoubleStone, plain | 1,794,868.53 | 2,840,863.53 |
| Hashstone or DoubleStone, strict | 1,794,868.53 | 1,574,319.76 |

For these starting assumptions, use the two balance columns as `old` and `bare`. The 0.10 represents hidden bare BTC without a usable backup.

```text
P = e × (old + bare)
U = (1 − e) × (old + 0.10 × bare)
```

| Month 48, BTC | P · Slow | U · Hidden, no safe spend | P + U · Fast |
|---|---:|---:|---:|
| Waystone | 475,502 | 1,918,261 | 2,393,763 |
| Hashstone | 920,851 | 1,665,987 | 2,586,838 |
| Hashstone with strict defaults | 669,262 | 1,564,492 | 2,233,754 |
| DoubleStone | 920,851 | 1,665,987 | 2,586,838 |
| DoubleStone with strict defaults | 669,262 | 1,564,492 | 2,233,754 |

Refusal leaves more BTC on old addresses under Waystone. Strict Hashstone moves more BTC. Public keys on some new bare paths raise P, while usable backups reduce U.

Compared with Waystone, strict Hashstone leaves **193,760 more BTC** in P and **353,770 fewer BTC** in U. The fast total falls by **160,009 BTC**. Each difference uses unrounded values. Refusal and backup rates are assumptions.

### Try it yourself

Start each experiment from Reset at month 48.

1. Reduce **Usable backup coverage** from 90% to 60%. This changes coverage for ordinary holders and permanent holdouts together. Waystone leads both cards. Strict Hashstone has **218,469 more BTC** at risk in the fast break. Slow amounts stay unchanged.
2. Choose **Waystone wallets ready 7 months later**. Strict Hashstone and strict DoubleStone lead both cards.
3. At Reset, DoubleStone and Hashstone match because they activate together and the label persuades nobody. Under **More assumptions**, set DoubleStone’s visibility effect to 30%. **With strict defaults on both**, DoubleStone leaves **75,144 fewer BTC** at risk in the fast break than Hashstone. Keep that setting and delay DoubleStone by one month. It now leaves **67,165 more BTC** at risk.

## About the detailed sections

All results below use the v3.2.5 starting settings and monthly steps unless a change is specified. The model is deterministic. The overview introduces the main results. The following sections explain other settings, timing rules, evidence and limits.

[Failure assumption](#the-failure-assumption) · [Policy choices](#policy-choices) · [Evidence and assumptions](#evidence-and-assumptions) · [Worked example](#worked-example) · [Monthly calculation](#monthly-calculation) · [Timing and sensitivity](#timing-and-sensitivity) · [Refusal sensitivity](#refusal-sensitivity) · [Reproduction](#reproduction)

## The failure assumption

The model assumes that only secp256k1 fails and that P-521 and SHRINCS remain secure. This assumption could favour Waystone if its greater reliance on alternative cryptography introduced additional risks. Hashstone and DoubleStone also rely on these protections through hybrid keys and recovery paths. The simulator does not establish the direction or magnitude of this potential bias.

Independent or correlated failures of the alternative cryptography, and implementation defects in those primitives, are outside scope. No probability of cryptographic failure is estimated. The model does capture selected implementation delays, migration costs and behavioural effects.

## Reading the interface

The page ranks all five options. Start with **Reset**. It has seven main controls and seven presets, including the starting settings. **Waystone wallets ready 7 months later** and **Hashstone wallets ready 7 months later** (which also delays DoubleStone wallets) are sensitivity scenarios, not predictions. The delayed-defaults preset changes only the rollout delay to 12 months. A preset preserves the fee rate and milestone target. Reset restores both.

**More assumptions** holds eight further controls: wallet availability (`rP`, `rK`), migration behaviour (`paceW`, `temp`), wallet defaults (`covS`, `covO`) and DoubleStone or address flag (`vis`, `actD`). A badge counts how many differ from the start. `rP` and `rK` set underlying availability; the main **Wallet readiness** control adds delay for one design on top. A negative `paceW` means a shorter migration time under Waystone. When bare k1 wallets arrive before stronger-key ones, the page says whether early outputs can carry a backup, which depends on `commit`.

**Settings without a control.** A link, a restored browser setting or a preset can carry other values. Every one stays in force and is listed above the results with its value. **Also changed** can alter exposure, **Reporting only** cannot, and **Stored but not in force** is kept for the rule that isn’t selected. Editing a control leaves them alone. Reset clears them.

**Exposed keys on new bare k1 addresses.** This control sets `bareX`, a multiplier of the old-address public-key rate, in 31 steps from 0 to 3. The readout is the resulting share of BTC, rounded. A value from a link that lies between steps is kept until the control is moved. See [exposure on new bare paths](#exposed-keys-on-new-bare-k1-addresses).

**Limitation.** The simulator compares outcomes under specified activation dates. It does not estimate the probability of reaching consensus, activation delays or an upgrade failing to activate. The “Early migration without a soft fork” section below the results includes a scenario where no upgrade activates by December 2030.

**The shared bar scale.** Both cards use the smallest limit of 3, 6, 12 or 24 million BTC that fits every displayed amount. The limit is a plotting choice, independent of the modelled pool. When backup coverage falls from 90% to 60% at Reset, the limit doubles from 3M to 6M. The slow bars halve in width even though their BTC amounts are unchanged. Compare the printed amounts across settings.

**The headline margin.** The lowest rows are classified across all five options. The margin under a leader is then measured against the lowest row of a different proposal (Waystone; Hashstone with or without strict defaults; DoubleStone with or without strict defaults), so it never compares two wallet policies of one proposal. It is omitted if every proposal is among the leaders. Practical ties and unsettled results show no margin of this kind.

**Without strict defaults.** When only strict-default rows are lowest, a second line compares Waystone, Hashstone and DoubleStone without strict defaults, using the same tie band. If that comparison differs between monthly and 16-step calculation, the line says it isn’t settled. It is not shown when the headline itself is unsettled or all five options are equal.

**What would change the result?** Interactive examples that change one assumption at a time, for each kind of break: relative wallet readiness, `rP`, `rK`, `paceW`, initial Waystone refusal, strict-default acceptance and usable backup coverage. Each direction is searched from the exact current setting, in steps of one month or one percentage point (linked refusal steps `hold`, fixed refusal steps `holdFix`), and the nearest qualifying value is shown. An example qualifies when the current result is clear and the same at monthly and 16-step resolution, none of the current lowest options stays among the lowest, and the new result agrees at both resolutions. Nothing is shown for a practical tie, five equal options or a numerically unsettled start. Wallet readiness is left out when imported delays don’t fit the control, and backup coverage when ordinary and permanent coverage differ.

**Tested values are not thresholds.** An example is the first whole step that qualifies, not the point where two options are exactly equal, and it is usually past it because the new leader must clear the tie band. The equality points in [refusal sensitivity](#refusal-sensitivity) and the [worked example](#worked-example) are a different calculation. The list is not a forecast or a full sensitivity analysis, and finding nothing does not mean the result can’t be reversed. The archived [technical interface](simulator/index.html) keeps the broader sensitivity analysis.

**How does exposure change over time?** The first chart is the alternative’s BTC at risk minus Waystone’s by break date: above zero is more at risk than Waystone, below is less. The shaded strip is the practical tie band at the configured threshold, and the zero line is exact equality. The other charts show the share of the modelled pool moved to new addresses (`movB`) and no longer relying on bare k1 (`strongB`). A backup does not remove a bare k1 path. Options whose whole displayed series are identical share one line with a combined label. Closeness within the tie band never merges lines. The detailed table splits exposure into public-key exposure and hidden BTC with no safe spend.

A consensus flag is represented by the same visibility and delay settings as DoubleStone. The model cannot compare their technical or political effects. The archived [technical interface](simulator/index.html) uses the same engine and has more controls, 22 named scenarios and further analyses. Its headline compares Waystone with the two Hashstone policies only.

### Translating the controls

| Quantity | This page | Model setting |
|---|---|---|
| Bare k1 preference | Share of potentially mobile BTC whose owners prefer bare k1, before the Waystone refusal rule | `bL`, `bM`, `bS` by size. Changing the common preference sets all three. A mixed value summarises the different rates. |
| Initial Waystone refusal | Share of all modelled BTC | In linked mode `hold` is a percentage of the bare-preferring group. In fixed mode `holdFix` is a percentage of the entire modelled pool. |
| Exposed keys on new bare k1 addresses | Share of BTC moving to new bare paths whose public key is already known | `bareX`, times the old-address rate, capped at 100%. |
| Usable backup coverage | Changes ordinary and permanent coverage together | `backup` and `backupPerm`. The separate public-key rate `backupPub` does not change exposure. |
| Acceptance of strict defaults | Share accepting when actually offered | `accept` is applied after wallet reach, among eligible owners, and from the offer date. At the start 90% acceptance times 65% reach gives 58.5% of persuadable BTC. |
| Timing | Event date and relative wallet delay | Month 0 is December 2026. Activation, wallet support, default offers and backup use have separate dates. A configured rate can be inactive at the chosen date. |

At uniform preference, the **linked refusal shown on the page** is the potentially mobile fraction of the pool times the bare preference fraction times the linked refusal rate. At the start, 100% × 20% × 25% gives 5%. Half can reconsider. The monthly equality point against strict Hashstone, 16.624% as a linked rate, is about **3.325% of the pool** at the starting preference. A 14% linked rate maps to 2.8% on the page. A 14.01% rate maps to 2.802%. These conditional thresholds describe BTC, not surveyed people.

In fixed mode, preference cannot support a larger refusal than the entire group that prefers bare k1. If 2% never move and 5% of all modelled BTC initially refuse, the common preference must reach 5% ÷ 0.98. The page keeps the feasible limit **5.1020408163265305%**. That many digits let an entry survive a round trip. They imply no empirical accuracy. Entering 5% instead creates a different, infeasible case. Use the settings code or JSON to reproduce any scenario exactly.

## Policy choices

**Bare k1** (standalone k1) means that at least one spending path accepts secp256k1 (k1) signatures alone. A second, stronger path can give the owner a recovery option while leaving the bare path in place. A design that requires k1 **and** another key on the same path can still qualify as having no bare path.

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

The 2.02 million BTC exclusion affects relative percentages. For example, strict Hashstone’s slow exposure is about 41% above Waystone’s at month 48. Adding the excluded BTC to both scores as a fixed public balance reduces that relative difference to about 8%, while the gap remains 193,760 BTC. Setting `dorm` to zero would also change the moving population, so it is a different experiment.

This applies a 21 December rate to a 6 December population. It also uses the BTC rate as a proxy for the share of **outputs** exposed. Both choices introduce uncertainty. The recent-output figure of about 25% mentioned in the interface is context only.

- The starting `expMode` is `census`, which uses the calculation above. The stored value of 20% for `exp` takes effect only in manual mode (`free`).
- `expMode = size` uses separate BTC and output rates. For counts in the 0.001–0.01 BTC band it borrows the next band's rate, affecting about 56% of included outputs. The function `fitN` adjusts count shares to keep average exposed and hidden output sizes within each band.
- `bareX` multiplies the old-address public rate for new bare paths, capped at 100%. The default multiplier of one is an assumption about reuse. Paid moves to hide keys can subsequently reduce exposure.

### Exposed keys on new bare k1 addresses

At the starting settings, 19.86% of BTC moving to bare k1 is assumed to have an exposed public key. This applies the adjusted old-address rate to new bare k1 paths. The rate applies at migration. The model can reduce exposure through subsequent moves to fresh addresses but does not add exposure from later reuse.

In the 21 December 2026 census, 977,559 of about 3.91 million BTC in outputs created since 8 November and still unspent had an exposed key or script. That is 25.0%, or 24.1% excluding Taproot. The corresponding figures were 17.8% for P2WPKH and 33.3% for P2WSH. A new output can pay an old address. These data cannot identify owners, establish why a key became public or estimate the rate for future P2MR outputs. Source: the [census at block 981,048 and its table of outputs created since 8 November](https://delvingbitcoin.org/t/unmigrated-coins-getting-the-data-on-the-table/3834?page=2).

#### How much does public-key exposure matter?

At the starting settings, lower exposure can put Hashstone with strict defaults ahead on both cards. Higher exposure can put Waystone ahead on both. The table is for December 2030 (month 48) with every other assumption at Reset. It compares Waystone with Hashstone with strict wallet defaults, which DoubleStone with strict defaults matches. It does not replace the five-way cards. Each entry is the option with less BTC at risk. At 0% the plain variants also share the lowest slow score.

| Exposure | Slow break | Fast break |
|---|---|---|
| 0–4% | Strict Hashstone | Strict Hashstone |
| 5–10% | Too close to call | Strict Hashstone |
| 11–27% | Waystone | Strict Hashstone |
| 28–34% | Waystone | Too close to call |
| 35% and above | Waystone | Waystone |

The table uses exact whole percentages, while slider labels are rounded. A practical tie is a gap of at most 50,000 BTC. With monthly steps the two options are equal at about 7.56% (slow) and 31.16% (fast). At 256 steps per month the figures are 7.61% and 31.43%. The interface keeps its monthly and 16-step comparison. The slider stop labelled about 28% is 27.81%. There the fast result falls inside the tie band with monthly steps and just outside it with 16, so the page marks it as not settled.

#### How much does one month matter?

If wallets arrive in June 2028, six months of migration have elapsed by December 2028. By December 2030, 30 months have elapsed. The same delay can matter much more early on. Everything else is at Reset. “By” is the difference in BTC at risk between Waystone and strict Hashstone, in favour of the option named, with monthly steps and a 50,000 BTC tie band.

| Wallet arrival | Dec 2028 slow | Dec 2028 fast | Dec 2030 slow | Dec 2030 fast |
|---|---|---|---|---|
| Together | Waystone by 83k | Strict Hashstone by 109k | Waystone by 194k | Strict Hashstone by 160k |
| Waystone 1 month later | Strict Hashstone by 90k | Strict Hashstone by 982k | Waystone by 165k | Strict Hashstone by 304k |
| Hashstone 1 month later | Waystone by 245k | Waystone by 776k | Waystone by 221k | Too close to call |

The Hashstone wallet delay also applies to DoubleStone. At the starting settings, delaying an upgrade by a month has the same effect on BTC at risk as delaying all its wallets by a month. Activation and wallet support remain different events, and the two delays need not share causes or dates. The equivalence is not claimed for custom settings.

### Behaviour and policy settings

None of the following starting values is a measured adoption forecast. Percentages describe shares of BTC in the relevant group. The same behavioural fractions are applied to that group's output count.

| Question | Starting choice | Parameters |
|---|---|---|
| When does migration begin? | Month 0 is December 2026. Activation in month 12, both wallet types ready six months later. No design-specific offsets. | `act`, `actW`, `actH`, `actD`, `rP`, `rK`, `xW`, `xH` |
| How quickly do people move? | Nine-month adoption half-life. Same pace under Waystone. Nobody takes an earlier, less preferred wallet or stays put under all options. | `half`, `paceW`, `interim`, `stay` |
| Who prefers bare k1? | 20% of potentially mobile BTC in each size group. | `bL`, `bM`, `bS` |
| Who refuses Waystone? | 25% of bare-preferring BTC. Half of these holdouts can reconsider, with an 18-month half-life. | `holdMode`, `hold`, `holdFix`, `temp`, `come` |
| Who accepts a strict default? | 50% of eligible BTC in single-signer wallets. Reach of 80% there and 50% elsewhere. Acceptance of 90% when offered, with no extra rollout delay. | `single`, `covS`, `covO`, `accept`, `defStart` |
| What happens after a move? | Flexible bare k1 holders request upgrades at 10% per year. No paid key hiding. | `later`, `rot` |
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

A shared delay in `rP` affects every stronger wallet. It can leave a period when only bare wallets are available under Hashstone. A delay in `xW` affects Waystone alone. Hashstone and DoubleStone share the wallet delay `xH`. The offset `actD` shifts DoubleStone’s planned activation and the dates tied to it. The model has no separate wallet delay for DoubleStone or the flag proxy.

The activation offsets describe **planned** dates, so the real gap can be smaller. With `act = 3`, `actH = −5` and `actD = 4`, Hashstone is planned for month −2 and DoubleStone for month 2. Hashstone's date is limited to month 0, so they activate two months apart, not four.

Owners normally wait for the wallet they prefer. Among owners willing to use either type, the `interim` fraction takes the first available type. Holdouts wait for bare k1 unless they reconsider. Before a strict offer exists, those who would accept it behave like other bare-preferring owners. The offer does not retroactively upgrade existing outputs. The model assumes no extra adoption friction from making an option the default.

**How a DoubleStone label works here.** `vis` is the share of flexible bare-preferring BTC whose owners a public label persuades. From activation, those owners follow every rule for owners who prefer stronger keys. They wait for a stronger wallet, except for the `interim` fraction, which takes whichever wallet comes first. Anyone who took bare k1 that way upgrades at the normal pace and pays for a second move. Defaults act on the flexible owners the label did not persuade. Holdouts ignore the label unless they reconsider. Those who had not yet moved then respond like other flexible owners. Those already on bare k1 stay there until they upgrade at the `later` rate.

**This is an assumption about behaviour.** No measurement was found of how many owners a label would persuade, or of what they would do before a stronger wallet exists. Another reading is that a label works only at the moment of choice. Owners would then take bare k1 if it came first and upgrade slowly. Versions 3.2 to 3.2.2 gave that result, without documenting it. The two readings differ only when `vis` is above zero and bare wallets come first. `BEFORE-AND-AFTER.md` compares them.

At `vis = 0` and `actD = 0`, D matches H and DX matches HX. The separate `strictUse` setting (80%) affects the displayed address split only. A permissive address can contain no bare path.

**Why strict defaults matter for the label comparison.** At Reset the strict policy already converts 58.5% of the flexible group. A label that persuades 30% adds 12.45 percentage points to the combined take-up (`0.30 × (1 − 0.585)`). Without defaults, it adds all 30 percentage points. At month 48, changing only visibility and the indicated activation delay gives these pairwise fast-break differences.

| DoubleStone minus Hashstone, 30% visibility effect | Same activation | DoubleStone one month later |
|---|---:|---:|
| Plain policies (D − H) | −181,069 BTC | −39,347 BTC |
| Strict defaults on both (DX − HX) | −75,144 BTC | +67,165 BTC |

Negative values mean less exposure under DoubleStone. The delayed plain comparison is within the starting 50,000 BTC practical tie band. The one-month reversal in the overview concerns the strict pair.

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

## Equations, code and tests

Symbols are local to each calculation. In particular, `u`, `g`, `b` and `D` can have different meanings in different sections. This section connects the monthly rules above to the [engine](simulator/model.js). All rates here are fractions after dividing percentage inputs by 100. The calculations use BTC shares within each size group. The same behavioural shares apply to output counts, which determine demand for block space.

### From preferences to first moves

For a size group with `V` BTC, write `s` for the fraction that never moves under any policy and `b` for the group's bare preference. Define

```text
prefers stronger = (1 − s) × (1 − b)
preferred = (1 − s) × b
available BTC = sum over groups of V × preferred
refusal fraction = hold                                      in linked mode
                 = min(1, holdFix × total modelled BTC / available BTC) in fixed mode
initial refusal = preferred × refusal fraction
temporary = initial refusal × temp
permanent = initial refusal − temporary
flexible = preferred − initial refusal
```

When availability is zero the fixed fraction is zero. `people().ok` is false if a fixed request exceeds availability by more than 0.000001 BTC (100 satoshis). Preference is conditional on potentially mobile BTC. The refusal percentage on the page uses the full modelled pool.

For flexible BTC, `v` is `vis` on D and DX and zero otherwise. `w` is wallet reach times acceptance on HX and DX and zero otherwise.

```text
reach = single × covS + (1 − single) × covO
w = reach × accept                      for the strict policies
persuaded by label = flexible × v
assigned to default = flexible × (1 − v) × w
remaining bare preference = flexible × (1 − v) × (1 − w)
```

The last three shares describe intended choices and sum to the flexible group under H, HX, D and DX. Under Waystone all flexible owners choose a stronger path. Before strict offers start, the assigned group behaves like bare-preferring owners. A temporary holdout who reconsiders while waiting or queued joins this split. One who already moved to bare k1 can upgrade later. At Reset, `v = 0` and `w = 0.585` on the strict policies. With `vis = 30%`, DX assigns `0.30 + 0.70 × 0.585 = 70.95%` of the **flexible group** to the label or default. This percentage describes hypothetical choices within that group. Actual protection also requires a completed move.

**Initial waiting classes.** Apply these assignments within each size group. Set `rest = 1 − s − preferred`. For H, HX, D and DX, let `i` be the `interim` fraction. The three flexible shares are defined above.

| Starting share | Wait for preferred wallet | Take the first usable wallet |
|---|---|---|
| `rest + persuaded by label` | Class 0 gets `(rest + persuaded by label) × (1 − i)` | Class 1 gets `(rest + persuaded by label) × i` |
| Remaining bare preference | Class 2 gets fraction `1 − i` | Class 7 gets fraction `i` |
| Assigned to default | Class 6 gets fraction `1 − i` | Class 8 gets fraction `i` |

For every policy, temporary and permanent holdouts start in classes 3 and 4. The interim split does not apply to them. Class 5 is unused. The classes sum to `1 − s` and all queues start empty.

**Waystone exception.** The engine sets `i = 0`, puts `rest` in class 0 and puts the entire flexible share in class 2. Under Waystone both classes wait for the stronger wallet. Here class 2 represents acceptance of a stronger path despite an initial bare preference.

### From requests to completed moves

At the start of an interval, time is `t`, duration is `Δ = 1/k` months and `k` is the number of steps per month. For a service starting at date `τ`, write `A(τ) = max(0, min(Δ, t + Δ − τ))`. The active durations for stronger keys, bare k1, strict offers and backup commitment are `S`, `B`, `D` and `C` respectively. The engine sets `B = 0` under Waystone. Define `M = max(S,B)` and `E = max(0,S−B)`.

Apply these rules in the [specified event order](#order-of-events-in-sim). **Reconsideration comes first.** A fraction `1 − 2^(−S / come)` of temporary holdouts reconsiders, where `come` is the reconsideration half-life in months. Apply this fraction separately to waiting class 3 (`s.wait[3]` in the code) and queued class 3 (`s.q[3]`). Reassign each amount using the flexible split for that policy. Under Waystone it all goes to class 2. Waiting BTC stays in the waiting pool. Queued BTC remains queued without requesting another first move. The same fraction of existing temporary bare holdings moves from bare class 2 to bare class 1 before upgrade demand is calculated.

The table gives eligible duration `d` and the fraction `g` of completed first moves going to a stronger path. A zero denominator gives zero. Use the first two rows for Waystone and the remaining rows for H, HX, D and DX.

| Group | d | g |
|---|---:|---:|
| Waystone · 0 and 2 after reconsideration is processed | S | 1 |
| Waystone · 3 and 4 still refusing | 0 | No moves |
| 0 · Prefers stronger, waits | S | 1 |
| 1 · Prefers stronger, takes first | M | S / M |
| 2, 3, 4 · Waits for bare, including holdouts | B | 0 |
| 6 · Accepts default when offered, otherwise waits for bare | max(B,D) | D / max(B,D) |
| 7 · Prefers bare, takes first | M | E / M |
| 8 · Accepts default, takes first | M | min(S,E+D) / M |

Use the balances after reconsideration for both `waiting` and `previous queue` in the following equations.

```text
requests = waiting × (1 − 2^(−d / migration half-life))
waiting next = waiting − requests
queued demand = previous queue + requests
served = queued demand × service fraction
queue next = queued demand − served
new stronger = served × g
new bare = served × (1 − g)
```

Use the wallet mix at service. Multiplying queued shares by group output counts and bytes per move gives demand in virtual bytes (vB). Migration has `Δ × 30.4 × 144 × 1,000,000 × block × M/Δ` vB available, with `block` a fraction. At each stage, serve no more than the stage's demand. Shared allocation uses the same `min(1, available vB / total demand)` for every group. Largest first uses each group's demand and the capacity left after larger groups. Zero demand needs no service.

Existing bare balances have separate upgrade queues. For each eligible class, demand is `old queue + max(0, opening bare − old queue) × transition fraction`. The opening balance includes reconsiderations and excludes new first moves. The flexible class uses `1 − (1 − later)^(S/12)`. The class waiting to switch to stronger keys uses `1 − 2^(−S/half)`. Only capacity left after first moves can serve these queues. Remove the served proportion from that class's **opening** bare balances and their public and backup weights. Add it to the stronger balance.

### From balances to the two exposure scores

The next equations include optional size cutoffs, paid key hiding and delayed backups. For each group, use the three BTC weights from `pool().g[i].cut`. The denominator in each case is the group's entire starting BTC, including amounts below the selected cutoff.

| Symbol | Code | Numerator |
|---|---|---|
| c | `cut.B` | BTC included by the size cutoff |
| e | `cut.eB` | Included BTC weighted by old-address public-key rates |
| x | `cut.xB` | Included BTC weighted by new bare-path public-key rates |

The bare balances have four classes, distinct from the waiting classes. Waiting class 1 maps to bare class 0 (waiting to upgrade), 2 and 6–8 to class 1 (flexible), 3 to class 2 (temporary holdouts) and 4 to class 3 (permanent holdouts). When a temporary holder reconsiders, the engine transfers the corresponding fraction of all five weights from bare class 2 to 1.

For each bare holder class `j`, `a[j]` is its share of the group, and `r[j]` is that share weighted by the remaining public exposure after key hiding. `ea`, `ek` and `er` track early creation and subsequent spending. New bare amounts add to `a`, and add their amount times `rot` to `r`, where local `rot` is the group's remaining exposure multiplier, initially one. This differs from the annual input named `rot`.

To reproduce fractional months, define `part(y,z)` as `min(1,y/z)` for positive `z`, otherwise zero. The fraction of served bare outputs created with commitment support is `part(max(0,C−d×g), d×(1−g))` for ordinary classes. Use `part(C,B)` for class 7 and `part(max(0,C−D),B−D)` for class 8. The rest add their amount to `ea` and their public weight to both `ek` and `er`. Eligibility at creation alone gives no credit until backup use is available.

Paid moves to hide keys use spare capacity, including the part of the interval before migration is available. Use post-upgrade balances and full output weights. If `N` is the group's output count, `legacy` is the remaining old-address share, `rr` is the annual hiding rate converted to this interval and `rot` is the local multiplier, then

```text
hiding demand in vB = N × rr × (max(0, legacy − s) × rot × all.eN × vb
                              + sum r[j] × all.xN × 128)
```

Set `z` to `rr` times the served fraction of hiding requests. Multiply the remaining exposure multiplier and each `r` by `1−z`. For each class, subtract `old er × z` from `er` and `old er × z × (1−C/Δ)` from `ek`. This tracks whether an early output was re-spent after commitments became possible. `ea` still records its early origin. Unserved hiding requests do not carry over as a queue.

At the deadline, `u[j]` is zero before backup use starts, then `backupPerm` for permanent holdouts and `backup` for the other classes. All sums below run over the four bare holder classes within a group.

```text
bare = sum a[j]
legacy = 1 − strong − bare
old weight = (legacy − s) × remaining exposure multiplier + s
public share = old weight × e + x × sum r[j]
safe hidden share = sum u[j] × ((a[j] − ea[j]) × c − (r[j] − ek[j]) × x)
unsafe hidden share = (legacy + bare) × c − public share − safe hidden share

P = sum over groups of V × public share                 = slowB
U = sum over groups of V × unsafe hidden share          = stuckB
Slow = P                                                = KIND.slow
Fast = P + U                                            = KIND.fast
```

Without a cutoff, `c = 1`. The public-backup rate affects `onlyB`, a separate measure of available paths. It cannot remove a public exposure. The display uses the score functions on unrounded month-end records. The risk calculation treats the failure date as an input.

### Where to inspect each rule

The line numbers refer to the unchanged v3.2.5 files. The links below identify **available** checks. Each covers particular cases. The short overview check has the narrower scope described next.

| Rule | Implementation | Check to inspect |
|---|---|---|
| Starting data, groups and size cutoff | [Inputs](simulator/model.js#L4-L24), [pool](simulator/model.js#L39-L54) | [Source totals and group balances](simulator/checks.js#L9-L13), [cutoff case](simulator/tests/run.js#L119) |
| Preferences, flexible owners and refusal | [people](simulator/model.js#L56-L60), [allocation](simulator/model.js#L78-L84) | [Refusal and backups](simulator/tests/run.js#L124-L142) |
| Wallet dates, labels and strict defaults | [coverage and dates](simulator/model.js#L26-L37), [class rules](simulator/model.js#L62-L83) | [Wallet timing](simulator/checks.js#L15-L22), [DoubleStone](simulator/tests/run.js#L143-L188) |
| Monthly order, capacity and upgrades | [queues and service](simulator/model.js#L99-L119) | [Congestion and cost](simulator/tests/run.js#L65-L71) |
| Re-spending, backup eligibility and scores | [record](simulator/model.js#L85-L98), [first moves](simulator/model.js#L109-L113), [rotation and scores](simulator/model.js#L120-L126) | [Backups](simulator/checks.js#L19-L20), [key hiding](simulator/checks.js#L40), [overview check](tests/check-overview.cjs) for the exposure scores only |
| Milestones and limiting shares | [ceiling, milestone and settles](simulator/model.js#L128-L152) | [Boundaries](simulator/checks.js#L30-L35) |
| Timing search, jumps and numerical warnings | [match and timeStep](simulator/model.js#L154-L223) | [Matching dates](simulator/checks.js#L24-L28), [numerical cases](simulator/tests/run.js#L82-L87) |
| Conversion and backup thresholds | [reachNeeded and holdoutBackups](simulator/model.js#L224-L233) | [Conversion](simulator/tests/run.js#L54), [backup examples](simulator/tests/run.js#L102-L105), [DoubleStone comparison](simulator/tests/run.js#L163-L170) |
| Screen labels, rounding and rival selection | [app/src/home.js](app/src/home.js) → `compare`, `rivalOf`, `conclusion` | [Browser checks](app/tests/quick.py) |

For a card, `compare` finds the minimum across the five policy rows. It includes rows whose gap to that minimum is below 0.001 BTC or within the configured practical band. The starting band is 50,000 BTC. A practical tie requires distinct values in this set. Identical values can share the lead. When a margin is shown, `rivalOf` excludes all wallet policies of proposals already leading. Subtract first, then round. See [timing and sensitivity](#timing-and-sensitivity) for the separate pairwise searches and numerical limits.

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

**Reaching a target and staying there.** In `#s323-target-75-act-3-rP-0-rK-2-interim-100-half-1-block-100-bL-100-bM-100-bS-100-hold-0-later-0`, only stronger wallets are available for the first two months of migration. All five options reach 75% of BTC without a bare path in month 5. Their subsequent paths differ.

- **Plain Hashstone and plain DoubleStone** stay at 75%. Bare wallets arrive in month 5. Owners still waiting choose bare k1 as they subsequently move, and later upgrades are disabled.
- **With strict defaults**, Hashstone and DoubleStone continue towards 89.625%. Of the remaining 25%, a further 58.5% choose a stronger path on their first move (`75% + 25% × 58.5% = 89.625%`).
- **Waystone** approaches 100% because this example sets refusal to zero and every new address excludes bare k1.

The separate *willing BTC* measure excludes the common stayers for all options and also excludes permanent holdouts for Waystone. Its target therefore covers less BTC for Waystone at the starting settings. If less than one satoshi is willing, the share is undefined. The page then shows N/A, and JSON gives a null month with the reason `no_willing_btc`.

- **Time resolution.** The archived technical interface reruns eight comparisons at 16 steps per month: both Hashstone and both DoubleStone options against Waystone, in each kind of break. It warns when a result category changes and names the option. One warning covers both DoubleStone and Hashstone only if their balances agree and both fall in the same category at both step sizes. Neither step size is the true answer. A change means that the result is sensitive to the method. The check covers the chosen dates, not every alternative start. In `#s323-T-24-block-3-rot-30-order-shared`, moving HX in the slow case produces several estimated crossings. Only months 21–24 qualify at 1, 16, 64 and 256 steps. Give priority to whole months.
- **Sensitivity ranges.** The technical interface’s chart varies one setting at a time over up to five distinct points per hand-chosen range. The headline range excludes the event month. Range widths influence the ranking. The bars have no statistical confidence interpretation.
- **Different thresholds.** `holdoutBackups()` varies permanent-holdout backup coverage. `reachNeeded()` varies effective take-up of wallet defaults among flexible users. The starting fast comparison reaches equality at about 41% for the former and 32% for the latter. They refer to different populations. The page applies `reachNeeded()` to Hashstone. Called with `'D'`, it answers the same question for DoubleStone with strict defaults.

**This page compares the five-way result** at one and 16 steps per month. If only a comparison without strict defaults is sensitive, its warning is scoped to that comparison. For example, `#s323-hold-31` keeps the same strict leaders. At `#s323-vis-20` the overall result is sensitive. The copied summary and, where applicable, the additional JSON field `five_option_time_step` identify the scope. The compact share text flags an unsettled overall result only.

**The warning is a diagnostic.** Set refusal on the page to 10% and backup coverage to 47%, starting from Reset. The monthly gap favouring W over HX is 54,801 BTC. At 16 steps it is 50,105 BTC. Both sit just outside the tie band. At 256 steps the gap is 49,806 BTC, inside that band. Do not infer convergence from the absence of a warning.

### Refusal sensitivity

**Refusal** is the share of the BTC preferring bare k1 whose owners initially refuse every Waystone-compatible option (`hold`). The starting setting is 25%, and half of that BTC can reconsider. Both figures are illustrative assumptions. No public survey of either was found.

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

In linked mode, raising the bare k1 preference makes each gap bigger in proportion. It doesn't change which design leaves less exposed, as long as block space isn't short. In fixed mode it also lowers refusal, and that is what reverses the result.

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

## Early migration without a soft fork

The simulator compares outcomes under specified activation dates. It does not estimate the probability of reaching consensus, activation delays or an upgrade failing to activate. The “Early migration without a soft fork” section below the results includes a scenario where no upgrade activates by December 2030.

The collapsed section of this name is a separate example, not another upgrade proposal. It starts from the Reset assumptions and has three inputs of its own: the share of BTC protected under today’s rules by June 2028, the upgrade delay and the migration half-life. It does not read the main controls, except to say when they differ from Reset, and it changes none of them. It covers the fast break in December 2030 only, for Waystone and Hashstone with strict defaults.

Let `f` be the effective early share, the same in every group and under both proposals, and `F` a fast score without early moves. The remaining risk is `(1 − f) × F` and the reduction is `f × F`. Early BTC protected is `f × pool`. With no activation by December 2030, `F` is the whole pool. With the same share on both schedules a delay adds `(1 − f) × (delayed F − on-time F)`. If only the delayed schedule has early protection, matching the unprotected on-time case needs `f = 1 − on-time F / delayed F`, as mathematical equality without the tie band.

It assumes equal participation, protection and recovery that stay usable through December 2030, ample block space, unchanged behaviour by others and no transaction or implementation costs. It does not extend to limited block space or targeted uptake, and makes no claim about the security, feasibility or likely use of any method. The research companion is in [pqsb/](pqsb/PQSB.md).

## Reproduction

### Check the overview

With Node.js 20 or later, from the repository root run

```sh
node tests/check-overview.cjs
node tests/check-overview.cjs simulator/model.js
```

The [first command](tests/check-overview.cjs) calculates the balances from the written rules. The second also verifies the supplied engine's SHA-256 against the reviewed v3.2.5 digest before loading it. It compares five monthly balances (`legB`, `bareB`, `strongB`, `slowB`, `stuckB`) and calls both score functions used by the cards (`KIND.slow` and `KIND.fast`). Use a trusted copy of the repository.

| Settings relative to Reset | Options checked | Month-48 fast difference, first minus second |
|---|---|---:|
| Reset | W, H, HX, D, DX | HX − W = −160,009 BTC |
| `backup = backupPerm = 60` | W, HX | HX − W = +218,469 BTC |
| `vis = 30` | HX, DX | DX − HX = −75,144 BTC |
| `vis = 30`, `actD = 1` | HX, DX | DX − HX = +67,165 BTC |

**How much does this cover?** Eleven runs from month 0 to 48 give 539 snapshots. Of these, 210 precede any migration. Five runs repeat an entire trajectory because the changed settings have no effect on that option, or the policies coincide. At six decimal places in BTC, the checked values give 150 distinct combinations after migration begins, plus the common initial state. These are related calculations. In particular, `KIND.slow` should return `slowB`.

**Uneven inputs.** A separate case changes `temp` to 70%, `single` to 30%, `backupPerm` to 40% and `bareX` to 1.5. All other inputs stay at Reset. Checking all five options adds 245 monthly snapshots. These deliberately different values help detect swapped inputs that could agree at Reset. This case is a software check, with no claim about the likelihood of its inputs.

Every compared value must agree within 0.000001 BTC (100 satoshis). The checker prints the actual maximum discrepancy separately for the two groups. It uses unrounded amounts for comparisons. Check its output against the printed table separately. The script does not read the documentation.

#### Reconstructing the balances by move date

The checker sums over possible first-move and reconsideration dates. The engine instead carries each group's balances forward from one month to the next. Both calculations assume the same inputs and event order. In these cases capacity never binds, wallets for a given design arrive together, backup support is immediate, all output sizes count, exposure rates are uniform across sizes and nobody pays to hide a key.

Let `n` count complete months since readiness, with zero before readiness. Work in fractions of the starting pool. Define monthly retention factors `q = 2^(−1/9)`, `r = 2^(−1/18)` and `u = 0.90^(1/12)` for waiting, still refusing and staying bare after becoming eligible to upgrade. Write `f(j) = (1−q)q^(j−1)` and `a(j) = (1−r)r^(j−1)` for first moves and reconsiderations in month `j`. Sums over empty ranges are zero.

The initial 5% refusing splits into temporary `T₀ = 0.05 × temp` and permanent `F₀ = 0.05 − T₀`, using fractions for percentage inputs. At Reset both are 0.025. Here `old` and `bare` are fractions. Multiply them by the pool to get the BTC balances in the overview.

For the cases in this check, use the [preference rules](#from-preferences-to-first-moves) with these inputs.

- On D and DX, `n = max(0, month − 18 − actD)` and `v = vis / 100`. Otherwise `n = max(0, month − 18)` and `v = 0`.
- On HX and DX, `w = 0.585` in the headline cases and `w = 0.531` in the unequal-input case (`(0.30 × 0.80 + 0.70 × 0.50) × 0.90`). On W, H and D, `w = 0`.

```text
Waystone
  old  = F₀ + T₀ r^n + 0.95 q^n
         + T₀ sum[j=1..n] a(j) q^(n−j+1)
  bare = 0
  permanent bare = 0

Hashstone and DoubleStone
  old = q^n
  flexible at j = 0.15 + T₀ (1−r^j)
  open still bare(j) = flexible at j × (1−v) × (1−w) × u^(n−j)
  late still bare(j) = T₀ sum[k=j+1..n] a(k) u^(n−k+1)
  bare = sum[j=1..n] f(j) ×
         (F₀ + T₀ r^n + open still bare(j) + late still bare(j))
  permanent bare = F₀ × (1−old)

All options
  stronger = 1 − old − bare
  x = min(1, e × bareX)
  unbacked bare = (bare − permanent bare) × (1−backup)
                  + permanent bare × (1−backupPerm)
  P = pool × (e × old + x × bare)
  U = pool × ((1−e) × old + (1−x) × unbacked bare)
```

Here `e` is the [starting public-key rate](#snapshot-data-and-derived-inputs). The exponents differ by one because owners who reconsider on an existing bare path can upgrade during that month, while a newly created bare output must wait until the next month.

**Limits.** The checker shares the model's assumptions. A mistake in a shared rule can survive both calculations. The wallet dates within each policy are equal, so swapping them could go undetected. These cases do not test congested blocks, fees, alternative migration speeds, delayed defaults or backups, fixed refusal, paid key hiding, size cutoffs, finer time steps, browser controls, exports or threshold searches. The [equation and test guide](#equations-code-and-tests) points to additional checks. Real wallet support, refusal and recovery rates need separate evidence.

### Additional checks

**In the browser**, reset the page and export JSON for settings, timing intervals and warnings. The CSV contains months 0–120 for all five options. Its values are rounded and it carries no warnings. For current bare BTC without a usable backup, subtract `old_address_btc` from `k1_only_usable_way_btc`. The column `bare_k1_created_before_backups_btc` records creation history. It can include outputs subsequently re-spent. Settings saved here use the prefix `s323`. Links from v3.2, v3.2.1 and v3.2.2 use `s32`. They still open and give the same Waystone and Hashstone numbers. DoubleStone's numbers can differ if `vis` is above zero and bare wallets come first, and the page says so.

**From the repository root**, use Node.js 20 or newer. The quick check reads the embedded scripts in the built page. The next example uses the frozen source to print the four signed differences and latest qualifying dates, followed by the refusal tables. The last line is an optional longer test of the reference release and requires Python 3. The current browser check is described in the [README](README.md).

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
| `tests/check-overview.cjs` | Separate calculation of selected scenarios by move date, with an additional unequal-input check |
| `tests/quick-check.cjs` and `app/tests/quick.py` | Selected engine results and focused interface regression checks |
| `baseline/v3.2.5/` | Reference HTML, three scripts and original release manifest for comparison |

The existing Python implementation checks a subset of BTC balances and timing cases under the same assumptions. It uses monthly steps only. Its scope excludes congestion, paid hiding, size-specific exposure, size cutoffs, fixed holdouts, output counts, fees, milestones, DoubleStone and multiple crossings within one month. A second script, `simulator/tests/doublestone_check.py`, covers DoubleStone’s balances, block space used and conversion thresholds in 14 cases. It excludes cases in which blocks fill up and has the other limits listed above. It does not check DoubleStone's start dates or milestones. Agreement checks arithmetic. Evidence about production wallet support, user choices and recovery practices must come from outside the simulator.

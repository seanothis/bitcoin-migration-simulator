# Bitcoin Migration Simulator | Comparison with Published Data and Migration Studies

[Simulator guide](README.md) · [Model and assumptions](MODEL.md) · [Reproduction appendix](#reproduction-appendix)

**Interface 4.1.0 · Engine v3.2.5 · 27 December 2026**

ChatGPT prepared this analysis for the simulator project. Citing a study implies no endorsement by its authors. This work does not constitute independent third-party validation. Behavioural inputs remain hypothetical.

## What the evidence supports

At the starting settings, strict-default Hashstone leaves **193,760 BTC more** with a public key exposed than Waystone at month 48. It also leaves **353,770 BTC less** with a hidden key and no safe way to spend. The simulator counts these two harms equally, giving strict-default Hashstone a **160,009 BTC advantage** in the fast scenario. The figures round separately.

Those conclusions depend on choices the ledger cannot settle. The two policies draw level if impaired spending carries about 55% of the weight of public exposure. At equal weights, changing the queue rule under heavy congestion can reverse the ordering. The four comparisons below test specific inputs and explain some differences between studies. None establishes a preferred upgrade.

| Exercise | Result | What a reviewer can rely on |
|---|---|---|
| 1. Galaxy Research | Close agreement on value concentration. Partial agreement on block space. | Outputs worth at least 0.01 BTC held about 99.6% of BTC in both snapshots. The 146 vB approximation works less well for the entire output set. |
| 2. Exposure censuses | Same ranking across three nearby counts. Sensitive to the snapshot date. | The month-48 refusal crossover varies from 16.60% to 16.65% across the December 20–21 counts. An earlier count moves it to 22.81%. |
| 3. Historical adoption | A single adoption rate transfers poorly across upgrades and periods. | Neither SegWit nor Taproot supplies an empirical nine-month half-life for a future migration. |
| 4. Sammo and BlockSavvy | Fixed-reference replay reproduced. Block-space comparison reconciled by stage and population. | The output cutoff, queue priority and inclusion of later spends can change the answer substantially. |

## Reading the comparisons

- **Population.** A UTXO is an unspent transaction output. One owner can control many outputs. The raw snapshot contains 161,904,457 outputs. The default simulation excludes balances below 0.001 BTC and assumes 2.02 million BTC never move. That leaves approximately 18.091 million BTC in 38.418 million modelled outputs. The output count is estimated after the dormancy adjustment.
- **Policies.** W is Waystone, which excludes a standalone secp256k1 (k1) spending path in the new format. H is Hashstone, which permits one. HX uses the same rules as H with strict wallet defaults. D and DX add DoubleStone visibility to H and HX respectively. These are policy scenarios. No wallet commitment is assumed to have been verified.
- **Scores.** **Public** means BTC spendable by k1 alone with its key already public. **Impaired** means additional BTC with a hidden key and no modelled safe way to spend in the fast-break scenario. The fast score adds the two disjoint amounts with equal weight. Neither amount measures realised losses. Breaks are supplied as scenarios throughout. Only k1 is assumed to fail, with P-521 and SHRINCS remaining secure; see the [failure assumption](MODEL.md#the-failure-assumption).
- **Sign.** Unless stated otherwise, Δ means HX minus W at month 48. A positive Δ favours W. A negative Δ favours HX. The simulator calls an absolute gap of 50,000 BTC or less a practical tie. This tolerance is a display setting. It has no statistical interpretation.
- **Clock.** The default run allows 12 months to activation and six more to wallet readiness, leaving 30 months of migration. The engine normally takes one step per month. Capacity estimates assume 144 blocks per day. A virtual byte (vB) measures block-space use. Reported precision is for reproduction.

## 1. Galaxy Research | How much value fits in the available space?

### Rebuild the cumulative bands

I checked all nine retained bands and the sum of the six smaller bands against the original [Bitview data archived on 6 December](https://github.com/FF-GardenFn/shrincs-plus-research/blob/af713c381eda214ea861f114a5da7fe3c2096b6e/proposal/background/spend-affordability/data/bands.json) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The counts and satoshis agree exactly with the corresponding values in [the simulator inputs](simulator/data/inputs.json). The [same-height Bitview snapshot](https://gist.github.com/anlan666/711de4b0dc6e3a93bcb83ff3dc5cd5c3) also gives the band totals. This checks transcription. The external comparison uses [Galaxy Research’s 4 December chart](https://x.com/glxyresearch/status/2128875255062020601), the [transcribed cumulative counts](https://gist.github.com/tunguyenNode/1194c106a7acb6f4931f4f80d51c412c) and the [reported timing table and method](https://coinscreamer.com/galaxy-bitcoin-quantum-migration-utxo-block-space/). The Galaxy columns below use secondary transcriptions. The original X chart could not be checked directly for this release.

The snapshots are 205 blocks apart. Each column uses its own full supply before any dormancy deduction. The 6 December denominator is 20,121,519.84 BTC. Each threshold includes everything above it.

| Minimum BTC | Galaxy outputs, block 978,754 | Bitview outputs, block 978,959 | Galaxy BTC share | Recomputed BTC share |
|---:|---:|---:|---:|---:|
| 100 | 22,830 | 22,843 | 57.4% | 57.415% |
| 10 | 164,661 | 164,734 | 80.2% | 80.282% |
| 1 | ≈1.1m | 1,078,737 | 91.6% | 91.573% |
| 0.1 | ≈5.2m | 5,226,918 | 97.7% | 97.705% |
| 0.01 | ≈17.1m | 17,127,195 | 99.6% | 99.579% |
| 0.001 | ≈38.7m | 38,726,478 | 99.95% | 99.948% |
| All | ≈159.6m | 161,904,457 | 100% | 100% |

The largest difference in BTC share is 0.082 percentage points. The all-output counts differ by about 2.30 million, almost entirely below 0.001 BTC. Differences in snapshot and filtering prevent exact reconciliation.

### Separate throughput from owner response

For each Bitview count `N`, the fixed-size calculation is `N × 146 / (144,000,000 × capacity share)` days. It assumes every selected output is ready, one input funds one destination, and the allocated space is filled continuously. Fractional blocks are allowed in this calculation. Galaxy groups spends by address, uses script-specific input sizes and a 43 vB destination. Its underlying transaction construction was unavailable for a transaction-level rerun.

| Minimum BTC | Galaxy at 100% | Fixed size at 100% | Galaxy at 25% | Fixed size at 25% |
|---:|---:|---:|---:|---:|
| 100 | 32 min | 33.4 min | 2.1 h | 2.22 h |
| 10 | 4.1 h | 4.01 h | 16.4 h | 16.03 h |
| 1 | 1.1 d | 1.09 d | 4.3 d | 4.37 d |
| 0.01 | 16 d | 17.37 d | 63 d | 69.46 d |
| 0.001 | — | 39.26 d | — | 157.06 d |
| All | 121 d | 164.15 d | 483 d | 656.61 d |

A dash means no corresponding time was verified. Galaxy’s columns are independently rounded. Using Galaxy’s own approximate counts at 100% gives 17.34 days for 0.01 BTC and above and 161.82 days for all outputs. Population differences therefore explain little of the all-output gap. The latter calculation is about 34% above Galaxy even after matching counts.

**Interpretation.** The evidence supports the concentration argument. A small subset of outputs carries most BTC. A coordinated first transfer of that subset can fit in relatively few blocks. This says little about the time to deploy wallets, coordinate signers or recover access. It also leaves many small outputs behind. The simulator’s `minBand` filters reported risk. It leaves the migration queue unchanged, so selecting a cutoff in the interface will not recreate this capacity experiment.

## 2. Exposure | Does the choice of census change the result?

### Substitute one measured input at a time

The [Delving Bitcoin census discussion, posts 27–32](https://delvingbitcoin.org/t/unmigrated-coins-getting-the-data-on-the-table/3834?page=2) records the ChainQuery figures, its correction on bare multisig, and Jonathan Bulkeley’s 23 December report (post 29). Post 32 records the Project Eleven Bitcoin Risq List total displayed by bitcoin-supply.com on 23 December. I used the reported snapshot totals. I did not reconstruct their underlying key or address indexes.

The reference census counts exposure at the key level. Project Eleven’s reported snapshot is address based. ChainQuery excludes bare multisig value from its total. Comparing different classifications of the same ledger provides a check on scale. It cannot establish that the methods find the same outputs.

To isolate the exposure count `E`, keep the reference supply and the assumed exposed, never-moving balance fixed. Set `expMode='free'` and `exp = 100 × (E − 2,020,000) / (20,128,047.94 − 2,020,000)`. The engine accepts fractional percentages directly. This reproduces the default census run exactly. The resulting rate is applied to the eligible pool, whose size comes from the earlier band snapshot.

| Snapshot | Exposed BTC | Adjusted rate | Δ public BTC | Δ impaired BTC | Δ fast BTC | Refusal at equality |
|---|---:|---:|---:|---:|---:|---:|
| Reference, 21 Dec · 981,048 | 5,617,017.06 | 19.864% | +193,760 | −353,770 | −160,009 | 16.624% |
| Project Eleven · 981,050 | 5,611,118 | 19.832% | +193,443 | −353,913 | −160,471 | 16.602% |
| ChainQuery, 20 Dec · 980,886 | 5,623,418 | 19.900% | +194,105 | −353,614 | −159,508 | 16.648% |

Each column is rounded independently. The three fast gaps span about 962 BTC before rounding. With the starting behaviours, W leads on public exposure and HX leads on the combined score. Plain H trails W on both scores in every row, by about 192,000–194,000 BTC on the combined score. With equal activation dates and visibility persuasion set to zero, D equals H and DX equals HX by construction. The engine’s separate size-dependent exposure option gives Δ fast of −162,048 BTC.

**Refusal denominator.** In linked mode, the model measures refusal as a percentage of BTC whose owners prefer standalone k1. The page shows initial Waystone refusal as a percentage of **all modelled BTC**. With 20% preference and no common non-movers, 25% linked refusal means 5% on the page. Half of those initially refusing can reconsider with an 18-month half-life. The reference monthly equality is about **16.62% linked** or **3.325% of all modelled BTC**. For uniform preference, multiply the linked refusal fraction by the willing fraction and then by the preference fraction. The conversion changes with those inputs. These are conditional break-even points. No owner survey is implied.

**A boundary case.** The reference monthly practical tie interval is approximately 14.01–19.24% linked refusal. At exactly 14%, the three monthly gaps in table order are +50,135, +49,730 and +50,575 BTC. Only Project Eleven lands inside the tie band. At 256 steps per month all three are ties, at +47,363, +46,958 and +47,802 BTC. This is why the page can label 2.8% differently from 2.802%, corresponding to linked values of 14% and 14.01%. The latter gives a reference monthly gap of +49,944 BTC. The interface checks monthly results against 16 steps per month. The 256-step values are separate calculations.

### Separate measurement differences from changes over time

| Exposure count substituted | Δ fast BTC | Refusal at equality | Page backup coverage at equality | Permanent holdouts only | Relative weight at equality |
|---|---:|---:|---:|---:|---:|
| 8 Nov · 7,164,754 | −38,905 | 22.81% | 86.55% | 76.66% | 0.877 |
| 21 Dec · 5,617,017 | −160,009 | 16.62% | 77.32% | 40.99% | 0.548 |
| 24 Dec · ≈5,460,000 | ≈−172,300 | ≈16.0% | ≈76.5% | ≈37.8% | ≈0.52 |

The 8 November figure is from the same census method at block 975,019. The [24 December Glassnode figure](https://quantum.glassnode.com/) is rounded and uses a different classification. These are sensitivity tests that change only the numerator. They do not reconstruct the network or owner population on those dates. Using the earlier November count alone puts the fast comparison inside the practical tie band. [Kumar and Sahay, 16 December](https://arxiv.org/abs/2612.26891) separately report an 878,277 BTC fall during 1–13 December, with outputs of at least 100 BTC accounting for 92.2% of the decline. A single uniform exposure rate can miss that concentration.

Each threshold column varies one assumption, leaving the others at their starting values.

- **Page backup coverage** changes `backup` and `backupPerm` together. At month 48 this gives equality at **77.32%** for the reference census. **Permanent holdouts only** changes `backupPerm` while ordinary coverage stays at 90%, giving **40.99%**. For the page’s control, the continuous monthly tie range is about 73.35% to 81.28%, or 74% through 81% at whole percentages. Public-key coverage (`backupPub`) stays at 90% in both. Varying it too leaves these exposure scores unchanged because already public keys still count as exposed. Neither threshold establishes that owners can actually restore and use a fallback.
- **Relative weight** solves `Δ public + w × Δ impaired = 0` outside the engine. With the reference data, `193,760 / 353,770 ≈ 0.548`. Below this value W has the lower weighted score. Above it HX does. The built-in fast score uses `w = 1`. The ledger cannot tell us how to value these consequences.

**Implication.** Label exposure with its block height. Repeat the date sensitivity when the underlying stock moves materially. An owner moving to a fresh address may reduce public exposure while retaining the same standalone signing dependency.

## 3. Historical adoption | How well does the timing assumption travel?

### A retrospective holdout test

The [Kumar and Sahay repository](https://github.com/bitcoindatalabs/pq-exposure-migration) provides the [pinned month-end series](https://github.com/bitcoindatalabs/pq-exposure-migration/blob/628a056fe30891d173f7e9b9705793cee89b69af/data/stage03_exposure_series.json) through November 2026. All ten script categories sum exactly to supply in each of 215 months. The P2WPKH, P2WSH and P2TR shares match all 72 overlapping readings in [Maketo’s month-end table](https://maketo.com/bitcoin/address-types) to its displayed 0.01 percentage point, December 2024 through November 2026. This is a consistency check. The sources may share underlying data.

Native SegWit v0 sums P2WPKH and P2WSH. Wrapped SegWit inside P2SH is excluded. Taproot uses P2TR. Each denominator is BTC held in the unspent set at that month-end. Month zero is the end of the activation month, [August 2017](https://www.blockchain.com/explorer/blocks/btc/481824) or [November 2021](https://www.blockchain.com/explorer/blocks/btc/709632). I used each actual starting share, including tiny pre-existing balances.

| BTC share | +12 months | +24 | +36 | +48 | +60 |
|---|---:|---:|---:|---:|---:|
| Native SegWit v0 | 0.767% | 1.912% | 4.132% | 12.927% | 20.455% |
| Taproot | 0.090% | 0.228% | 0.526% | 0.927% | 1.083% |

The simulator applies a constant transition rate to eligible balances after readiness. To test that shape, I fitted an exponential to the two endpoints, months 0 and 36. I then predicted the 24 monthly observations from months 37 through 60 without further fitting. For a starting share `y` in percent and half-life `h`, the predicted share after `t` months is `100 − (100 − y) × 2^(−t/h)`. This diagnostic treats all remaining BTC as eligible. The implied half-lives are unconstrained and were never entered into the simulator.

| Series | Observed month 60 | Fitted month 60 | Fitted error | Flat baseline error | Nine-month half-life error |
|---|---:|---:|---:|---:|---:|
| Native SegWit v0 | 20.455% | 6.791% | 7.330 pp | 8.721 pp | 45.111 pp |
| Taproot | 1.083% | 0.874% | 0.220 pp | 0.402 pp | 55.455 pp |

The last three columns are mean absolute errors over the same 24 months, in percentage points. Using only months 24 and 36 to estimate the rate lowers the errors to 6.470 and 0.096 points respectively. The fitting window matters. The nine-month illustration gives 84.90% and 84.33% at month 60 if all remaining BTC can move immediately from month 36.

**What failed to transfer.** The fitted curve beats a flat baseline on both series but misses the acceleration in native SegWit. It cannot capture reversals. From activation month through November 2026, the BTC share fell in 9 of 111 monthly intervals for native SegWit and 7 of 60 for Taproot. Coins can leave a format, supply changes, and receipt into a format need not represent a deliberate upgrade. The simulator instead follows cumulative first moves of a fixed stock. Historical voluntary upgrades also had different incentives and readiness delays. These errors measure how well a timing assumption transfers between contexts. They cannot measure the accuracy of a future migration forecast.

**Within the unmodified model**, changing the common adoption half-life to 9, 18 and 36 months yields Δ fast of −160,009, −135,650 and −92,025 BTC respectively. Refusal equality moves from 16.62% to 16.14% to 15.88%. Slower adoption for both policies preserves this ranking. The history supplies no estimate of the relative delay of one policy versus the other.

### Recent observations and the starting pace

Once suitable wallets are ready, the starting nine-month half-life corresponds to 1 − 2^(−1/9), or about 7.41% of the remaining willing and eligible BTC per month, assuming sufficient capacity.

Liu studied six events between December 2024 and April 2026. For active exposed keys, about 1.4% of the pre-event balance on average moved to previously unseen hash-protected addresses in 30 days. Each key carried equal weight. The study excluded identified exchange and custody keys, and transfers could include routine payments. It found no detectable increase attributable to the warnings. See Yulin Liu, pp. 3–5 and 17–18, including Fig. 2: [main finding](https://arxiv.org/pdf/2612.23015#page=4) and [methods, sample exclusions and equal weighting of keys](https://arxiv.org/pdf/2612.23015#page=18).

[Bitview](https://bitview.space/blog/exposed-third/) recorded 7.27 million BTC with an exposed public key or script at the close of 3 December 2026 and 6.36 million on 12 December. This was a net fall of about 12.5% in nine days. Over the same period, it recorded about 1.50 million BTC moving from exposed addresses to addresses with hidden keys, including change. Gross transfers and changes in outstanding balances measure different things.

Neither observation measures adoption of a new wallet type or validates the simulator's starting pace.

### The 5 million BTC shortcut

The 5 million BTC shortcut is a hypothetical example, about 27.6% of the modelled BTC. It is not an estimate of likely use. The June 2028 date and uniform participation are simulator assumptions.

## 4. Other migration models | Which differences survive matching?

### 4A. Sammo’s first-movement and fee model

[Nazmus Salehin Sammo’s 23 December preprint](https://arxiv.org/abs/2612.38273) studies first movement and affordability. See section 5.3 for the method and [section 7.1, Table 6](https://arxiv.org/pdf/2612.38273#page=15) for results. The source [cohort file](https://github.com/Salehin-Sammo/bitcoin-pq-transition-artifacts/blob/c24a1194fa324b450a8520386bd684f169d9fdbd/experiments/2026-12-10-observed-inputs/utxo-height-900000-cohorts.csv.gz) derives from [Baquero and Menezes, block 900,000](https://zenodo.org/records/23018409) under CC BY 4.0. Sammo’s cohort file has 101,633 rows representing 169,857,136 outputs and 19,874,782.09 BTC. That total includes 15,196 zero-value outputs in addition to the positive-value vectors from Baquero and Menezes. It predates the simulator’s snapshot.

**Fixed-reference replay.** A separate implementation uses the published balance cohorts to simulate the daily queue. The baseline uses 18% permanent dormancy, 109 vB per input, a maximum fee budget of 10% of each input’s value and a constant ordinary-traffic fee reference of 1.125 sat/vB. The 10% budget is a spending limit. It does not reserve 10% of block space.

Planned readiness has midpoints of 90, 180 and 365 days for outputs worth at least 10 BTC, 0.1 to under 10 BTC, and below 0.1 BTC. Emergency midpoints are 7, 30 and 90 days. Each day the highest bids clear first against ordinary demand. The marginal cohort can partially clear. The appendix specifies the formulas.

All **3,393 daily output percentages** matched the published [constant-reference series](https://github.com/Salehin-Sammo/bitcoin-pq-transition-artifacts/blob/c24a1194fa324b450a8520386bd684f169d9fdbd/experiments/2026-12-10-observed-inputs/figure-observed-coverage.csv) to the precision shown. The final BTC share, final output share and day 194 for 90% of active BTC agree with the [results table](https://github.com/Salehin-Sammo/bitcoin-pq-transition-artifacts/blob/c24a1194fa324b450a8520386bd684f169d9fdbd/experiments/2026-12-10-observed-inputs/results.csv). Day 194 corresponds to 73.812% of original BTC and only 5.166% of original outputs.

| Fixed reference, all outputs | Day 550 BTC | Day 550 outputs | Day 3,393 BTC | Day 3,393 outputs |
|---|---:|---:|---:|---:|
| Published case replayed · 109 vB, 10% budget | 81.815% | 34.818% | 81.998% | 38.680% |
| New size sensitivity · 146 vB, 10% | 81.815% | 34.071% | 81.998% | 37.873% |
| New fee sensitivity · 109 vB, 25% | 81.815% | 41.739% | 82.000% | 70.175% |

All percentages use the original stock before deducting dormancy. The BTC share approaches the assumed 82% ceiling. A larger fee budget has a much greater effect on the number of outputs. Under the fixed reference, the 25% case first clears both 80% of original BTC and 60% of original outputs on day 986.

**Historical fees.** Sammo reports 45.20% of outputs moved by day 3,393 at a 10% budget and day 3,244 for the joint target at 25%. In the separate 550-day post-snapshot replay, planned adoption at 10% gives about 81.82% of BTC and 39.95% of outputs. These are published results only. The [data notes](https://github.com/Salehin-Sammo/bitcoin-pq-transition-artifacts/blob/c24a1194fa324b450a8520386bd684f169d9fdbd/docs/data.md) identify the exact fee files but omit them from the archive. I could not reproduce those price paths independently.

### Match the population and isolate readiness

I removed outputs below 100,000 satoshis from the external cohorts. No cohort straddles the boundary. This retains 36,372,585 outputs, **21.41% by count and 99.948% by BTC**. The simulator’s raw December bands retain 23.92% by count and 99.948% by BTC. The near-identical value fractions conceal different output populations.

The next rows are new experiments on the external data. All use 146 vB, the 10% budget, the same fixed ordinary fee reference and the same 18% dormancy. Only the first row includes tiny outputs. Shares use each row’s initial population. The last column reports the first day on which 90% of active BTC has moved, equivalent to 73.8% of the starting BTC.

| Population and readiness | Day 550 BTC | Day 550 outputs | Days to 90% of active BTC |
|---|---:|---:|---:|
| All outputs, planned | 81.815% | 34.071% | 194 |
| At least 0.001 BTC, planned | 81.821% | 75.082% | 194 |
| At least 0.001 BTC, emergency | 82.000% | 82.000% | 32 |
| At least 0.001 BTC, uniform nine-month half-life | 61.645% | 61.645% | 909 |

The cutoff changes reported output coverage by **41.01 percentage points**, with only a 0.006-point change in BTC coverage. The readiness schedule then changes BTC coverage by about 20.18 points. This explains why two defensible studies may appear to disagree. A coverage figure should always identify the denominator and the readiness assumptions.

### Match the clock and the available space

For a direct engine run I used H with nobody preferring bare k1, no refusal, no separate dormant subtraction, 18% staying put, and wallets ready at activation. That makes every completed move a first move with no subsequent upgrade demand. The engine’s three-month activation setting is outside the measurement clock. Thirty 30.4-day months after readiness equal exactly 912 days. The external replay uses uniform readiness and the same 146 vB. I added a ceiling on migration space in the external calculation, keeping its ordinary fee demand in place.

| Day 912 after readiness | BTC moved | Outputs moved |
|---|---:|---:|
| v3.2.5 at 30%, either queue | 73.865% | 73.865% |
| External replay at 30%, highest bids first | 73.865% | 73.865% |
| v3.2.5 at 3%, large groups first | 73.504% | 69.682% |
| v3.2.5 at 3%, proportional allocation | 69.682% | 69.682% |
| External replay at 3%, highest bids first | 73.865% | 73.865% |
| External replay with equal space per starting output | 73.857% | 69.682% |

The final row sets the external ceiling to `3% × 36,372,585 / 38,726,478 ≈ 2.818%`. This corrects for the different number of eligible outputs. Both calculations then process the same fraction of outputs. Under a common fee budget, exact balance ordering gives larger balances priority within each size group. The simulator pools owners into three broad groups. This helps explain why value coverage differs even where count coverage agrees. Different vintages and daily versus monthly steps remain.

The 30% agreement follows mechanically from the shared readiness formula and spare capacity. At day 912 it is `82% × (1 − 2^(−30/9))`. The exercise tests consistency and identifies what drives the difference. It offers no independent evidence for the assumed nine months.

### 4B. BlockSavvy’s block-space bounds

[BlockSavvy’s 22 December discussion](https://delvingbitcoin.org/t/exact-blockspace-lower-bounds-for-mainnet-p2mr-migration-block-961-000-census/3951) and the [pinned v14 results](https://github.com/BlockSavvy/QRCLib/blob/16568f370239998ec8d1d20493b5d380bfb088b5/docs/p2mr-migration-bounds.md) use 94,014,109 exposed outputs at block 961,000 on 4 August. I matched the population, the 10% allocation, full sponsorship and 144 blocks per day. I compared the published depth-one detail schedule through deposit separately from its later spends.

| Calculation | Blocks | Days | Scope |
|---|---:|---:|---|
| Reported sweep plus deposit | 118,767 | 824.77 | 5,220 sweep, zero intermediate and 113,547 deposit blocks |
| Independent single-input weight floor | 122,421 | 850.15 | One destination per original output, ideal packing |
| Independent separate packing by input type | 122,520 | 850.83 | Whole transactions, each type packed separately |
| Uniform 146 vB weight floor | 137,261 | 953.20 | Same count, one fixed size |
| Reported successor stage alone | 222,251 | 1,543.41 | Later spends |
| Reported complete schedule | 341,018 | 2,368.18 | All three stages including successors |

**Independent arithmetic.** The [one-input transaction examples](https://gist.github.com/sjtuyy93-max/f15119e353b6c92b95ba01c611912e0d) give 668, 804, 486 and 444 weight units for P2PK, compressed P2PKH, P2WPKH and key-path P2TR respectively, including one 43-byte destination and no change. I multiplied these by 44,634, 17,455,108, 22,193,221 and 54,321,146 outputs. The result is 48,968,216,574 weight units, or 130.22 vB per output on average. [BIP 141](https://bips.dev/141/) allows four million weight units per block. The test allocates 400,000.

The single-input estimates are about 3.1% above the published through-deposit subtotal. The fixed 146 vB figure is 15.6% above it. BlockSavvy uses a different transaction structure and optimises the complete schedule. Its subtotal is not necessarily the optimum for an isolated first transfer. The public summary links the underlying v14 work to a private laboratory repository. I could check the arithmetic and construct an independent comparison, but could not re-solve the optimisation or reproduce its fee scenarios.

**Implication.** Comparing 2,368 days with the simulator’s first-move time mixes two objectives. Future spending and affordability deserve separate scrutiny. A successful first move does not guarantee a later spend is economical.

## Decision test | Can the capacity assumptions reverse the result?

I returned to the unmodified policy comparison with the normal starting population, defaults, exposure and 48-month clock. I changed the migration share, first-move size and treatment of queues. First moves have priority over later upgrades. The large-first rule serves outputs of 100 BTC or more first, then 1 to under 100 BTC, then smaller outputs. Proportional allocation serves the same fraction of each group’s requested space. Neither rule simulates a live fee auction.

| Available space | First move | Δ fast, large groups first | Δ fast, proportional |
|---:|---:|---:|---:|
| 30% | 146 vB | −160,009 BTC | −160,009 BTC |
| 10% | 146 vB | −160,009 BTC | −160,009 BTC |
| 3% | 146 vB | −64,489 BTC | +375,974 BTC |
| 3% | 130 vB | −60,271 BTC | +422,248 BTC |
| 3% | 110 vB | −159,577 BTC | −155,267 BTC |

**Why the ranking reverses.** At 3% and 146 vB, both policies move 70.24% of outputs. Serving large balances first moves 88.27% of eligible BTC under HX and 85.26% under W. That extra 3.01 percentage points of value offsets the remaining bare paths under HX. With proportional service both policies move 70.24% of BTC. HX loses its advantage in value moved, while some of its migrated BTC still contributes to the fast score. At 256 steps per month, the two fast gaps are −66,937 and +376,559 BTC. The reversal survives the finer time step.

At 3% with proportional allocation the monthly fast gap moves from −95,498 BTC at 114 vB to a practical tie of +41,832 at 115 vB and +176,793 at 116 vB. The three classifications persist at 256 steps per month. This sharp boundary depends on how closely available capacity matches queued demand. It is specific to these settings. The 130 vB case draws on the independent script mix above, while 110 vB is the lowest interface setting. Neither is a measured estimate for the actual December pool.

Changing only the engine fee input from 1 to 2, 20 or 100 sat/vB leaves the policy scores unchanged. The fee setting calculates expenditure. Owners do not change their behaviour in response. Sammo’s replay demonstrates why this distinction matters, especially for smaller balances.

## What to test next

| Evidence to request | Decision it would improve |
|---|---|
| Wallet and custodian estimates of **BTC covered** by stronger defaults at launch and after one year, split by single-signer and coordinated signers | Whether the defaults reach enough value, early enough, to justify HX assumptions |
| Recovery drill results after device replacement, seed restoration and loss of a signer, including whether the fallback was committed when funds arrived | Whether practical fallback coverage could plausibly clear the conditional 77% threshold |
| A choice experiment distinguishing a preference for bare k1 from initial refusal, reconsideration and permanent refusal | Whether refusal could fall on either side of the conditional 16.6% threshold |
| Representative transaction templates and batching policies by balance group, alongside likely fee budgets | Whether congestion looks more like proportional service or priority for large balances |

A wallet count cannot stand in for a BTC-weighted sample. The four checks leave network confidence, privacy, fungibility, coordination incentives and the value assigned to impaired spending unresolved. They also leave DoubleStone’s persuasion effect unmeasured.

---

## Reproduction appendix

The calculations use the unchanged [simulator/model.js](simulator/model.js) from v3.2.5. Its SHA-256 digest is `63ef33a76d8fe91a032d9f30f8b160d48f6dc4764922dc1b1888480fbc50366c`. These checks concern the engine and its assumptions. They do not certify any interface release. All extra calculations below run outside the application. No source changes are required.

For a quick check of the candidate page, run `node tests/quick-check.cjs index.html` from the repository root. The following three analyses are optional. They run separately from the simulator.

For the full calculations, create an empty working directory **outside** the repository. Copy `simulator/model.js` there as `model.js` without changes. Save each code block in that same directory using the filename given below, then run its command there. Download the raw data files from the pinned links under their original names. Leave the cohort file compressed. The scripts make no network requests and print results to standard output. The reference environment used Node.js 24, Python 3.12 and NumPy 2.3.5.

| Input | Purpose |
|---|---|
| [bands.json](https://github.com/FF-GardenFn/shrincs-plus-research/blob/af713c381eda214ea861f114a5da7fe3c2096b6e/proposal/background/spend-affordability/data/bands.json) | Raw Bitview counts and satoshis |
| [stage03_exposure_series.json](https://github.com/bitcoindatalabs/pq-exposure-migration/blob/628a056fe30891d173f7e9b9705793cee89b69af/data/stage03_exposure_series.json) | Kumar and Sahay monthly supply and unspent value by script |
| [utxo-height-900000-cohorts.csv.gz](https://github.com/Salehin-Sammo/bitcoin-pq-transition-artifacts/blob/c24a1194fa324b450a8520386bd684f169d9fdbd/experiments/2026-12-10-observed-inputs/utxo-height-900000-cohorts.csv.gz) | Published cohort input, kept compressed |
| [figure-observed-coverage.csv](https://github.com/Salehin-Sammo/bitcoin-pq-transition-artifacts/blob/c24a1194fa324b450a8520386bd684f169d9fdbd/experiments/2026-12-10-observed-inputs/figure-observed-coverage.csv) | Sammo daily output percentages |

The calculations here used copies of all four data files. Some individual GitHub file links could not be reopened during the final source check. The following SHA-256 digests identify the exact local inputs. Differences in line endings or compression can change a digest without changing the observations.

```text
6278a0721c7eb391de4a4df0d53ee1fd4b4fefb056a22520ebe48cdd3ec8a340  bands.json
45c41c94d373958c0fc9f5f397cfbe94ea3b2f5e822a97552f673d81e8013086  stage03_exposure_series.json
22713872e6754ac14d6fe2b8d678597c3fb6db75328d5102f0947cda84b88dbc  utxo-height-900000-cohorts.csv.gz
30242ef1adf56d08c9ee99da1588254183ab7f7b15999f1da98db99ca47dbf68  figure-observed-coverage.csv
```

### A. Simulator, cumulative bands and capacity calculations

Save as `compare.cjs` and run `node compare.cjs`. With only `model.js` available, the script skips the raw Bitview cross-check. Add `bands.json` for that check. Each crossover uses continuous bisection on the signed gap for this specific bracket. The reported practical boundaries solve for ±50,000 BTC. A general scenario can have multiple crossings. The code only applies this search to the specified one-variable cases.

```js
const { START:S, BANDS, DUST, TOTAL, CENSUS, pool, sim, outcome } = require('./model.js')
const assert = require("node:assert/strict")
const fs = require("node:fs")
const log = console.log, sum = xs => xs.reduce((a,b)=>a+b,0)
const raw = fs.existsSync("bands.json") ? JSON.parse(fs.readFileSync("bands.json","utf8")).bands : null
if (raw) {
  const dust = raw.filter(t=>t.lo<1e5)
  assert.equal(dust.length,6)
  assert.equal(sum(dust.map(t=>t.count)),DUST.n)
  assert.equal(sum(dust.map(t=>t.sats)),DUST.sat)
  assert.deepEqual(raw.filter(t=>t.lo>=1e5).map(t=>[t.lo,t.count,t.sats]),
                   BANDS.map(([lo,hi,n,sat])=>[lo,n,sat]))
} else log("Skipped raw Bitview check. Add bands.json to enable it.")
for (const cut of [100,10,1,.1,.01,.001,0]) {
  const b = BANDS.filter(t=>t[0]>=cut*1e8)
  const n = cut ? sum(b.map(t=>t[2])) : TOTAL.n
  const sats = cut ? sum(b.map(t=>t[3])) : TOTAL.sat
  if (raw) {
    const source = raw.filter(t=>t.lo>=cut*1e8)
    assert.equal(sum(source.map(t=>t.count)),n)
    assert.equal(sum(source.map(t=>t.sats)),sats)
  }
  const days = n*146/144e6
  log('band',cut,n,100*sats/TOTAL.sat,days,days*4)
}
function scores(s,o='HX') {
  return ['slow','fast'].map(k=>outcome(s,o,k).d)
}
function root(f) {
  let a=0,b=100
  if (!(f(a)>0 && f(b)<0)) throw Error('bracket')
  for (let i=0;i<38;i++) {
    const m=(a+b)/2
    if (f(m)>0) a=m
    else b=m
  }
  return (a+b)/2
}
for (const e of [5617017.06,5611118,5623418,7164754,5460000]) {
  const exp=100*(e-2020000)/(CENSUS.total-2020000)
  const s={...S,expMode:'free',exp}
  const d=hold=>outcome({...s,hold},'HX','fast').d
  const [slow,fast]=scores(s)
  if (e===CENSUS.exposed) assert.deepEqual(scores(s),scores(S))
  const coverage = root(b=>scores({...s,backup:b,backupPerm:b})[1])
  assert.equal(coverage,root(b=>scores({...s,backup:b,backupPub:b,backupPerm:b})[1]))
  log("Simple backup, permanent backup, monthly and fine at 14%", e, coverage,
    root(b=>scores({...s,backupPerm:b})[1]),d(14),
    outcome({...s,hold:14},'HX','fast',48,256).d)
  log('exposure',e,exp,slow,fast-slow,fast,slow/(slow-fast),
    root(d),root(h=>d(h)-50000),root(h=>d(h)+50000))
  for (const o of ['H','D','DX']) log(o,...scores(s,o))
}
log('initial',pool(S).V,pool(S).N,...scores(S))
log('Simple refusal at equality, monthly gap at 2.802% refusal',
    0.2*root(hold=>scores({...S,hold})[1]), scores({...S,hold:14.01})[1])
for (const half of [9,18,36]) {
  const s={...S,half}
  log('half',half,...scores(s),root(hold=>scores({...s,hold})[1]))
}
for (const block of [30,10,3]) for (const order of ['large','shared'])
  for (const vb of [110,114,115,116,130,146]) {
    const s={...S,block,order,vb}
    const r=sim(s,'HX',48)[48]
    const w=sim(s,'W',48)[48]
    log('space',block,order,vb,...scores(s),100*r.movB/r.allB,100*r.movN/r.allN,
        100*w.movB/w.allB,100*w.movN/w.allN)
    if(block===3) log('fine',order,vb,outcome(s,'HX','fast',48,256).d)
  }
const plain={...S,act:3,rP:0,rK:0,stay:18,dorm:0,hold:0,
             bL:0,bM:0,bS:0,block:100,vb:146}
for (const t of [15,18,19,30,48]) {
  const r=sim(plain,'H',t+3)[t+3]
  log('plain',t,100*r.movB/r.allB,100*r.movN/r.allN)
}
for(const block of [3,30]) for(const order of ['large','shared']){
  const r=sim({...plain,block,order},'H',33)[33]
  log('matched',block,order,100*r.movB/r.allB,100*r.movN/r.allN)
}
for (const fee of [1,2,20,100]) log('fee',fee,...scores({...S,fee}))
log('size',...scores({...S,expMode:'size'}))
const counts=[44634,17455108,22193221,54321146],wu=[668,804,486,444]
const w=sum(counts.map((n,i)=>n*wu[i]))
const sep=sum(counts.map((n,i)=>Math.ceil(n/Math.floor(400000/wu[i]))))
log('blocks',sum(counts),w,w/(4*sum(counts)),Math.ceil(w/400000),sep,
    Math.ceil(sum(counts)*146/100000),118767*100000/sum(counts))
```

### B. Historical holdout test

Save as `adoption.py` beside `stage03_exposure_series.json` and run `python3 adoption.py`. Each fit prints the implied half-life, predictions at months 48 and 60, and the 24-month mean absolute error. Infinity is the flat baseline.

```python
import json, math, statistics as st
d = json.load(open("stage03_exposure_series.json"))
series = {k:v["unspent"] for k,v in d["by_type_sats"].items()}
supply = d["levels_sats"]["supply"]
assert len(supply) == 215 and list(map(sum,zip(*series.values()))) == supply
for start, types in [("2017-08",["p2wpkh","p2wsh"]),("2021-11",["p2tr"])]:
    first = d["months"].index(start)
    y = [100*sum(series[k][i] for k in types)/supply[i]
         for i in range(first,len(supply))]
    def rate(a,b):
        return math.log2((100-y[a])/(100-y[b]))/(b-a)
    print(start, [y[t] for t in (0,12,24,36,48,60,-1)],
          sum(a>b for a,b in zip(y,y[1:])),len(y)-1)
    for begin in (0,24):
        h = 1/rate(begin,36)
        print("fit",begin,h)
        for half in (h,9,math.inf):
            f = lambda i: 100-(100-y[36])*2**(-(i-36)/half)
            print(half, f(48), f(60), st.mean(abs(y[i]-f(i)) for i in range(37,61)))
```

### C. Fixed-reference replay and matched experiments

Save as `replay.py` beside the two Sammo files. Run `python3 replay.py` with NumPy installed. The first call checks every published daily constant-reference output percentage, allowing for rounding to six decimal places. The remaining calls are sensitivities. The printed daily fields give the day, BTC percentage, output percentage, first day reaching 90% of active BTC and first day reaching both 80% of original BTC and 60% of original outputs. A missing crossing is shown as `None`.

```python
import csv, hashlib
from pathlib import Path
import numpy as np
path = Path("utxo-height-900000-cohorts.csv.gz")
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "22713872e6754ac14d6fe2b8d678597c3fb6db75328d5102f0947cda84b88dbc")
with open("figure-observed-coverage.csv") as f:
    target = {int(r["day"]):float(r["output_pct"]) for r in csv.DictReader(f)
              if r["fees"]=="constant"}
assert set(target) == set(range(1,3394))
x = np.loadtxt(path, delimiter=",",
               skiprows=1, dtype=np.int64)
assert (len(x), *x[:,2:].sum(axis=0)) == (101633,169857136,1987478209074494)
assert not ((x[:,0]<100000) & (x[:,1]>=100000)).any()
def replay(floor,vb,budget,pace,last,share=1):
    data = x[x[:,0]>=floor]
    val = data[:,3]/data[:,2]
    order = np.argsort(-val)
    n,v = data[order,2],val[order]
    N,B = n.sum(),data[:,3].sum()
    print(floor,vb,budget,pace,N,B/1e8)
    bid = np.minimum(10000,budget*v/vb)
    keep = bid>1.125
    n,v = n[keep],v[keep]
    # For each bid, subtract ordinary traffic at that bid from daily capacity.
    cap = 144e6/vb*(1-np.sqrt(1.125/bid[keep]))
    cap = np.minimum(cap,144e6*share/vb)
    g = np.where(v>=1e9,0,np.where(v>=1e7,1,2))
    t = np.array([90,180,365] if pace=="planned" else [7,30,90])
    a = 1/(1+np.exp(4.394))
    moved = np.zeros(len(n))
    errors = []
    d90 = joint = None
    for day in range(1,last+1):
        frac = (1/(1+np.exp(4.394*(1-day/t)))-a)/(1-a)
        r = 1-2**(-day/(9*30.4)) if pace=="uniform" else frac[g]
        queue = np.maximum(0,.82*n*r-moved)
        cum = queue.cumsum()
        # Cumulative requests rise as bid prices and capacity fall.
        j = np.searchsorted(cum-cap,0)
        if j < len(n):
            queue[j] = max(0,cap[j]-(cum[j-1] if j else 0))
            queue[j+1:] = 0
        moved += queue
        btc,out = 100*(moved*v).sum()/B,100*moved.sum()/N
        if d90 is None and btc>=73.8: d90=day
        if joint is None and btc>=80 and out>=60: joint=day
        if (floor,vb,budget,pace)==(0,109,.10,"planned") and day in target:
            errors.append(abs(out-target[day]))
        if day in (194,365,550,912,1461,3393): print(day,btc,out,d90,joint)
    if errors:
        print("daily checks",len(errors),max(errors))
        assert len(errors)==len(target) and max(errors)<=5.01e-7
for vb,p in [(109,.10),(146,.10),(109,.25)]:
    replay(0,vb,p,"planned",3393)
for schedule in ("uniform","planned","emergency"):
    replay(100000,146,.10,schedule,1461)
for share in [.03,.03*36372585/38726478,.30]:
    print("share cap",share)
    replay(100000,146,.10,"uniform",912,share)
```

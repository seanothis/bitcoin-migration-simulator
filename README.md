# Bitcoin Migration Simulator

**5.0.0** · Engine **v3.2.5**

[Run the simulator](https://bitcoinmigration.org/) · [Wallet-strategy model](WALLET-MODEL.md) · [Offline HTML](index.html) · [Original Comparison HTML](original/index.html) · [Changes](CHANGELOG.md) · [Test record](test-results/REPORT.md)

**How much bitcoin could remain exposed if k1 fails?** The [revised Waystone draft](https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-waystone.md) permits spending with secp256k1 signatures alone (bare k1) on new addresses. The simulator compares three wallet strategies under those proposed rules.

| | Strategy | December 2030, fast break, starting settings |
|---|---|---:|
| **A** | No strong defaults | 2,586,838 BTC |
| **B** | Strong defaults from launch | 2,233,754 BTC |
| **C** | Strong defaults 12 months after launch | 2,456,125 BTC |

These examples assume wallets launch in June 2028 and half the remaining eligible BTC seeks to move every nine months. Exposure measures how much BTC could be affected if k1 fails. The simulator does not predict losses. The model covers 18.09M BTC. A further 2.02M BTC assumed never to move stays publicly exposed under every strategy. [WALLET-MODEL.md](WALLET-MODEL.md) explains the pool, inputs, measures, delays, ties, uncertainty and reproducible examples.

**To reproduce the table**, check that the site footer shows “Model v3.2.5 · simulator 5.0.0”. Choose **Reset** or open the [starting scenario](https://bitcoinmigration.org/#wallet-v1). You can also run this exact version offline.

## Use it offline

Download the repository ZIP, extract it and open the top-level **index.html** in a browser. Keep the folder structure: **Original Comparison** opens `original/index.html`. No server or installation is needed.

## Check version 5.0.0

Node.js 20 or later, without third-party packages:

```sh
node tests/quick-check.cjs index.html
node tests/quick-check.cjs original/index.html
node app/tests/wallet-figures.cjs
node tests/check-overview.cjs simulator/model.js
sha256sum -c SHA256SUMS
```

Rebuild with Python 3.12 (standard library only): `python3 app/build.py`. It writes the wallet simulator to `index.html` and identical copies of Original Comparison to `original/index.html` and `app/index.html`.

Browser checks, with Playwright for Python and Chromium:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python app/tests/wallet.py
python app/tests/quick.py
```

`wallet.py` takes several minutes. Both accept the path of an existing Chromium as their first argument. They serve or open local files and intercept the public address, so nothing reaches the website. Checks of the hosted copy are listed separately in the [test record](test-results/REPORT.md#hosted-only-checks).

## Repository layout

| Path | What it is |
|---|---|
| [index.html](index.html) | Standalone wallet-strategy simulator |
| [original/index.html](original/index.html) | Standalone historical comparison. [app/index.html](app/index.html) is identical. |
| [app/](app/) | Interface source, build script and browser tests. The wallet page is in [app/src/wallet/](app/src/wallet/). |
| [simulator/](simulator/) | The reviewed v3.2.5 engine and archive, unchanged |
| [baseline/v3.2.5/](baseline/v3.2.5/) | Reference subset for comparisons. Its [SHA256.txt](baseline/v3.2.5/test-results/SHA256.txt) describes the complete `simulator/` tree. |
| [WALLET-MODEL.md](WALLET-MODEL.md) | Method for the wallet-strategy page |
| [MODEL.md](MODEL.md) | Engine method and worked examples for the Original Comparison |
| [test-results/](test-results/) | Verification records |

---

# Original Comparison (historical)

The rest of this page describes the earlier five-option comparison, now at [original/index.html](original/index.html). Simulator 4.1.0 compared the proposals as they stood before the revision. In this section, Waystone means the 17 December 2026 proposal, which excluded bare k1 on new addresses. [MODEL.md](MODEL.md) is unchanged from that release, so where it names `index.html` or `app/index.html` as the built page, the comparison is now `original/index.html`.

### A five-minute introduction

1. Read the [mathematical overview](MODEL.md#mathematical-overview). It explains what the two cards count, how to calculate each score and why the results can differ.
2. Try two separate changes in the [simulator](original/index.html). Choose Reset and reduce usable backup coverage from 90% to 60%. Waystone takes the lead in the fast break. Slow exposure stays unchanged. Reset again and choose **Waystone wallets ready 7 months later**. Strict Hashstone and strict DoubleStone now lead both cards.

Allow longer to follow the [worked example](MODEL.md#worked-example), [trace the equations to code and tests](MODEL.md#equations-code-and-tests), [run the short checks](#check-it-yourself) or assess the assumptions and evidence.

### Where to look

| Path | What it is |
|---|---|
| [original/index.html](original/index.html) | The standalone offline comparison |
| [simulator/model.js](simulator/model.js) | The computational engine: self-contained plain JavaScript with no external dependencies |
| [simulator/state.js](simulator/state.js) | Settings and saved scenarios |
| [simulator/checks.js](simulator/checks.js) | Consistency checks |
| [MODEL.md](MODEL.md) | Methodology and mathematical [worked example](MODEL.md#worked-example) |
| [tests/check-overview.cjs](tests/check-overview.cjs) | Separate calculation for the overview scenarios and an unequal-input case |
| [COMPARISONS.md](COMPARISONS.md) | Comparisons with published data |

**Repository layout**

- `original/index.html` and [app/index.html](app/index.html) are identical generated builds.
- [app/](app/) holds the current interface source, build process and browser tests.
- [simulator/](simulator/) preserves the reviewed v3.2.5 implementation and provides source for the current application. Its documents describe that archived version.
- [baseline/v3.2.5/](baseline/v3.2.5/) is a reference subset for comparisons. Its [SHA256.txt](baseline/v3.2.5/test-results/SHA256.txt) describes the complete archived `simulator/` tree, so check it against `simulator/`, not the baseline directory alone.
- [simulator/previous-versions/](simulator/previous-versions/) contains historical releases.
- [test-results/](test-results/) is current verification evidence. [simulator/test-results/](simulator/test-results/) is historical.

### Start here

1. Download the ZIP, extract it and open **original/index.html** in a browser. On GitHub, use **Download raw file** on [original/index.html](original/index.html) to get the same standalone page. It runs offline without a server or installation.
2. Select **Reset**. On a phone, open **Adjust assumptions** first. The starting date is December 2030, month 48 measured from December 2026.
3. In **Explore scenarios**, try two presets. With **Waystone wallets ready 7 months later**, strict Hashstone and strict DoubleStone lead both scenarios. With **Strict defaults 12 months later**, Waystone leads both.
4. Open **What would change the result?**, **Early migration without a soft fork** and **How does exposure change over time?** below the cards. The first gives interactive one-assumption reversal examples and two fixed reference tables, on public-key exposure and on one month’s wallet delay. The second is a separate example with its own three inputs. The broader sensitivity analysis is in the technical simulator. [Reading the interface](MODEL.md#reading-the-interface) explains both.

The simulator compares exposure under the assumptions you choose. It does not recommend an upgrade.

The page is one interface. [simulator/index.html](simulator/index.html) is the archived v3.2.5 technical interface: the same engine with more controls, 22 named scenarios and further analyses (timing maps, crossovers, costs and block space).

### Check it yourself

Use Node.js 20 or later from the repository root. No third-party packages are needed.

```sh
node tests/quick-check.cjs original/index.html
node tests/check-overview.cjs simulator/model.js
node examples/try-your-own.cjs
```

| Command | What it checks |
|---|---|
| [Quick check](tests/quick-check.cjs) | Checks the three embedded script hashes and 30 selected results, warnings and link behaviours. |
| [Overview check](tests/check-overview.cjs) | Calculates balances from the written rules by summing over possible move dates. Checks monthly balances and both score functions in [the overview examples and one case with unequal inputs](MODEL.md#check-the-overview). Omit the file argument to print the separate calculation alone. |
| [Your own scenario](examples/try-your-own.cjs) | Edit `mine` to try different inputs. As supplied it changes ordinary and permanent holdout backup coverage together. |

These checks cover specific arithmetic and release integrity. Behavioural assumptions, user interface behaviour and the credibility of each policy require separate evidence.

#### Ask an AI to review the model

```text
Review the Bitcoin Migration Simulator critically. State the version,
files you read and commands you actually ran. Treat the k1 failure
date as an external input. Do not assess attack feasibility.

Start with the root MODEL.md and its mathematical overview. Before
reading the implementation, derive the first migration month and
write down which inputs you needed. Then inspect simulator/model.js,
app/src/home.js and tests/check-overview.cjs. Trace the
slow and fast scores from the balances to the two cards. Cite source
lines for any discrepancy, missing rule or undocumented assumption.

If you can run Node.js, run the three commands under “Check it yourself”. Explain
what each checks and where the second calculation shares assumptions
with the engine. Try one additional case outside its scope, such as
restricted block space, and say how you established the expected result.

Summarise how the model works in five sentences. Identify which
assumptions change the outcome, any bias in the framing, the strongest
objection for each proposal and the evidence worth gathering from
wallet makers. Explain what the flag proxy omits. Use COMPARISONS.md
to distinguish measured inputs from assumed behaviour.

Separate calculation errors, implementation gaps, uncertain inputs
and value judgements. State what remains unverified. If execution is
unavailable, identify the review as static.
```

### The proposals behind the model

- [Waystone](https://delvingbitcoin.org/t/waystone-bitcoin-cryptography-upgrade-proposal/3789)
- [Hashstone reference draft](https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md)
- [Samson Mow's Stonecover proposal](https://x.com/Excellion/status/2134117641417605181)

These are evolving proposals, represented here through simplified policy scenarios. Listing them implies no endorsement in either direction.

### What the two results mean

**Slow break** counts BTC that secp256k1 (k1) alone can spend and whose key is already public. **Fast break** adds BTC with a hidden key that lacks a modelled safe way to spend. Each BTC counts once and the two harms carry equal weight. Exposure does not imply theft. The date and failure conditions are supplied by the user.

| Policy at month 48 | Public key exposed, BTC | Hidden key, no safe spend, BTC | Fast total, BTC |
|---|---:|---:|---:|
| Waystone | 475,502 | 1,918,261 | 2,393,763 |
| Hashstone | 920,851 | 1,665,987 | 2,586,838 |
| Hashstone + strict defaults | 669,262 | 1,564,492 | 2,233,754 |
| DoubleStone | 920,851 | 1,665,987 | 2,586,838 |
| DoubleStone + strict defaults | 669,262 | 1,564,492 | 2,233,754 |

The starting pool is about 18.091 million BTC. Values round independently. The reference distribution excludes outputs below 0.001 BTC and assumes 2.02 million BTC never move. These totals describe the modelled pool. [Input data and source dates](simulator/data/inputs.json) are fixed in the release.

Bare k1 (standalone k1) means you can spend with k1 signatures alone, even if a separate backup path also exists. Waystone rules it out on new outputs. Hashstone allows it. Strict defaults are a voluntary wallet policy. DoubleStone illustrates aspects of Stonecover and serves as a proxy for a consensus-enforced address flag. The model cannot compare their technical, political or privacy effects. At Reset the label effect and activation difference are both zero, so each DoubleStone row matches the corresponding Hashstone policy.

**Why the result changes.** At the start, strict Hashstone has about 194,000 BTC more public exposure than Waystone and about 354,000 BTC less impaired spending. If a reader gives impaired spending roughly 55% of the weight of public exposure, those two effects balance. The built-in fast result weights them equally. See the [worked example](MODEL.md#worked-example) and [external comparisons](COMPARISONS.md).

### The failure assumption

The model assumes that only secp256k1 fails and that P-521 and SHRINCS remain secure. This assumption could favour Waystone if its greater reliance on alternative cryptography introduced additional risks. Hashstone and DoubleStone also rely on these protections through hybrid keys and recovery paths. The simulator does not establish the direction or magnitude of this potential bias.

Independent or correlated failures of the alternative cryptography, and implementation defects in those primitives, are outside scope. No probability of cryptographic failure is estimated. The model does capture selected implementation delays, migration costs and behavioural effects.

### Seven presets

Each preset restores the starting exposure assumptions with the change below. The fee and milestone target are retained. The final column shows the lowest fast exposure at month 48, using the initial tie band.

| Preset | Change | Lowest fast exposure |
|---|---|---|
| Starting assumptions | No change | Strict Hashstone and strict DoubleStone |
| Waystone wallets ready 7 months later | `xW=7` | Strict Hashstone and strict DoubleStone |
| Hashstone wallets ready 7 months later | `xH=7`, also delays DoubleStone wallets | Waystone |
| Strict defaults accepted by 35% | `accept=35` | Waystone |
| Strict defaults 12 months later | `defStart=12` | Waystone by 62,362 BTC |
| Backup coverage 50% | `backup=50`, `backupPerm=50` | Waystone |
| DoubleStone labels persuade 30% | `vis=30` | Strict DoubleStone |

**Try changing one assumption at a time.** These three comparisons all refer to the month-48 fast result for Waystone versus strict Hashstone.

- **Refusal.** The linked setting starts at 25% of the BTC that prefers bare k1. At 20% preference that is 5% of the full pool, which is what the page shows. The monthly equality point is about 16.62% linked, or 3.325% of the pool.
- **Usable backups.** Equality is about 77.32% when using the page’s backup control. It is 40.99% if only permanent holdouts change and ordinary coverage remains at 90%. The thresholds describe different questions.
- **Congestion.** Give migration 3% of block space. Large outputs first favours strict Hashstone by 64,489 BTC. Proportional allocation favours Waystone by 375,974 BTC.

A practical tie includes gaps of up to 50,000 BTC at the start. This is a reporting tolerance. The page checks monthly results against 16 steps per month. A finer calculation can move a close result across the boundary even when the warning is absent. [Timing and sensitivity](MODEL.md#timing-and-sensitivity) explains the limits.

### Save or reproduce a scenario

On the public site, **Share** copies a canonical `bitcoinmigration.org/original/` link with your settings. **Share on X** opens a prepared draft only after you click it; it never posts automatically. A downloaded or embedded build without a configured public address copies only the settings code, for example `#s323-defStart-12` (the delayed-defaults preset). It never includes a local path or preview address. Add that code to the end of the recipient's simulator address to reopen the scenario.

Under **Downloads**, CSV contains monthly balances for five options from month 0 to 120. JSON carries precise settings and warnings. **Copy a summary** includes the settings code and all five results. Use the code or JSON for exact reproduction. The filenames of model exports still carry the engine version. The [model guide](MODEL.md#reproduction) explains the older `s32` links and the scope of warnings.

### Build and check

Run commands from the extracted repository root. The standalone page needs none of these development tools. The routine checks are grouped below. The other scripts in [app/tests](app/tests/) and the suite in [simulator/tests](simulator/tests/) are optional extended or historical regression tests, and are not part of a routine release check. The older interface scripts in `app/tests` were written for earlier release candidates and expect the removed Advanced view.

**Fast numerical check** with Node.js 20 or later, without third-party packages

```sh
node tests/quick-check.cjs original/index.html
node tests/quick-check.cjs simulator/
node tests/check-overview.cjs simulator/model.js
(cd simulator && sha256sum -c test-results/SHA256.txt)
```

Each run of `quick-check.cjs` covers the three reviewed script hashes and 30 selected results, warnings and link behaviours. The script stops before executing any engine code on a hash mismatch. Use it with trusted project builds. It does not inspect the whole interface or validate the assumptions.

**Rebuild** with Python 3.12 and the standard library

```sh
python3 app/build.py
node tests/quick-check.cjs app/index.html
```

The builder writes `original/index.html`, `app/index.html` and the wallet-strategy page at the root. It reads the reference source, [interface files](app/src/), root model guide and licence. [Display and redraw edits](app/src/gates.json) apply to the reference interface in memory. All three engine scripts are embedded unchanged.

**Focused browser checks** with Playwright for Python and Chromium

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python app/tests/quick.py
```

The example uses a POSIX shell. With Playwright and a browser already available, pass the browser executable as the first argument instead of downloading Chromium. The tests use local pages and intercept clipboard writes. [Test record and scope](test-results/REPORT.md) lists the checks run for this candidate.

### Limits and evidence

The simulator compares outcomes under specified activation dates. It does not estimate the probability of reaching consensus, activation delays or an upgrade failing to activate. The “Early migration without a soft fork” section below the results includes a scenario where no upgrade activates by December 2030.

The early migration section has its own assumptions and does not use edits made on the main page. Its research companion, with extended cost, capacity, participation and timing analyses, is [pqsb/PQSB.md](pqsb/PQSB.md) ([one-page PDF](pqsb/PQSB-overview.pdf)). That companion records a comparison with v4.0.1 and engine v3.2.5.

Migration rates, refusal, wallet behaviour, custody practices and recovery success need evidence from implementers. BTC exposure does not measure market confidence, privacy, fungibility, coordination costs, political acceptability or resistance to confiscation. The simulator does not assess attack feasibility. The [comparison study](COMPARISONS.md) identifies which external figures can be checked and which behavioural questions remain open.

## Attribution and licences

- Version 5.0.0 was prepared by Doc Block.
- The [MIT licence](LICENSE) and original copyright notice are retained. The simulator and accompanying checks were developed with AI assistance, including Claude and ChatGPT. The comparison study identifies its authorship and sources. Citation does not imply endorsement.
- [Bitview](https://bitview.space/) size bands, [archived snapshot](https://github.com/FF-GardenFn/shrincs-plus-research/blob/af713c381eda214ea861f114a5da7fe3c2096b6e/proposal/background/spend-affordability/data/bands.json), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The engine groups the six smallest bands.
- [Written in Bitcoin](https://writteninbitcoin.com/en/quantum) size-specific counts, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Counts are divided by Bitview output counts. The 0.01 to 0.1 BTC share is also used for the next smaller band.
- [Other input sources and reuse notes](simulator/data/inputs.json) cover census totals and transaction sizing. Third-party sources retain their respective terms.
- [Inter](simulator/fonts/OFL-Inter.txt) and [Spectral](simulator/fonts/OFL-Spectral.txt) use the SIL Open Font License. Notices are embedded in the page.

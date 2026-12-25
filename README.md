# Bitcoin Migration Simulator

**4.0-rc.5** · Engine **v3.2.5** · Private release candidate · 25 December 2026

[Open the standalone file](index.html) · [Model and worked example](MODEL.md) · [Comparisons with published data](COMPARISONS.md) · [Changes](CHANGELOG.md) · [Test record](test-results/REPORT.md)

How much bitcoin might remain exposed if owners move faster under one set of upgrade rules, but more of them keep a spending path that relies on secp256k1 alone?

The simulator follows the same starting BTC through five policy scenarios. You choose the hypothetical failure date, wallet availability, adoption and recovery assumptions. It calculates balances under those assumptions. It assigns no probability to an event or to the behaviour of owners.

## Start here

1. Download the ZIP, extract it and open the top-level **index.html** in a browser. On GitHub, use **Download raw file** on [index.html](index.html) to get the same standalone page. It runs offline without a server or installation.
2. Select **Reset** in Simple. On a phone, open **Adjust assumptions** first. The starting date is December 2030, month 48 measured from December 2026.
3. In **Explore scenarios**, choose **Strict defaults 12 months later**. The fast result changes from a joint lead for the strict options to Waystone. All three policies keep the same activation dates. Only the offer of the wallet default moves.
4. Open **Advanced** to examine the assumptions, compare timing, or try one of 22 named scenarios. To see the model and sources from Simple, expand **Methodology**.

The root file and [app/index.html](app/index.html) are identical RC5 builds. The pages under `simulator/` and `baseline/` are reference material for tests. Use the root page for this release.

## What the two results mean

**Slow break** counts BTC that secp256k1 (k1) alone can spend and whose key is already public. **Fast break** adds BTC with a hidden key that lacks a modelled safe way to spend. Each BTC counts once and the two harms carry equal weight. Exposure does not imply theft. The date and failure conditions are supplied by the user.

| Policy at month 48 | Public key exposed, BTC | Hidden key, no safe spend, BTC | Fast total, BTC |
|---|---:|---:|---:|
| Waystone | 475,502 | 1,918,261 | 2,393,763 |
| Hashstone | 920,851 | 1,665,987 | 2,586,838 |
| Hashstone + strict defaults | 669,262 | 1,564,492 | 2,233,754 |
| DoubleStone | 920,851 | 1,665,987 | 2,586,838 |
| DoubleStone + strict defaults | 669,262 | 1,564,492 | 2,233,754 |

The starting pool is about 18.091 million BTC. Values round independently. The reference distribution excludes outputs below 0.001 BTC and assumes 2.02 million BTC never move. These totals describe the modelled pool. [Input data and source dates](simulator/data/inputs.json) are fixed in the release.

Waystone rules out a standalone k1 path on the new outputs. Hashstone allows one. Strict defaults are a voluntary wallet policy. DoubleStone represents visible policy choices and is also used as a proxy for an address flag. At the start the visibility effect and extra activation delay are both zero, so each DoubleStone variant equals its Hashstone counterpart. These are stylised policy choices. They do not establish that the designs are interchangeable.

**Why the result changes.** At the start, strict Hashstone has about 194,000 BTC more public exposure than Waystone and about 354,000 BTC less impaired spending. If a reader gives impaired spending roughly 55% of the weight of public exposure, those two effects balance. The built-in fast result weights them equally. See the [worked example](MODEL.md#worked-example) and [external comparisons](COMPARISONS.md).

## Seven Simple presets

Each preset restores the starting exposure assumptions with the change below. The fee and milestone target are retained. The final column shows the lowest fast exposure at month 48, using the initial tie band.

| Preset | Change | Lowest fast exposure |
|---|---|---|
| Starting assumptions | No change | Strict Hashstone and strict DoubleStone |
| Waystone wallets 7 months later | `xW=7` | Strict Hashstone and strict DoubleStone |
| Hashstone wallets 7 months later | `xH=7`, also delays DoubleStone wallets | Waystone |
| Strict defaults accepted by 35% | `accept=35` | Waystone |
| Strict defaults 12 months later | `defStart=12` | Waystone by 62,362 BTC |
| Backup coverage 50% | `backup=50`, `backupPerm=50` | Waystone |
| DoubleStone labels persuade 30% | `vis=30` | Strict DoubleStone |

**Try changing one assumption at a time.** These three comparisons all refer to the month-48 fast result for Waystone versus strict Hashstone.

- **Refusal.** Advanced starts at 25% of the BTC that prefers standalone k1. At 20% preference that is 5% of the full pool in Simple. The monthly equality point is about 16.62% in Advanced, or 3.325% in Simple.
- **Usable backups.** Equality is about 77.32% when using the Simple control. It is 40.99% if only permanent holdouts change and ordinary coverage remains at 90%. The thresholds describe different questions.
- **Congestion.** Give migration 3% of block space. Large outputs first favours strict Hashstone by 64,489 BTC. Proportional allocation favours Waystone by 375,974 BTC.

A practical tie includes gaps of up to 50,000 BTC at the start. This is a reporting tolerance. The page checks monthly results against 16 steps per month. A finer calculation can move a close result across the boundary even when the warning is absent. [Timing and sensitivity](MODEL.md#timing-and-sensitivity) explains the limits.

## Save or reproduce a scenario

Use **Share** to copy a scenario link. An offline link starts with a local file path that other people cannot open. To exchange settings privately, share the fragment beginning with `#s323` and have the recipient append it to their own copy of the page. For example, `#s323-defStart-12` reproduces the delayed-defaults preset. The release has an empty public URL and posting is disabled.

Under **Downloads**, CSV contains monthly balances for five options from month 0 to 120. JSON carries precise settings and warnings. **Copy a summary** includes the settings code and all five results. Use the code or JSON for exact reproduction. The filenames of model exports still carry the engine version. The [model guide](MODEL.md#reproduction) explains the older `s32` links and the scope of warnings.

## Build and check

Run commands from the extracted repository root. The standalone page needs none of these development tools.

**Fast numerical check** with Node.js 20 or later, without third-party packages

```sh
node tests/quick-check.cjs index.html
node tests/quick-check.cjs simulator/
```

Each command checks the three reviewed script hashes and 30 selected results, warnings and link behaviours. The script stops before executing any engine code on a hash mismatch. Use it with trusted project builds. It does not inspect the whole interface or validate the assumptions.

**Rebuild** with Python 3.12 and the standard library

```sh
python3 app/build.py
node tests/quick-check.cjs app/index.html
```

The builder writes both RC5 pages. It reads the reference source, [interface files](app/src/), root model guide and licence. [Display and redraw edits](app/src/gates.json) apply to the reference interface in memory. All three engine scripts are embedded unchanged.

**Focused browser checks** with Playwright for Python and Chromium

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python app/tests/quick.py
```

The example uses a POSIX shell. With Playwright and a browser already available, pass the browser executable as the first argument instead of downloading Chromium. The tests use local pages and intercept clipboard writes. [Test record and scope](test-results/REPORT.md) lists the checks run for this candidate. The original, longer engine test suite remains in [simulator/tests](simulator/tests/).

## Limits and evidence

Migration rates, refusal, wallet behaviour, custody practices and recovery success need evidence from implementers. BTC exposure does not measure market confidence, privacy, fungibility, coordination costs, political acceptability or resistance to confiscation. The simulator does not assess attack feasibility. The [comparison study](COMPARISONS.md) identifies which external figures can be checked and which behavioural questions remain open.

## Attribution and licences

- The [MIT licence](LICENSE) and original copyright notice are retained. The simulator and accompanying checks were developed with AI assistance, including Claude and ChatGPT. The comparison study identifies its authorship and sources. Citation does not imply endorsement.
- [Bitview](https://bitview.space/) size bands, [archived snapshot](https://github.com/FF-GardenFn/shrincs-plus-research/blob/af713c381eda214ea861f114a5da7fe3c2096b6e/proposal/background/spend-affordability/data/bands.json), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The engine groups the six smallest bands.
- [Written in Bitcoin](https://writteninbitcoin.com/en/quantum) size-specific counts, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Counts are divided by Bitview output counts. The 0.01 to 0.1 BTC share is also used for the next smaller band.
- [Other input sources and reuse notes](simulator/data/inputs.json) cover census totals and transaction sizing. Third-party sources retain their respective terms.
- [Inter](simulator/fonts/OFL-Inter.txt) and [Spectral](simulator/fonts/OFL-Spectral.txt) use the SIL Open Font License. Notices are embedded in the page.

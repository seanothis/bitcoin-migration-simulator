# Waystone vs Hashstone: Bitcoin migration simulator

Version 3.2.5, 24 December 2026. Private release candidate, not published.

It asks one question: under assumptions you choose, when does each draft upgrade leave less bitcoin at risk if secp256k1 (k1) breaks? It doesn't predict anything or recommend a proposal.

## Use it

[Open the private simulator](https://congenial-halibut-wr465gwv5gq2v64q-8000.app.github.dev/) · [Start or resume the Codespace](https://congenial-halibut-wr465gwv5gq2v64q.github.dev/) · [Read the model and worked example](MODEL.md)

Sign in with the GitHub account that owns this Codespace. If the preview is asleep, open the workspace link, wait for the connection to finish and reload the simulator.

For offline use, open [index.html](index.html), select **Download raw file** and open the downloaded file in your browser. The simulator runs locally. No installation is required.

[MODEL.md](MODEL.md) explains the evidence, assumptions, calculations and sensitivity to wallet choices. The [source](model.js), [input data](data/inputs.json) and [tests](tests/) are included in this repository.

[The v3.2.5 comparison](BEFORE-AND-AFTER-v3.2.5.md) explains the reporting corrections. [The v3.2.3 comparison](BEFORE-AND-AFTER.md) explains the change to DoubleStone and its effect on saved scenarios.

## Private preview

The [startup configuration](.devcontainer.json) serves a copy of only `index.html` on localhost. Keep forwarded port 8000 private. To stop the workspace, use [Your codespaces](https://github.com/codespaces). A new workspace gets a different address. Remove these personal workspace links before any public release.

## Check it

You need Node 20 or newer. The Python check needs Python 3. Neither needs any packages.

```sh
node tests/run.js            # 180 tests, about 80 seconds
node tests/run.js --python   # 181 tests. Also reruns both independent Python versions, about two minutes more
python3 build.py             # rebuilds index.html, which should come out identical
```

The browser test is optional and needs [Playwright for Python](https://playwright.dev/python/) and Chrome or Chromium. It takes about three minutes, or longer on a busy machine. It has no fixed waits: the page says when it's finished updating, and each step waits for that.

```sh
python3 tests/browser.py /path/to/chrome
```

It saves all 22 named scenarios as links, reopens each with empty storage, and compares the settings, the whole CSV, the milestones, the fees and the text on the page. It then checks the reviews' page-level cases and 60 random settings.

Every command exits with an error if anything fails.

## How to read a date

- **Whole months are the answer.** Each one is calculated directly.
- **A date with a decimal is an estimate** between two whole months. The model moves a month at a time, so it can't really resolve anything finer. At the starting settings, 16 steps a month move these dates by up to 0.06 months.
- **A whole month can also change if it's close to level.** The version 3.2 audit compared 176 latest-month answers with 64 steps a month. Four changed: two from month 22 to 21, and two from none to month 6. All four were within 5,097 BTC of level.
- **When blocks are full, the estimates can cross level several times inside one month.** That comes from working in steps. Finer steps make the wobbles smaller but don't remove them. The page says so and points to the whole months.
- **Sometimes there's no level point.** If starting one instant later means backups can't be used before the break, the result can jump from one side to the other. If the two are exactly equal just before the jump, that month still counts as level.

## Where the starting results reverse

Each row changes one setting and keeps the rest at the starting point. Each cell shows which design leaves less BTC at risk. A tie is a gap of 50,000 BTC or less. `node tests/reversals.js` prints this table.

| Setting | Start | Plain Hashstone, slow | Plain Hashstone, fast | Strict defaults, slow | Strict defaults, fast |
|---|---:|---|---|---|---|
| Prefer bare k1, % | 20 | equal 0, tie 1 to 2, Waystone 3 to 100 | equal 0, tie 1 to 5, Waystone 6 to 100 | equal 0, tie 1 to 5, Waystone 6 to 100 | equal 0, tie 1 to 6, Hashstone 7 to 100 |
| Waystone holdouts, % of those | 25 | Waystone throughout | Waystone 0 to 31, tie 32 to 35, Hashstone 36 to 100 | Waystone throughout | Waystone 0 to 14, tie 15 to 19, Hashstone 20 to 100 |
| Permanent holdouts with a backup, % | 90 | Waystone throughout | Waystone throughout | Waystone throughout | Waystone 0 to 25, tie 26 to 56, Hashstone 57 to 100 |
| Everyone on bare k1 with a backup, hidden keys, % | 90 | Waystone throughout | Waystone 0 to 96, tie 97 to 100 | Waystone throughout | Waystone 0 to 73, tie 74 to 81, Hashstone 82 to 100 |
| BTC won over by strict defaults, % | 58.5 | Waystone throughout | Waystone throughout | Waystone 0 to 91, tie 92 to 100 | Waystone 0 to 23, tie 24 to 40, Hashstone 41 to 100 |
| Extra wallet time, Waystone only, months | 0 | Waystone −6 to 9, tie 10 to 11, Hashstone 12 to 24 | Waystone −6 to 0, tie 1, Hashstone 2 to 24 | Waystone −6 to 4, tie 5 to 6, Hashstone 7 to 24 | Waystone −6 to −2, tie −1, Hashstone 0 to 24 |
| Extra wallet time, Hashstone and DoubleStone, months | 0 | Waystone throughout | Hashstone −6 to −2, Waystone −1 to 24 | Waystone throughout | Hashstone −6 to 0, tie 1, Waystone 2 to 24 |
| Stronger-key wallets after activation, months; early bare k1 has no backup | 6 | Waystone throughout | Waystone throughout | Waystone throughout | Hashstone 6, tie 7, Waystone 8 to 30 |
| The same; early bare k1 includes a backup | 6 | Waystone throughout | Waystone 6 to 10, tie 11 to 13, Hashstone 14 to 30 | Waystone throughout | Hashstone throughout |
| Bare-k1 keys public, times the old-address rate | 1 | Hashstone 0 to 0.1, tie 0.2, Waystone 0.3 to 3 | Hashstone 0 to 0.5, tie 0.6 to 0.7, Waystone 0.8 to 3 | Hashstone 0 to 0.2, tie 0.3 to 0.5, Waystone 0.6 to 3 | Hashstone 0 to 1.3, tie 1.4 to 1.7, Waystone 1.8 to 3 |
| Owners who hide a public key, % a year | 0 | Waystone 0 to 42, tie 43 to 80 | Waystone 0 to 7, tie 8 to 15, Hashstone 16 to 80 | Waystone 0 to 28, tie 29 to 80 | Hashstone throughout |
| k1 breaks in month | 48 | tie 19, Waystone 20 to 120 | tie 19 to 23, Waystone 24 to 120 | tie 19 to 21, Waystone 22 to 120 | tie 19 to 20, Hashstone 21 to 120 |

These use the simulator's monthly steps. Right at an edge, finer steps can change the answer: 14% refusal against strict defaults and 31% against plain Hashstone both become ties. `MODEL.md` has the details, and shows how backups change these figures.

None of these ranges is a forecast. They show how far a setting has to move before the answer changes. Several of them start close to a reversal, most of all in a fast break against strict defaults.

## The 90% backup rate

It's an illustration. No source supports it. Against strict defaults in a fast break, it decides who leads. If only permanent holdouts' rate changes, the two are level at about 41% and too close to call from 26% to 56%. With 64 steps a month those become about 40%, and 25% to 55%.

## What the tests show, and what they don't

- **The Python version is separate code, not a separate model.** It uses the same assumptions and input data. Agreement means the arithmetic is right, not that the assumptions are.
- **It covers** BTC balances for Waystone, Hashstone and Hashstone with strict defaults in 20 configurations, for every whole start month in both directions. That includes separate wallet dates, late defaults, late backups and permanent holdouts' own backup rate. It also finds level points where the lead changes between two neighbouring whole months.
- **It refuses** DoubleStone, any setting it doesn't have, and any case where blocks could fill up.
- **A second Python script covers DoubleStone.** `tests/doublestone_check.py` checks balances at the break, block space for first and second moves, and the default conversion DoubleStone needs, in 14 cases. It doesn't check DoubleStone's start dates or milestones, and it has the other gaps listed below.
- **Neither checks** full blocks, key hiding, exposure by coin size, a size cutoff, fixed holdouts, output counts, fees, milestones, or several level points inside one month. `tests/run.js` covers these, but using `model.js` itself.
- **The solver between whole months is tested against direct runs.** `node tests/dense-grid.js` does this for as many random settings as you like.
- **Passing tests don't make the model neutral or realistic.** Most settings are guesses.

## Files

| File | What it is |
|---|---|
| `model.js` | The whole model. Every monthly balance, activation date and wallet date is the same as in version 3.2.3 |
| `state.js` | Setting ranges, named scenarios, and how a scenario is saved and reopened |
| `checks.js` | Checks that run both in the page and in the tests |
| `ui.js`, `shell.html`, `build.py`, `fonts/` | The page and how it's put together |
| `data/inputs.json` | Every published figure used, with its block, source and reuse terms |
| `tests/run.js` | The test runner. Sections 3 to 10 are the reviews' counterexamples. Section 11 checks `MODEL.md` against the model. Section 12 covers DoubleStone. Sections 13 and 14 cover the reporting fixes in versions 3.2.4 and 3.2.5 |
| `tests/audit-v3.1-gates.js` | The version 3.1 review's own eight checks, unchanged |
| `tests/dense-grid.js` | The solver test on random settings |
| `tests/milestone-limits.js` | A slower check of limits that are reached or only approached, against an oracle that doesn't use the model's own rule |
| `tests/reversals.js`, `tests/refusal.js` | The scripts behind the reversal table here and the refusal tables in `MODEL.md` |
| `tests/independent_check.py`, `cases.json`, `independent-results.json` | The Python version, the 20 cases it runs, and its saved output |
| `tests/doublestone_check.py`, `doublestone-results.json` | The Python version of DoubleStone, with its 14 cases, and its saved output |
| `tests/doublestone.js` | The script behind the tables in `BEFORE-AND-AFTER.md` |
| `tests/browser.py` | The browser test |
| `tests/fixtures/` | The version 1, 2, 3, 3.1, 3.2, 3.2.3 and 3.2.4 models and the version 3.2.1 settings, unchanged |
| `previous-versions/` | The unchanged v3.2.2 and v3.2.4 pages used by the browser tests for saved links and export comparisons |
| `test-results/` | Test logs supplied with v3.2.5 and a SHA-256 manifest for the current package files |
| `MODEL.md` | How the model works and what its results depend on |
| `BEFORE-AND-AFTER-v3.2.5.md` | What version 3.2.5 changed, and what was checked |
| `BEFORE-AND-AFTER.md` | What version 3.2.3 changed: results before and after, old links, and every file it touched |
| `CHANGELOG.md` | What changed and why, with a reply to every audit finding |

## Saved scenarios

A saved link ends in a code such as `s323-T-24-rP-18`. The first part names the rules it was saved under. It lists each setting that differs from the starting point, with every digit kept. `m` stands for a minus sign and `p` for a decimal point. The code covers the fee rate and the view as well as the model settings. It's also in every row of the CSV and in the JSON file.

**Links from versions 3.2.3 and 3.2.4 also start with `s323`.** They open here, with the same settings and the same balances. Where a milestone's target equals the most that can ever qualify, the month reported can differ between these versions.

**Links from versions 3.2 to 3.2.2 start with `s32` and still open**, with every setting kept. Every Waystone and Hashstone number is the same.

**DoubleStone's numbers can differ, even with identical settings.** That happens only if both of these are true:

- The label persuades someone (`vis` is above zero).
- Bare-k1 wallets are ready before stronger-key wallets.

The page, the copied summary and the JSON file all say so for any scenario like that. To compare exported files, check the version in the JSON file, or the start of the `settings_code` in the CSV: `s323` is version 3.2.3, 3.2.4 or 3.2.5, and `s32` is 3.2 to 3.2.2. Version 3.2.2 won't open an `s323` link.

Links from before version 3.2 aren't converted, because more rules have changed. The page says so if you open one.

## Warnings in saved results

The page compares both kinds of Hashstone and both kinds of DoubleStone with Waystone again at 16 steps a month, in each kind of break. If any answer changes, it warns you and names the option. Neither step size is the true answer: a change means the result is sensitive, so treat it as rough.

The copied summary and the JSON file carry the same warning. In the JSON file, look at `warnings`. For Hashstone, `depends_on_time_step` and `estimates_too_fine` also mark each comparison. DoubleStone has no timing section, so only `warnings` covers it. One warning covers both DoubleStone and Hashstone only if they give the same balance and the same answer at both step sizes.

This covers the dates you chose, not every other start date. The CSV has no warnings. Each row has a settings code, which reopens the page with them.

## Backup columns in the CSV

`bare_k1_created_before_backups_btc` is history: coins still on bare k1 that were first created before wallets could add a backup path. Some may have been spent again since, to hide a public key, and could have one now. For bare k1 with no usable backup today, subtract `old_address_btc` from `k1_only_usable_way_btc`.

## What it leaves out

- How likely a break, an activation or any setting is.
- Whether P-521, SHRINCS or new wallet code has flaws of its own.
- Fee markets. The fee rate is constant and doesn't change what anyone does.
- 123.2 million outputs under 0.001 BTC. About 25 million of them hold 10,000 sats or more, so many could afford to move.
- Everyday spending after moving. Costs cover moves and upgrades only.
- Wider effects of a theft on people whose own coins are safe.
- Who owns the coins. An output isn't a person or a wallet.

## Licences and data

- **Code:** MIT, see `LICENSE`. The page includes the full text.
- **Coins by size:** [Bitview](https://bitview.space/) data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), taken from [shrincs-plus-research at af713c3](https://github.com/FF-GardenFn/shrincs-plus-research/blob/af713c381eda214ea861f114a5da7fe3c2096b6e/proposal/background/spend-affordability/data/bands.json) and regrouped.
- **Public keys by coin size:** [Written in Bitcoin](https://writteninbitcoin.com/en/quantum), whose data tables are CC BY 4.0. Its counts of exposed outputs are divided here by Bitview's output counts, and the 0.01 to 0.1 BTC share is copied to the band below it.
- **Other public-key figures and space per move:** individual figures quoted from the pages listed in `data/inputs.json`. Two of those pages state no licence.
- **Fonts:** Inter and Spectral, SIL Open Font License. Full texts are in `fonts/` and in the page.

Nobody named here or on the page has reviewed or endorsed it. Built with Claude, made by Anthropic, and audited with ChatGPT, made by OpenAI.

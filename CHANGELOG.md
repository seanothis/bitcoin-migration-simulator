# Change log

## 5.0.0 · build dated 31 December 2026

Engine v3.2.5 · Settings codes `wallet-v1` (wallet strategies) and `s323` (Original Comparison)

- The new main page compares three wallet strategies under the revised Waystone draft, which permits bare k1. A has no strong defaults. B introduces them at wallet launch. C lets you choose when they begin. Separate controls delay B’s whole release or C’s default.
- Results for k1 alone, slow break and fast break; a chart over 120 months; a slower-migration comparison for B; a migration-target calculator; sharing, CSV and JSON.
- Explanations of the 18.09M BTC modelled pool and the excluded 2.02M BTC. New method document, [WALLET-MODEL.md](WALLET-MODEL.md).
- The five-option comparison moves to `original/`, with a dated notice that it describes the earlier proposals. Old `#s…` links on the root page are forwarded to it.
- `app/index.html` is now identical to `original/index.html`, not to the root page.
- Unreadable or repeated settings in links are refused with a warning.
- The computational engine, `simulator/`, `baseline/`, licences and MODEL.md are unchanged.

## 4.1.0 · 27 December 2026

Engine v3.2.5 · Settings code `s323`

- New main control, “Exposed keys on new bare k1 addresses” (`bareX`, 31 steps). Values from older links are kept exactly.
- Two fixed reference tables under “What would change the result?”: how public-key exposure and one month of wallet delay affect the comparison.
- New collapsed section, “Early migration without a soft fork”, with its own three inputs, and a shortcut to it under More assumptions.
- Clearer wallet timing help, a stated limitation on activation risk, and new evidence notes in MODEL.md and COMPARISONS.md.
- Adds the unchanged research companion in `pqsb/`.
- The computational engine, starting values, ranges, scenarios, presets and settings codes are unchanged.

## 4.0.1 · 26 December 2026

Engine v3.2.5 · Settings code `s323`

- Uses “bare k1” (standalone k1) as the single term, defined in the introduction, its information box and How it works.
- Plainer introduction, control hints and status lines. Information boxes now give fixed definitions; changing figures stay under the controls.
- Longer How it works: bitcoin included, the three timings, where the starting assumptions come from, and a 100 BTC example.
- The two wallet-delay presets are now “Waystone wallets ready 7 months later” and “Hashstone wallets ready 7 months later”.
- How it works now opens a mathematical overview, taken from MODEL.md when the page is built, with links to the source code and to Methodology and sources. Opening them keeps the settings in the address.
- The bar scale is labelled “Both cards use a 0–3M BTC scale” (or the current limit), on phones as well.
- README.md and MODEL.md are reorganised around the overview. `tests/check-overview.cjs` separately calculates the overview scenarios.
- The computational engine, assumptions, starting values, preset configurations, results, controls and settings codes are unchanged.

## 4.0.0 · 25 December 2026

Engine v3.2.5 · Settings code `s323`

- Added an accessible “How it works” dialog, the approved DoubleStone and Stonecover introduction, and the requested source and project credits.
- Public sharing now uses the canonical `https://bitcoinmigration.org/` address. Builds without a configured public address copy only the settings code; Share on X opens a draft only when clicked.
- Updated the public release documentation, interface version, screenshots and verification records. The offline simulator remains available.
- The computational engine, starting assumptions, scenarios, numerical methods, results and settings codes are unchanged.

## 4.0-rc.8 · 25 December 2026

**Private release candidate** · Engine v3.2.5 · Settings code `s323`

- The margin under a leading result names the proposal it is measured against, and never compares two wallet policies of the same proposal.
- When only strict defaults lead, a second line gives the comparison without them, in the cards, phone summaries, announcements and copied summary.
- Revised introduction. The README walks through two presets with different leaders.
- Millions in margins are shown to two decimal places.
- The computational engine, assumptions, lowest-row rules, tie band and settings codes are unchanged.

## 4.0-rc.7 · 25 December 2026

**Private release candidate** · Engine v3.2.5 · Settings code `s323`

- **What would change the result?** now holds interactive reversal examples for seven assumptions, both directions, for both kinds of break. The sensitivity chart and its selectors are gone from the page; the [technical interface](simulator/index.html) keeps that analysis.
- On desktop, the result cards stay in view while **More assumptions** is open, if the window is tall enough.
- Corrected two entries in the changed-settings line: `strictUse` is described as reporting only, and a chosen public-key rate shows its value even at 20%.
- Dropdowns have a consistent chevron with more space around it.
- The computational engine, starting assumptions, tie rules and settings codes are unchanged.

## 4.0-rc.6 · 25 December 2026

**Private release candidate** · Engine v3.2.5 · Settings code `s323`

- One interface. The Simple/Advanced switch and the Advanced view are gone from the page. The archived [technical interface](simulator/index.html) keeps those controls, scenarios and analyses with the same engine.
- **More assumptions** now holds eight controls, adding wallet availability and Waystone migration time.
- Non-default settings without a control are listed above the results.
- Four sections below the results: sensitivity and reversal examples, change over time, methodology and sources, downloads. They compute only while open.
- New charts: difference from Waystone with the tie band, BTC moved, and BTC no longer relying on standalone k1.
- The computational engine, starting assumptions, numerical steps, tie rules and settings codes are unchanged. Links and exports work as before.

## 4.0-rc.5 · 25 December 2026

**Private GitHub candidate** · Engine v3.2.5 · Settings code `s323`

This package contains the local RC5 release build. It incorporates the completed Replit RC5 source and the precision, source-download and documentation corrections below.

### Housekeeping for private external review

- The introduction now states the failure assumption: only k1 fails, and P-521 and SHRINCS remain secure. The strict-default wallet requirement moved into that setting's information. README, model guide and comparison study explain the assumption's limits.
- From a file or an embedded page without a shareable address, Share and Advanced copy only the settings code, never a local file path. Hosted links are unchanged.
- README now maps the repository, links the proposals, explains the quick checks and adds an optional AI review prompt. Added [examples/try-your-own.cjs](examples/try-your-own.cjs).
- The quick browser check now also covers the Reset button, offline sharing and the new wording.
- The computational engine is unchanged: `model.js`, `state.js`, `checks.js` and everything under `simulator/` and `baseline/` are as before. The interface version stays 4.0-rc.5.

### What changes for a reviewer coming from v3.2.5

- Simple shows slow and fast exposure for five policies, seven presets and explanations of the assumptions. Advanced retains the 22 model scenarios, timing, costs and sensitivity analysis. The flag uses DoubleStone as a proxy.
- The two views share settings. A Simple edit defers hidden analysis until it is opened. Links and exports use current settings. The copied summary adds the five-way results. JSON carries the additional interface version and five-option warning when relevant. CSV retains the original schema.
- The interface checks both the five-way result and, when strict defaults alone lead, the comparison without strict defaults. A warning about the latter leaves the overall leaders in place.
- The offline page contains downloadable copies of the model guide, input records and three engine scripts. Public posting is disabled.

### RC5 corrections since RC4

1. Preserve the refusal distinction between 2.8% and 2.802% in Simple and 14% and 14.01% in Advanced. These examples lie on opposite sides of the reporting tolerance.
2. Keep the feasible preference minimum when a fixed refusal constrains it. Genuine infeasibility still raises a warning.
3. Derive migrated, still-exposed BTC from the underlying bare and safe balances. A genuine zero shows as zero. A size cutoff still suppresses the split.
4. Identify which comparison changes with the numerical step size. Only an uncertain overall result is marked as rough in the short share text.
5. Explain the two disjoint components of fast exposure and their equal weights.
6. Show when defaults or backup recovery have yet to become available, alongside the assumed rates.
7. Add **Strict defaults 12 months later**. The existing `defStart` parameter supplies the delay.

### Final package corrections

- Simple, Advanced, assistive text and the copied summary preserve the precise common preference. Individual amounts by output size remain distinct. A 5% fixed refusal with 2% common non-movers requires 5.1020408163265305% preference. An entry of exactly 5% in Advanced is a different scenario.
- The source-download handler strips the single line break inserted by the HTML wrapper before an engine script. All five Method downloads now match their package files byte for byte.
- The build writes identical standalone pages at the root and under `app/`. It embeds the current [model guide](MODEL.md). The root [comparison study](COMPARISONS.md) carries the source notes and reproduction examples. The [quick check](tests/quick-check.cjs) accepts either a built page or a source directory.
- The browser checks cover the precision boundary, downloaded files, warning scope and call count. The reference copy uses the supplied offline archive. Machine-specific development links are absent from this release.

### Unchanged

The embedded `model.js`, `state.js` and `checks.js` are identical to the v3.2.5 originals. There are no changes to the equations, starting assumptions, 22 engine scenarios, input ranges, monthly step, 16-step diagnostic, default tie band or link codec. Links using `s32` still open subject to the [historical DoubleStone caveat](MODEL.md#reproduction).

[Release checks](test-results/REPORT.md) · [Full history through v3.2.5](simulator/CHANGELOG.md) · [Previous reporting fixes](simulator/BEFORE-AND-AFTER-v3.2.5.md)

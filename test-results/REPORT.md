# Release checks · Bitcoin Migration Simulator 4.0-rc.5

**25 December 2026 · Private candidate · Engine v3.2.5**

[Start here](../README.md) · [Changes](../CHANGELOG.md) · [Model](../MODEL.md) · [Comparison study](../COMPARISONS.md)

## Result

The current release passed the focused checks below. These tests establish reproducibility for the cases checked. The estimates of adoption, refusal, wallet implementation and effective backup coverage remain hypothetical.

| Check | Outcome | Evidence |
|---|---|---|
| Original offline v3.2.5 archive | All 49 files in its original checksum list matched. The reference HTML and three engine files also matched the separate baseline. | [Original manifest](../baseline/v3.2.5/test-results/SHA256.txt) |
| Built page and engine | 33/33 checks passed. The same check passed on the source directory. The numbers are repeated checks of the same model. | [Numerical log](numerical.txt) |
| Browser regression | 57/57 passed in a single 84-second run from a clean extraction. Includes links, CSV, JSON, copied text, rapid edits, warning scope and both viewports. | [Browser log](browser.txt) |
| Simple performance | One settled 90% to 89% acceptance edit made 20 simulation calls and no hidden redraws. | [Browser log](browser.txt) |
| Preference precision | The exact minimum survives blur, mode changes, re-entry and reload. All three size groups, the copied summary, JSON and the saved code agree. A genuinely infeasible 5% remains flagged. | [Phone example](screenshots/quick-390-preference.png) |
| Method downloads | The three scripts, current model guide and input file saved from the page match their corresponding files byte for byte. | [Browser log](browser.txt) |
| Documentation | All five starting rows and seven Simple preset outcomes checked against the root page. Advanced exposes 22 scenarios. Both worked examples and the refusal tables ran. | [Presets](presets.txt) · [Worked examples](model-examples.txt) |
| Comparison appendix | Three analyses reran using four saved inputs with matching digests. The replay matched 3,393 published daily fixed-reference observations to six decimal places. | [Output](comparisons.txt) · [Data and instructions](../COMPARISONS.md#reproduction-appendix) |

**Diagnostic example.** The monthly Simple backup tie interval is approximately 73.35%–81.28%. At exactly 73%, Waystone has 54,462 BTC less exposure than strict Hashstone. The first whole percentage inside the band is 74%. Equality is near 77.32%. The separate 40.99% threshold varies permanent holdouts alone.

**Screenshots** · [Desktop](screenshots/quick-1366x768.png) · [Phone](screenshots/quick-390x660.png) · [Warning for the non-strict comparison](screenshots/quick-1366-hold-31.png)

## Reproduction and integrity

The final page was built from source in a clean extraction. Rebuilding produced identical bytes. The two RC5 pages have SHA-256 `cea0cf2973c2a24df516b27675f971f00f9ba06a47edab964a95266bebbf047e`. A separate test with an extra newline in a disposable copy of a script wrapper was rejected before execution. [Consistency checks](consistency.txt) include the script and documentation checks.

From the extracted repository root, using a POSIX shell and GNU SHA utilities

```sh
sha256sum -c SHA256SUMS
python3 app/build.py
cmp index.html app/index.html
sha256sum -c SHA256SUMS
node tests/quick-check.cjs index.html
python3 app/tests/quick.py
```

The [root manifest](../SHA256SUMS) covers all included files except itself. For the last command, install Playwright and its Chromium build or supply a compatible Chromium executable as described in the [README](../README.md#build-and-check). The run here used Python 3.12.16, Node 24.24.0, Playwright 1.62.0 and Chromium 141.0.7390.0 on Linux. The viewports were 1366 × 768 and 390 × 660 with touch emulation for the latter. The log omits the temporary screenshot directory.

## Scope

- Chromium was the only browser tested. Phone emulation does not cover Safari or physical iOS devices. No HTTP requests or script errors were observed in the focused browser run. The share-text checks made no post.
- The full historical regression, exhaustive numerical audit and legacy browser suites were not rerun. Files in [simulator/test-results](../simulator/test-results/) belong to the archived v3.2.5 release. Current results are in this directory.
- The study reproduces calculations with saved data. Some original links were unavailable during the final spot check. The appendix identifies the files by digest and notes use of secondary transcriptions. It does not reproduce every third-party optimisation or historical fee path.
- The [simulator](../simulator/) directory preserves the offline v3.2.5 archive, including its historical pages. The earliest reference pages can load external fonts. The current top-level RC5 page contains its own fonts and scripts.
- The [baseline](../baseline/v3.2.5/) holds the reference HTML, three scripts and original manifest. The archived full tree lives in `simulator/`. The comparison suite verifies that tree against the pinned manifest and cross-checks the baseline subset.
- The ZIP is a complete proposed repository tree. Compare it with the existing GitHub tree before replacing tracked files. Overlaying folders alone would leave obsolete v3.2.5 files at the root. The private development configuration is intentionally excluded.

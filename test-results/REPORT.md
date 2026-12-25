# Release checks · Bitcoin Migration Simulator 4.0-rc.7

**25 December 2026 · Private candidate · Engine v3.2.5**

[Start here](../README.md) · [Changes](../CHANGELOG.md) · [Model](../MODEL.md) · [Comparison study](../COMPARISONS.md)

## Result

These checks establish reproducibility for the cases checked. The estimates of adoption, refusal, wallet implementation and effective backup coverage remain hypothetical.

| Check | Outcome | Evidence |
|---|---|---|
| Frozen engine and archive | The three scripts match their reviewed hashes. All 49 files listed for `simulator/` match the [original manifest](../baseline/v3.2.5/test-results/SHA256.txt). `simulator/`, `baseline/` and `tests/` are unchanged. | [Consistency checks](consistency.txt) |
| Built page and engine | 33/33 quick checks passed. | [Numerical log](numerical.txt) |
| Example script | Month-48 starting and example results unchanged. | [Consistency checks](consistency.txt) |
| Browser checks | 141/141 passed in a 109-second run: the ten starting reversal examples with Apply and Undo, other scenarios, a practical tie and an unsettled result, linked and fixed refusal, imported wallet and backup settings, both changed-setting corrections, layout, and the retained checks. | [Browser log](browser.txt) |
| Reversal search | Starts only with the section open. About one second from Reset in this environment, run in short slices. Cancelled when settings change or the section closes. | [Browser log](browser.txt) |
| Performance | One settled 90% to 89% acceptance edit with sections closed made 20 simulation calls and no section work. | [Browser log](browser.txt) |
| Desktop visibility | With More assumptions open, both cards stay in view down the panel at 1366 × 768 and 900 × 700. At 1366 × 480 the page scrolls normally. | [Browser log](browser.txt) |

**Screenshots** · [Examples, desktop](screenshots/rc7-1366-examples.png) · [Examples, phone](screenshots/rc7-390-examples.png) · [Results in view, desktop](screenshots/rc7-1366-visibility.png)

The `rc6-*` and `quick-*` images in the same folder are retained from earlier candidates.

### Earlier RC5 evidence, not rerun

The engine, scenarios and presets have not changed since these were recorded.

| Check | Outcome | Evidence |
|---|---|---|
| Documentation | All five starting rows, seven preset outcomes, both worked examples and the refusal tables. | [Presets](presets.txt) · [Worked examples](model-examples.txt) |
| Comparison appendix | Three analyses reran using four saved inputs with matching digests. | [Output](comparisons.txt) · [Data and instructions](../COMPARISONS.md#reproduction-appendix) |

## Reproduction and integrity

The two RC7 pages have SHA-256 `9cd7de1669e82b2ab5188d10b098ca5d07da2829231f7ff9739125e1225d1ea4`.

From the repository root, using a POSIX shell and GNU SHA utilities

```sh
sha256sum -c SHA256SUMS
(cd simulator && sha256sum -c test-results/SHA256.txt)
python3 app/build.py
cmp index.html app/index.html
sha256sum -c SHA256SUMS
node tests/quick-check.cjs index.html
node examples/try-your-own.cjs
python3 app/tests/quick.py
```

The [root manifest](../SHA256SUMS) covers every release file except two: itself, and `.devcontainer.json`, which is repository configuration for GitHub Codespaces and not part of the simulator. For the last command, install Playwright and its Chromium build or supply a compatible Chromium executable as described in the [README](../README.md#build-and-check). This run used Python 3.12.16, Node 22.24.0, Playwright 1.66.1 and Chromium 159.0.8154.58 on Linux. Phone runs used touch emulation. The log omits the temporary screenshot directory.

## Scope

- Chromium was the only browser tested. Phone emulation does not cover Safari or physical iOS devices.
- Hosted sharing was checked with pages served from memory. Nothing was published or posted.
- The full historical regression, exhaustive numerical audit and legacy browser suites were not rerun. The older interface scripts in `app/tests` expect the removed Advanced view. Files in [simulator/test-results](../simulator/test-results/) belong to the archived v3.2.5 release.
- The [simulator](../simulator/) directory preserves the offline v3.2.5 archive, including its technical interface. The [baseline](../baseline/v3.2.5/) holds the reference HTML, three scripts and original manifest.

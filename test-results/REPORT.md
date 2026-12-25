# Release checks · Bitcoin Migration Simulator 4.0-rc.8

**25 December 2026 · Private candidate · Engine v3.2.5**

[Start here](../README.md) · [Changes](../CHANGELOG.md) · [Model](../MODEL.md) · [Comparison study](../COMPARISONS.md)

## Result

These checks establish reproducibility for the cases checked. The estimates of adoption, refusal, wallet implementation and effective backup coverage remain hypothetical.

| Check | Outcome | Evidence |
|---|---|---|
| Frozen engine and archive | The three scripts match their reviewed hashes. All 49 files listed for `simulator/` match the [original manifest](../baseline/v3.2.5/test-results/SHA256.txt). `simulator/`, `baseline/` and `tests/` are unchanged. | [Consistency checks](consistency.txt) |
| Built page and engine | 33/33 quick checks passed. | [Numerical log](numerical.txt) |
| Example script | Month-48 starting and example results unchanged. | [Consistency checks](consistency.txt) |
| Browser checks | 162/162 passed in a 91-second run: headline margins and the comparison without strict defaults against exact engine figures (start, delayed Waystone wallets, 30% visibility), unsettled, tied and all-equal cases, on desktop, phone, announcements and copied text, plus the retained checks. | [Browser log](browser.txt) |
| Performance | One settled 90% to 89% acceptance edit with sections closed made no more than 20 simulation calls. | [Browser log](browser.txt) |
| Layout | No sideways scroll at 1366 × 768 or 390 × 660. The retained checks for introduction height and results staying in view pass. | [Browser log](browser.txt) |

**Screenshots** · Desktop: [start](screenshots/rc8-1366-start.png), [delayed Waystone wallets](screenshots/rc8-1366-waylate.png), [unsettled comparison](screenshots/rc8-1366-hold31.png) · Phone: [start](screenshots/rc8-390-start.png), [delayed Waystone wallets](screenshots/rc8-390-waylate.png), [unsettled comparison](screenshots/rc8-390-hold31.png)

The `rc6-*`, `rc7-*` and `quick-*` images in the same folder are retained from earlier candidates.

### Earlier RC5 evidence, not rerun

The engine, scenarios and presets have not changed since these were recorded.

| Check | Outcome | Evidence |
|---|---|---|
| Documentation | All five starting rows, seven preset outcomes, both worked examples and the refusal tables. | [Presets](presets.txt) · [Worked examples](model-examples.txt) |
| Comparison appendix | Three analyses reran using four saved inputs with matching digests. | [Output](comparisons.txt) · [Data and instructions](../COMPARISONS.md#reproduction-appendix) |

## Reproduction and integrity

The two RC8 pages have SHA-256 `826006458cb3fd476ddf623666d5930280330ea84c92fdcd730baed854097751`.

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

# Release checks · Bitcoin Migration Simulator 5.0.0

**Build tested 31 December 2026 · Engine v3.2.5**

[Start here](../README.md) · [Changes](../CHANGELOG.md) · [Wallet-strategy model](../WALLET-MODEL.md) · [Engine model](../MODEL.md)

## Result

These checks establish reproducibility for the cases checked. Adoption, wallet behaviour and fallback coverage remain hypothetical.

| Check | Outcome |
|---|---|
| Clean build (`python3 app/build.py`) | `index.html`, `original/index.html` and `app/index.html` match the hashes below |
| Engine identity | The three frozen scripts match their reviewed hashes; `simulator/` matches its manifest. `simulator/`, `baseline/`, licences and MODEL.md are unchanged. |
| Quick integrity check | 33/33 on `index.html`, `original/index.html` and `simulator/` |
| Wallet figures (`app/tests/wallet-figures.cjs`) | 109/109 |
| Wallet browser suite (`app/tests/wallet.py`) | 486/486: both pages, shared links, legacy `#s…` links, offline navigation with no network request, CSV and JSON, sharing, desktop and narrow layouts |
| Original Comparison browser suite (`app/tests/quick.py`) | 308/308 |
| Mathematical overview (`tests/check-overview.cjs`) | Passed |

December 2030 fast-break totals at the starting settings: A 2,586,838, B 2,233,754, C 2,456,125 BTC.

Environment: Python 3.12.16, Node 22.24.0, Playwright 1.66.1, Chromium 159.0.8154.58 on Linux.

## Hashes

| Page | SHA-256 |
|---|---|
| `index.html` | `38b1f83911499b722854290ae9d51728f901bd6fd0347be14e2d17c724e29928` |
| `original/index.html` and `app/index.html` | `83c41ce631f9bfbb9712cce1563a07c2ba1fe82903717f5fdd0e52c81bccbd36` |

[SHA256SUMS](../SHA256SUMS) covers every file in the repository except itself.

```sh
python3 app/build.py
cmp original/index.html app/index.html
sha256sum -c SHA256SUMS
```

## Hosted-only checks

The website serves copies of these two pages with a visit-counting script and a privacy note added. That hosting step is not part of this repository, so these checks cannot be run from it. They were run separately against hosted copies built from the pages above:

- 14 browser checks: the script is added once with its privacy note; loading links, legacy redirects, reset, undo and refused entries record nothing; six named actions are recorded with no attached values; a preview address records nothing; settings are stripped from the address and referrer sent.
- A further mocked analytics check: 29/29.

These checks used local copies and sent no events to a live service. They do not verify production deployment or delivery of live analytics.

## Scope

- Chromium only. Phone layouts use emulation, not Safari or physical devices.
- The X composer was intercepted; nothing was posted.
- The older scripts `legacy_browser.py`, `equivalence.py`, `ui.py`, `stability.py` and `rc4.py` in `app/tests` were written for earlier layouts. They fail on the current comparison page and were not rerun on this tree.
- The exhaustive engine audit was not rerun; the engine is byte-identical.

---

# Earlier record: version 4.1.0

Kept as published. Its commands and page hash describe the 4.1.0 layout, in which `app/index.html` matched the root page.

## Release checks · Bitcoin Migration Simulator 4.1.0

**27 December 2026 · Engine v3.2.5**

[Start here](../README.md) · [Changes](../CHANGELOG.md) · [Model](../MODEL.md) · [Comparison study](../COMPARISONS.md)

### Result

These checks establish reproducibility for the cases checked. Estimates of adoption, refusal, wallet implementation and effective backup coverage remain hypothetical.

| Check | Outcome | Evidence |
|---|---|---|
| Frozen engine and archive | The three scripts match their reviewed hashes in both source copies and the built page. All 49 files listed for `simulator/` match the original manifest. `simulator/`, `baseline/`, `tests/quick-check.cjs` and `tests/check-overview.cjs` are unchanged. | [Consistency checks](consistency.txt) |
| Built page and engine | 33/33 quick checks passed. | [Numerical log](numerical.txt) |
| Mathematical overview | A separate calculation matches the engine across 539 headline monthly snapshots (largest difference 9.3e-09 BTC) and, separately, 245 uneven-input snapshots (largest 7.5e-09 BTC). The two sets are overlapping monthly observations. | [Overview log](overview.txt) |
| Example script | Month-48 starting and example results are unchanged. | [Consistency checks](consistency.txt) |
| Browser checks | 308/308 passed in a 204-second Chromium run: the earlier checks, plus the exposure control, both reference tables and their links, old links, Reset, Undo, Restore, sharing and exports, and the early migration section. | [Browser log](browser.txt) |
| Layout | No sideways scroll at 1366 × 768, 390 × 660 or 320 × 640, including with every section open. | [Browser log](browser.txt) |
| Performance | A settled acceptance edit with sections closed makes no more than 20 simulation calls. The fixed tables need none. The early migration section runs four on first opening and none on coverage edits. | [Browser log](browser.txt) |
| Research companion | The 14 supplied files are unchanged and match their manifest. Its short timing check covers 360 comparisons. It refers to v4.0.1 and engine v3.2.5. | [Companion check](companion.txt) |
| Reproducible build | `index.html` and `app/index.html` reproduce byte-for-byte. These are the two standalone pages. The hosted copy adds the analytics helper and a footer note. | [Build instructions](#reproduction-and-integrity) |

**4.1.0 screenshots** · Desktop: [control](screenshots/v4.1.0-1366-control.png), [exposure table](screenshots/v4.1.0-1366-ref-exposure.png), [wallet tables](screenshots/v4.1.0-1366-ref-wallet.png), [early migration](screenshots/v4.1.0-1366-early.png) · Phone: [control](screenshots/v4.1.0-390-control.png), [exposure table](screenshots/v4.1.0-390-ref-exposure.png), [wallet tables](screenshots/v4.1.0-390-ref-wallet.png), [early migration](screenshots/v4.1.0-390-early.png)

The `v4.0.*`, `rc*` and `quick-*` images are retained from earlier versions.

#### Earlier RC5 evidence, not rerun

The engine, scenarios and presets have not changed since these were recorded.

| Check | Outcome | Evidence |
|---|---|---|
| Documentation | All five starting rows, seven preset outcomes, both worked examples and the refusal tables. | [Presets](presets.txt) · [Worked examples](model-examples.txt) |
| Comparison appendix | Three analyses reran using four saved inputs with matching digests. | [Output](comparisons.txt) · [Data and instructions](../COMPARISONS.md#reproduction-appendix) |

### Reproduction and integrity

From the repository root, using a POSIX shell and GNU SHA utilities:

```sh
python3 app/build.py
cmp index.html app/index.html
sha256sum -c SHA256SUMS
(cd simulator && sha256sum -c test-results/SHA256.txt)
node tests/quick-check.cjs index.html
node tests/check-overview.cjs simulator/model.js
python3 pqsb/check-pace.py
(cd pqsb && sha256sum -c SHA256SUMS)
node examples/try-your-own.cjs
python3 app/tests/quick.py
```

The generated `index.html` and `app/index.html` pages have SHA-256 `a46986a7b721ca5bf3b4107d0bb50bd46eef017032de76e7c81b03a3cfcebb7a`. The hosted copy at bitcoinmigration.org adds the analytics helper and a footer note, so its bytes differ from these. The [root manifest](../SHA256SUMS) covers every release file except itself and `.devcontainer.json`, which is Codespaces configuration rather than simulator content. Install Playwright and its Chromium build, or supply a compatible Chromium executable as described in the [README](../README.md#build-and-check). This run used Python 3.12.16, Node 22.24.0, Playwright 1.66.1 and Chromium 159.0.8154.58 on Linux. Phone runs used touch emulation. The browser log records screenshots by repository-relative folder.

### Scope

- Chromium was the only browser tested. Phone emulation does not cover Safari or physical iOS devices.
- Configured sharing was checked with pages served from memory. The X composer was intercepted; nothing was posted. Custom analytics events on the hosted copy were not verified.
- The full historical regression, exhaustive numerical audit and legacy browser suites were not rerun. Older interface scripts in `app/tests` expect the removed Advanced view. Files in [simulator/test-results](../simulator/test-results/) belong to the archived v3.2.5 release.
- The [simulator](../simulator/) directory preserves the offline v3.2.5 archive, including its technical interface. The [baseline](../baseline/v3.2.5/) holds the reference HTML, three scripts and original manifest.

# Release checks · Bitcoin Migration Simulator 4.0.0

**25 December 2026 · Built for private release preparation; not deployed · Engine v3.2.5**

[Start here](../README.md) · [Changes](../CHANGELOG.md) · [Model](../MODEL.md) · [Comparison study](../COMPARISONS.md)

## Result

These checks establish reproducibility for the cases checked. Estimates of adoption, refusal, wallet implementation and effective backup coverage remain hypothetical.

| Check | Outcome | Evidence |
|---|---|---|
| Frozen engine and archive | The three scripts match their reviewed hashes. All 49 files listed for `simulator/` match the original manifest. `simulator/`, `baseline/` and `tests/quick-check.cjs` are unchanged. | [Consistency checks](consistency.txt) |
| Built page and engine | 33/33 quick checks passed. | [Numerical log](numerical.txt) |
| Example script | Month-48 starting and example results are unchanged. | [Consistency checks](consistency.txt) |
| Browser checks | 176/176 passed in a 94-second run. This includes the existing behavior, exact engine comparisons, configured and unconfigured sharing, the accessible explainer, and the released intro and credits. | [Browser log](browser.txt) |
| Layout | No sideways scroll at 1366 × 768, 390 × 660 or 320 × 640. The header stays on one row; the explainer scrolls inside its dialog; the credits wrap on narrow screens. | [Browser log](browser.txt) |
| Performance | One settled 90% to 89% acceptance edit with sections closed made no more than 20 simulation calls. | [Browser log](browser.txt) |
| Reproducible build | `index.html` and `app/index.html` reproduce byte-for-byte. The Replit preview copy also matched, but is not part of the GitHub release files. | [Build instructions](#reproduction-and-integrity) |

**4.0.0 screenshots** · Desktop: [start](screenshots/v4.0.0-1366x768.png), [explainer](screenshots/v4.0.0-1366-how.png), [share panel](screenshots/v4.0.0-1366-share.png), [footer](screenshots/v4.0.0-1366-footer.png) · Phone: [start](screenshots/v4.0.0-390x660.png), [explainer](screenshots/v4.0.0-390-how.png), [footer](screenshots/v4.0.0-390-footer.png), [narrow explainer](screenshots/v4.0.0-320-how.png)

The `rc6-*`, `rc7-*`, `rc8-*` and earlier `quick-*` images remain as historical candidate evidence.

### Earlier RC5 evidence, not rerun

The engine, scenarios and presets have not changed since these were recorded.

| Check | Outcome | Evidence |
|---|---|---|
| Documentation | All five starting rows, seven preset outcomes, both worked examples and the refusal tables. | [Presets](presets.txt) · [Worked examples](model-examples.txt) |
| Comparison appendix | Three analyses reran using four saved inputs with matching digests. | [Output](comparisons.txt) · [Data and instructions](../COMPARISONS.md#reproduction-appendix) |

## Reproduction and integrity

From the repository root, using a POSIX shell and GNU SHA utilities:

```sh
python3 app/build.py
cmp index.html app/index.html
sha256sum -c SHA256SUMS
(cd simulator && sha256sum -c test-results/SHA256.txt)
node tests/quick-check.cjs index.html
node examples/try-your-own.cjs
python3 app/tests/quick.py
```

The generated `index.html` and `app/index.html` pages have SHA-256 `d692eba66f574c2367687c9c8423f1b9c07ad3f4c49efd3472c9bb3a350b1347`. In the Replit workspace, the local preview copy matched these bytes too. The [root manifest](../SHA256SUMS) covers every release file except itself and `.devcontainer.json`, which is Codespaces configuration rather than simulator content. Install Playwright and its Chromium build, or supply a compatible Chromium executable as described in the [README](../README.md#build-and-check). This run used Python 3.12.16, Node 22.24.0, Playwright 1.66.1 and Chromium 159.0.8154.58 on Linux. Phone runs used touch emulation. The browser log records screenshots by repository-relative folder.

## Scope

- Chromium was the only browser tested. Phone emulation does not cover Safari or physical iOS devices.
- Configured sharing was checked with pages served from memory. The X composer was intercepted; nothing was posted. The public website was not republished.
- The full historical regression, exhaustive numerical audit and legacy browser suites were not rerun. Older interface scripts in `app/tests` expect the removed Advanced view. Files in [simulator/test-results](../simulator/test-results/) belong to the archived v3.2.5 release.
- The [simulator](../simulator/) directory preserves the offline v3.2.5 archive, including its technical interface. The [baseline](../baseline/v3.2.5/) holds the reference HTML, three scripts and original manifest.

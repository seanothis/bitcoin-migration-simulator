# Bitcoin Migration Simulator

**Version 3.2.1 · Private review**

[Open the simulator](https://congenial-halibut-wr465gwv5gq2v64q-8000.app.github.dev/) · [Start or resume the Codespace](https://congenial-halibut-wr465gwv5gq2v64q.github.dev/)

Sign in as the GitHub account that owns this Codespace. If the preview is asleep, open the workspace link, wait for the connection to finish and reload the simulator. The preview uses private port 8000. GitHub Pages is disabled.

For offline use, open [index.html](./index.html), select **Download raw file** and open the downloaded file in your browser. The simulator runs locally. No installation is required.

[MODEL.md](MODEL.md) explains the evidence, assumptions and calculations behind the simulator. It includes a worked example through month 48 and a standalone calculation you can run without the simulator. The regression tests and source files it references are in the full v3.2.1 package.

## Review status

This private preview contains the self-contained v3.2.1 page with the original code and font notices. The results depend on the migration and wallet assumptions you choose. Use whole months for timing comparisons. Fractional dates are estimates.

The page, copied summaries and JSON exports warn when using smaller time steps changes the outcome at the selected dates. CSV exports contain the numbers only. Saved v3.2 links remain compatible.

## Hosting

The startup configuration copies only index.html to a temporary directory, listens on localhost and forwards the preview through GitHub Codespaces. Keep port 8000 private. To stop the workspace, use [Your codespaces](https://github.com/codespaces). A new workspace gets a different preview address. Remove these personal workspace links before a public release.

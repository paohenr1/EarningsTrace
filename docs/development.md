# Development

Start with [the quick start](../README.md#quick-start). The browser opens `web/index.html` and loads `web/import.html`. The optional loopback server in `core/analysis.py` uses `core/providers.py` for AI connections and `core/workspaces.py` for local saves.

## Run the checks

Use Python 3.10 or newer and Chrome or Chromium. If detection fails, set `CHROME` to your browser executable. Run these commands from the repository root in a clean checkout.

```sh
python -B tests/providers.py
python -B tests/browser.py
python -B tests/analysis.py
python -B tests/workspaces.py
```

The suites use simulated provider responses and temporary browser profiles. They require no API key or paid requests.

- **Providers** checks model selection, stale sessions, source validation, usage and request caps.
- **Browser** covers the offline reader, keyboard navigation, layouts and exports.
- **Analysis** exercises the Python reader in Chrome against a local server.
- **Workspaces** tests saves, concurrent writes, deletion retries and [backup and restore](reader.md#back-up-computer-saves) using a temporary library.

## Before sharing changes

Enable the repository guard with `git config --local core.hooksPath .githooks`. Run `sh .githooks/pre-commit` to check the staged snapshot manually. The same guard runs in the Reader checks workflow. Private repositories require a manual workflow run.

- Review every new file before extending the public file list.
- Supply transcripts through the importer. The guard rejects literal private workspace paths and common personal directories in `core/` and `web/`.
- Keep demo source recognition in `web/demo.js`. The Python demo fetcher is `microsoft_call` in `core/analysis.py`. General citation and export code uses metadata from the imported report.
- The guard flags direct string comparisons on issuer fields and literal filename prefix checks outside `web/demo.js`. For example, `company === 'Example'` fails. Comparing two inputs such as `company === selectedCompany` is allowed. Review aliases, computed paths and indirect lookups manually.
- Run `python -B tests/browser.py` to verify source links, missing metadata, varying fiscal periods and unfamiliar issuers. Local hooks can be bypassed, so inspect the staged diff before sharing.

Keep synthetic transcripts inside tests only. Ship the reader without bundled calls. Keep original customer files and environment settings outside the tracked tree. Run the browser checks from a clean checkout to confirm all required assets are included.

## Research reliability checks

Run both browser suites when changing speaker detection, citations, search or financial comparisons. Keep a valid pair next to each rejection case. Include a mixed-basis percentage, a trailing total beside a quarterly figure, a forecast, a movement and a range. Keep the source line and exact amount available for inspection. Never infer a missing figure from other statements.

The local reader does not extract financial results automatically. The optional server checks proposed comparisons in core/analysis.py. Keep section transitions consistent with core/metrics.js for workspace restore. When old rows cannot be trusted under a changed rule, restore the user's selected lines without the numeric comparison. Test both legacy and current saves.

Line numbers start at one and character offsets start at zero. Match quotes against the original text and preserve signs, units and source positions when a sentence spans lines. A call date alone cannot establish the period of a figure.

Workspace saves share immutable transcript files. Commit the removal of a reference before deleting text, then check for remaining references under the database lock. Opening the library retries unfinished deletions. Backups must include committed changes and exclude deleted rows.

## Deferred work

Use a `shortcut:` comment for a deliberate limitation with a concrete trigger for revisiting it. Run `git grep -n 'shortcut:' -- core web tests` to list the current items.

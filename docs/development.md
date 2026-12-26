# Development

Start with [the quick start](../README.md#quick-start). The browser opens `web/index.html` and loads `web/import.html`. The optional loopback server in `core/analysis.py` uses `core/providers.py` for AI connections and `core/workspaces.py` for local saves. Run the following checks from the repository root.

Run `python -B tests/providers.py` to check the four provider routes against simulated responses, including model selection, stale sessions, source validation, usage and request caps. The tests use loopback HTTP and a simulated keyring. No paid requests are required.

Run `python -B tests/workspaces.py` for computer and browser saves, reuse, concurrent writes, deletion retries, backup restore and integrity checks. It uses temporary Chrome profiles and a temporary library. Keep the database and transcript files together on local disk. Use the [backup command](reader.md#back-up-computer-saves) to capture a consistent snapshot while the reader is running.

Run `python -B tests/analysis.py` to exercise the full-call reader in Chrome against a temporary loopback server with a simulated model. No API key or paid calls are needed.

Run `python -B tests/browser.py` from the root with Python 3.10+ and Chrome or Chromium installed. Set the CHROME environment variable to point at your browser executable if detection fails.

Enable the repository guard with `git config --local core.hooksPath .githooks`. It checks the complete staged file list against an explicit list of public files. Review additions before extending the list. The hook runs locally and can be bypassed. Always review the staged diff before sharing changes.

Keep synthetic transcripts inside tests only. Ship the reader without bundled calls. Keep original customer files and environment settings outside the tracked tree. Run the browser checks from a clean checkout to confirm all required assets are included.

## Research reliability checks

Run both browser suites when changing speaker detection, citations, search or financial comparisons. Keep a valid pair next to each rejection case. Include a mixed-basis percentage, a trailing total beside a quarterly figure, a forecast, a movement and a range. Keep the source line and exact amount available for inspection. Never infer a missing figure from other statements.

The local reader does not extract financial results automatically. The optional server checks proposed comparisons in core/analysis.py. Keep section transitions consistent with core/metrics.js for workspace restore. When old rows cannot be trusted under a changed rule, restore the user's selected lines without the numeric comparison. Test both legacy and current saves.

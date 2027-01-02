# Development

Follow the [quick start](../README.md#quick-start) from a fresh clone. No package installation or build step is required.

- **Browser** — Open `web/index.html` with your own transcripts. It loads the reader in `web/import.html`.
- **Local server** — Run `python core/analysis.py --max-requests 0` to try the Microsoft demo with provider calls disabled. The server uses `core/providers.py` for AI connections and `core/workspaces.py` for local saves.
- **Terminal review** — `core/review.py` runs separately. The server's request limit does not apply to [terminal reviews](api.md#review-only-the-selected-excerpts).

## Check a change locally

Run `git config --local core.hooksPath .githooks` once per clone to enable the commit checks. Every commit checks the staged file list, private paths and issuer-specific rules. When you stage `core/analysis.py` or `tests/analysis.py`, the hook also runs the Python checks on a temporary copy of the staged files. Unstaged edits stay out of the check.

To test financial comparisons, timing and citations in your working copy without Chrome, run `python -B tests/analysis.py --quick`. To check the staged snapshot manually, run `sh .githooks/pre-commit` in a POSIX shell or Git Bash on Windows.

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

The [Reader checks workflow](../.github/workflows/checks.yml) runs the repository guard and all four suites on pull requests, using two workers. The local commands above remain serial for troubleshooting. A new run cancels an older run on the same pull request. Public repositories also run the checks on pushes to `main`. To test a branch manually, choose **Actions → Reader checks → Run workflow**.

- For a new file, run `git check-ignore -v -- path/to/file` to see whether an ignore rule applies. Review the file before adding its exact path to `.githooks/pre-commit`. New top-level files also need an exception in `.gitignore`.
- Supply transcripts through the importer. The guard rejects literal private workspace paths and common personal directories in `core/` and `web/`.
- Keep demo source recognition in `web/demo.js`. The Python demo fetcher is `microsoft_call` in `core/analysis.py`. General citation and export code uses metadata from the imported report.
- The guard flags direct string comparisons on issuer fields and literal filename prefix checks outside `web/demo.js`. For example, `company === 'Example'` fails. Comparing two inputs such as `company === selectedCompany` is allowed. Review aliases, computed paths and indirect lookups manually.
- Run `python -B tests/browser.py` to verify source links, missing metadata, varying fiscal periods and unfamiliar issuers. Local hooks can be bypassed, so inspect the staged diff before sharing.

Use small test fixtures in `tests/` to reproduce a bug. Keep transcripts, exports and environment settings out of commits. Run the browser checks from a clean checkout to confirm all required assets are included.

## Research reliability checks

Run both browser suites when changing speaker detection, citations, search or financial comparisons. Keep a valid pair next to each rejection case. Include a mixed-basis percentage, a trailing total beside a quarterly figure, a forecast, a movement and a range. Keep the source line and exact amount available for inspection. Never infer a missing figure from other statements.

The local reader does not extract financial results automatically. The optional server checks proposed comparisons in `core/analysis.py`. The browser checks company scope again in `core/metrics.js` when reopening a workspace. Add shared examples to `revenue_cases` or `timing_cases` in [the analysis suite](../tests/analysis.py). The quick check covers Python. The full suite also runs those examples in Chrome.

Keep the distinction between a briefing and a line in the transcript. A briefing can say **Management commentary** where the reader shows no timing badge. When old comparison rows fail a new check, restore the selected lines without the numeric comparison. Test both legacy and current saves.

Line numbers start at one and character offsets start at zero. Match quotes against the original text and preserve signs, units and source positions when a sentence spans lines. A call date alone cannot establish the period of a figure.

Workspace saves share immutable transcript files. Commit the removal of a reference before deleting text, then check for remaining references under the database lock. Opening the library retries unfinished deletions. Backups must include committed changes and exclude deleted rows.

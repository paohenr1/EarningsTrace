# EarningsTrace

Compare two earnings calls and take a pair of sourced quotes into your research notes. Search both transcripts, check the surrounding exchange and export the passages with line numbers.

![EarningsTrace in Local mode with separate drop zones for the earlier and later calls](docs/reader.png)

## Quick start

**Have two transcripts?** Download and extract the repository, then open `web/index.html` in your browser. Local comparison works offline without an account, Python or an API key.

**Starting without files?** Install Python 3.10 or newer and run the local reader from the extracted folder. The demo uses the Python standard library.

```sh
python core/analysis.py
```

Open [EarningsTrace](http://127.0.0.1:8766/web/import.html). Expand **Try four real Microsoft calls** and pick any two FY2025 quarters. The reader downloads the two transcripts directly from Microsoft Investor Relations and searches for “cash flow”. Internet access is required for this demo. No OpenAI key is needed. The source pages are [Q1](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q1), [Q2](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q2), [Q3](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q3) and [Q4](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q4).

**Your own files** — Drop two real earnings transcripts into the earlier and later slots. Use UTF-8 text or Markdown files up to 2 MB each. Search for a phrase such as “cash flow”, select one excerpt from each call and choose **Copy both quotes**. Choose **New comparison** to clear both files. Unsaved work clears on reload.

## Save and reopen research

**Save workspace** creates a named copy of both transcripts, selected evidence, comparisons and research answers. Choose **New comparison** to open or delete saved copies. Reopening costs nothing. Workspaces never include credentials or payment permissions.

- **This computer** is the default when you run `python core/analysis.py`. Open the reader in another browser on the same computer to continue. You can also choose either saved transcript for a new comparison.
- **This browser** keeps the copy in the current browser profile and site address, including the port. Clearing site data removes it. This is the only option when you open the HTML file directly. To move a browser copy, open it in the local reader at the original address and save it to **This computer**.

Check the **Company and period labels** before saving. EarningsTrace suggests labels from filenames such as `MSFT Q1 2025.txt` and `MSFT_Q2_FY2025.md`. Enter a company or ticker and period for each call, or leave fields blank. Search saved workspaces by name or labels, for example `MSFT Q2`.

Within each destination, new saves share identical transcript text across comparisons. Deleting the last reference removes the shared text from active storage. Existing backups retain their copies. Earlier saves with embedded transcripts still open.

Use a trusted computer. Anyone with access to the running local reader can open or delete computer saves. Anyone using your browser profile can read its saves. EarningsTrace adds no encryption and saves no API keys or payment approvals.

**Back up computer saves** with `python core/workspaces.py --backup`. The reader keeps a SQLite database and transcript text files in `.earningstrace` under your home folder. The command keeps the two latest manual backups in its `backups` folder as `current.zip` and `previous.zip`. Copy a ZIP to another drive for protection against disk failure. Browser saves are separate.

**Upgrading from Callnote** — Existing libraries and backups with `callnote.db` still open. The reader uses `~/.callnote` if it contains your database and no new library exists. `EARNINGSTRACE_HOME` takes precedence over `CALLNOTE_HOME`. Browser saves and preferences stay available at the same browser address and profile. Existing device keys still work for the same destination.

To restore, stop the reader and extract a trusted backup into a new empty folder. Set `EARNINGSTRACE_HOME` to the folder containing `earningstrace.db` and `transcripts` before starting the reader or running a backup. For example, in PowerShell run `$env:EARNINGSTRACE_HOME = "$HOME\EarningsTrace-Restored"` and start the reader in that same window. Verify a saved comparison before removing any old files.

After both files load, **Overview** shows selected evidence and topic counts, **Analysis** shows the original lines behind each change, **Transcript** searches both calls, and **Compare** pairs source excerpts. Switching tabs keeps your files in memory.

In the Python reader, try **Broaden search** when a phrase has no exact match or you reach its last match. It searches that call on your computer, respects the speaker filter and shows up to five additional lines ranked by keyword. **Missing terms** lists words the search could not match on that line. Related word forms count as matches. The search uses up to 32 distinct terms. Even a line matching every term may describe a different period or metric. Check the wording before selecting a quote. This uses no AI credits and leaves no saved search index.

In **Transcript**, open **Research** to highlight a suggested phrase in both calls. Local questions are presets shown only when a phrase matches. Counts cover all speakers. Choosing a question clears speaker filters. Each call has its own filter when labels are detected. EarningsTrace infers speakers from role labels, repeated name headings and introductions. A label can span several paragraphs. Check the original lines before attributing a quote.

For personal files up to 2 MB each, try a phrase such as **operating margin**. Check the surrounding lines in **Evidence** for the speaker and period. Choose **Hide context** to focus on the selected excerpts. Select one line per call and choose **Export pair (.tsv)** to save both excerpts with filenames and line numbers. Changing one AI-selected line starts a manual pair. Choose the other line before exporting. Use **Jump to line** to find a selection hidden by a search or pagination. Replacing either file clears both selections. TSV exports flatten tabs and line breaks to spaces and prefix formula-like cells for spreadsheet safety.

Use **Previous match** and **Next match** to move between matching lines in either call without changing the selected evidence. Copying includes filenames, line numbers, saved labels and inferred speakers where available. If clipboard access is blocked, copy the selected text manually.

Local comparison leaves financial figures uncalculated. Search ignores case and treats “cash flow” and “cashflow” alike. Search for “free cash flow” to skip operating cash flow. Copies preserve the original wording. PDF files are unsupported.

## Checking a comparison

Read both cited passages before using a change in a research note. Check that the figures describe the same business, period and accounting basis. A trailing twelve-month total can appear beside a quarterly figure in one sentence.

AI Compare checks the cited amount against nearby metric wording and withholds some ambiguous or incompatible pairs. These checks can miss context or reject valid comparisons. They cannot establish accounting accuracy. Manual excerpts remain available when a figure is withheld. Older saved comparisons may reopen as source excerpts without the numerical result.

## Optional full-call analysis

**Privacy and cost** — Full-call analysis sends both transcripts to your chosen provider after approval. Provider fees may apply. Use only documents you have permission to share.

OpenAI has been tested with live requests. Anthropic, Gemini and compatible endpoints have been tested with simulated responses. Model availability depends on your provider and account. Each quote must fit on one source line. The reader treats regular and nonbreaking spaces as equivalent for lookup, then displays the original text. It rejects ambiguous matches and quotes assembled across lines. Check the original passage when an answer is withheld.

Choose one provider when starting the Python reader. To use OpenAI with a temporary key, run this command from the project folder with Python 3.10 or newer.

    python core/analysis.py --key prompt

Open [the reader](http://127.0.0.1:8766/web/import.html), choose both transcripts and switch from **Local** to **AI Analysis**. **Model settings** lets you choose the first model and an optional second review. OpenAI starts with Luna and offers Terra, Sol and Astra. Review starts off. Stop the reader with Ctrl+C and reload the page after switching providers.

### Other providers

Replace MODEL_ID with an ID available in your account. Repeat `--model` to populate both selectors. For a compatible service use its full HTTPS Chat Completions URL. Verify the destination before entering a service-specific key.

    python core/analysis.py --provider anthropic --model MODEL_ID --key prompt
    python core/analysis.py --provider gemini --model MODEL_ID --key prompt
    python core/analysis.py --provider compatible --endpoint https://example.invalid/v1/chat/completions --model MODEL_ID --key prompt

Claude uses Anthropic Messages. Gemini and compatible services must support Chat Completions with JSON object output. A model may return unusable JSON or fail citation checks even when a provider charges for the request. Check the provider’s retention policy before sending either transcript.

### Keys and usage

Without `--key`, the reader checks the selected provider's environment variable. OpenAI uses `OPENAI_API_KEY`, Anthropic uses `ANTHROPIC_API_KEY`, Gemini uses `GEMINI_API_KEY` and compatible services use `EARNINGSTRACE_CHAT_KEY`. For compatibility, the reader uses `CALLNOTE_CHAT_KEY` if the new variable is unset. Clear both before changing endpoints. The browser never receives the key. Anyone able to access the running local reader can use its configured account.

For optional device storage, install the Python `keyring` package separately and use `--key save` with a supported native system keyring. Use `--key device` on subsequent launches or `--key forget` to delete the saved key for the same destination. Deleting it locally does not revoke it at the provider.

Open **Usage** to see attempted requests and reported tokens across tabs since startup. Turn off repeat cost notices there for the current page. Each transfer still requires clicking **Send both calls** or **Run research**. Reload to restore the prompts.

Add `--max-requests 10` to limit this reader process to ten attempts. Zero disables provider requests. Reviews and retries each count separately, including failed attempts. Both slots must be available before a two-step run starts. Restarting resets the counter. Use the provider dashboard for billing and account-wide limits.

**Estimate locally** and **Check request** send files only to the Python process on your computer. OpenAI estimates assume four bytes per input token, standard cache writes and up to 3,000 output tokens per comparison step or 6,000 for research. Review estimates exclude the candidate rows. Actual charges vary. Other providers have no built-in dollar estimate.

Only select **Send both calls** if you have permission to share both transcripts with the selected provider. Each request includes both numbered texts and omits filenames. OpenAI requests disable response storage. Review makes a second request with the proposed comparisons, even when using the same model. Inspect changed rows alongside the original results. If review fails, the initial results remain available. Check usage before retrying because both steps will run again.

AI analysis accepts up to 240,000 bytes including line labels and request formatting. Larger files can still use local comparison within the 2 MB per file limit.

EarningsTrace checks for the metric name and quoted amount on each cited line and computes changes locally. A match cannot establish whether the periods, segments or accounting definitions agree. Select a result to inspect the original evidence. A missing result does not mean the company omitted the figure.

## Optional excerpt review

Export a pair and run the following command from the project folder with Python 3.10 or newer. Replace the example path with the downloaded file.

    python core/review.py "path/to/earningstrace-comparison.tsv"

Previewing works offline. To request a paid review, set [OPENAI_API_KEY](https://developers.openai.com/api/docs/quickstart/) in the terminal environment before starting. Inspect the request and type **SEND** to submit it once. Press Enter to cancel. Only the two excerpts (up to 4,000 characters each), call labels and review instructions go to OpenAI with the model settings. Check the excerpts for sensitive information first. The command uses GPT-6 Luna with response storage disabled and prints its answer in the terminal. Verify each claim against the original calls.

## Ask AI about both transcripts

In the local AI reader, open **Transcript → Research → Ask AI**. Enter a question of up to 500 characters or leave it blank for up to three suggested questions and answers. Choose a model, check the request, then approve the transfer to the selected provider. Research is separate from Compare.

Luna defaults to one optional GPT-6.1 Terra retry. If source checks withhold answers, EarningsTrace sends both full transcripts and only the eligible withheld questions in one extra paid request. The estimate shows both scenarios. Uncheck **Retry withheld questions** before estimating to use Luna alone. Terra must pass the same source checks. If the retry fails, accepted Luna answers remain available. Other primary models run once.

Answers group claims by call. Each claim needs a unique verbatim excerpt on its cited line. The reader withholds an answer if a claim lacks a matching citation or a detected figure is missing from its own quote. Only the reader supplies line numbers. When the model adds a leading quarter found in a clear call introduction but absent from the metric excerpt, EarningsTrace can show the exact excerpt in place of that claim. A separate introduction link identifies the call period. It does not establish the period of the metric. Select a line reference to highlight the quote without changing your export selection. Matching text does not establish that a conclusion is correct. Check speaker, period and context. Unsaved answers are held in the tab and cleared when files change or the page reloads.

## Development

The reader ships without transcripts. Synthetic fixtures are confined to automated tests.

See [Contributing](CONTRIBUTING.md) and the [development notes](docs/development.md) for browser tests and commit checks.

## License

[Apache License 2.0](LICENSE) covers this repository. You retain control of your own documents.

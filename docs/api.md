# Optional AI setup

[Quick start](../README.md#quick-start) · [Reader guide](reader.md)

Local search, comparison, export and saving work without an API key. For AI analysis, start the Python reader with one provider at a time. Only share transcripts you have permission to send. Review the provider’s fees and data retention policy first.

## Choose a connection

Run **one** command from the repository root with Python 3.10 or newer. Replace `MODEL_ID` with an available model that supports the required output format. For a compatible service, replace the example URL with its full trusted HTTPS Chat Completions endpoint.

| Connection | Start with a hidden key prompt | Environment variable |
| --- | --- | --- |
| OpenAI Responses | `python core/analysis.py --key prompt` | `OPENAI_API_KEY` |
| Anthropic Messages | `python core/analysis.py --provider anthropic --model MODEL_ID --key prompt` | `ANTHROPIC_API_KEY` |
| Gemini | `python core/analysis.py --provider gemini --model MODEL_ID --key prompt` | `GEMINI_API_KEY` |
| Compatible endpoint | `python core/analysis.py --provider compatible --endpoint https://example.invalid/v1/chat/completions --model MODEL_ID --key prompt` | `EARNINGSTRACE_CHAT_KEY` |

OpenAI uses the built-in model selector. For the other connections, repeat `--model` to offer more choices. Gemini and compatible endpoints must support Chat Completions with JSON object output. Support varies by model. OpenAI has been tested with live calls. The other routes have been tested with simulated responses.

Open [the local reader](http://127.0.0.1:8766/web/import.html) and load two calls. Choose **Ask AI** for a question or **Metrics → AI Analysis** in Compare for a full comparison. Stop the server with Ctrl+C before switching providers. Restart it and reload the page. Use a separate key for each destination. Prefer `--key prompt` when changing endpoints.

## Choose what to send

**Estimate locally**, **Estimate cost** and **Check request** send data only to the Python reader. **Send both calls** and **Run research** transfer both numbered transcripts to the configured provider without filenames. Full-call requests must fit within 240,000 bytes including formatting and line labels. A file that opens locally may be too large for AI analysis.

- **Key developments** in **Overview** sends both full calls once for up to three paired findings. It has no automatic retry. Opening Overview, checking the request and reopening a saved briefing make no paid calls.
- **Compare** checks proposed figures against the cited lines and computes changes locally. In **Model settings**, you can add a second review. It sends both transcripts and the proposed comparisons again. If the review fails, the first results remain available.
- **Ask AI** in **Compare** or **Transcript** accepts a question up to 500 characters. Leave it blank for up to three suggested questions. When available, **Retry withheld questions** can send both calls again for one additional attempt. Turn it off for a single request.

### Review only the selected excerpts

This separate terminal command uses OpenAI regardless of the provider you choose for the reader. It reads `OPENAI_API_KEY` and sends only the two exported passages, their call labels and review instructions. Each passage can contain up to 4,000 characters.

In **Compare**, open **Terminal review** and choose **Download TSV for review**. This command reads tab-separated files.

```sh
python core/review.py "path/to/earningstrace-comparison.tsv"
```

Replace the example path with the downloaded file. Review the preview offline. Press Enter to cancel or type `SEND` to submit a paid request.

## Check the evidence

Select a citation to highlight its original wording without changing your export selection. **Ask AI** checks one unique passage on the cited line. **Key developments** also accepts sentences wrapped across up to four consecutive lines from the cited line. If a sentence’s first word sits alone at the end of the preceding line, the reader can include that word and show the corrected range. The rest of the quote must match from the beginning of the cited line and the passage must be unique in that window.

A line ending in an abbreviation such as “U.S.” can continue into lowercase text. The reader checks for blank lines, headings and speaker changes. Confirm the speaker and time period in context.

Regular and nonbreaking spaces are equivalent for lookup. **Key developments** also recognizes “e-commerce” and “currency-neutral” with or without the hyphen when matching PDF text. It preserves the original source characters for display and highlighting. Number signs and other hyphens must match.

An answer can be withheld when a figure lacks support, a period is unclear or a paragraph mixes segment and company results. A missing comparison does not establish that the company omitted a figure. Use **Find** to check the original wording and [verify the speaker, period and scope](reader.md#before-you-cite-a-number). A provider may charge for a response even when no answer passes validation.

## Manage access and spending

Without `--key`, the reader checks the environment. The browser never receives the key, but anyone with access to the running reader can use its configured account. For optional device storage, install the Python `keyring` package separately and use a supported native keyring. Use `--key save`, `--key device` or `--key forget` for the same destination. Removing a local key does not revoke it with the provider.

**Usage** shows attempts and reported tokens since startup across tabs. You can hide repeated cost notices for the current page. Each submission still requires an explicit action. OpenAI estimates use approximate input size and maximum output. They exclude candidate rows from the review estimate. Other connections show no dollar estimate.

Append `--max-requests 10` to cap attempts for this server process. Use `--max-requests 0` to disable provider calls in the reader. This limit does not apply to the separate terminal review command. Failed attempts, reviews and retries count. A two-step run needs two available slots. Restarting resets the counter. Check your provider dashboard for actual charges and account-wide limits.

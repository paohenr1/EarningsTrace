# EarningsTrace

[![Reader checks](https://github.com/paohenr1/EarningsTrace/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/paohenr1/EarningsTrace/actions/workflows/checks.yml)
[![Apache License 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

**Compare two earnings calls and trace each quote to its source.** Search both transcripts at once, read the exchange around each match and export a pair of passages with filenames and line numbers.

Have two transcripts? [Open them offline](#use-your-own-transcripts) in your browser. Starting without files? [Try two Microsoft calls](#try-the-microsoft-demo) with Python. Neither path requires an account or API key.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/reader.jpg">
  <img src="docs/walkthrough.gif" alt="EarningsTrace compares Microsoft FY2025 Q3 and Q4. Search for free cash flow, select Amy Hood’s remarks in each call and preview the quotes with their source lines.">
</picture>

[View a still image](docs/reader.jpg) · [Try this comparison](#try-the-microsoft-demo)

## Quick start

[Download the ZIP](https://github.com/paohenr1/EarningsTrace/archive/refs/heads/main.zip) and extract it. If you use Git, run these commands instead.

```sh
git clone https://github.com/paohenr1/EarningsTrace.git
cd EarningsTrace
```

### Use your own transcripts

1. Open `web/index.html` from the extracted folder in a recent browser. Chrome and Chromium are used for testing.
2. Drop an earlier and a later transcript into the two slots. Use UTF-8 text or Markdown files up to 2 MB each.
3. Explore the topics in **Overview** or open **Compare** to search for a phrase such as `free cash flow`. Select one line in each call and check the speaker and period in **Evidence**.
4. Open **Export** to preview both quotes. Use **Adjust excerpt** to trim a long paragraph or include the next line, then choose **CSV** or **Markdown**. **Save workspace** keeps your selections after you close the tab.

### Try the Microsoft demo

Open a terminal in the folder containing `core` and `web`. The demo needs Python 3.10 or newer and an internet connection to Microsoft Investor Relations. No extra Python packages are required.

```sh
python core/analysis.py
```

Leave the terminal open. Visit [the local reader](http://127.0.0.1:8766/web/import.html), expand **Try four real Microsoft calls** and choose **Open overview**. The reader downloads only the two selected quarters. Press Ctrl+C in the terminal when you finish.

**Try a comparison.** Keep Q3 and Q4 selected. In **Compare**, search for `free cash flow`. Look for $20.3 billion in Q3 and $25.6 billion in Q4. The same passages mention operating cash flow. Select the two lines, then open **Export** and check the quotes before downloading them.

**Try a forecast.** Start a new comparison with Q1 and Q2. Search for `Azure guidance`. The Python reader looks for related passages when the exact phrase is missing. Both calls forecast 31% to 32% growth in constant currency, but the first forecast is for Q2 and the second is for Q3.

Microsoft FY2025 sources · [Q1](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q1) · [Q2](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q2) · [Q3](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q3) · [Q4](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q4)

## What stays local?

Search, manual comparison, saves and exports run on your device. **Overview** counts lines that mention a topic. Those counts tell you where to look, not whether a business metric rose or fell. Check the original speaker, period and units before citing a passage.

The Python reader supports [optional AI analysis](docs/api.md) with your own provider and key. Full-call analysis sends both transcripts to that provider after approval and may incur fees. Start the reader with `python core/analysis.py --max-requests 0` to disable provider calls.

## Troubleshooting

- **No demo button to load calls?** Open the local address printed by Python. Opening the HTML file directly supports your own files only.
- **Python command missing?** Try `python3` on macOS or Linux, or `py` on Windows. Check the version with `--version`.
- **Can't find a save?** Return to the same browser profile and address. Browser saves made from a file and from the local server are separate. See [save and reopen](docs/reader.md#save-and-reopen).

## Guides

- [Reader guide](docs/reader.md) covers speaker filters, search, exports, saves and backups.
- [Optional AI setup](docs/api.md) explains provider connections, permissions and request limits.
- [Contributing](CONTRIBUTING.md) and [development checks](docs/development.md) explain how to test a change.

## License

[Apache License 2.0](LICENSE)

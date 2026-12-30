# EarningsTrace

[![Reader checks](https://github.com/paohenr1/EarningsTrace/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/paohenr1/EarningsTrace/actions/workflows/checks.yml)
[![Apache License 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Optional reader requires Python 3.10 or newer](https://img.shields.io/badge/optional%20reader-Python%203.10%2B-3776AB)](#try-the-microsoft-demo)

**Compare two earnings calls and trace each quote to its source.** Search both transcripts at once, read the surrounding exchange and copy the two passages into a research note with filenames and line numbers.

Local comparison works offline in your browser. No account or API key is required.

![Microsoft FY2025 Q3 and Q4 Overview showing topic counts and management outlook for both calls](docs/reader.jpg)

## Quick start

[Download the ZIP](https://github.com/paohenr1/EarningsTrace/archive/refs/heads/main.zip) and extract it, or clone this repository.

### Use your own transcripts

1. Open `web/index.html` in your browser.
2. Drop an earlier and a later transcript into the two slots. Use UTF-8 text or Markdown files up to 2 MB each.
3. Explore the topics in **Overview** or open **Compare** to search for a phrase such as `free cash flow`. Select one line in each call and check the speaker and period in **Evidence**.
4. Open **Export** to preview both quotes. Use **Adjust excerpt** to trim a long paragraph or include the next line, then choose **CSV** or **Markdown**. **Save workspace** keeps your selections after you close the tab.

### Try the Microsoft demo

With Python 3.10 or newer, run this command from the extracted folder. No packages are required.

```sh
python core/analysis.py
```

Open [the local reader](http://127.0.0.1:8766/web/import.html), expand **Try four real Microsoft calls** and choose **Open overview**. The reader downloads the selected quarters directly from Microsoft Investor Relations.

For the example above, keep Q3 and Q4 selected. **Overview** shows how many lines in each call mention a topic. Choose **Cash flow** to see the passages behind the counts. Notice how each passage discusses both operating cash flow and free cash flow. Check which measure you are citing.

For a forecast comparison, try Q1 and Q2 with **Find** set to `Azure guidance`. The Python reader shows related passages when a call has no exact match. Check the quarter after “we expect” against the call date. For a question about both calls, **Ask AI** uses your [configured provider](docs/api.md) after approval.

Microsoft FY2025 sources · [Q1](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q1) · [Q2](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q2) · [Q3](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q3) · [Q4](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q4)

## What stays local?

Search, manual comparison, saves and exports run on your device. The demo needs an internet connection. With **Metrics** set to **Manual**, you choose which figures to compare.

The Python reader supports [optional AI analysis](docs/api.md) with your own provider and API key. To disable provider requests, start it with `python core/analysis.py --max-requests 0`. Full-call analysis sends both transcripts after approval and may incur fees. Check the original passages before relying on a comparison. A matching quote alone cannot establish accounting accuracy.

## Guides

- [Reader guide](docs/reader.md) covers speaker filters, search, exports, saves and backups.
- [Optional AI setup](docs/api.md) explains provider connections, permissions and request limits.
- [Contributing](CONTRIBUTING.md) and [development checks](docs/development.md) explain how to test a change.

## License

[Apache License 2.0](LICENSE)

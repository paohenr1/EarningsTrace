# EarningsTrace

[![Reader checks](https://github.com/paohenr1/EarningsTrace/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/paohenr1/EarningsTrace/actions/workflows/checks.yml)
[![Apache License 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Optional reader requires Python 3.10 or newer](https://img.shields.io/badge/optional%20reader-Python%203.10%2B-3776AB)](#try-the-microsoft-demo)

**Compare two earnings calls and trace each quote to its source.** Search both transcripts at once, read the surrounding exchange and copy the two passages into a research note with filenames and line numbers.

Local comparison works offline in your browser. No account or API key is required.

![Microsoft FY2025 Q3 and Q4 cash flow passages in Overview, with source lines 296 and 304 and topic counts for both calls](docs/reader.png)

<details>
<summary>Watch the Microsoft comparison in 10 seconds</summary>

![Select Q3 and Q4, find cash flow in both calls, then review the selected passages in Overview](docs/walkthrough.gif)

</details>

## Quick start

[Download the ZIP](https://github.com/paohenr1/EarningsTrace/archive/refs/heads/main.zip) and extract it, or clone this repository.

### Use your own transcripts

1. Open `web/index.html` in your browser.
2. Drop an earlier and a later transcript into the two slots. Use UTF-8 text or Markdown files up to 2 MB each.
3. Search for a phrase such as `free cash flow`. Select one line in each call and check the speaker and period in **Evidence**.
4. Choose **Copy both quotes** for your notes or **Export pair (.tsv)** for a spreadsheet. **Save workspace** keeps your work after you close the tab.

### Try the Microsoft demo

With Python 3.10 or newer, run this command from the extracted folder. No packages are required.

```sh
python core/analysis.py
```

Open [the local reader](http://127.0.0.1:8766/web/import.html), expand **Try four real Microsoft calls** and choose **Compare calls**. The reader downloads the selected quarters directly from Microsoft Investor Relations and searches for `cash flow`.

For the example above, keep Q3 and Q4 selected. Choose the matching line in each call, then open **Overview**. Notice how the same passage discusses both operating cash flow and free cash flow. Check which measure you are citing.

Microsoft FY2025 sources · [Q1](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q1) · [Q2](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q2) · [Q3](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q3) · [Q4](https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q4)

## What stays local?

Search, manual comparison, saves and exports run on your device. The demo needs an internet connection. Local mode leaves financial calculations to you.

The Python reader also supports **optional AI analysis** with your own provider and API key. Full-call analysis sends both transcripts after approval and may incur fees. Check the original passages before relying on a comparison. A matching quote alone cannot establish accounting accuracy.

## Guides

- [Reader guide](docs/reader.md) covers speaker filters, search, exports, saves and backups.
- [Optional AI setup](docs/api.md) explains provider connections, permissions and request limits.
- [Contributing](CONTRIBUTING.md) and [development checks](docs/development.md) explain how to test a change.

## License

[Apache License 2.0](LICENSE)

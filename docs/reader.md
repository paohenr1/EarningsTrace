# Working with two calls

[Quick start](../README.md#quick-start) · [Optional AI setup](api.md)

## Check what changed

New and saved pairs open in **Overview**. Choose **Change calls** to replace a file. Replacing either file clears both selections. If you already have a pair of excerpts, **Resume comparison** returns to them in **Compare**.

- **Lines mentioning each topic** counts a line once per topic. A change from 21 to 11 means ten fewer lines mentioned the subject. It says nothing about whether revenue or demand fell. The two largest changes are highlighted.
- Choose a chart row or one of the **Research questions** to read matches in **Transcript**.
- **Management outlook** shows up to two examples per call. Open each source to check who spoke and which period they meant. Other forecasts may appear elsewhere.

## Find and cite a passage

1. Open two UTF-8 text or Markdown files up to 2 MB each. Convert PDFs to text first. Check the company and period labels, especially if the filenames contain several dates.
2. In **Compare**, type a phrase. Search ignores case and matches both “cash flow” and “cashflow”. Use “free cash flow” to narrow the results.
3. Select one line per call. After the first pick, **View quote** opens that passage on its own. After the second pick, open **Transcript excerpts** to read both. **Previous match** and **Next match** move through results without changing the selected pair. **Jump to line** returns to a selection hidden by a filter or another page of results.
4. Check nearby passages in **Evidence**. **Hide context** shows just the selected lines. **Copy both quotes** includes the original wording, filenames, line numbers, labels and inferred speakers where available. If clipboard access fails, copy the text in the field that appears.

**Match** tracks where you are in the results. **Selected** identifies what you will export. A new search keeps your selections. Check any **outside this search** warning. On a phone, **Jump to results** skips the evidence panel.

In **Transcript**, filter by speaker or choose a phrase under **Research** to clear those filters. **Rows** counts visible entries. **Lines** uses the original file numbering, including blank lines. Opening a citation temporarily removes filters and highlights the full passage. Choose **Review in Compare** to return.

### When a search comes up empty

The Python reader automatically looks for up to five related lines in a call with no exact match. If there are exact matches, choose **Broaden search** after the last one. Both searches run locally and respect speaker filters. Try `Azure guidance` to find forecasts phrased as “we expect”. Inspect **Weak matches** and **Missing terms** before concluding that a topic was absent.

**Reported** and **Forecast** are clues from the wording. A single line can include both. Check the speaker, segment, accounting basis and period. For example, a quarterly result and a trailing twelve-month total can appear together.

## Export a comparison

1. Open **Export** to preview both excerpts. Use **Earlier call** or **Later call** above the quotes to jump to that citation. Choose **Adjust excerpt** to include the previous or next line. Highlight the words to keep and choose **Use selection**. This changes that side in Compare and Analysis. Selecting the same starting line again keeps the entire excerpt. Choosing a different line replaces it. Notes stay on their original lines.
2. Check the wording and line ranges, then choose a format. Both downloads include the selected quotes, filenames and line numbers.

   - **CSV** keeps each excerpt in one cell, including line breaks. Cells that could be interpreted as formulas get a leading apostrophe. If the wrong app opens, use **File → Open** in Excel or another spreadsheet app.
   - **Markdown** creates a research note with a section for each call. Citations include inferred speakers when available and links to Microsoft Investor Relations for demo calls. Open the file in a Markdown editor or any text editor.

Changing one line of an AI-selected pair starts a manual comparison. Choose the other line before exporting.

## Review AI findings

In the Python reader, **Find** and **Ask AI** keep separate drafts. Switching modes sends nothing. **Run research** sends the question and both transcripts to your provider and may incur charges. **Ask AI** works with **Metrics** set to **Manual**. [Review the API settings](api.md#choose-what-to-send).

For a short briefing in the Python reader, expand **Generate key developments · AI**, choose a model and select **Check request**. Generating sends both transcripts to your provider once and may cost money. Each topic pairs an earlier statement with a later one. Expand **Supporting excerpts** and select a line to check the speaker, time period and wording. Matching quotes alone cannot verify an interpretation.

After **Check request**, press **Tab** to reach the consent checkbox if shown, **Space** to check it, then **Tab** and **Enter** to generate. When the briefing is ready, focus moves to **Key developments** and its finding count unless you’ve moved elsewhere. Each finding has its own heading. Press **Tab** from the briefing heading to reach **Supporting excerpts**, then **Enter** to expand it. Tab to either citation and press **Enter** to read the highlighted passage.

Choose **Use these excerpts in Compare** to replace the current selections with both complete passages and clear the search. This works offline with a saved briefing. Markdown includes the briefing’s timing label for each unchanged passage. Adjusting a passage drops its original label. **Save workspace** keeps your selections and the original briefing.

Each new finding labels both excerpts from their wording. **Reported results** indicates a measured outcome, **Forecast** indicates management’s expectations or plans, and **Management commentary** covers other statements. Check the target periods before treating two forecasts as a revision. The reader filters apparent result-versus-forecast comparisons and repeated topics or evidence. It can show fewer than three findings. These checks can miss ambiguous wording.

A link such as **Lines 211–213** highlights all three lines in Transcript. **Source excerpt** means the reader shows the original wording in place of an AI summary. This can happen when a sentence continues on another line.

## Read the analysis

**Analysis** collects answers, comparisons and selected passages. Choose **Read earlier call in context** or **Read later call in context** to check the source. Microsoft demo citations also link to Investor Relations.

When a comparison passes source checks, **Overview** and **Analysis** show both values on a shared scale for that metric. Each metric has its own scale. Select a chart to open **Compare**, then choose an amount to jump to its source.

## Add an interpretation

In **Compare**, select a pair or choose **View quote** for a single line. Open **Analyst notes & forecast periods**. If management forecasts Q3 during the Q2 call, enter Q3 as the forecast period. Leave it blank when the period is uncertain. You can record an open question against one quote, such as “Hours disclosed. No hourly rate found.”

Each entry belongs to one line of one transcript. Select that line again to edit the entry. Clear both fields to remove it. **Analysis** shows your comments separately from management’s words. **Copy with notes** includes your labels and notes for the selected excerpts. Ordinary quote copying, file exports and AI requests omit them.

## Save and reopen

**Save workspace** keeps a named copy of both files, selected lines, all analyst notes and forecast periods, visible broader search results, comparisons and research answers. It excludes credentials and approvals. Choose **Open saved** to search, reopen or delete a save. Older copies without saved broader results may need **Broaden search** again. Reopening does not send an AI request.

After **New comparison** or **Open saved**, choose **Undo new comparison** to return to the previous pair. This temporary copy stays in memory until you load another transcript or leave the page. Save your work before reloading.

| Destination | Where to find it |
| --- | --- |
| **This browser** | Use the same browser profile and address, including the port. Clearing site data removes these saves. This is the only option when opening the HTML file directly. |
| **This computer** | The Python reader shares its library across browsers on the same computer. You can reuse either transcript in a new comparison. |

Use a trusted computer. Anyone with access to the running reader can open or delete computer saves. Anyone sharing your browser profile can read browser saves. The app adds no encryption. Deleting the last reference removes shared transcript text from active storage. Existing backups retain their copies.

## Back up computer saves

Run this from the project folder using the same library setting as the reader.

```sh
python core/workspaces.py --backup
```

The default library is `~/.earningstrace`. The two latest manual backups are `backups/current.zip` and `backups/previous.zip`. Copy a ZIP to another drive. Browser saves are separate.

To restore, stop the reader and extract a trusted backup into a new empty folder. Set `EARNINGSTRACE_HOME` to the folder containing `earningstrace.db` and `transcripts`. For example, in PowerShell run the following commands.

```powershell
$env:EARNINGSTRACE_HOME = "$HOME\EarningsTrace-Restored"
python core/analysis.py
```

Verify a saved comparison before removing old files. Keep the database and transcript directory together.

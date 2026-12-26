# Working with two calls

[Quick start](../README.md#quick-start) · [Optional AI setup](api.md)

## Find and cite a passage

1. Open two UTF-8 text or Markdown files up to 2 MB each. Convert PDFs to text first. Check the company and period labels, especially if the filenames contain several dates.
2. In **Compare**, type a phrase. Search ignores case and matches both “cash flow” and “cashflow”. Use “free cash flow” to narrow the results.
3. Select a line in each call. **Previous match** and **Next match** move through results without changing the selected pair. **Jump to line** returns to a selection hidden by a filter or another page of results.
4. Check nearby passages in **Evidence**. **Hide context** shows just the selected lines. **Copy both quotes** includes the original wording, filenames, line numbers, labels and inferred speakers where available. If clipboard access fails, copy the text in the field that appears.
5. Use **Export pair (.tsv)** for a spreadsheet. Export replaces tabs and line breaks with spaces and prefixes cells that could be interpreted as formulas.

Replacing a file clears both selections. Changing one line of an AI-selected pair starts a manual comparison. Choose the other line before exporting.

## Check what changed

**Overview** shows the selected evidence and topic counts. **Analysis** shows the lines behind a change. **Transcript** lets you search both calls and filter by speaker. Open **Research** for suggested phrases. Choosing one clears the speaker filters. Topic counts include all speakers.

If the wording changed, try **Broaden search** in the Python reader after the last exact match or when no match appears. It searches locally, respects speaker filters and returns up to five ranked lines. It considers the first 32 distinct terms and related word forms. **Missing terms** lists unmatched words. The search index lasts only for that request.

Check the speaker, business segment, reporting period and accounting basis before citing a passage. A quarterly figure and a trailing twelve-month total can appear together. Speaker labels are inferred and may span several paragraphs. A missing search result does not prove management stopped discussing a topic.

## Save and reopen

**Save workspace** keeps a named copy of both files, selected lines, comparisons and research answers. It excludes credentials and approvals. Reloading clears unsaved work. Choose **New comparison** to find, reopen or delete a save. Reopening does not send an AI request.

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

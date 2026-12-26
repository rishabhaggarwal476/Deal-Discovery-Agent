# Connections and setup

All optional. Deal Discovery Agent works without any of them.

| Connection | What moves | How | Checked |
|---|---|---|---|
| Another Claude artifact | Selected records, in and out | Claude carries them in a chat or a scheduled run | Yes, with test artifacts |
| Changes file | The same records, as a file | You download and import it on the page | Yes |
| Excel or CSV | Export out; tracker import | On the page, or by Claude | Yes |
| Google Sheets | One-way copy out | Your Google Sheets connector, or import the Excel file | File only. Connector not tested |
| Google Drive | Notes and decks in, Excel file of each run out | Your Google Drive connector, in the session that does the run | Not tested. No connector in the test account |
| Notion | Meeting notes in | Your Notion connector | Not tested |
| Tracxn and similar | Your own exports in | You attach the file | Not tested with a real export |

## Excel files in Google Drive

1. In Claude, open Plugins and connect Google Drive. Allow it to add files.
2. In Deal Discovery Agent, open **Settings**, **Google Drive**. Paste a folder link, turn on the export and save.
3. Choose **Check access**. A test file goes into that folder, and the page shows the result.

After each run, one new file arrives, such as `Deal-Discovery-Agent_2027-01-29_0200_RUN-….xlsx`. It has seven or eight sheets: run summary, scope and coverage, research sources, new companies, updated companies, scores, citations and the full tracker. Private notes are left out. [See a sample](../examples/Sample-Run-Export.xlsx).

If Drive says no, the run is saved all the same and shows **Upload skipped** with the reason. Deal Discovery Agent does not try another folder and never makes a public link.

## Connect another artifact

1. **Settings**, **Connected Artifacts**, **+ Connect Artifact**. Paste a name and link. Save.
2. It says **Reference only**. A link alone moves nothing.
3. Press **Test Connection**. The page starts a Claude session that checks reading, and the result appears after a few minutes. If you allowed writing, it asks you first, then tests that separately with one disposable record.
4. Press **Sync Now**. Incoming records wait on the page. You see matches, repeats and conflicts before anything changes.
5. To send, choose **Prepare records to send**, check the exact content and approve it.

New connections are read only. You must be able to open both artifacts. Nothing is ever made public.

| Status | Meaning | What to do |
|---|---|---|
| Reference only | A saved link, not tested | Test Connection |
| Pending | Claude has a request to do | Wait a few minutes, or look at Activity |
| Manual sync | Works when you ask | Sync Now |
| Connected | Tested, with a recurring setting | Nothing |
| Permission required | Claude cannot open it | Use the right account, or ask its owner |
| Paused, Disconnected | You stopped it | Resume, or add it again. History stays |
| Failed | The last try did not finish | Sync again. Finished records are not repeated |

**Every sourcing run** happens inside each run. **Weekly** and **Monthly** need a Claude schedule.

The other artifact receives records in a collection called `incoming`. Whether its page shows them depends on that page.

[Field mappings and rules](../skill-source/deal-discovery-agent/references/connected-artifacts.md) · [Connectors and schedules](../skill-source/deal-discovery-agent/SETUP.md) · [Trackers and Google Sheets](../skill-source/deal-discovery-agent/references/google-sheets-sync.md)

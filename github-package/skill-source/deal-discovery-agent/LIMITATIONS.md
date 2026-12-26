# Limitations

**Runs and schedules**

- **Full research runs in a Claude session in the cloud.** The page starts one through Claude's own scheduler, after you allow it. Each run uses your Claude plan. Some views, and some work accounts, do not offer this. Deal Discovery Agent then says "Needs activation" and gives you one message to send.
- **Claude's scheduler works by the clock and at most once an hour.** Every 1, 2, 3, 4, 6, 8 or 12 hours works directly. For every 2 days or every 2 weeks, it wakes more often and stops at once when no run is due. Those checks use a little of your allowance. Every 5 or 7 hours is not possible and is marked "Unsupported interval".
- **Runs can start some minutes late.**
- **Deleting a schedule** also deletes the Claude chats of its past runs. Results in the workspace stay.
- **Coverage is planned effort, not a promise.** Public search can fail. Run history shows each area that was not searched.

**Google Drive**

- The page cannot reach Drive. The session that does the run uploads the file, and needs the Google Drive connector with permission to add files. If that fails, the run says "Upload skipped" and you download the file from Run history.

**Workspace**

- **A paid plan is needed.** Claude lists artifact storage for Pro, Max, Ultra, Team and Enterprise.
- **Storage:** 100 MB and 25,000 records, the audit trail included. It was tested with 2,000 companies; beyond a few thousand, expect it to slow down.
- **Deleting the workspace deletes the data.** Keep a backup.
- **Skills and workspaces do not carry your data to another account.** Use a backup and Restore.
- **The audit trail is a working record.** The page cannot edit it, but someone who can edit the workspace's database through Claude could. Changes that Claude makes in a chat show through run history and the company's own change history.
- **The rule that Claude never decides is an instruction, not a lock.** Claude acts with your access. The research tool cannot write to your review records.
- **Two people saving the same field at the same moment:** the later one wins. Different fields are both kept.
- **The demo lives in one browser.** If that browser is cleared, the original example opens again.

**Research**

- **Public research is incomplete.** Paywalled, patent, tender and company-record sites often cannot be read. "No institutional round found" means the search found none.
- **One run does not read every research source.** A General Run aims for 20% of the sources that fit, a Deep Run for 40%. You can change this. It starts with those not checked for longest, and the coverage view shows the rest.
- **Claude allows about 100 web calls in one background session**, searches and opened pages together. This cannot be changed here. Longer runs are split into batches of 50 searches, each in its own session. A Deep Run needs about five.
- **Batches continue by themselves** while the page is open. With the page closed, the scheduler wakes each hour and continues the run. A run that is still incomplete after its last wake-up waits for you: choose Resume research.
- **Runs on the page** need it to stay open. One request to Claude is counted as one search, although Claude may look at several results. They do not look for news on your watchlist: names from your workspace stay out of the search.
- **Usage:** every run, batch and wake-up uses your Claude allowance. If it is used up, the run stops, keeps what it saved and can be resumed.
- **A link in the source list is not a promise of access.** Sources that say "Not checked yet" have not been opened. Only a page read from the source's own site counts as a success.
- **Conclusions:** when you choose Combine both views, Claude reads your saved view. It is not used in a web search. Anyone who can open your workspace can read all three conclusions.
- **Ask Agent and Compare** use Claude's web search on the page. They read less than a full run. Answers marked "link not confirmed" name a page that the search did not list.
- **Scores are judgements.** Use them to choose what to read first.
- **Documents:** the page reads text, not scanned pages or pictures. For those, attach the file in a chat.
- **Connected Artifacts need Claude.** A page cannot open another artifact. Claude carries the data in a session, or you use a changes file.
- **Google Sheets is a one-way copy.**
- **Not advice.** It does not replace legal, financial, technical or clinical checks.

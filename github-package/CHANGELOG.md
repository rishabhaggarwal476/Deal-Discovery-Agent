# Changes

## 5.0, 27 December 2026

**New name:** DealScout is now **Deal Discovery Agent**. Workspaces, backups, schedules and connections made under the old name keep working. A few internal names stay as they were, because older data uses them.

**Fixed: starting a run from the page**

- Claude's scheduler refused every run and schedule with "this call is not tied to a session". The page now says that each run opens its own session.
- **Start run** starts at once through one reusable task in your own account. It no longer waits for a one-time appointment.
- If the cloud cannot take the run, it goes on on the page by itself, and Run history says why. There is no message to copy any more.
- Background sessions use the instructions kept in your workspace, so an older installed copy cannot get in the way.

**Quick, General and Deep Runs**

- 30, 100 or 250 searches, each with its own look-back, depth, sources and minimum coverage. All can be changed under **Advanced research settings**, for one run, or for one schedule.
- Several schedules side by side, in hours, days, weeks or months, in one table with a switch for each.
- An area that another scheduled run searched the same day is not searched again.

**Batches, resuming and coverage**

- Claude allows about 100 web calls in one background session. Longer runs are split into batches, saved after each sector, and continue by themselves.
- **Resume research** goes on with what is left, under the same run.
- Run history shows searches, sources, sectors, areas and companies apart, and every number opens what is behind it.
- Clear states: Pending, Awaiting Authorisation, Queued, Running, Completed, Partially Completed, Failed, Cancelled. A run is Completed only if its results are saved and the minimum of sources and areas was reached.

**Not changed:** design, scoring, mandate, sector shares, source list, approval, connections and every record.

## 4.2, 26 December 2026

**Research sources**

- **Add Research Source:** a name and an address are enough. Category and sectors are suggested. Save it for the next runs, or search it at once.
- 313 built-in sources in 11 categories: the 249 of earlier versions and 64 new ones, among them technology company blogs, consulting reports, banks and brokers, private equity firms, hospitals and ministries. They are added to an existing workspace once, by themselves.
- Search, filters, edit, pause, test, remove. Your own sources and choices survive updates.
- Every manual and scheduled run reads the list when it starts, checks part of it, and starts with what it has not checked for longest.
- Each run shows which sources had relevant items, had nothing relevant, failed, were restricted or were left for later. Also in the Excel file.
- A source counts as read only if a page from its own site came back.

**Compare**

- Three conclusions, saved apart: **Claude's Conclusion** with its sources, **My Conclusion**, and **Final Conclusion**, which combines both and keeps disagreements.
- Every save is a new version. A final conclusion is flagged when one of the views, or the research, has changed since.
- Shareable exports hold Claude's conclusion only.

**Fixed**

- The source list hid its categories in closed sections and had no search.

**Not changed:** mandate, scoring, approval, schedules, connections, decisions and records.

## 4.1, 26 December 2026

**Click to explore**

- Company names open the company profile on every screen, the weekly digest and the audit trail included.
- The four numbers on Overview, every chart bar, run counts and sector counts open exactly the companies they count. The filter is shown and can be cleared.
- Table values open what stands behind them: score, evidence, funding, founders, source, sector, stage and location. Follow-up date, person and next action can be changed on the spot.
- An audit entry opens its full details.
- **Back to** on a company page returns to the list with its filters, search, selection and position.

**Hover descriptions**

- A short description appears after a third of a second on menus, numbers, chart bars, column headers, badges, fields and buttons.
- Company names show a small preview. Private notes are never in it.
- Works with the keyboard, closes with Escape, and shows on a phone when you press and hold.

**Fixed**

- "Overdue follow-ups" opened all follow-ups. It now opens the overdue ones.
- Removing a sector, stage or decision filter left its tick in the menu.

**Not changed:** research, scoring, mandate, schedules, connections, decisions and records.

## 4.0, 26 December 2026

**New**

- **Run Scout** starts a full run from the page. Search all sectors, focus more on selected areas, or search only those. You see the planned searches first, and afterwards what was and was not searched.
- **Schedules** inside the page: hours, days or weeks, time zone, next three dates, pause, edit, duplicate, delete, run once. Missed and failed runs are shown.
- **Demo | Live** switch at the top.
- **My decision** can be changed in every table. Watchlist asks for the milestone, Pass asks for the reason.
- **Activity** is a searchable audit trail with export.
- **Compare** starts from an empty screen, finds any company in the database, and researches outside companies on the web.
- **Ask Agent** opens beside every screen and searches your workspace or the public web, India to Global or Global to India.
- **Investment mandate** has a preview, versions and restore. Past scores stay.
- **Excel file after each run**, to Google Drive if connected, or as a download.
- **Guide**, with working links.
- Dark design with a menu at the side.

**Fixed**

- Compare did nothing unless rows had been ticked in a table first. It could not add or search for a company.
- "Not decided" is now "Pending Review" everywhere.
- A new find in a second sector could be added twice in one quick scan.

**Kept:** all records, IDs, decisions, notes, saved views, connections and old links.

## 3.1, 23 December 2026

- **Installation steps** now follow Claude's Plugins page.
- **Explore Demo** stays in the menu bar and becomes **Resume Demo**. Sample edits, filters and the last screen are kept. Reset asks first.
- The demo sends nothing, and its exports are marked as samples.
- Say "Open Deal Discovery Agent demo" in a chat to go back to it.
- A save that was still running when you switched screens can no longer replace the rest of that record.
- New colours for the page, badges, charts and pictures.
- Every link in the guides was checked again.

## 3.0, 23 December 2026

- **Connected Artifacts:** exchange selected records with other Claude artifacts, with tests, preview, approval and history.
- **Explore Demo and Set Up My Own Agent** on first use, and a five-minute check.
- A funding round reported by several outlets counts once. Equity, debt and grants stay apart.
- Shareable and private versions of exports, PDF summaries and the digest. Private notes are now off by default.
- A new workspace can restore a backup straight away.
- The page sets itself up with the recommended defaults.

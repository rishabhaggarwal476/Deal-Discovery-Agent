# Release checks

Version 5.0, 27 December 2026. All tests used sample data or a disposable test workspace.

**How to read the status**

- **Passed, live:** real Claude scheduler, database or web search, in one account. Each row says which.
- **Passed, scripted:** the final page in Claude's own artifact viewer with a test database. Answers from Claude and from the scheduler were scripted.
- **Passed, file:** files or scripts checked directly.
- **Blocked by permissions** and **Not tested** mean just that. Nothing else stands behind them.

## New in 5.0: starting runs, kinds of run, coverage

**Not verified, please read first.** Nobody has pressed **Start run** in a signed-in page on this version yet. The error it gave before is reproduced and fixed against a stand-in for Claude's scheduler that refuses in the same words. Starting a background session for this version was also not permitted in the test account. The last background run that Claude's scheduler really carried out was on version 4.2.

| Test | Expected | Actual | Status |
|---|---|---|---|
| Cause of "this call is not tied to a session" | Found | The page did not say that a run opens its own session. The parameter `create_new_session_on_fire` is named in the message itself and in public reports about this tool | Passed, file |
| Start run | One request that opens its own session, starts at once, nothing to copy | As expected | Passed, scripted |
| A reusable task without a timetable | Accepted by Claude's scheduler | Accepted, from a chat | Passed, live |
| Starting that task | A session opens and does the batch | From a chat: refused in the test account. From a signed-in page: not tried | Blocked by permissions |
| A temporary schedule on 5.0, left to run by itself | Runs at its time, then is removed | Creating it was refused in the test account, so there is none to remove | Blocked by permissions |
| Scheduler answers with an error | The run goes on on the page, the reason stays visible | As expected | Passed, scripted |
| No permission | "Awaiting Authorisation", ask again or run on the page | As expected | Passed, scripted |
| Session never starts | "Failed" with the reason after 15 minutes | As expected | Passed, scripted |
| Research in three sectors | Shares kept, results saved in the right workspace | 9 searches: 4, 2 and 3. 9 new companies, known ones recognised, sources linked. Carried out in a chat with the packaged instructions and helper, on the real web and a real workspace | Passed, live |
| Interrupted after the first sector, resumed twice | Only what is left. One run, no repeats | 5 searches, then 0, were left. Same run ID, no company twice | Passed, live |
| Completed only with coverage | Partly completed until the minimum of sources was read | "Sources read: 1%. The minimum is 2%", then Completed after two more sources | Passed, live |
| Instructions without an installed skill | The copy in the workspace is enough | The whole live test used only that copy | Passed, live |
| Deep Run, 250 searches | Five batches, shares 45, 25 and 30%, nothing searched twice | As expected, with a break in the middle | Passed, file |
| A limit is reached | Never "Completed" | "Partially Completed", can be resumed | Passed, file and scripted |
| Coverage on the page and in the helper | Same numbers | Same | Passed, scripted |
| Every number in Coverage | Opens the sources, areas or companies behind it | As expected | Passed, scripted |
| Six schedules at once | One task each, one switch each | As expected | Passed, scripted |
| 260 random schedules, months included | Page and helper agree, no planned time is missed by the timetable | None | Passed, scripted |
| Two schedules on one day | Nothing searched twice | As expected | Passed, file |
| Next batch with the page open or closed | Starts by itself | As expected with a stand-in for the scheduler | Passed, scripted |
| Workspace of the earlier version | Companies, scores, decisions, opinions, conclusions, watchlist, sources, mandate, audit trail, connections and schedules identical | Identical, also after opening 17 screens | Passed, scripted |
| Backup and schedule made as DealScout | Accepted. The schedule gets the new name and instructions | As expected | Passed, scripted |
| Old name in the package | Only where older data needs it | Listed under "The old name" below | Passed, file |
| Clean installation | A new workspace starts without anything from another account | From the packaged files, without Claude's upload screen | Passed, file |
| Schedule over several real days, several real batches | Works | | Not tested |

**The old name** remains in: the changelog, the README heading for existing users, the skill's description and set-up steps, which recognise an older workspace; the names of a browser store, a record ID and an origin mark, which older data uses; and the check that accepts older backups.

## New in 4.2: research sources

| Test | Expected | Actual | Status |
|---|---|---|---|
| Fresh workspace, and an existing one | Full list, added once | 313 sources. In an open workspace they appeared by themselves within seconds of the update | Passed, live and scripted |
| Update run twice | No duplicates. Paused, removed and added sources stay | As expected | Passed, scripted |
| Every source named in the request | In the list | 146 of 146 | Passed, file |
| Add by name and address, then reload | On, with suggested category and sector | As expected | Passed, scripted |
| Run by hand, in the background | Reads the list at the start, new source first, logs every source | 4 sources checked, the added one first. All 4 were read and had nothing relevant. 299 left for later. The 4 area searches found 6 companies elsewhere. No decision made | Passed, live |
| Find traced from source to run log to citation | Same source, page and company | As expected. The live run found nothing in the added source, so this path is scripted | Passed, scripted and file |
| Run by a schedule | Same plan and log, shown apart from runs by hand | Same code as the live run. Not run again by the scheduler on this version | Passed, file |
| Pause | Next run skips it | Quick scan skipped it. The plan worked out from the live workspace skipped it too | Passed, scripted. Plan checked on live data |
| Two sections of one site | Two sources | As expected | Passed, scripted |
| Same address with tracking added | Found, not saved twice | As expected | Passed, scripted |
| Invalid, local and private addresses | Refused with a reason | 5 of 5 | Passed, scripted |
| Subscription source | "Restricted". Date of the last success does not move | As expected | Passed, scripted |
| Claude says a source was read, but no page came back | Counted as failed | As expected | Passed, scripted and file |
| Source without a relevant item | "Nothing relevant" | As expected | Passed, live and scripted |
| Test and Save & search now with real web answers | Works | Needs a signed-in person | Not tested |
| Check access of many sources at once | Results saved | The test was not permitted | Blocked by permissions |

**Access of the built-in list:** 36 sources were read, 4 are partly restricted, 2 are restricted, 31 have no confirmed public address, 11 are manual inputs. The other 229 say "Not checked yet". Their addresses are kept from earlier versions or are the publisher's own site.

## New in 4.2: three conclusions

| Test | Expected | Actual | Status |
|---|---|---|---|
| Save my view first | Saved without the other two | As expected | Passed, scripted |
| A view that disagrees, combined, edited, saved, reopened | All three return, the disagreement stays | As expected | Passed, scripted |
| Write Claude's conclusion again, change my view, new research | Earlier versions stay. Final conclusion says "Needs review" and why | As expected | Passed, scripted |
| Other companies | Nothing is taken over. The earlier one can be opened | As expected | Passed, scripted |
| Shareable export | Claude's conclusion only | As expected | Passed, scripted |
| Private export | All three, reviewer, dates, versions | As expected | Passed, scripted |
| Audit trail | Saves and versions, private text by length only | As expected | Passed, scripted |
| Scores, decisions, stages | Unchanged | Unchanged | Passed, scripted |
| Claude cannot answer | Saved conclusions stay. Both views are placed side by side | As expected | Passed, scripted |
| Demo | Simulated, writes nothing live | As expected | Passed, scripted |

## From 4.1: clicking and hovering

Tested in the Live and Demo workspaces separately, with test records.

| Test | Expected | Actual | Status |
|---|---|---|---|
| Company names | Open the right profile from every section | Correct on 22 Live and 15 Demo screens that held names. None left as plain text | Passed, scripted |
| Numbers on Overview | List holds as many records as the number | All four equal | Passed, scripted |
| Chart bars | List holds as many companies as the bar, with a filter to clear | Every bar equal | Passed, scripted |
| Run counts and sector counts | Same | Equal | Passed, scripted |
| Score, evidence, funding, founders | Open that part of the profile | As expected | Passed, scripted |
| Editable cells | One click opens, two clicks edit, the decision list stays on the page | As expected | Passed, scripted |
| Back | Search, filters, selection and position kept, also with the browser's Back | As expected | Passed, scripted |
| Sources and websites | Open in a new tab | Every outside link is set to. The websites themselves were not opened | Passed, scripted |
| Looking around | No record changes | Companies, reviews, meetings and settings identical | Passed, scripted |
| Descriptions exist | Every menu item, button, field, column and badge | None missing on 34 screens and three forms, in Live and Demo | Passed, scripted |
| Descriptions placed | One at a time, inside the window, not over the item | 448 checked, near the edges and in scrolled tables too | Passed, scripted |
| Delay, keyboard, Escape, dialogs | About 350 ms. Focus shows it. Escape closes it first | As expected | Passed, scripted |
| Company preview | Same facts as the record, no private notes | As expected | Passed, scripted |
| Touch | Press and hold shows it, a tap opens | As expected in a simulated phone. No real phone or tablet was used | Passed, file |
| Earlier tests | Still pass | All did | Passed, scripted |

The rows from 4.2 and below were run again on 5.0 where they say scripted or file. Rows that say live were run on 4.0. Those parts did not change.

## Three plain answers

| Question | Answer |
|---|---|
| Did a schedule run with the page closed? | **Yes, on versions 4.0 and 4.2.** Claude's scheduler started a session at the planned time. It searched the web, saved eight companies with sources and closed the run. On a day when no run was due, it stopped after eight seconds and wrote nothing |
| Did fresh outside research run inside the page? | **Yes, for Compare.** On version 4.1 a signed-in person researched an outside company, and the page saved it with its sources. Questions in Ask Agent and searching one source were tested only with scripted answers |
| Did an Excel file reach Google Drive? | **No.** No Google Drive connector was available. The live run made the file, marked "Upload skipped" with the reason, and finished |

**Release blockers:** no licence chosen, and no installation yet in a second person's account.

## Runs and coverage

| Test | Expected | Actual | Status |
|---|---|---|---|
| All sectors, 40 searches | 45, 25 and 30% | 18, 10 and 12 searches | Passed, scripted |
| Focus more on robotics and semiconductors | Twice their usual weight, then rescaled. Every sector still searched | As expected. Total stays 40 | Passed, scripted |
| Too few searches for the choice | Warned and refused | Needs 6, 5 refused | Passed, scripted |
| Only selected, across two sectors | Those areas and nothing else. No area counted twice | As expected | Passed, scripted |
| Page and helper plan the same searches | Equal | Equal in 200 random plans | Passed, scripted and file |
| Zero results and never searched | Shown apart | "No eligible company" and "Not searched" | Passed, scripted |
| Run on this page | New company saved, repeat joined, no link refused | As expected | Passed, scripted |

## Schedules

| Test | Expected | Actual | Status |
|---|---|---|---|
| Every 6 hours | Next three times | Correct | Passed, scripted |
| Every 2 days at 2:00 AM IST across a month end | 29 Jan, 31 Jan, 2 Feb | 29 Jan, 31 Jan, 2 Feb | Passed, scripted and file |
| Every 2 weeks on Tuesday and Friday | 5, 8, 19 Jan | 5, 8, 19 Jan | Passed, scripted and file |
| 300 random schedules in four time zones | Same as an independent calculation | Same | Passed, scripted |
| Every 5 hours | "Unsupported interval", nothing registered | As expected | Passed, scripted |
| Create, edit, pause, resume, duplicate, delete, cancel | One task for each schedule, no second one on retry | As expected | Passed, scripted |
| Scheduler registers another time | Reported, not called Active | "Needs attention" | Passed, scripted |
| Schedule: permission refused, scheduler missing | Saved as "Needs activation", with the reason | As expected | Passed, scripted |
| Register, change time, pause, delete | Accepted by Claude's scheduler, next run at the time asked | As expected, with the same request the page sends | Passed, live |
| Background run | Claimed once, searched, saved, closed | 3 planned searches, 3 done, 8 new companies, no decisions made. About three minutes | Passed, live |
| Wake-up on a day without a run | Stops, writes nothing | Eight seconds, nothing written | Passed, live |
| Session without the skill | Uses the copy in the workspace | Used it | Passed, live |
| Same planned time claimed twice | Refused | Refused | Passed, file |
| Failed, partial and missed runs | Shown with a reason and a way to recover | As expected | Passed, scripted |
| Pressing Save in a live page and allowing the scheduler | Task appears | Needs a signed-in person | Not tested |
| Repeating over several real days | Runs on each due day | Two wake-ups on one day only | Not tested |

A time on the full hour in UTC can start some minutes later: Claude's scheduler moved one such test from 14:00 to 14:08.

## Demo, decisions and history

| Test | Expected | Actual | Status |
|---|---|---|---|
| Demo to Live, twice | Own records on each side, live data unchanged | Identical before and after | Passed, scripted |
| Empty live workspace | Three ways to start, still empty after the demo | As expected | Passed, scripted |
| Switch while an answer is loading | The late answer lands in neither | As expected | Passed, scripted |
| Demo run, schedule, connection | Simulated or turned off. Nothing sent | No call made | Passed, scripted |
| Decision in the row and on the company page | Confirmed after saving, undo, cancel, keyboard | As expected | Passed, scripted |
| Watchlist and Pass | Ask for a milestone or a reason | As expected | Passed, scripted |
| Only Approve makes a lead | Others stay out of the pipeline | As expected | Passed, scripted |
| Return from a company | Filters and position kept | As expected | Passed, scripted |
| Audit trail | Who, when, before, after, reason, outcome. Undo adds an entry | As expected. Private text shows its length only | Passed, scripted |

## Compare, questions and mandate

| Test | Expected | Actual | Status |
|---|---|---|---|
| Open Compare directly | A start, not an empty page | As expected | Passed, scripted |
| Find by name, founder | Found | Found | Passed, scripted |
| Two saved companies and one outside | Side by side, with sources | As expected | Passed, scripted |
| Unclear name | Asks which one | As expected | Passed, scripted |
| One lookup fails | Other columns stay | As expected | Passed, scripted |
| Add the outside company twice | One record, undecided | As expected | Passed, scripted |
| Export | Sources in, private text out | As expected | Passed, scripted |
| India to Global, Global to India | Companies with a link, saved to history | As expected | Passed, scripted |
| Workspace question on past decisions | Uses notes, no web search | As expected | Passed, scripted |
| Private text in a web question | Never included | None found in any request | Passed, scripted |
| Real web answers in Compare | Company saved with sources | As expected | Passed, live |
| Real web answers in Ask | Useful, sourced | Needs a signed-in person | Not tested |
| Mandate: totals, preview, versions, restore | 100% enforced, past scores kept | As expected | Passed, scripted |
| Keep old scores, or rescore | None move, or all move with history kept | As expected | Passed, scripted |

## Excel, guide, design and package

| Test | Expected | Actual | Status |
|---|---|---|---|
| Excel file of a run | Eight sheets, totals match the workspace, no private text, partial run stated | As expected | Passed, scripted and file |
| Upload to Google Drive | File in the chosen folder | No connector in the test account | Blocked by permissions |
| Upload skipped | Run finishes, reason shown, file can be downloaded | As expected | Passed, live and scripted |
| Google Sheets and Notion | Records move | Not connected in the test account | Blocked by permissions |
| Guide links | All open a screen | All of them | Passed, scripted |
| Contrast | Text 4.5 to 1, controls 3 to 1 | Lowest text 6.0 to 1, at 1366, 820 and 390 pixels wide | Passed, file |
| 1366 by 768 | Controls and first table on the first screen | As expected | Passed, file |
| Phone app and a second device | Works | A narrow window showed no overflow | Not tested |
| 2,000 companies | Opens | About four seconds | Passed, scripted |
| Upgrade from 3.1 | Every record stays | Identical records before and after in a sample workspace. 60 of 60 records restored from an older backup | Passed, live and scripted |
| Fresh setup from the installer | Defaults saved, page opens empty | As expected | Passed, scripted |
| Installing through Claude's upload screen | Deal Discovery Agent under Your plugins | Needs a signed-in person | Not tested |
| Another person's account | Works | | Not tested |
| Links in the guides | None broken in a clean copy | None | Passed, file |
| Private details in both ZIPs | None | None found, nested files and pictures included | Passed, file |
| Both copies of the installer | Identical | Identical | Passed, file |

## Kept from earlier versions

Connected Artifacts, meeting intake, the digest, exports and backup were run again on this version with scripted answers and passed. Reading from and writing to another real artifact was last tested live on version 3.0.

The [tests in this package](tests/README.md) can be run by anyone.

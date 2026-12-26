# Troubleshooting

## Installing

**You see Customize and not Plugins.** Some accounts still have the earlier menu. Select **Customize → Skills → + → + Create skill → Upload a skill**, then choose `Deal-Discovery-Agent-Claude-Skill.zip`.

**There is no upload button, or it is greyed out.**

- On your own plan: open **Settings → Capabilities** and turn on **Code execution and file creation**. It may be called **Create and edit files**.
- On a Team or Enterprise plan: an owner turns on code execution and skills in **Organization settings → Plugins & skills → Policy**. An owner can also stop members from adding their own skills. Ask yours to allow it.

**Claude refuses the file.** Check that you chose `Deal-Discovery-Agent-Claude-Skill.zip`, still zipped. The project ZIP from **Code → Download ZIP** cannot be installed. If the file is only a few kilobytes, you saved a web page: open the file on GitHub again and select **Download raw file**.

Checked on 26 December 2026 against Anthropic's [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) and [How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).

## Using Deal Discovery Agent

| Problem | What to do |
|---|---|
| Claude does not know Deal Discovery Agent | Check that the skill is on, then say "Use the Deal Discovery Agent skill. Set up Deal Discovery Agent and open Explore Demo." |
| Setup says it cannot create a workspace | Artifacts with storage need a paid plan, and a work account's administrator may have turned artifacts or code execution off |
| The page says "Your data cannot be reached" | Sign in and open it on claude.ai or in the desktop app |
| "1 change not saved" | Press Try again in the red bar. Do not clear your browser before that |
| "May be out of date" | The connection is slow. The page keeps trying |
| Claude made a second workspace | Give it the link of the right one, and delete the other yourself |
| A run finished but the page looks the same | Reload it. Then look at Research, Run history. No new line means that nothing was saved |
| Research shows a different value from mine | That is by design. Choose "Keep mine" or "use the research" |
| A PDF cannot be read on the page | It may be scanned. Attach it in a chat and say "Add this to Deal Discovery Agent" |
| Export does not start | Accept the download question. Try Chrome or the desktop app |
| The same company twice | Open the newer one and choose Duplicate |
| A source says Restricted | It needs a sign-in or subscription. Deal Discovery Agent does not go around it. If you have access, import what you may use yourself |
| A source says Could not be opened | Open the source, check the address under Edit, then choose Test |
| A run did not use my source | Check that it is On and covers the sector of that run. A run reads only a part of the list, which you can raise. New ones of yours come first |
| A source is Waiting to sync | It is not saved yet. Choose Save now. Runs use it only after that |
| The final conclusion says Needs review | One of the views or the research changed since. Combine again, or edit and save. The old version stays |
| A schedule says Needs activation | Choose Activate, and allow "Claude Code Remote" when Claude asks. The reason stands under the schedule. A work account may block it |
| A schedule says Unsupported interval | Claude's scheduler works by the clock. Choose 1, 2, 3, 4, 6, 8 or 12 hours, or days or weeks |
| A run says Failed | Read the reason in Run history, then choose Try again or Resume research. If it waits for approval, open the task under Scheduled in Claude and check its permissions |
| A run says Awaiting Authorisation | Choose Try again, and allow "Claude Code Remote" when Claude asks. Or choose Run on this page, which needs no scheduler |
| A run says Partially Completed | Results are saved. The reason says what is missing. Choose Resume research |
| "This call is not tied to a session" | An error of version 4. Update to version 5 |
| A run continues on this page although I chose Start run | The cloud did not take it. Run history shows the reason. Keep the page open |
| A run was missed | Schedules lists it. Choose Run once now |
| Upload skipped | The reason stands next to it. Download the file in Run history. Then turn on the Google Drive connector and choose Check access |
| An area was not searched | The run is not complete yet, or a search failed. Choose Resume research, raise the number of searches, or choose fewer areas |
| Ask, Run on this page or Read with Claude does nothing | Allow the page to use Claude when it asks. Your usage limit also applies |
| A connection stays at Reference only | It needs a test. Press Test Connection and wait a few minutes |
| A connection says Failed, no readable data | That artifact keeps no database. Use a changes file, or keep it as a reference |
| The demo shows other numbers than expected | Press Reset Demo and follow the steps in order |
| I am in the demo and miss my own data | Select **Live** at the top. Your own data was not changed |
| My sample edits in the demo are gone | They are kept in one browser only. If that browser was cleared, the original example opens and a message says so |
| Test or Sync is turned off, or a run says Simulated | You are in the demo. Select **Live** at the top |

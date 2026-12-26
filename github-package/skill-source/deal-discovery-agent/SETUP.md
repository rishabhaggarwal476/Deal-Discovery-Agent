# Connections and schedules

All optional. Set up the workspace and do one run first.

## Google Drive, Notion and Google Sheets

1. In claude.ai/plugins, connect the ones you use. Sign in yourself and choose what Claude may reach. On a work account, an owner may have to turn a connector on.
2. In the workspace, open Settings. Paste the Drive folder under Google Drive, and the Notion or sheet link under General settings.
3. For Drive, choose Check access. In a chat, say "Sync my Notion" or "Copy my data to Google Sheets".

The sheet is a one-way copy. The workspace stays the record.

## Another Claude artifact

In the workspace: Settings, Connected Artifacts, + Connect Artifact. Paste a name and link, then press Test Connection. New connections are read only.

## Runs and schedules

On the page, choose **Run Scout** or **Schedule**. The first time, Claude asks whether the page may use "Claude Code Remote", which is Claude's own scheduler. Allow it. There is nothing to copy and no ID to enter.

- **Start run** opens a Claude session in the cloud. You can close the page.
- If the cloud cannot take the run, it goes on **on this page** by itself. Keep the page open. Run history says why.
- Long runs are split into batches. The next batch starts by itself, or choose **Resume research**.

You can have several schedules at once, each with its own kind of run, interval, time and coverage. A schedule says **Active** only after Claude's scheduler has confirmed it. It then runs while the page is closed. Needs a paid plan, and each run uses your allowance.

**If it says "Needs activation":** turn it on and read the reason under its name. If this view cannot reach the scheduler, open the workspace on claude.ai and try there. If your organisation blocks it, an owner has to allow it.

**If a run waits for approval:** open the task under Scheduled in Claude and check its permissions.

Other repeating work can still be asked for in a chat. Replace LINK with your workspace link:

| Task | Text |
|---|---|
| Weekly connections | Every Friday at 5:13 AM India time: use the Deal Discovery Agent skill and sync the weekly connections on my workspace LINK. Send only packages I approved. Do not record any decision. |
| Weekly digest | Every Monday at 7:43 AM India time: use the Deal Discovery Agent skill, write the weekly digest from my workspace LINK and save it there. Do not send it to anyone. |

## Sharing

The workspace is private. If you share it, everyone who can open it can read all of it, including notes and pass reasons. A Contributor can also change records; only you and Editors can approve. Each saved change shows who made it.

## Update Deal Discovery Agent

1. In the workspace, open Export and backup and download a full backup.
2. Upload the new skill.
3. Say "Update my Deal Discovery Agent workspace to the new version."

The page changes. Your companies, decisions, notes and connections stay. Schedules you made in Claude before stay as they are: pause them before you make the same one on the page.

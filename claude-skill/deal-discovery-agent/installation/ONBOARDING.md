# Set up Deal Discovery Agent

Under ten minutes. Use plain words. Ask at most the two questions below, together.

**"Set up Deal Discovery Agent and open Explore Demo."** The user has chosen. Skip step 2: check, create the page, then do step 4a. Do not ask for a workbook, a connection or a mandate. If a Deal Discovery Agent page already exists, do not make another; open the demo in it.

## 1. Check

Look for an artifact titled "Deal Discovery Agent", or "DealScout" from before version 5. If there is one, open it and ask before making another. You need a tool that publishes artifacts and one that writes to an artifact's database. Without them, say that this account cannot hold a saved workspace, and why. Then offer the demo page as a file, or file mode in `references/google-sheets-sync.md`.

## 2. Ask

**Explore Demo, or Set Up My Own Agent?** Both use the same page. The demo is dated 23 December 2026, needs no connection and stays in the browser. It never touches the workspace.

**Keep the recommended defaults?** India; pre-seed to Series A; healthcare 45%, enterprise AI 25%, DeepTech 30%. The user can give changes, a fund name or an existing tracker to import. If the user already said "use recommended defaults", do not ask.

## 3. Create the page

Publish `installation/Deal-Discovery-Agent-Workspace.html` **exactly as it is**, as `index.html`, titled **Deal Discovery Agent**, icon "chart". Do not rewrite it. Keep it private. Declare:

```json
{"db": {}, "downloads": {}, "user": {"scopes": ["profile"]}, "sample": {"webSearch": true},
 "mcp": {"servers": [{"server": "Claude Code Remote", "tools": ["create_trigger", "fire_trigger", "update_trigger", "delete_trigger", "list_triggers", "list_environments"]}]}}
```

If the publishing tool accepts only empty settings, publish with `{"db": {}, "downloads": {}, "user": {}}`, then declare the full set. If `mcp` or its server is refused, leave it out: schedules then show "Needs activation", and Run Scout works on the page itself while it stays open.

`mcp` lets the page ask Claude's own scheduler for a run or a schedule. The user allows it the first time.

Then add a copy of these instructions for scheduled sessions: `python scripts/deal_discovery_runs.py bundle bundle.json`, and publish it to the same artifact as `agent/bundle.json`. It holds no user data. Then merge the artifact's link into `settings/main` as `workspaceUrl`. **Background runs and schedules need that link.** Every user's page then makes its own tasks, in that user's own account. Nothing from another account is stored in the page or the skill.

## 4a. Explore Demo

Open the demo as described below and give the link. The user then chooses **Verify in five minutes** in the strip at the top. The page shows each expected result beside the actual one. Offer to walk through it: verify a source, recompute a score, record a Pass, approve a lead, reconcile a connected referral, apply the second batch twice, export and make the digest. `demo/expected-results.json` holds the answers, worked out by `demo/check_demo.py`, which shares no code with Deal Discovery Agent. **Reset Demo** asks first, then restores the example only.

**Demo | Live** at the top switches between the two at any time, and **Resume Demo** stays at the bottom of the menu. Live returns to the user's own screen, or to the first-use choice if there is no workspace yet.

### Open the demo from a chat

1. Find the Deal Discovery Agent artifact. If there is none, create it (step 3).
2. Write `requests/open-demo` in its database: `{"type": "open-demo", "status": "open", "at": "<now, UTC>"}`. If it exists, use its version. The page opens the demo when it next loads, or at once if it is open, and marks the note as done.
3. Open the artifact, or give its link. Say that **Demo** at the top of the page does the same.

This note is the only thing written. If it cannot be written, give the link and name the button. Without artifacts, send `installation/Deal-Discovery-Agent-Workspace.html` as a file: it opens in a browser, and **Explore Demo** works there.

You cannot press these buttons for the user, because the demo lives in their browser. Never copy demo records into a real workspace.

## 4b. Set Up My Own Agent

The user can press **Use Recommended Defaults**, or you can do it:

1. Write, read back and delete `requests/setup-check`. If it fails, stop and say so.
2. `python scripts/deal_discovery_store.py start OUT --link "workspace link" --fund "fund name"`, then save every batch in `OUT/plan.json`. Edit the settings file first if the mandate changed.
3. Merge `setupAt` (now, UTC) into `settings/main`.

If the page did it, only `workspaceUrl` is left to merge. An existing tracker: `references/google-sheets-sync.md` or `references/subscription-imports.md`, and show the user what will be imported first.

Then follow the five steps on the page's **Setup steps** screen: private workspace; storage; mandate and scoring; a company, referral or connected artifact; first run, one decision and the digest.

## 5. Tell the user

- **What is saved:** companies, research sources, scores, decisions, conclusions, notes, meetings and connections.
- **Where:** in the workspace's own database, in their Claude account. **Data and sync** on the page shows the last save, pending edits and refresh time.
- **How to refresh:** say "Refresh Deal Discovery Agent". Saved changes appear on the open page by themselves.
- **Private:** until they share it.

## 6. Offer only as needed

- Connected Artifacts: `references/connected-artifacts.md`
- Google Drive, Notion or a Google Sheets copy
- A schedule, after the first run worked: **Schedule** on the page

## Updating later

An older workspace called DealScout is updated in place: same link, same data. Change its title to Deal Discovery Agent. Schedules made before version 5 keep working. To give them the new name and instructions, open Schedules and choose **Check with scheduler**.

1. Suggest a backup first: **Export and backup**, Download full backup.
2. Read what the artifact declares. Declare the full set of step 3, so that a new page finds what it needs.
3. Publish the new page **and** a new `agent/bundle.json` to the **same** artifact. Name only these two files, so that everything else stays. The database stays: companies, decisions, notes, views, connections and history.
4. Check that `workspaceUrl` in `settings/main` holds the link. Count the companies before and after.
5. Leave existing Claude schedules as they are and list them for the user. A schedule made on the new page would run beside an old one, so ask which to keep.

Nothing has to be converted. Newer versions add collections and leave the old ones as they are.

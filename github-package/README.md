# Deal Discovery Agent

Deal Discovery Agent is a sourcing analyst inside Claude. It finds early-stage companies in healthcare, enterprise AI and DeepTech, checks the facts, scores them and keeps your decisions in one private page.

![Deal Discovery Agent overview, showing the demo](screenshots/overview.png)

**Each week:** choose **Run Scout** or let a schedule do it → decide in the table → compare the close calls → share the digest.

[Download the installer](Deal-Discovery-Agent-Claude-Skill.zip) · [Quick start](#quick-start) · [Sample digest](demo/sample-weekly-digest.md) · [Sample Excel file](examples/Sample-Run-Export.xlsx) · [Help](docs/TROUBLESHOOTING.md)

## Quick start

About five minutes. No files of your own and no other accounts needed.

1. **Download the installer.** Open [Deal-Discovery-Agent-Claude-Skill.zip](Deal-Discovery-Agent-Claude-Skill.zip) and select **Download raw file** (the download icon). Keep it zipped. Do not use **Code → Download ZIP**: that is the whole project, and Claude cannot install it.
2. **Open Plugins.** Go to [claude.ai/plugins](https://claude.ai/plugins), or select **Plugins** in the Claude sidebar.
3. **Upload it.** Select **Add → Upload plugin** and choose `Deal-Discovery-Agent-Claude-Skill.zip`.
4. **Check it.** Deal Discovery Agent appears under **Your plugins**. Make sure it is on.
5. **Start.** In a new Claude chat, enter:

```text
Set up Deal Discovery Agent and open Explore Demo.
```

A page called Deal Discovery Agent opens with five example companies. When you are ready for your own, select **Live** at the top, then **Use Recommended Defaults**, and choose **Run first scout**.

*Install steps checked against Anthropic's [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) on 26 December 2026. Still see **Customize**, or no upload button? See [Installing](docs/TROUBLESHOOTING.md#installing).*

**What you need:** a Claude plan with artifact storage (Pro, Max, Ultra, Team or Enterprise) for your own workspace.

## Demo and Live

**Demo | Live** at the top of the page switches between the sample and your own workspace. Each keeps its own screen, filters and edits. After your first visit, **Resume Demo** also stays at the bottom of the menu. **Reset Demo** asks first, and restores only the example.

You can also enter **Open Deal Discovery Agent demo** in a Claude chat. To look without installing, download [Deal-Discovery-Agent-Demo.html](demo/Deal-Discovery-Agent-Demo.html) and open it in a browser.

The demo has three real companies with dated public sources and two fictional ones. Its notes and decisions are invented. Runs and schedules in it are simulated, and it sends nothing.

## A walkthrough for reviewers

About ten minutes, all in the demo.

1. **Overview.** Four numbers, then the companies waiting for you. Change **My decision** in a row.
2. **Trace a score.** Open Cosine Robots, then **Score** and **Sources**.
3. **Pass** on Lumora Photonics. It asks for a reason and what would change your mind.
4. **Compare.** Add both companies, then **Research external company** and enter "Lumen".
5. **Schedule.** Every 2 days, 2:00 AM, focus more on robotics and semiconductors. Read the three dates.
6. **Activity.** Every step you just took is there.
7. **Settings, Verify in five minutes.** Expected results sit next to the actual ones. They come from [a separate script](demo/check_demo.py). Details: [score check](demo/score-check.md), [sources](demo/source-evidence.md), [second batch](demo/second-run/README.md).

![A company preview, shown on hover](screenshots/preview.png)

![Three companies side by side, one from outside the database](screenshots/compare.png)

## Everyday tasks

| To | Do this |
|---|---|
| Find companies | **Run Scout**. Choose a Quick, General or Deep Run and the areas, then **Start run** |
| Repeat it | **Schedule**. Have as many as you like: General every 2 days, Deep every Sunday, one sector every Wednesday |
| See how complete a run was | **Research, Run history, Coverage**. Click a number to see what is behind it |
| Finish a run that broke off | **Resume research** in Run history |
| Look behind a number | Click it. Names, scores, chart bars and table values open what stands behind them. Rest the pointer on anything for a short description |
| Decide | Change **My decision** in any table or on the company page |
| Ask something | **Ask Agent**: your own workspace, or the public web from India to Global and back |
| Add a research source | **Research, Research sources, Add Research Source**. Name and address, then **Save & enable** |
| Compare | **Compare**, **Add company** or **Research external company** |
| Change what you look for | **Settings, Investment mandate**. Preview the effect, then save. Earlier versions can be restored |
| See who changed what | **Activity** |
| Connect another artifact | **Settings, Connected Artifacts** |
| Learn the rest | **Guide**, in the page |

![A schedule with its next three dates](screenshots/schedule.png)

## Quick, General and Deep Runs

| | Quick | General | Deep |
|---|---|---|---|
| Searches | 30 | 100 | 250 |
| Looks back | 3 days | 7 days | 30 days |
| Best for | Funding and big news | Regular discovery | Companies that news misses: grant winners, spin-outs, patent holders, stealth founders |
| Suggested rhythm | When you need it | Every 2 days | Every week |

You can change every number under **Settings, Investment mandate, Advanced research settings**, or for one run or schedule only.

**Batches.** Claude allows about 100 web calls in one background session, searches and opened pages together. Longer runs are split into batches of 50 searches, each saved and continued by itself. A Deep Run takes about five.

**Coverage.** Searches, pages, sources and companies are counted apart. A source counts only if a page of it was read. A run is **Completed** when its searches are done, or an area gave nothing new, *and* it reached its minimum of sources and areas. Running out of searches is **Partially Completed**, with the reason and a **Resume research** button.

![What a run covered](screenshots/coverage.png)

## Your research sources

Every run reads one list: **Research, Research sources**. It starts with 313 built-in sources, [listed here](skill-source/deal-discovery-agent/references/source-registry.md). A listing is not a promise of access. Most say **Not checked yet** until a run or a test has read a page.

1. **Add one.** Choose **Add Research Source**, enter a name and an address, then **Save & enable**. **Save & search now** looks for companies in it at once.
2. **See whether a run used it.** Under **Which sources did runs use?**, choose **See each source**. The last run you started and the last scheduled run are shown apart. Or open the source: it lists each run, the pages read and the companies found.
3. **Read the result.** *Nothing relevant* means pages were read. *Failed* means none could be. *Restricted* means it needs a sign-in, which Deal Discovery Agent does not go around. *Left for a later run* means it was not tried: a General Run aims for a fifth of the sources that fit, a Deep Run for 40%, those not checked for longest first.

![The list of research sources](screenshots/research-sources.png)

## Three conclusions in Compare

1. Put two or more companies side by side and choose **Write conclusion**.
2. Write your own assessment and choose **Save my view**.
3. Choose **Combine both views**, edit the result, then **Save final conclusion**.

Each is kept on its own with every version, and comes back when you open the saved comparison. Nothing here changes a score or a decision. A shareable export leaves out your view and the final conclusion.

![My conclusion and the final conclusion](screenshots/conclusions.png)

## Runs, schedules and Google Drive

- **Runs and schedules** use Claude's own scheduler and your plan's allowance. Claude asks once whether the page may use "Claude Code Remote". There is nothing to copy and no ID to enter: the page finds your own workspace and account. If the cloud cannot take a run, it goes on in the page while you keep it open. A schedule says **Active** only after the scheduler has confirmed it, and then works while the page is closed. If the scheduler cannot be reached, it says **Needs activation** and why.
- **Intervals:** 1, 2, 3, 4, 6, 8 or 12 hours, or any number of days, weeks or months. A long run wakes again each hour until it is complete.
- **Google Drive** is optional. It needs the Google Drive connector in Claude and a folder link. If an upload fails, the run still counts and you download the Excel file from **Run history**.

An [inactive example schedule](examples/example-schedule.json) shows what is stored.

## Already using DealScout or an earlier version?

1. In your workspace, open **Export and backup** and download a full backup.
2. Install the new version as in the Quick start. If **DealScout** is still listed under **Your plugins**, turn it off, so that only one of them answers.
3. In a Claude chat, enter "Update my Deal Discovery Agent workspace to the new version."

The same page is updated in place. Companies, decisions, notes, views and connections stay. Schedules made on the page keep running. **Check with scheduler**, under **Research, Schedules**, gives them the new name and instructions. Pause a schedule that you had made yourself in a chat before you make the same one on the page.

## Good to know

- **Your decisions are yours.** Research never approves, passes or contacts anyone.
- **Your page is private** until you share it. The data sits in the page's own database, in your Claude account.
- **Public research has gaps.** Run history shows what was searched and what was not.
- **Scores help you choose what to read.** They are not investment advice.

## More

[What was tested](RELEASE-CHECKS.md) · [Changes](CHANGELOG.md) · [Connections and setup](docs/INTEGRATIONS.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Privacy](docs/PRIVACY.md) · [Limits](skill-source/deal-discovery-agent/LIMITATIONS.md) · [Tests](tests/README.md) · [Clean tracker](templates/Deal-Discovery-Agent-Tracker.xlsx) · [Example tracker](demo/Deal-Discovery-Agent-Tracker-Demo.xlsx)

**Licence:** none chosen yet. The owner must add one before others can safely copy or change this work. The page includes the Inter typeface, under the [SIL Open Font License 1.1](artifact-source/fonts/LICENSE-Inter.txt).

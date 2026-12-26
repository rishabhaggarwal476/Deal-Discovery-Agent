# Page source

For people who change the page. Investors do not need this folder.

The page is one HTML file, `../skill-source/deal-discovery-agent/installation/Deal-Discovery-Agent-Workspace.html`, built from the parts here: `a.html` (frame), `theme.css` (design), `fonts/inter.css` (Inter, a subset, under the SIL Open Font License), `b.js` (data and scoring), `c.js` (tables and company page), `d.js` (screens), `f.js` (merging and Connected Artifacts), `g.js` (demo and first use), `h.js` (runs, schedules, Drive, mandate), `i.js` (menu, audit trail, Compare, Ask, Guide), `j.js` (click-through and hover descriptions), `k.js` (research sources, the three conclusions), `l.js` (kinds of run, batches, coverage, starting and resuming), `e.js` (digest, exports, backup).

`python3 build.py` puts them together with the default settings, the source list and demo records.

To recreate the workspace, publish the file as a Claude artifact with the settings listed in `../skill-source/deal-discovery-agent/installation/ONBOARDING.md`.

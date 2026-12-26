# Notion

Needs the Notion connector in the user's own Claude account. If it is missing, ask the user to paste or attach the meeting notes; everything else works the same.

## "Sync my latest Notion meetings with Deal Discovery Agent"

1. Read the Notion link in `settings/main`. If it is empty, ask which database holds meetings, then save the answer.
2. Read only that database. Do not search the rest of the workspace.
3. Take meetings changed since the latest one in `meetings`.
4. Skip any page whose ID is already recorded, unless it was edited since.
5. Leave out meetings that are not about a company. Name them so the user can correct you.
6. Follow `meeting-intelligence.md` for each one. Put the page link in `link` and the page ID in `sourceItem`.
7. Report: read, added, updated, skipped.

Do not write to Notion unless asked.

## Useful Notion fields

Company, date, participants, notes, follow-up date. Free text works too.

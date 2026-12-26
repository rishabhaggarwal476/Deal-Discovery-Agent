# Google Sheets: an optional copy

The workspace database is the source of truth. A Google Sheet is a copy for colleagues who prefer one.

## Make or refresh the copy

1. Read `companies` and `reviews` from the workspace.
2. `python scripts/deal_discovery_store.py export STATE Deal-Discovery-Agent-copy.xlsx templates/Deal_Discovery_Master.xlsx`
3. With the Google Sheets connector, update the sheet linked in settings. Without it, give the user the file, or point them to Export data in the workspace.

The copy goes one way. Changes made in the sheet do not come back by themselves. If the user edited it, read the sheet, show the differences and apply only the ones they confirm.

## Start from an existing Deal Discovery Agent workbook

`python scripts/deal_discovery_store.py import-workbook BOOK.xlsx OUT`, then save the batches in `OUT/plan.json`. It also prints decisions found in the workbook. Show them, and record only those the user confirms.

Start from another spreadsheet: read it, map its columns, and use the normal merge.

## File mode

Only if no artifact tool with a database exists in this conversation: keep the records in `templates/Deal_Discovery_Master.xlsx` with `scripts/deal_discovery_workbook.py` (run it without arguments for help), and say plainly that changes are then kept in the file and not in a living workspace.

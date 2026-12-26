# Tests

| File | Checks | Needs |
|---|---|---|
| [test_rules.py](test_rules.py) | Search allocation, schedule dates, one run for each planned time, Excel file | Python 3.9, openpyxl |
| [test_sources.py](test_sources.py) | Research sources: which ones a run checks, what counts as read, pause, upgrade | Python 3.9 |
| [test_batches.py](test_batches.py) | Kinds of run, batches, resuming after a break, coverage, several schedules | Python 3.9 |
| [test_page.py](test_page.py) | The demo page, by clicking through it | Python, Playwright with Chromium |
| [check_demo.py](../demo/check_demo.py) | The demo's expected results | Python |

From the main folder: `python3 tests/test_rules.py`, `python3 tests/test_sources.py`, `python3 tests/test_batches.py` and `python3 tests/test_page.py`. They use no account and send nothing.

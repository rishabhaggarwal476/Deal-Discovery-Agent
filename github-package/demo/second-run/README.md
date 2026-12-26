# Second batch

[batch.json](batch.json) holds changes about fictional companies only. In the demo, choose **Verify in five minutes**, then **Apply second batch** twice.

| Item in the batch | Expected |
|---|---|
| A new company, Kelvara Robotics | Added once. 6 companies in total |
| "LMR Photonics Pvt Ltd", another name for Lumora Photonics | Joins the same record |
| A second report of the ₹9 crore round | Still 1 round and ₹9 crore |
| Location corrected from Pune to Bengaluru | Changed. The old value stays in History |
| First paid order | Flags the Pass for another look. The decision stays Pass |

First run: 1 new, 1 updated, 0 unchanged. Repeat: 0 new, 0 updated, 2 unchanged.

[expected-results.json](expected-results.json) was made by [check_demo.py](../check_demo.py) from [demo-records.json](../demo-records.json): `python3 check_demo.py demo-records.json`.

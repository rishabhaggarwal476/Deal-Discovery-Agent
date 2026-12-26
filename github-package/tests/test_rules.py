"""Checks the rules behind runs and schedules. Needs Python 3.9 and openpyxl. Run: python3 tests/test_rules.py"""
import json, os, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); S = os.path.join(R, "skill-source", "deal-discovery-agent"); sys.path.insert(0, os.path.join(S, "scripts")); sys.dont_write_bytecode = True
import deal_discovery_runs as H
from openpyxl import load_workbook
ok = []
def T(name, cond, got=""): ok.append(bool(cond)); print("PASS" if cond else "FAIL", name, "" if cond else got)
D = json.load(open(os.path.join(S, "installation", "Default-Configuration.json"), encoding="utf-8")); s = D["settings"]; TH = {x["id"]: x for x in D["themes"]}
q = lambda p: {x["short"]: x["q"] for x in p["sectors"]}
p = H.allot({"mode": "all", "budget": 40}, s, TH); T("All sectors: 18, 10 and 12 of 40 searches", q(p) == {"Healthcare": 18, "Enterprise AI": 10, "DeepTech": 12}, q(p))
A = ["u:Robotics and automation", "u:Semiconductors"]; m = H.allot({"mode": "more", "areas": A, "budget": 40}, s, TH); a, b = ({u["k"]: u["pct"] for u in x["units"]} for x in (p, m))
T("Focus more: the two areas get twice the share of their neighbours", all(abs(b[k] - 2 * b["u:Space technology"]) < .2 for k in A), b); T("Focus more: every sector is still searched, total unchanged", min(q(m).values()) >= 2 and sum(q(m).values()) == 40, q(m))
T("Focus more: too few searches is refused", not H.allot({"mode": "more", "areas": A, "budget": 5}, s, TH)["ok"]); o = H.allot({"mode": "only", "areas": A + A, "budget": 20}, s, TH); T("Only selected: nothing else, nothing twice", {u["k"] for u in o["units"] if u["q"]} == set(A) and sum(u["q"] for u in o["units"]) == 20)
sch = dict(name="Example", start="2027-01-29", time="02:00", tz="Asia/Kolkata", n=2, unit="days", days=[], end="", follow="mandate", state="active", xlsx=True, drive="", scope=dict(mode="more", areas=A, budget=40)); ist = lambda t: (t + timedelta(hours=5, minutes=30)).strftime("%d %b %H:%M"); U = lambda *x: datetime(*x, tzinfo=timezone.utc)
T("Every 2 days at 2:00 AM IST across a month end", [ist(t) for t in H.occurrences(sch, U(2027, 1, 28), U(2027, 2, 4))] == ["29 Jan 02:00", "31 Jan 02:00", "02 Feb 02:00", "04 Feb 02:00"][:4], [ist(t) for t in H.occurrences(sch, U(2027, 1, 28), U(2027, 2, 4))])
T("Every 6 hours", [ist(t) for t in H.occurrences({**sch, "unit": "hours", "n": 6}, U(2027, 1, 28, 20), U(2027, 1, 29, 15))] == ["29 Jan 02:00", "29 Jan 08:00", "29 Jan 14:00", "29 Jan 20:00"])
T("Every 2 weeks on Tuesday and Friday", [ist(t)[:6] for t in H.occurrences({**sch, "start": "2027-01-05", "unit": "weeks", "days": [2, 5]}, U(2027, 1, 1), U(2027, 1, 31))] == ["05 Jan", "08 Jan", "19 Jan", "22 Jan"])
with tempfile.TemporaryDirectory() as d:
    def save(c, x): json.dump([{"id": i, "data": v, "version": 1} for i, v in x.items()], open(f"{d}/{c}.json", "w"))
    save("settings", {"main": s}); save("themes", TH); save("schedules", {"SCH-1": sch}); demo = json.load(open(os.path.join(S, "demo", "demo-records.json"), encoding="utf-8"))["records"]; C = {k[10:]: v for k, v in demo.items() if k.startswith("companies/")}; save("companies", C); save("reviews", {"DEMO-0004": {"decision": "Pass", "opinion": "PRIVATE TEXT"}})
    due = lambda *t: H.due(d, "SCH-1", U(*t)); T("A wake-up on a day without a run stops", not due(2027, 1, 29, 20, 31)["due"]); x = due(2027, 1, 30, 20, 31); T("A wake-up on a run day is due once, with its planned time in the ID", x["due"] and x["job"] == "RUN-SCH-1-202701302030", x)
    save("jobs", {x["job"]: {"type": "full", "status": "done", "at": "2027-01-30T20:31:00Z"}}); T("The same planned time is not run twice", not due(2027, 1, 30, 20, 40)["due"])
    new = "DEMO-0005"; save("runs", {x["job"]: {"date": "2027-01-31", "finished": "2027-01-30T20:55:00Z", "type": "Sourcing", "counts": {"discovered": 2}, "sourceLog": [{"id": "x", "n": "Example Gazette", "result": "none", "pages": [], "ids": []}], "areas": [{"n": "Semiconductors", "sec": "DeepTech and Industrial", "planned": 2, "searches": 0, "status": "Not searched: search failed"}], "changes": [{"id": new, "name": C[new]["name"], "kind": "new", "text": ""}]}})
    r = subprocess.run([sys.executable, "-B", os.path.join(S, "scripts", "deal_discovery_runs.py"), "excel", d, "--job", x["job"], d], capture_output=True, text=True); w = load_workbook(r.stdout.strip()); t = str([list(z) for y in w for z in y.iter_rows(values_only=True)])
    T("Workbook: name, eight sheets, every company, partial run stated, no private text", os.path.basename(r.stdout.strip()) == f"Deal-Discovery-Agent_2027-01-31_0225_{x['job']}.xlsx" and len(w.sheetnames) == 8 and w["Tracker"].max_row == len(C) + 1 and "Partial" in t and "PRIVATE" not in t, r.stdout + r.stderr)
print(sum(ok), "of", len(ok), "passed"); sys.exit(not all(ok))

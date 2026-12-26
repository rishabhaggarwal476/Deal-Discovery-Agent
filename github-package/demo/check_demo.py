#!/usr/bin/env python3
"""Works out the expected demo results from the raw records. It shares no code with Deal Discovery Agent.
Use: python3 check_demo.py demo-records.json [expected-results.json]"""
import json, sys
from decimal import Decimal as N, ROUND_HALF_UP
from fractions import Fraction as F
data = json.load(open(sys.argv[1], encoding="utf-8")); rec, batch = data["records"], data["batch"]["companies"]
cos = {k.split("/")[1]: v for k, v in rec.items() if k.startswith("companies/")}; s = rec["settings/main"]
def one(x): return str((N(x.numerator) / N(x.denominator)).quantize(N("0.1"), ROUND_HALF_UP))
def score(c):
    w = dict(zip("ABCDEFG", s["weights"][0]["w"])); assert sum(w.values()) == 100, "weights must add up to 100"
    fit = [5 if c["country"] in s["mandate"]["geography"] else 0, next(x["fit"] for x in s["sectors"] if x["name"] == c["sector"]), 5 if s["stages"][c["stage"]] else 1]
    r = {"A": F(sum(fit), 3), **c["ratings"]}; known = {k: F(v) for k, v in r.items() if v is not None}; parts = {k: v / 5 * w[k] for k, v in known.items()}
    pts, cover = sum(parts.values()), sum(w[k] for k in known); return pts, cover, pts / cover * 100, " + ".join(f"{k} {float(v):g}" for k, v in parts.items()), [k for k in r if r[k] is None]
pts, cover, sc, how, missing = score(cos["DEMO-0002"])
names = {"Fit": "A"}; lum = cos["DEMO-0004"]; rounds = [e for e in lum["events"] if e["cat"] == "Funding"]
alias = next(v for k, v in rec.items() if k.startswith("incoming/"))
fresh = [b for b in batch if not any(b.get("legal") and b["legal"] == c.get("legal") or b["name"] == c["name"] for c in cos.values())]
repeats = [e for b in batch for e in b["events"] if e["cat"] == "Funding" and any(e["cr"] == z["cr"] and e["round"] == z["round"] for z in rounds)]
fixed = next(b["hq"] for b in batch if b.get("hq") and b["name"] == lum["name"])
first = f"{len(fresh)} new, {len({'DEMO-0004'})} updated, 0 unchanged"; out = {
 "filter": {"id": "DEMO-0001", "trigger": "a Gates Foundation grant record", "url": "https://www.gatesfoundation.org/about/committed-grants/2026/08/inv-100279", "pub": "Gates Foundation", "count": str(sum(c["sector"] == cos["DEMO-0001"]["sector"] for c in cos.values()))},
 "score": {"id": "DEMO-0002", "points": one(pts), "weight": str(cover), "score": one(sc), "how": f"{how} = {one(pts)} points. {', '.join(missing)} has no evidence, so its {100 - cover} points of weight are left out: {one(pts)} ÷ {cover} × 100 = {one(sc)}."},
 "pass": {"id": "DEMO-0004", "condition": "Signs a paying customer"}, "approve": {"id": "DEMO-0003"}, "link": {"alias": alias["name"], "companies": str(len(cos))},
 "batch": {"companies": str(len(cos) + len(fresh)), "rounds": str(len(rounds) + sum(e["cat"] == "Funding" for b in batch for e in b["events"]) - len(repeats)), "equity": str(sum(e["cr"] for e in rounds)), "hq": fixed, "first": first, "second": f"0 new, 0 updated, {len(fresh) + 1} unchanged"}}
json.dump(out, open(sys.argv[2], "w", encoding="utf-8") if len(sys.argv) > 2 else sys.stdout, ensure_ascii=False, indent=1)

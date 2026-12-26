#!/usr/bin/env python3
"""The research sources every run uses. Claude runs this; the investor never does.

  list STATE                                       every source as it stands now: built-in list, the investor's changes, last results
  plan STATE [--budget N] [--sectors "A;B"]        which sources this run should check, and which wait for a later run
  check STATE OUT LOG.json                         save the result of an access check or a test. LOG.json is a list, as sourceLog in a pack

STATE is a folder of saved database reads with registry.json, as for deal_discovery_store.py. Send what OUT/plan.json lists.
"""
import json, os, re, sys, unicodedata
from datetime import datetime, timezone
from urllib.parse import urlparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RESULTS = ("found", "none", "failed", "restricted", "deferred"); ACCESS = ("open", "partly", "restricted", "failed")

def builtin(): return json.load(open(os.path.join(HERE, "..", "installation", "Source-Registry.json"), encoding="utf-8"))
def host(u): return re.sub(r"^(www|m|amp)\.", "", (urlparse(u or "").hostname or "").lower())
def same_host(a, b): return bool(a and b and (a == b or a.endswith("." + b) or b.endswith("." + a)))
def slug(s): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()).strip("-")

def registry(state):
    """Built-in entry, then the investor's own changes, then what earlier runs and tests found."""
    import deal_discovery_store as D
    db = {i: r["data"] for i, r in D.load(state, "registry").items()}; mine = builtin(); kept = db.get("defaults") or {}
    items = {**(kept.get("items") or {}), **({} if kept.get("version", 0) >= mine["version"] else mine["items"])}; m = {i: dict(x) for i, x in items.items()}
    for g in D.load(state, "sources").values():                                    # lists saved by earlier versions
        for x in g["data"].get("items", []):
            if x.get("name") and slug(x["name"]) not in m: m[slug(x["name"])] = {"n": x["name"], "u": x.get("url", ""), "g": g["data"].get("cat", ""), "s": [] if x.get("sector") in ("All", None, "") else [x["sector"]], "k": "ongoing", "l": x.get("sub", "No"), "p": 2, "user": True}
    for i, x in db.items():
        if i not in ("defaults", "status"): m[i] = {**m.get(i, {}), **x}
    st = (db.get("status") or {}).get("items") or {}; out = {}
    for i, x in m.items():
        if x.get("gone") or not x.get("n"): continue
        z = st.get(i, {}); out[i] = {"id": i, "s": [], "p": 2, "k": "ongoing", "u": "", **x, "on": x.get("on") is not False and x.get("k") != "manual", "last": z.get("try", ""), "ok": z.get("ok") or x.get("c", ""), "access": z.get("a") or x.get("a", ""), "note": z.get("note") or x.get("note", "")}
    return out

def plan(state, budget, sectors, room=100, cats=(), share=None):
    """A share of the run goes to named sources: right sector, longest since the last attempt, the investor's own first."""
    R = registry(state); on = [x for x in R.values() if x["on"] and (not cats or x.get("user") or x.get("g") in cats)]; ok = [x for x in on if not x["s"] or set(x["s"]) & set(sectors)]; fit = [x for x in ok if not (x["k"] == "report" and x["last"])]
    fit.sort(key=lambda x: (x["last"], not x.get("user"), x["p"], x["n"])); n = max(4, min(24, budget // 2, max(4, room - budget))) if share is None else max(4, -(-len(ok) * share * 12 // 1000)); own = [x for x in fit if x.get("user") and not x["last"]][:n]; pick = list(own)
    lanes = [[x for x in fit if s in x["s"] and x not in own] for s in sectors] + [[x for x in fit if not x["s"] and x not in own]]
    while len(pick) < n and any(lanes):                                            # sectors and general sources take turns
        for l in lanes:
            while l and l[0] in pick: l.pop(0)
            if l and len(pick) < n: pick.append(l.pop(0))
    ids = {x["id"] for x in pick}
    return {"eligible": [x["id"] for x in ok], "check": [{k: x[k] for k in ("id", "n", "u", "g", "s", "k", "access", "note") if x.get(k)} for x in pick], "deferred": [x["id"] for x in on if x["id"] not in ids], "paused": sum(not x["on"] and x["k"] != "manual" for x in R.values())}

def tidy(state, log, planned=(), find=lambda n: None):
    """Checks a source log. A source counts as read only with a page from its own site."""
    R = registry(state); out = []; seen = set()
    for x in log:
        i = x.get("id"); r = x.get("result")
        if i not in R: raise SystemExit(f"sourceLog: {i} is not in the list of sources")
        if r not in RESULTS: raise SystemExit(f"sourceLog {i}: result is one of {', '.join(RESULTS)}")
        if i in seen: continue
        seen.add(i); s = R[i]; h = host(s["u"]); f = host(x.get("final")); pages = [p for p in x.get("pages", []) if str(p.get("url", "")).startswith("http") and (not h or same_host(host(p["url"]), h) or f and same_host(host(p["url"]), f))][:6]; note = x.get("note", "")
        if r in ("found", "none") and not pages: r, note = "failed", note or "No page from this source was read."
        good = r in ("found", "none"); acc = x.get("access") if good and x.get("access") in ("open", "partly") else "open" if good else r if r in ("failed", "restricted") else ""
        out.append({"id": i, "n": s["n"], "result": r, "access": acc, "pages": pages, "ids": sorted({c for n in x.get("names", []) if good and (c := find(n))}), "note": note})
    return out + [{"id": i, "n": R[i]["n"], "result": "deferred", "access": "", "pages": [], "ids": [], "note": "Not reached in this run"} for i in planned if i in R and i not in seen]

def status(state, log, run=""):
    """The record that holds the last attempt and the last success of each source, and the version it is based on."""
    import deal_discovery_store as D
    row = D.load(state, "registry").get("status") or {}; d = json.loads(json.dumps(row.get("data") or {"items": {}})); at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for x in log:
        if x["result"] == "deferred": continue
        z = d.setdefault("items", {}).setdefault(x["id"], {}); z.update({"try": at, "res": x["result"], "a": x["access"], "note": x["note"], "run": run})
        if x["result"] in ("found", "none"): z["ok"] = at; z["latest"] = x["pages"][0]
        if x["ids"]: z["ids"] = sorted({*z.get("ids", []), *x["ids"]})[-300:]
    return d, row.get("version")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = {a[i][2:]: a[i + 1] for i in range(len(a) - 1) if a[i].startswith("--")}
    if len(a) < 2 or a[0] not in ("list", "plan", "check"): raise SystemExit(__doc__)
    import deal_discovery_store as D
    if a[0] == "list": print("\n".join(f"{x['id']}\t{'on' if x['on'] else 'off'}\t{x['access'] or 'not checked'}\t{x['last'] or '-'}\t{x['n']}\t{x['u']}" for x in sorted(registry(a[1]).values(), key=lambda x: (x["last"], not x.get("user"), x["p"], x["n"]))))
    if a[0] == "plan":
        main = (D.load(a[1], "settings").get("main") or {}).get("data") or {}
        print(json.dumps(plan(a[1], int(opt.get("budget", main.get("runBudget") or 40)), opt["sectors"].split(";") if "sectors" in opt else [s["name"] for s in main.get("sectors", []) if s.get("share")]), ensure_ascii=False, indent=1))
    if a[0] == "check":
        log = tidy(a[1], json.load(open(a[3], encoding="utf-8"))); o = D.Out(a[2]); d, v = status(a[1], log); o.add("registry/status", d, v); n = {}
        for x in log: n[x["result"]] = n.get(x["result"], 0) + 1
        o.close(checked=n)

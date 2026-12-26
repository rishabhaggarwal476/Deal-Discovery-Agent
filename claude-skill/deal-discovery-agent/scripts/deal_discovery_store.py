#!/usr/bin/env python3
"""Prepares changes for the Deal Discovery Agent workspace database. Claude runs it; the investor never does.

The workspace (a Claude artifact) keeps two separate records for each company:
  companies/<id>  research. Written by the agent. This helper writes only here, and to runs, themes, sources, digests, globals, referrals
  reviews/<id>    the investor's decisions, opinions, corrections and notes. This helper reads it and NEVER writes it

  merge STATE PACK.json OUT [--today YYYY-MM-DD]   compare new research with the stored records
  check STATE                                      look for duplicates, broken links and invalid data
  import-workbook BOOK.xlsx OUT                    turn a Deal Discovery Agent workbook into workspace documents
  (sources of a run: deal_discovery_sources.py)
  start OUT [--link URL] [--fund NAME]             the documents a new workspace needs, if the page did not set itself up
  export STATE OUT.xlsx MASTER.xlsx                copy the workspace into a workbook, for example for Google Sheets

STATE is a folder with one file per collection (companies.json, reviews.json, settings.json, runs.json, requests.json),
each saved from a database read. OUT receives one JSON file per document and plan.json, the list of writes in order.
"""
import json, os, re, sys, unicodedata
from datetime import date, datetime, timezone
from difflib import SequenceMatcher
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
SUFFIX = re.compile(r"\b(private|pvt|limited|ltd|llp|inc|corp|llc|company|co|india)\b\.?", re.I)
SHARED = ("linkedin.com", "crunchbase.com", "tracxn.com", "facebook.com", "x.com", "twitter.com", "medium.com", "substack.com", "github.com", "instagram.com", "youtube.com")
BLANK = {"", "not verified", "not disclosed", "none disclosed", "unknown", "no current information", "not confirmed"}
FACTS = ("legal website linkedin hq country founded sector sector2 sub tags model desc problem products maturity ip founders founderBg stage funding fundingCr lastRound lastRoundCr lastFundingDate "
         "investors raising valuation revenue traction customers contracts partnerships regulatory exports diff market competition institutional").split()
VIEW = "thesis whyNow risks meet pass critical questions missing next".split()
FLAGS = "grant patent spinout accelerator commercial referral".split()

def stamp(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def norm(n):
    n = unicodedata.normalize("NFKD", str(n or "")).encode("ascii", "ignore").decode().lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", SUFFIX.sub(" ", n)).strip()
def domain(u):
    if not u: return ""
    h = (urlparse(u if "//" in str(u) else "//" + str(u)).hostname or "").lower().removeprefix("www.")
    return "" if any(h == s or h.endswith("." + s) for s in SHARED) else h
def people(s): return {norm(p) for p in re.split(r"[,;&]| and ", re.sub(r"\([^)]*\)", "", str(s or ""))) if len(norm(p).split()) >= 2 and "not verified" not in norm(p)}
def day(x):
    try: return date.fromisoformat((str(x) + "-01-01" if len(str(x)) == 4 else str(x) + "-01" if len(str(x)) == 7 else str(x))[:10])
    except ValueError: return None
def gap(a, b): return abs((day(a) - day(b)).days) if day(a) and day(b) else 0
def money(e): return e.get("cat") in ("Funding", "Grant award")
def kind_of(e): return e.get("type") or ("debt" if re.search("debt|loan", str(e.get("text")), re.I) else "grant" if re.search("grant", f"{e.get('cat')} {e.get('text')}", re.I) else "equity")
def same_event(a, b):
    """Coverage of one round is one event, however many outlets report it."""
    if money(a) and money(b):
        near = bool(a.get("cr") and b.get("cr") and abs(a["cr"] - b["cr"]) / max(a["cr"], b["cr"]) <= .02)      # the same sum reported months later is still one round
        return (kind_of(a) == kind_of(b) and gap(a.get("date"), b.get("date")) <= (200 if near else 45) and (not a.get("round") or not b.get("round") or a["round"] == b["round"])
                and (not a.get("cr") or not b.get("cr") or abs(a["cr"] - b["cr"]) / max(a["cr"], b["cr"]) <= .12))
    return a.get("cat") == b.get("cat") and gap(a.get("date"), b.get("date")) <= 31 and norm(a.get("text"))[:40] == norm(b.get("text"))[:40]
def blank(v): return v is None or v == [] or str(v).strip().lower() in BLANK or str(v).lower().startswith("none disclosed")
def same(a, b): return a == b or (not isinstance(a, (int, float)) and norm(a) == norm(b) and norm(a) != "" ) or str(a) == str(b)

def load(state, name):
    """Accepts {"id":..,"data":..,"version":..} rows: a JSON list, JSON lines, or either one inside a tool's saved answer."""
    p = os.path.join(state, name + ".json")
    if not os.path.exists(p): return {}
    text = open(p, encoding="utf-8").read(); rows = []
    try:
        j = json.loads(text); rows = j if isinstance(j, list) else j.get("documents") or j.get("docs") or ([j] if "data" in j else [])
    except ValueError:
        for line in text.splitlines():
            line = line.strip().rstrip(",")
            if line.startswith("{") and '"data"' in line:
                try: rows.append(json.loads(line))
                except ValueError: pass
    return {r["id"]: r for r in rows if isinstance(r, dict) and "id" in r and "data" in r}

class Out:
    def __init__(self, folder): self.f = folder; self.plan = []; os.makedirs(folder, exist_ok=True)
    def add(self, path, data, version=None):
        if path.split("/")[0] in ("reviews", "views", "data", "meetings", "links", "compares", "conclusions") or path.startswith("registry/") and path not in ("registry/defaults", "registry/status"): raise SystemExit("Refused: this helper never writes the investor's own records")
        name = path.replace("/", "__") + ".json"; json.dump(data, open(os.path.join(self.f, name), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        self.plan.append({"op": "set", "path": path, "file_path": os.path.abspath(os.path.join(self.f, name)), **({"ifVersion": version} if version else {})})
    def close(self, **extra):
        size = 0; group = []; batches = [group]
        for p in self.plan:
            n = os.path.getsize(p["file_path"])
            if len(group) >= 45 or size + n > 850_000: group = []; batches.append(group); size = 0
            group.append(p); size += n
        json.dump({"batches": batches, **extra}, open(os.path.join(self.f, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps({"documents": len(self.plan), "batches": len(batches), **extra}, ensure_ascii=False, indent=1))

def effective(c, r):
    """The record as the investor sees it: their corrections win."""
    fix = (r or {}).get("fix") or {}; return {**c, **{k: v["v"] for k, v in fix.items() if v}}

def score(c, s, ratings=None):
    """Same arithmetic as the workspace page."""
    ratings = ratings or (c.get("ratings") or {}); w = next((x["w"] for x in s["weights"] if x["ver"] == s["activeWeights"]), None)
    if not w: return None
    fit = []
    if c.get("country"): fit.append(5 if str(c["country"]).lower() in s["mandate"]["geography"].lower() else 0)
    if c.get("sector"): fit.append(next((x["fit"] for x in s["sectors"] if x["name"] == c["sector"]), 1))
    if c.get("stage") in s["stages"]: fit.append(5 if s["stages"][c["stage"]] else 1)
    a = int(sum(fit) / len(fit) * 10 + .5) / 10 if len(fit) > 1 else None; r = [a] + [ratings.get(k) for k in "BCDEFG"]; W = sum(w)
    pts = sum(x / 5 * y for x, y in zip(r, w) if x is not None); m = sum(y for x, y in zip(r, w) if x is not None)
    if all(x is None for x in r[1:]): return None
    return {"score": round(pts / m * 100, 1), "coverage": round(m / W, 3), "low": round(pts / W * 100, 1)}

def find(c, companies, reviews):
    n, l, d, f = norm(c.get("name")), norm(c.get("legal")), domain(c.get("website")), people(c.get("founders")); best = (None, "new", "")
    for cid, row in companies.items():
        x = effective(row["data"], (reviews.get(cid) or {}).get("data")); names = {norm(v) for v in [x.get("name"), row["data"].get("name"), x.get("legal"), *(x.get("formerNames") or [])] if v}
        xd = domain(x.get("website")); shared = f & people(x.get("founders"))
        if d and d == xd: return cid, "same", "Same website"
        hit = bool(({n, l} - {""}) & names); clash = bool(d and xd and d != xd)
        if hit and not clash:
            if f and people(x.get("founders")) and not shared: best = (cid, "possible", "Same name, different founders")
            elif shared or x.get("sector") == c.get("sector") or not c.get("sector") or not x.get("sector"): return cid, "same", "Same name"
            else: best = (cid, "possible", "Same name, different sector")
        elif hit: best = (cid, "possible", "Same name, different website")
        elif best[1] == "new" and n:
            q = max((SequenceMatcher(None, n, y).ratio() for y in names), default=0)
            if q >= .9 or (q >= .7 and shared): best = (cid, "possible", "Similar name" + (" and same founder" if shared else ""))
    return best

def merge(state, pack, out, today):
    C, R, S, Q = load(state, "companies"), load(state, "reviews"), load(state, "settings"), load(state, "requests"); s = (S.get("main") or {}).get("data")
    if not s: raise SystemExit("settings.json has no 'main' document. Read the settings collection first")
    run = {"date": today, "type": pack.get("run", {}).get("type", "Sourcing"), "period": pack.get("run", {}).get("period", ""), "sectors": pack.get("sectors", []), "areas": pack.get("areas", []), "scope": pack.get("scope", ""), "changes": []}
    runid = pack.get("run", {}).get("job") or "RUN-" + datetime.now().strftime("%Y%m%d-%H%M%S");
    before_run = load(state, "runs").get(runid); saved = (before_run or {}).get("data") or {}; save = pack.get("run", {}).get("save")
    if before_run and save != (saved.get("saves") or 1) + 1: raise SystemExit(f"{runid} is saved already. Do not save it twice. The next part has save number {(saved.get('saves') or 1) + 1}")
    counts = dict(discovered=0, new=0, updated=0, unchanged=0, duplicates=0, possible=0, priority=0, watchlist=0, reconsider=0, conflicts=0, corrections=0, repeats=0); touched = {}; o = Out(out)
    num = max([int(m[1]) for i in C if (m := re.fullmatch(r"DS-(\d+)", i))], default=0); bysec = {}
    def change(cid, kind, text): run["changes"].append({"id": cid, "name": C[cid]["data"]["name"], "kind": kind, "text": text})
    for it in pack["companies"]:
        counts["discovered"] += 1; asof = it.get("asOf") or today; c = {k: v for k, v in it.items() if k in FACTS or k in VIEW or k in ("name", "source", "sourceCat", "formerNames")}; cid = it.get("id")
        if cid and cid not in C: raise SystemExit(f"{it.get('name')}: ID {cid} is not in the workspace")
        why = "Same ID" if cid else ""; sure = "same" if cid else ""
        if not cid: cid, sure, why = find(c, C, R)
        sec = bysec.setdefault(c.get("sector") or (C[cid]["data"].get("sector") if cid else "") or "Other", {"new": 0, "known": 0})
        if sure == "same" and cid in touched: counts["duplicates"] += 1
        if sure != "same":
            maybe = cid; num += 1; cid = f"DS-{num:04d}"; sec["new"] += 1; counts["new"] += 1
            d = {**c, "origin": "agent", "kind": it.get("kind", "live"), "discovered": today, "researched": today, "evidence": [], "events": [], "history": [], "scores": [], "flags": {}}
            C[cid] = {"id": cid, "data": d, "version": None}; change(cid, "new", c.get("desc") or "New company")
            if sure == "possible": d["possibleDuplicate"] = {"id": maybe, "why": why}; counts["possible"] += 1; change(cid, "possible duplicate", f"May be {C[maybe]['data']['name']}: {why}")
            isnew = True
        else: isnew = False; d = C[cid]["data"] = json.loads(json.dumps(C[cid]["data"])); sec["known"] += cid not in touched
        t = touched.setdefault(cid, {"new": isnew, "facts": 0, "evidence": 0, "material": 0}); fix = ((R.get(cid) or {}).get("data") or {}).get("fix") or {}; old_research = str(asof) < str(d.get("researched") or "")[:10] and not isnew
        d.setdefault("history", []); d.setdefault("evidence", []); d.setdefault("events", []); d.setdefault("scores", []); d.setdefault("flags", {})
        if not isnew:
            if norm(c.get("name")) != norm(d["name"]) and c.get("name"): d["formerNames"] = sorted({*(d.get("formerNames") or []), c["name"]})
            for k in FACTS + VIEW:
                v = c.get(k)
                if blank(v) or same(d.get(k), v): continue
                if old_research and not blank(d.get(k)): continue           # never replace newer research with older
                if k in FACTS and not blank(d.get(k)):
                    d["history"].append({"at": today, "run": runid, "field": k, "old": d[k], "new": v}); change(cid, "changed", f"{k}: {d[k]} → {v}")
                    if fix.get(k) and not same(fix[k].get("v"), v): counts["corrections"] += 1; change(cid, "your correction kept", f"{k}: you wrote {fix[k]['v']}; research now says {v}")
                d[k] = v; t["facts"] += k in FACTS
        keys = {(norm(e.get("claim")), e.get("url")) for e in d["evidence"]}
        for e in it.get("evidence", []):
            if not e.get("url") or not e.get("claim"): raise SystemExit(f"{d['name']}: evidence needs a claim and a url")
            if (norm(e["claim"]), e["url"]) in keys: continue
            keys.add((norm(e["claim"]), e["url"])); d["evidence"].append({"rdate": today, "read": "Search extract", "status": "Single source", "rel": "Medium", **e}); t["evidence"] += 1
        for e in it.get("events", []):
            z = next((z for z in d["events"] if same_event(z, e)), None)
            if z:                                                          # the same round or milestone is not counted twice
                counts["repeats"] += 1
                if e.get("url") and e["url"] != z.get("url") and e["url"] not in z.get("also", []): z.setdefault("also", []).append(e["url"]); t["evidence"] += 1
                for k in ("cr", "round", "amount", "currency", "type"):
                    if z.get(k) is None and e.get(k) is not None: z[k] = e[k]
                continue
            d["events"].append({"found": today, "material": True, **e})
            if e.get("material", True) and not isnew: t["material"] += 1; change(cid, "development", e["text"])
        for f in FLAGS:
            if it.get("flags", {}).get(f): d["flags"][f] = True
        if it.get("ratings"):
            for k, v in it["ratings"].items():
                if v is not None and not (it.get("reasons") or {}).get(k): raise SystemExit(f"{d['name']}: rating {k} needs a written reason")
                if v is not None and not 0 <= v <= 5: raise SystemExit(f"{d['name']}: rating {k} must be 0 to 5")
            if d.get("ratings") != it["ratings"]:
                before = d["scores"][-1] if d["scores"] else None; d["ratings"] = it["ratings"]; d["reasons"] = it["reasons"]; x = score(effective(d, {"fix": fix}), s)
                if x: d["scores"].append({"date": today, "at": stamp(), "ver": s["activeWeights"], **x})
                if x and before and before["score"] != x["score"]: change(cid, "score", f"Score {before['score']:g} → {x['score']:g}")
        rv = (R.get(cid) or {}).get("data") or {}; dec = rv.get("decision")
        for m in it.get("conditionsMet", []):
            if not m.get("url"): raise SystemExit(f"{d['name']}: a met condition needs a source")
            c0 = next((x for x in rv.get("reconsider") or [] if norm(x) == norm(m["condition"]) or any(w in x.lower() for w in m.get("words", []))), None)
            if c0 and not any(z["condition"] == c0 for z in d.get("reconsider", [])):
                d.setdefault("reconsider", []).append({"at": today, "condition": c0, "finding": m["finding"], "url": m["url"]}); t["met"] = True; change(cid, "condition met", f"{c0}: {m['finding']}")
        t["dec"] = dec
        if not old_research: d["researched"] = today
        if t["facts"] or t["evidence"] or t["material"] or isnew: d["updated"] = today
    for cid, t in touched.items():
        d = C[cid]["data"]; x = score(effective(d, (R.get(cid) or {}).get("data")), s)
        if not t["new"]: counts["updated" if t["facts"] or t["evidence"] or t["material"] else "unchanged"] += 1
        if x and x["score"] >= s["thresholds"]["conversation"] and x["coverage"] >= .4 and not t["dec"]: counts["priority"] += 1
        if t["dec"] in ("Watchlist", "Revisit Later") and t["material"]: counts["watchlist"] += 1
        if t["dec"] in ("Pass", "Out of Mandate") and (t["material"] or t.get("met")):
            counts["reconsider"] += 1; d["reassess"] = {"at": today, "why": "; ".join(z["text"] for z in run["changes"] if z["id"] == cid and z["kind"] in ("development", "condition met"))}
        if len(d["history"]) > 300: d["history"] = d["history"][-300:]
        o.add("companies/" + cid, d, C[cid].get("version"))
    for x in run["sectors"]: x.update(bysec.get(x.get("sector"), {"new": 0, "known": 0}))
    done = [q for q in pack.get("requestsDone", []) if q["id"] in Q]
    for q in done: o.add("requests/" + q["id"], {**Q[q["id"]]["data"], "status": "done", "result": q["result"], "doneAt": today}, Q[q["id"]]["version"])
    for name in ("globals", "themes", "digests", "referrals"):
        old = load(state, name)
        for x in pack.get(name, []):
            i = x.pop("id")
            if x.get("names"): x["ids"] = [c for n in x.pop("names") if (c := find({"name": n}, C, R)[0])]
            o.add(f"{name}/{i}", {**(old.get(i, {}).get("data") or {}), **x}, (old.get(i) or {}).get("version"))
    used = {e.get("pub") for it in pack["companies"] for e in it.get("evidence", [])}
    for i, r in load(state, "sources").items():
        hit = [x for x in r["data"]["items"] if x["name"] in used]
        if hit:
            for x in hit: x["used"] = today
            o.add("sources/" + i, r["data"], r["version"])
    if pack.get("sourceLog"):
        import deal_discovery_sources as W
        at = {norm(n): i for i in touched for n in (C[i]["data"].get("name"), *(C[i]["data"].get("formerNames") or []))}
        for it in pack["companies"]:
            if norm(it.get("name")) not in at: x = find({k: it.get(k) for k in ("name", "website", "founders", "sector")}, {i: C[i] for i in touched}, R); at[norm(it.get("name"))] = x[0] or ""
        run["sourceLog"] = W.tidy(state, pack.get("sourceLog", []), (), lambda n: at.get(norm(n))); run["deferred"] = pack.get("deferred") or []
        d, v = W.status(state, run["sourceLog"], runid); o.add("registry/status", d, v); counts["sources"] = sum(x["result"] in ("found", "none") for x in run["sourceLog"])
    run["counts"] = counts; run["finished"] = stamp(); run["angles"] = pack.get("angles", []); run["calls"] = pack.get("calls") or {}; run["saves"] = 1; run["newIds"] = [i for i, t in touched.items() if t["new"]]; run["updIds"] = [i for i, t in touched.items() if not t["new"] and (t["facts"] or t["evidence"] or t["material"])]; run["sameIds"] = [i for i in touched if i not in run["newIds"] + run["updIds"]]
    run["parts"] = [{"at": run["finished"], "searches": sum(a.get("searches") or 0 for a in run["areas"]), "new": counts["new"], "sources": len(run.get("sourceLog") or [])}]
    if before_run: run = join(saved, run)
    o.add("runs/" + runid, run, (before_run or {}).get("version")); m = s; m["lastRun"] = run["finished"]; o.add("settings/main", m, S["main"].get("version"))
    o.close(run=runid, counts=counts, changes=run["changes"])

RANK = {"found": 4, "none": 3, "restricted": 2, "failed": 1, "deferred": 0}
def join(a, b):
    """A later part of the same run: counts add up, one line for each area and source, one ID for the whole run."""
    o = {**a, "finished": b["finished"], "date": a["date"], "saves": (a.get("saves") or 1) + 1, "parts": [*(a.get("parts") or []), *b["parts"]], "changes": [*a.get("changes", []), *b["changes"]][-1500:]}
    had = {c["id"] for c in a.get("changes", []) if c["kind"] == "new"}; new = [*(a.get("newIds") or had), *b["newIds"]]; o["newIds"] = list(dict.fromkeys(new)); o["updIds"] = [i for i in dict.fromkeys([*(a.get("updIds") or []), *b["updIds"]]) if i not in new]; o["sameIds"] = [i for i in dict.fromkeys([*(a.get("sameIds") or []), *b["sameIds"]]) if i not in new and i not in o["updIds"]]
    o["counts"] = {k: (a.get("counts", {}).get(k) or 0) + (b["counts"].get(k) or 0) for k in {*a.get("counts", {}), *b["counts"]}}; o["counts"].update(new=len(o["newIds"]), updated=len(o["updIds"]), unchanged=len(o["sameIds"]))
    A = {x["n"]: dict(x) for x in a.get("areas") or []}
    for x in b["areas"]:
        y = A.get(x["n"])
        if not y or not y.get("searches"): A[x["n"]] = {**(y or {}), **x}
        else: found = (y.get("found") or 0) + (x.get("found") or 0); A[x["n"]] = {**y, **{k: (y.get(k) or 0) + (x.get(k) or 0) for k in ("searches", "sources", "found")}, "planned": max(y.get("planned") or 0, x.get("planned") or 0), "sat": y.get("sat") or x.get("sat"), "status": "Companies found" if found else x.get("status") if x.get("searches") else y.get("status")}
    o["areas"] = list(A.values()); L = {x["id"]: x for x in a.get("sourceLog") or []}
    for x in b.get("sourceLog") or []:
        if x["id"] not in L or RANK[x["result"]] >= RANK[L[x["id"]]["result"]]: L[x["id"]] = {**x, "ids": sorted({*x.get("ids", []), *(L.get(x["id"], {}).get("ids") or [])})}
    o["sourceLog"] = list(L.values()); G = {x["k"]: dict(x) for x in a.get("angles") or []}
    for x in b.get("angles") or []: G[x["k"]] = {**x, "searches": (G.get(x["k"], {}).get("searches") or 0) + (x.get("searches") or 0)}
    o["angles"] = list(G.values()); Z = {x["sector"]: dict(x) for x in a.get("sectors") or []}
    for x in b.get("sectors") or []: y = Z.get(x["sector"], {}); Z[x["sector"]] = {**y, **x, "queries": [*(y.get("queries") or []), *(x.get("queries") or [])], **{k: (y.get(k) or 0) + (x.get(k) or 0) for k in ("new", "known")}}
    o["sectors"] = list(Z.values()); o["calls"] = {k: ((a.get("calls") or {}).get(k) or 0) + ((b.get("calls") or {}).get(k) or 0) for k in {*(a.get("calls") or {}), *(b.get("calls") or {})}}; return o

def check(state):
    C, R = load(state, "companies"), load(state, "reviews"); out = []; names = {}; doms = {}
    for i, r in C.items():
        d = effective(r["data"], (R.get(i) or {}).get("data")); hide = ((R.get(i) or {}).get("data") or {}).get("decision") == "Duplicate"
        for m, k in ((names, norm(d.get("name"))), (doms, domain(d.get("website")))):
            if k and not hide and k in m: out.append(f"Possible duplicate: {d['name']} ({i}) and {m[k]}")
            if k and not hide: m[k] = f"{d['name']} ({i})"
        if d.get("ratings") and any(v is not None and not (d.get("reasons") or {}).get(k) for k, v in d["ratings"].items()): out.append(f"{d['name']}: a rating has no reason")
        if any(not e.get("url") for e in d.get("evidence", [])): out.append(f"{d['name']}: evidence without a source")
    for t in ("reviews", "meetings", "referrals"):
        for i, r in load(state, t).items():
            k = i if t == "reviews" else r["data"].get("company")
            if k and k not in C: out.append(f"{t}/{i} points to {k}, which does not exist")
    print("\n".join(out) or f"No problems found in {len(C)} companies and {len(R)} reviews")

def defaults(): return json.load(open(os.path.join(HERE, "..", "installation", "Default-Configuration.json"), encoding="utf-8"))
def start(out, link="", fund=""):
    o = Out(out); d = defaults(); d["settings"].update(workspaceUrl=link, fund=fund); o.add("settings/main", d["settings"])
    for x in d["themes"]: o.add("themes/" + x["id"], {k: v for k, v in x.items() if k != "id"})
    for x in d["sources"]: o.add("sources/" + x["id"], {k: v for k, v in x.items() if k != "id"})
    b = json.load(open(os.path.join(HERE, "..", "installation", "Source-Registry.json"), encoding="utf-8")); o.add("registry/defaults", {"version": b["version"], "at": stamp(), "items": b["items"]})
    o.close()

MAP = {"name": "Company name", "legal": "Legal name", "website": "Website", "linkedin": "LinkedIn URL", "hq": "Headquarters", "country": "Country", "founded": "Founding year", "sector": "Primary sector", "sector2": "Secondary sector", "sub": "Sub-sector", "model": "Business model", "desc": "One-line description", "founders": "Founder names", "founderBg": "Founder background", "stage": "Investment stage", "funding": "Total disclosed funding", "lastRound": "Last funding round", "lastFundingDate": "Last funding date", "investors": "Existing investors", "raising": "Current fundraising status", "traction": "Commercial traction", "diff": "Technology differentiation", "source": "Discovery source", "sourceCat": "Discovery source category", "discovered": "Discovery date", "next": "Next action", "institutional": "Institutional round found"}
def rows(w, t):
    ws = w[t]; h = [c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] not in (None, ""): yield {k: (v.date().isoformat() if isinstance(v, datetime) else "" if v is None else v) for k, v in zip(h, r) if k}
def crore(text, fx):
    m = re.search(r"(₹|INR|Rs\.?|\$)\s?([\d.,]+)\s*(crore|cr|m|million|lakh)?", str(text or ""), re.I)
    if not m or "or $" in str(text): return None
    n = float(m[2].strip(".,").replace(",", "")); u = (m[3] or "").lower(); return round(n * fx / 10 if m[1] == "$" and u.startswith("m") else n / 10 if u.startswith("m") else n / 100 if u == "lakh" else n, 2) if u else None
def import_workbook(path, out):
    from openpyxl import load_workbook
    w = load_workbook(path, data_only=True); o = Out(out); s = defaults()["settings"]; fx = s["inrPerUsd"]; ev, ge, sc, rq, human = {}, {}, {}, {}, []
    for x in rows(w, "Evidence and Sources"): ev.setdefault(x["Company ID"], []).append({"cat": x["Claim category"], "claim": x["Claim"], "title": x["Source title"], "pub": x["Publisher"], "url": x["Source URL or document"], "pdate": x["Publication date"], "rdate": x["Retrieval date"], "read": x["Read as"], "status": x["Verification status"], "rel": x["Source reliability"], "conflict": x["Conflicting evidence"]})
    for x in rows(w, "Signal Tracker"): ge.setdefault(x["Company ID"], []).append({"date": x["Event date"], "found": x["Discovery date"], "cat": x["Event category"], "text": x["Event description"], "url": x["Source link"], "material": x["Material"] == "Yes"})
    for x in rows(w, "Investment Scoring"): sc.setdefault(x["Company ID"], []).append(x)
    for x in rows(w, "Human Review Queue"): rq[x["Company ID"]] = x
    for x in rows(w, "Discovery Inbox"):
        i = x["Company ID"]; d = {k: x.get(v, "") for k, v in MAP.items()}; q = rq.get(i, {}); syn = x.get("Data type") == "Synthetic"
        d.update(tags=[t.strip() for t in str(x.get("Technology tags") or "").split(";") if t.strip()], origin="agent", kind="synthetic" if syn else "live", researched=x["Last updated"] or x["Discovery date"], updated=x["Last updated"] or x["Discovery date"], thesis=q.get("Investment thesis", ""), whyNow=q.get("Why now", ""), risks=q.get("Key concerns", ""), evidence=ev.get(i, []), events=ge.get(i, []), history=[], scores=[], fundingCr=crore(d["funding"], fx))
        d["lastRoundCr"] = d["fundingCr"] if "plus" not in str(d["funding"]) else crore(d["funding"].split("plus")[0], fx); cat = {e["cat"] for e in d["evidence"]} | {e["cat"] for e in d["events"]}
        d["flags"] = {k: True for k, v in {"grant": "Grant" in cat or "Grant award" in cat or d["stage"] == "Grant-funded", "patent": "Patent" in cat, "spinout": any("spun out" in str(e["claim"]).lower() or "incubated" in str(e["claim"]).lower() for e in d["evidence"]), "commercial": "Customer" in cat, "referral": d["sourceCat"] == "Network referral"}.items() if v}
        for z in sc.get(i, []):
            rate = {k: (None if z[f"{k} {n} rating"] == "" else z[f"{k} {n} rating"]) for k, n in zip("BCDEFG", ("Team", "Technology", "Market", "Traction", "Economics", "Timing"))}
            d.update(ratings=rate, reasons={k: z[f"{k} evidence and reason"] for k in "BCDEFG"}, missing=z["Missing information"], meet=z["Reason to meet"], critical=z["Critical unanswered question"], questions=[t.strip() for t in str(z["Founder questions"]).split("|") if t.strip()]); d["pass"] = z["Reason to pass"]
            y = score(d, s, rate); y and d["scores"].append({"date": z["Scoring date"], "ver": str(z["Mandate version"]), **y})
        o.add("companies/" + i, d)
        if q.get("Human decision") not in (None, "", "Pending Review"): human.append({"id": i, "name": d["name"], "decision": {"Reject": "Pass"}.get(q["Human decision"], q["Human decision"]), "reviewer": q["Reviewer name"], "date": q["Decision date"], "comments": q["Reviewer comments"], "reason": q["Rejection reason"], "followUp": q["Follow-up date"]})
    o.close(decisionsForTheInvestorToConfirm=human)

def export(state, path, master):
    """One-way copy into the workbook layout, for a backup or a shared Google Sheet."""
    from openpyxl import load_workbook
    sys.path.insert(0, HERE); import deal_discovery_workbook as W
    b = W.Book(master); C, R = load(state, "companies"), load(state, "reviews"); back = {"Pass": "Reject", "Out of Mandate": "Reject", "Approve as Lead": "Approve as Lead", "Watchlist": "Watchlist", "Revisit Later": "Watchlist", "Duplicate": "Duplicate"}
    who = {}
    for r in R.values():
        if r["data"].get("decision"): n = r["data"].get("byName") or "Workspace owner"; who[n] = "Yes" if r["data"]["decision"] == "Approve as Lead" or who.get(n) == "Yes" else "No"
    for k, (n, ok) in enumerate(list(who.items())[:10]): b.wb[W.ST][f"D{48 + k}"] = n; b.wb[W.ST][f"E{48 + k}"] = "From the workspace"; b.wb[W.ST][f"F{48 + k}"] = ok
    for n, (i, r) in enumerate(sorted(C.items()), 1):
        rv = (R.get(i) or {}).get("data") or {}; d = effective(r["data"], rv); b.add(W.DB, {**{v: d.get(k) for k, v in MAP.items()}, "Company ID": i, "Technology tags": "; ".join(d.get("tags") or []), "Last updated": d.get("updated"), "Assigned analyst": rv.get("assignee"), "Data type": "Synthetic" if d.get("kind") == "synthetic" else "Live research"})
        for e in d.get("evidence", []): b.add(W.EV, {"Evidence ID": b.next_id(W.EV, "Evidence ID", "EV-", 5), "Company ID": i, "Claim category": e.get("cat"), "Claim": e.get("claim"), "Source title": e.get("title"), "Publisher": e.get("pub"), "Source URL or document": e.get("url"), "Publication date": e.get("pdate"), "Retrieval date": e.get("rdate"), "Read as": e.get("read"), "Verification status": e.get("status"), "Source reliability": e.get("rel"), "Conflicting evidence": e.get("conflict"), "Classification": "Public"})
        if d.get("ratings"): b.add(W.SC, {"Score number": n, "Company ID": i, "Scoring date": d.get("researched"), "Mandate version": "1.0", **{W.RATING[k]: v for k, v in d["ratings"].items()}, **{f"{k} evidence and reason": v for k, v in (d.get("reasons") or {}).items()}, "Missing information": d.get("missing"), "Reason to meet": d.get("meet"), "Reason to pass": d.get("pass"), "Critical unanswered question": d.get("critical"), "Founder questions": " | ".join(d.get("questions") or [])})
        q = b.add(W.RQ, {"Company ID": i, "Investment thesis": d.get("thesis"), "Why now": d.get("whyNow"), "Key concerns": d.get("risks"), "Added on": d.get("discovered"), "Follow-up date": rv.get("followUp")})
        if rv.get("decision"): b.write(W.RQ, q, {"Human decision": back.get(rv["decision"], "Further Research Required"), "Reviewer name": rv.get("byName") or "Workspace owner", "Decision date": str(rv.get("decidedAt") or "")[:10], "Reviewer comments": f"{rv['decision']}. {rv.get('opinion') or ''}".strip()}, human=True)
    b.wb.save(path); print(f"{len(C)} companies copied")

if __name__ == "__main__":
    a = sys.argv[1:]; today = date.today().isoformat()
    if "--today" in a: k = a.index("--today"); today = a[k + 1]; del a[k:k + 2]
    if not a: print(__doc__)
    elif a[0] == "merge": merge(a[1], json.load(open(a[2], encoding="utf-8")), a[3], today)
    elif a[0] == "check": check(a[1])
    elif a[0] == "start":
        g = lambda k: a[a.index(k) + 1] if k in a else ""
        start(a[1], g("--link"), g("--fund"))
    elif a[0] == "import-workbook": import_workbook(a[1], a[2])
    elif a[0] == "export": export(a[1], a[2], a[3])
    else: print(__doc__)

#!/usr/bin/env python3
"""Runs asked for on the Deal Discovery Agent page, now or on a schedule. Claude runs this; the investor never does.

  plan STATE SPEC.json                        how many searches each area gets. The page does the same sum
  due STATE SCH-ID [--now UTC]                is a run of this schedule due now? Prints the job ID and the coverage
  begin STATE OUT --job ID [--schedule SCH-ID] [--now UTC]     the record that claims the run
  end STATE OUT --job ID --result R.json      the record that closes it: done, partial or failed
  excel STATE --job ID OUT_FOLDER             the workbook of one run, without private notes
  bundle OUT.json                             this skill's text files in one file, for sessions that do not have the skill

STATE is a folder of saved database reads, as for deal_discovery_store.py. R.json: {"error": "", "areas": [...], "counts": {...}, "export": {...}}.
Send what OUT/plan.json lists, with the versions it gives. A claim has no version: if the database refuses it, another session has the run. Stop then.
"""
import json, os, re, sys, unicodedata
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import deal_discovery_store as D
import deal_discovery_sources as W

def js_round(x, n=0): m = 10 ** n; return int(x * m + .5) / m if n else int(x + .5)
def key(s):
    s = unicodedata.normalize("NFKD", str(s or "")).lower().replace("&", " and "); s = re.sub(r"\b(private|pvt|limited|ltd|llp|inc|corp|llc|company|co|india)\b\.?", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
def kids(s, sec, themes):
    u = [{"k": "u:" + x, "n": x, "sec": sec} for x in s["subs"].get(sec, [])]; have = {key(x["n"]) for x in u}
    return u + [{"k": "t:" + i, "n": t["name"], "sec": sec} for i, t in sorted(themes.items()) if t.get("sector") == sec and not re.fullmatch("paused|archived|off", t.get("status") or "", re.I) and key(t["name"]) not in have]

def allot(spec, s, themes):
    """Spreads the searches: first over the sectors by share, then over the areas in each one, taking turns from run to run."""
    act = [x for x in s["sectors"] if x["share"] > 0]; B = max(1, js_round(spec.get("budget") or s.get("runBudget") or 40)); spin = spec.get("spin") or 0; sel = set(spec.get("areas") or []); mode = spec.get("mode", "all"); U = []
    for x in act:
        k = kids(s, x["name"], themes)
        for i, u in enumerate(k):
            on = u["k"] in sel; U.append({**u, "sel": on, "turn": (i + spin) % len(k), "w": x["share"] / len(k) * (2 if mode == "more" and on else 0 if mode == "only" and not on else 1), "q": 0})
    tot = sum(u["w"] for u in U) or 1
    for u in U: u["q"] = int(mode != "all" and u["sel"])
    of = lambda x: [u for u in U if u["sec"] == x["name"]]
    if mode != "only":
        for x in act:
            mine = sorted(of(x), key=lambda u: u["turn"]); have = sum(u["q"] for u in mine)
            for u in mine:
                if have >= 2: break
                if not u["q"]: u["q"] = 1; have += 1
    need = sum(u["q"] for u in U)
    def most(l, ideal, has):
        best, b = None, -1e9
        for i, x in enumerate(l):
            w = ideal(x)
            if not w: continue
            g = w - has(x) - i * 1e-6
            if g > b + 1e-12: b, best = g, x
        return best
    for _ in range(B - need):
        x = most(act, lambda y: sum(u["w"] for u in of(y)) / tot * B, lambda y: sum(u["q"] for u in of(y)))
        if not x: break
        l = sorted(of(x), key=lambda u: u["turn"]); t = sum(u["q"] for u in l) + 1; w = sum(u["w"] for u in l); most(l, lambda u: u["w"] / w * t, lambda u: u["q"])["q"] += 1
    return {"units": [{"k": u["k"], "n": u["n"], "sec": u["sec"], "sel": u["sel"], "pct": js_round(u["w"] / tot * 100, 1), "q": u["q"]} for u in U],
            "sectors": [{"name": x["name"], "short": x["short"], "pct": js_round(sum(u["w"] for u in of(x)) / tot * 100, 1), "q": sum(u["q"] for u in of(x))} for x in act],
            "budget": B, "need": need, "ok": need > 0 and B >= need and (mode == "all" or any(u["sel"] for u in U))}

def ts(x): return datetime.fromisoformat(str(x).replace("Z", "+00:00")).astimezone(timezone.utc)
def occurrences(s, lo, hi):
    """Every date and time of the schedule from lo to hi. Each is counted from the start date, so it never drifts."""
    tz = ZoneInfo(s["tz"]); h, m = map(int, s["time"].split(":")); st = date.fromisoformat(s["start"]); end = date.fromisoformat(s["end"]) if s.get("end") else date.max; n = int(s["n"]); o = []
    at = lambda d: datetime(d.year, d.month, d.day, h, m, tzinfo=tz).astimezone(timezone.utc)
    if s["unit"] == "hours":
        t = at(st); step = timedelta(hours=n); t += step * max(0, (lo - t) // step)
        while t <= hi:
            if t >= lo and t.astimezone(tz).date() <= end: o.append(t)
            t += step
        return o
    if s["unit"] == "months":
        k = 0
        while True:
            m0 = st.year * 12 + st.month - 1 + k * n; d = date(m0 // 12, m0 % 12 + 1, min(st.day, 28)); k += 1
            if d > end or at(d) > hi: return o
            if at(d) >= lo: o.append(at(d))
    d = max(st, lo.astimezone(tz).date() - timedelta(1)); mon = st - timedelta(st.weekday())
    while d <= end and at(d) <= hi:
        ok = (d - st).days % n == 0 if s["unit"] == "days" else d.isoweekday() in s.get("days", []) and (d - mon).days // 7 % n == 0
        if ok and at(d) >= lo: o.append(at(d))
        d += timedelta(1)
    return o

def docs(state, c): return {i: r["data"] for i, r in D.load(state, c).items()}
def merged(state, sch=None):
    s = docs(state, "settings")["main"]; return {**s, **{k: v for k, v in (sch.get("saved") or {}).items() if v}} if sch and sch.get("follow") == "saved" else s
PER_BATCH, STALE = 50, timedelta(minutes=75)      # searches in one session. A session may use 100 web calls: searches, source checks and page reads together
def tuned(spec, s):
    """The settings of this run: built-in mode, then the investor's defaults for the mode, then what was chosen for this run or schedule."""
    d = D.defaults(); m = spec.get("run") if spec.get("run") in d["modes"] else "general"; x = {**d["modes"][m], **((s.get("modes") or {}).get(m) or {}), **{k: v for k, v in (spec.get("tune") or {}).items() if v is not None}}
    return {**x, "run": m, "budget": spec.get("budget") or x["budget"]}
def angles(m): o = ("quick", "general", "deep"); return [a for a in D.defaults()["angles"] if o.index(a["from"]) <= o.index(m)]
def left(d, run):
    """What this run still has to do. Worked out from what was saved, so nothing finished is searched again."""
    A = {a["n"]: a for a in run.get("areas") or []}; tried = {x["id"] for x in run.get("sourceLog") or [] if x["result"] != "deferred"}; seen = {a["k"] for a in run.get("angles") or [] if a.get("searches")}
    U = [{**u, "q": u["q"] - (A.get(u["n"], {}).get("searches") or 0)} for u in (d.get("plan") or {}).get("units", []) if u["q"] and not u.get("skip") and not A.get(u["n"], {}).get("sat")]
    return {"units": [u for u in U if u["q"] > 0], "sources": [i for i in (d.get("sources") or {}).get("check", []) if i not in tried], "angles": [a for a in angles((d.get("cfg") or {}).get("run", "general")) if a["k"] not in seen] if d.get("cfg") else []}
def batch(d, run):
    L = left(d, run); room = PER_BATCH; units = []; total = sum(u["q"] for u in L["units"]); n = max(1, -(-total // PER_BATCH), -(-len(L["sources"]) // 32))
    for u in L["units"]:
        if not room: break
        q = min(u["q"], room); units.append({**u, "q": q}); room -= q
    return {"units": units, "sources": L["sources"][:min(32, -(-len(L["sources"]) // n))], "angles": L["angles"][:-(-len(L["angles"]) // n)], "of": n}
def coverage(d, run, state=None):
    """Only what was really done counts. A source counts when a page of it was read."""
    p = d.get("plan") or {}; S0 = d.get("sources") or {}; log = {x["id"]: x["result"] for x in run.get("sourceLog") or []}; A = {a["n"]: a for a in run.get("areas") or []}; U = [u for u in p.get("units", []) if u["q"] or u.get("skip")]
    el = S0.get("eligible") or [*S0.get("check", []), *S0.get("deferred", [])]; good = [i for i in el if log.get(i) in ("found", "none")]; done = [u for u in U if u.get("skip") or (A.get(u["n"], {}).get("searches") or 0) > 0]; pct = lambda a, b: js_round(a / b * 100) if b else 100
    return {"planned": sum(u["q"] for u in U if not u.get("skip")), "done": sum(a.get("searches") or 0 for a in A.values()), "eligible": len(el), "read": len(good), "srcPct": pct(len(good), len(el)), "subs": len(U), "subsDone": len(done), "subPct": pct(len(done), len(U)), "sectors": len({u["sec"] for u in U}), "sectorsDone": len({u["sec"] for u in done})}

def more_sources(state, d, run):
    """Below the minimum of sources: plan more of those that fit. A source that was tried is not tried again in this run."""
    v = coverage(d, run); tried = {x["id"] for x in run.get("sourceLog") or []}; reg = W.registry(state); free = [i for i in (d.get("sources") or {}).get("eligible", []) if i not in tried and i in reg and reg[i]["on"]]; need = -(-v["eligible"] * (d.get("cfg") or {}).get("minSrc", 0) // 100) - v["read"]
    return free[:-(-need * 13 // 10)] if need > 0 and not left(d, run)["sources"] else []

def due(state, sid, now):
    sch = docs(state, "schedules").get(sid)
    if not sch: return {"due": False, "why": "This schedule does not exist"}
    if sch.get("gone") or sch.get("state") in ("paused", "ended", "unsupported"): return {"due": False, "why": "The schedule is " + ("deleted" if sch.get("gone") else sch["state"])}
    J = docs(state, "jobs"); old = lambda j: now - ts(j.get("beat") or j.get("startedAt") or j["at"]) > STALE
    if any(j.get("type") == "full" and j.get("status") == "running" and not old(j) for j in J.values()): return {"due": False, "why": "Another run is in progress"}
    for i, j in sorted(J.items(), reverse=True):                                       # an unfinished run goes first, under its own ID
        if j.get("schedule") == sid and now - ts(j.get("occurrence") or j["at"]) < timedelta(hours=20) and (j.get("status") == "waiting" or j.get("status") == "running" and old(j)): return {"due": True, "continue": True, "job": i, "occurrence": j.get("occurrence", ""), "spec": j["spec"], "plan": j["plan"], "mandate": merged(state, sch)["mandate"], "xlsx": bool(j.get("xlsx")), "drive": j.get("drive") or ""}
    grace = timedelta(hours=min(6, int(sch["n"]) / 2 if sch["unit"] == "hours" else 6)); o = occurrences(sch, now - grace, now + timedelta(minutes=30))
    if not o: return {"due": False, "why": "No run falls at this time"}
    job = f"RUN-{sid}-{o[-1]:%Y%m%d%H%M}"
    if job in J: return {"due": False, "why": f"{job} already exists: {J[job].get('status')}"}
    s = merged(state, sch); spec = {**sch["scope"], "spin": len(docs(state, "runs")) % 7}; spec["budget"] = tuned(spec, s)["budget"]
    return {"due": True, "job": job, "occurrence": f"{o[-1]:%Y-%m-%dT%H:%M:%SZ}", "spec": spec, "plan": allot(spec, s, docs(state, "themes")), "mandate": s["mandate"], "xlsx": bool(sch.get("xlsx")), "drive": sch.get("drive") or ""}

def begin(state, out, job, sid, now):
    o = D.Out(out); at = f"{now:%Y-%m-%dT%H:%M:%SZ}"; row = D.load(state, "jobs").get(job); runs = docs(state, "runs"); run = runs.get(job) or {}; main = docs(state, "settings")["main"]
    if sid:
        x = due(state, sid, now)
        if not x["due"]: raise SystemExit("NOT DUE. " + x["why"] + ". Stop now and write nothing.")
        if x["job"] != job: raise SystemExit(f"The due run is {x['job']}")
        s = merged(state, docs(state, "schedules")[sid])
    else: s = main
    if row:
        d = {**row["data"]}; old = now - ts(d.get("beat") or d.get("startedAt") or d["at"]) > STALE
        if d["status"] not in ("pending", "queued", "needs", "failed", "waiting", "partial") and not (d["status"] == "running" and old): raise SystemExit(f"This job is {d['status']} already. Stop.")
    elif sid:
        d = {"type": "full", "schedule": sid, "occurrence": x["occurrence"], "spec": x["spec"], "plan": x["plan"], "xlsx": x["xlsx"], "drive": x["drive"], "at": at}
        if not x["plan"]["ok"]: d.update(status="failed", startedAt=at, finishedAt=at, error="The saved coverage cannot be searched. Edit the schedule."); o.add("jobs/" + job, d); return o.close(job=job, stop=d["error"])
    else: raise SystemExit("This job is not in the workspace. Stop.")
    d["cfg"] = d.get("cfg") or tuned(d["spec"], s); c = d["cfg"]; d["plan"] = d.get("plan") or allot({**d["spec"], "budget": c["budget"]}, s, docs(state, "themes")); units = d["plan"]["units"]
    if sid and not run and not d.get("sources") and c["run"] != "deep" and d["spec"].get("mode") != "only":      # two schedules on one day do not search the same thing twice
        for i, r in runs.items():
            if now - ts(r.get("finished") or r["date"] + "T00:00:00Z") > timedelta(hours=20): continue
            for a in r.get("areas") or []:
                for u in units:
                    if u["n"] == a["n"] and u["q"] and (a.get("searches") or 0) >= u["q"]: u["skip"] = i
        if all(u.get("skip") for u in units if u["q"]):
            d.update(status="cancelled", startedAt=at, finishedAt=at, error="Not needed: every area was searched earlier the same day, in " + ", ".join(sorted({u["skip"] for u in units if u.get("skip")})) + "."); o.add("jobs/" + job, d); return o.close(job=job, stop=d["error"])
    secs = list(dict.fromkeys(u["sec"] for u in units if u["q"]))
    if not d.get("sources") or "eligible" not in d["sources"]:
        p = W.plan(state, d["plan"].get("budget") or 40, secs, cats=c.get("cats") or [], share=c["minSrc"]); d["sources"] = {"check": [x["id"] for x in p["check"]], "eligible": p["eligible"]}
    if run: d["sources"]["check"] += more_sources(state, d, run)
    reg = W.registry(state); d["sources"]["check"] = [i for i in d["sources"]["check"] if i in reg and reg[i]["on"]]      # paused since then: not searched
    d["batches"] = (d.get("batches") or 0) + 1; B = batch(d, run); d.update(status="running", startedAt=d.get("startedAt") or at, beat=at, error="", finishedAt=""); o.add("jobs/" + job, d, row and row["version"])
    words = [q for r in sorted(runs.values(), key=lambda r: r.get("finished") or r["date"], reverse=True)[:6] for z in r.get("sectors") or [] for q in z.get("queries") or []][:80]
    o.close(job=job, mode=c["name"], batch=f"{d['batches']}, about {B['of'] - 1} more after it", save=(run.get("saves") or 0) + 1, lookbackDays=c["lookback"], enrichment=c["depth"], stopAreaAfter=f"{c['sat']} searches in a row without a new company", plan=[f"{u['q']} × {u['n']} ({u['sec']})" for u in B["units"]], angles=[f"{a['k']} | {a['n']}" for a in B["angles"]],
            sources=[f"{i} | {reg[i]['n']} | {reg[i].get('u') or 'no address, look for it by name'} | {reg[i].get('access') or 'not checked'}" for i in B["sources"]], searchedElsewhereToday=[f"{u['n']}: {u['skip']}" for u in units if u.get("skip")], searchedBefore=words)

def end(state, out, job, res, now):
    row = D.load(state, "jobs").get(job)
    if not row: raise SystemExit("This job is not in the workspace")
    o = D.Out(out); d = row["data"]; run = docs(state, "runs").get(job) or {}; at = f"{now:%Y-%m-%dT%H:%M:%SZ}"; c = d.get("cfg") or {}; L = left(d, run); v = coverage(d, run); more = L["units"] or L["sources"] or run and more_sources(state, d, run); why = ""
    if not run: st = "failed"; why = res.get("error") or "Nothing was saved."
    elif more and not res.get("error") and c.get("auto") and (d.get("batches") or 1) < c.get("maxBatches", 1): st = "waiting"
    else:
        gaps = [u["n"] for u in L["units"]]; st = "partial"; why = res.get("error") or (f"Still to search: {', '.join(gaps[:6])}{' and more' if len(gaps) > 6 else ''}." if gaps else "")
        if not why and c and v["srcPct"] < c["minSrc"]: why = f"Sources read: {v['srcPct']}% of those that fit. The minimum is {c['minSrc']}%."
        if not why and c and v["subPct"] < c["minSub"]: why = f"Areas searched: {v['subPct']}%. The minimum is {c['minSub']}%."
        if not why: st = "done"
    d.update(status=st, error=why, beat=at, coverage=v, left={"searches": sum(u["q"] for u in L["units"]), "areas": len(L["units"]), "sources": len(L["sources"])}, finishedAt="" if st == "waiting" else at)
    if run: d["run"] = job; d["counts"] = run.get("counts")
    if res.get("text"): d["result"] = res["text"]
    if res.get("export") and st != "waiting":
        x = res["export"]
        if x.get("status") not in ("Uploaded", "Upload skipped", "Ready to download"): raise SystemExit("export.status is Uploaded, Upload skipped or Ready to download")
        if x["status"] == "Uploaded" and not x.get("link"): raise SystemExit("Say Uploaded only with the file's link")
        if x["status"] == "Upload skipped" and not x.get("reason"): raise SystemExit("Give the reason for a skipped upload")
        d["export"] = {**x, "at": at}
    o.add("jobs/" + job, d, row["version"]); o.close(status=d["status"], error=d["error"], left=d["left"], coverage=v)

def public(c, r):
    """The research record only: nothing from meetings, referrals, connections or the investor's review."""
    x = {k: v for k, v in c.items() if k == "name" or k not in (c.get("viaFields") or [])}; priv = lambda e: e.get("via") or e.get("status") == "Internal observation" or str(e.get("url") or "").startswith("https://claude.ai/")
    if c.get("sourceCat") in ("Network referral", "Founder meeting", "Connected artifact", "Manual entry"): x["source"] = c["sourceCat"]
    for k in ("evidence", "events"): x[k] = [e for e in c.get(k) or [] if not priv(e)]
    return x
def band(x, s):
    """The same words as the page."""
    if not x: return "Not scored"
    t = s["thresholds"]; n, c = x["score"], x["coverage"]
    if c < t["anyCoverage"]: return "Insufficient evidence"
    if n >= t["conversation"] and c < t["topCoverage"]: return "High potential, limited information"
    return "Priority partner review" if n >= t["priority"] else "Strong candidate for a founder conversation" if n >= t["conversation"] else "Further research required" if n >= t["research"] else "Monitor" if n >= t["monitor"] else "Low current priority"
def run_name(job, at): l = ts(at).astimezone(ZoneInfo("Asia/Kolkata")); return f"Deal-Discovery-Agent_{l:%Y-%m-%d_%H%M}_{job}.xlsx"
def excel(state, job, folder):
    from openpyxl import Workbook; from openpyxl.styles import Alignment, Font, PatternFill; from openpyxl.utils import get_column_letter as L
    C = docs(state, "companies"); R = docs(state, "reviews"); s = docs(state, "settings")["main"]; run = docs(state, "runs").get(job); j = docs(state, "jobs").get(job) or {}
    if not run: raise SystemExit("Save the run first. There is no runs/" + job)
    P = {i: public(c, R.get(i)) for i, c in C.items()}; ch = run.get("changes", []); new = list(dict.fromkeys(z["id"] for z in ch if z["kind"] == "new")); upd = [i for i in dict.fromkeys(z["id"] for z in ch if z["kind"] != "new") if i not in new]
    A = run.get("areas") or []; last = lambda c: D.score(c, s); gaps = [a["n"] for a in A if a.get("planned") and not a.get("searches")]; at = run.get("finished") or run["date"]
    T = lambda i: (lambda c, x: [i, c["name"], c.get("sector"), c.get("sub"), c.get("stage"), c.get("hq"), c.get("funding"), c.get("fundingCr"), c.get("lastFundingDate"), c.get("investors"), c.get("desc"), c.get("founders"), c.get("website"), x and x["score"], x and js_round(x["coverage"] * 100), band(x, s), c.get("critical"), c.get("risks"), c.get("discovered"), c.get("researched")])(P[i], last(P[i]))
    HT = ["Company ID", "Company", "Sector", "Sub-sector", "Stage", "Location", "Funding", "Funding, ₹ crore", "Last funding date", "Investors", "Description", "Founders", "Website", "Agent score", "Evidence coverage, %", "Agent recommendation", "Next diligence question", "Key risks", "Discovered", "Last researched"]
    HS = ["Company ID", "Company", "Score", "Evidence coverage, %", "Team", "Why: team", "Technology", "Why: technology", "Market", "Why: market", "Traction", "Why: traction", "Economics", "Why: economics", "Timing", "Why: timing"]
    def SC(i): c = P[i]; x = last(c); r = c.get("ratings") or {}; w = c.get("reasons") or {}; return [i, c["name"], x and x["score"], x and js_round(x["coverage"] * 100), *[v for k in "BCDEFG" for v in (r.get(k), w.get(k))]]
    B = [("Run summary", ["Item", "Value"], [["Run ID", job], ["Type", run.get("type")], ["Finished, UTC", at], ["Coverage", run.get("scope") or "All sectors"], *([["Research mode", j["cfg"]["name"]], ["Searches, planned and done", f"{coverage(j, run)['planned']} and {coverage(j, run)['done']}"], ["Sources read, of those that fit", f"{coverage(j, run)['read']} of {coverage(j, run)['eligible']}"], ["Areas searched", f"{coverage(j, run)['subsDone']} of {coverage(j, run)['subs']}"], ["Status", {"done": "Completed", "partial": "Partially completed", "waiting": "More batches to come"}.get(j.get("status"), j.get("status"))]] if j.get("cfg") else []), ["Schedule", j.get("schedule") or "None"], ["Complete", "Partial. Not searched: " + ", ".join(gaps) if gaps else "Yes"], ["Companies found", run["counts"].get("discovered", 0)], ["New companies", len(new)], ["Updated companies", len(upd)], ["Repeat finds combined", run["counts"].get("duplicates", 0)], ["Companies in tracker", len(C)], ["Private notes", "Not included"]]),
         ("Scope and coverage", ["Area", "Sector", "Planned searches", "Searches", "Sources read", "Result"], [[a["n"], a["sec"], a.get("planned"), a.get("searches"), a.get("sources"), a.get("status")] for a in A]),
         *([("Research sources", ["Source", "Result", "Pages read", "Companies", "Note"], [[x["n"], {"found": "Relevant items", "none": "Nothing relevant", "failed": "Failed", "restricted": "Restricted", "deferred": "Left for a later run"}[x["result"]], " ".join(p["url"] for p in x.get("pages", [])), ", ".join(P[i]["name"] for i in x.get("ids", []) if i in P), x.get("note")] for x in run["sourceLog"]])] if run.get("sourceLog") else []),
         ("New companies", HT, [T(i) for i in new]), ("Updated companies", ["Company ID", "Company", "What", "Detail"], [[z["id"], z["name"], z["kind"], z["text"]] for z in ch if z["kind"] != "new" and z["kind"] != "your correction kept"]),
         ("Scores", HS, [SC(i) for i in new + upd]), ("Citations", ["Company ID", "Company", "Type", "Claim", "Status", "Publisher", "Link", "Published", "Read"], [[i, P[i]["name"], e.get("cat"), e.get("claim"), e.get("status"), e.get("pub"), e.get("url"), e.get("pdate"), e.get("rdate")] for i in new + upd for e in P[i].get("evidence", [])]),
         ("Tracker", HT, [T(i) for i in sorted(C)])]
    wb = Workbook(); wb.remove(wb.active)
    for name, head, rows in B:
        ws = wb.create_sheet(name); ws.append(head)
        for r in rows: ws.append([str(v) if isinstance(v, (list, dict)) else v for v in r])
        for c in ws[1]: c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="023564"); c.alignment = Alignment(vertical="center", wrap_text=True)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if c.data_type == "f": c.data_type = "s"      # text from the web is never a formula
                c.font = Font(name="Arial", size=10); c.alignment = Alignment(vertical="top", wrap_text=True)
        for k, h in enumerate(head, 1): ws.column_dimensions[L(k)].width = 60 if h in ("Value", "Description", "Claim", "Detail", "Link") or h.startswith("Why") else 34 if h in ("Item", "Area", "Company", "Founders", "Investors", "Next diligence question", "Key risks", "Result", "Sector", "Website", "Agent recommendation") else 15
        ws.freeze_panes = "C2" if head[0] == "Company ID" else "A2"
        if rows and name != "Run summary": ws.auto_filter.ref = ws.dimensions
    os.makedirs(folder, exist_ok=True); p = os.path.join(folder, run_name(job, j.get("startedAt") or at)); wb.save(p); print(p)

def bundle(out):
    root = os.path.join(HERE, ".."); f = {}
    for sub in ("SKILL.md", "LIMITATIONS.md", "SETUP.md", "references", "scripts", "installation/Default-Configuration.json", "installation/Source-Registry.json"):
        p = os.path.join(root, sub)
        for q in [p] if os.path.isfile(p) else [os.path.join(p, x) for x in sorted(os.listdir(p)) if x.endswith((".md", ".py"))]: f[os.path.relpath(q, root).replace(os.sep, "/")] = open(q, encoding="utf-8").read()
    json.dump({"skill": "deal-discovery-agent", "files": f}, open(out, "w", encoding="utf-8"), ensure_ascii=False); print(f"{len(f)} files")

if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(k, d=None):
        if k not in a: return d
        i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    now = ts(opt("--now") or datetime.now(timezone.utc).isoformat()); job = opt("--job"); sid = opt("--schedule"); res = opt("--result")
    if not a: print(__doc__)
    elif a[0] == "plan": print(json.dumps(allot(json.load(open(a[2], encoding="utf-8")), docs(a[1], "settings")["main"], docs(a[1], "themes")), ensure_ascii=False))
    elif a[0] == "due": print(json.dumps(due(a[1], a[2], now), ensure_ascii=False, indent=1))
    elif a[0] == "begin": begin(a[1], a[2], job, sid, now)
    elif a[0] == "end": end(a[1], a[2], job, json.load(open(res, encoding="utf-8")) if res else {}, now)
    elif a[0] == "excel": excel(a[1], job, a[2])
    elif a[0] == "bundle": bundle(a[1])
    else: print(__doc__)

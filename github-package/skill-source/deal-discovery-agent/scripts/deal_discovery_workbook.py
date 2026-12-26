#!/usr/bin/env python3
"""Workbook helper that Claude runs when the workbook is an attached .xlsx file. The investor never runs it.

  add WORKBOOK PACK.json OUT.xlsx        add or enrich companies; never creates duplicates
  decisions WORKBOOK OUT.xlsx            copy valid human decisions into the pipeline, watchlist and archive tabs
  record WORKBOOK DECISIONS.json OUT.xlsx  write decisions that the user stated in this conversation, word for word
  check WORKBOOK                         look for duplicates, broken links and invalid approvals
  dashboard WORKBOOK TEMPLATE.html OUT.html [LABEL]   put the workbook's data into the dashboard page
  export WORKBOOK                        print the data as JSON

Formula cells and human decision cells are never written.
"""
import json, re, sys, unicodedata
from datetime import date, datetime
from urllib.parse import urlparse
from openpyxl import load_workbook

DB, RQ, PL, WL, RJ, RF, MT, SC, SR, RL, SG, TH, WD, ST, EV = ("Discovery Inbox", "Human Review Queue", "Approved Deal Pipeline", "Watchlist", "Rejected and Archived", "Network Referrals", "Meetings and Interactions",
    "Investment Scoring", "Source Registry", "Research Log", "Signal Tracker", "Investment Themes", "Weekly Digest", "Settings and Investment Mandate", "Evidence and Sources")
HUMAN = {"Human decision", "Reviewer name", "Decision date", "Rejection reason", "Reviewer comments", "Override score", "Override reason", "Override by"}
RATING = dict(B="B Team rating", C="C Technology rating", D="D Market rating", E="E Traction rating", F="F Economics rating", G="G Timing rating")
SUFFIX = re.compile(r"\b(private|pvt|limited|ltd|llp|inc|corp|llc|company|co|india)\b\.?", re.I)
SHARED = ("linkedin.com", "crunchbase.com", "tracxn.com", "facebook.com", "x.com", "twitter.com", "medium.com", "substack.com", "github.com")

def norm(n):
    n = unicodedata.normalize("NFKD", str(n or "")).encode("ascii", "ignore").decode().lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", SUFFIX.sub(" ", n)).strip()
def domain(u):
    if not u: return ""
    h = (urlparse(u if "//" in str(u) else "//" + str(u)).hostname or "").lower().removeprefix("www.")
    return "" if any(h == s or h.endswith("." + s) for s in SHARED) else h
def people(s): return {norm(p) for p in re.split(r"[,;&]| and ", str(s or "")) if len(norm(p).split()) >= 2 and "not verified" not in norm(p)}
def day(v):
    if isinstance(v, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", v): return date.fromisoformat(v)
    return v

class Book:
    def __init__(self, path):
        self.wb = load_workbook(path); self.h = {}
        for ws in self.wb:
            if ws.title not in ("Dashboard", ST): self.h[ws.title] = {c.value: c.column for c in ws[1] if c.value}
    def rows(self, t):
        ws, h = self.wb[t], self.h[t]
        for r in range(2, ws.max_row + 1):
            d = {k: ws.cell(r, c).value for k, c in h.items()}
            if any(v not in (None, "") and not str(v).startswith("=") for v in d.values()): yield r, {k: ("" if v is None or str(v).startswith("=") else v) for k, v in d.items()}
    def next_row(self, t):
        used = [r for r, _ in self.rows(t)]; r = max(used, default=1) + 1; ws = self.wb[t]
        if r > ws.max_row: self.extend(t, r)
        return r
    def extend(self, t, r):
        """Copy the last prepared row's formulas down when a tab is full."""
        from openpyxl.formula.translate import Translator
        from copy import copy
        ws = self.wb[t]
        for c in range(1, ws.max_column + 1):
            a, b = ws.cell(r - 1, c), ws.cell(r, c)
            if str(a.value or "").startswith("="): b.value = Translator(a.value, a.coordinate).translate_formula(b.coordinate)
            b._style = copy(a._style)
        print(f"Note: {t} is past its prepared rows. Extend the ranges in lookup formulas, or archive old rows.", file=sys.stderr)
    def write(self, t, r, vals, human=False):
        for k, v in vals.items():
            if k not in self.h[t] or v in (None, ""): continue
            if k in HUMAN and not human: raise ValueError(f"'{k}' is for people only")
            c = self.wb[t].cell(r, self.h[t][k])
            if str(c.value or "").startswith("="): continue
            if isinstance(v, str) and v[:1] in "=+@" : v = "'" + v
            c.value = day(v)
    def add(self, t, vals): r = self.next_row(t); self.write(t, r, vals); return r
    def next_id(self, t, col, prefix, width=4):
        n = [int(m[1]) for _, d in self.rows(t) if (m := re.fullmatch(prefix + r"(\d+)", str(d.get(col, ""))))]
        return f"{prefix}{max(n, default=0) + 1:0{width}d}"
    def setting(self, cell): return self.wb[ST][cell].value
    def team(self): return {str(self.wb[ST][f"D{r}"].value).strip(): str(self.wb[ST][f"F{r}"].value or "") for r in range(48, 58) if self.wb[ST][f"D{r}"].value}

def match(b, c, cache=None):
    """(row, id, how sure, why). 'same' is safe to combine. 'possible' needs a person."""
    n, d, f = norm(c.get("Company name")), domain(c.get("Website")), people(c.get("Founder names")); legal = norm(c.get("Legal name")); best = (None, None, "new", "")
    for r, x in (cache if cache is not None else b.rows(DB)):
        xn, xl, xd = norm(x["Company name"]), norm(x["Legal name"]), domain(x["Website"])
        name = n and n in (xn, xl) or legal and legal in (xn, xl); clash = d and xd and d != xd; shared = f & people(x["Founder names"])
        if d and d == xd: return r, x["Company ID"], "same", "Same website"
        if name and not clash:
            fa, fb = f, people(x["Founder names"])
            if fa and fb and not shared: best = (r, x["Company ID"], "possible", "Same name, different founders")
            elif shared or x["Primary sector"] == c.get("Primary sector") or not c.get("Primary sector"): return r, x["Company ID"], "same", "Same name" + (" and founder" if shared else " and sector")
            else: best = (r, x["Company ID"], "possible", "Same name, different sector")
        elif name: best = (r, x["Company ID"], "possible", "Same name, different website")
        elif best[2] == "new":
            from difflib import SequenceMatcher
            q = SequenceMatcher(None, n, xn).ratio()
            if q >= .9 or (q >= .7 and shared): best = (r, x["Company ID"], "possible", "Similar name" + (" and same founder" if shared else ""))
    return best

VOLATILE = {"Investment stage", "Total disclosed funding", "Last funding round", "Last funding date", "Existing investors", "Current fundraising status", "Commercial traction", "Next action", "Institutional round found"}
def add_pack(b, pack, today=None):
    today = today or pack.get("run", {}).get("date") or date.today().isoformat(); ver = str(b.setting("B7") or "1.0"); res = dict(new=[], updated=[], possible=[], conflicts=[], evidence=0)
    evid = {(d["Company ID"], norm(d["Claim"]), d["Source URL or document"]) for _, d in b.rows(EV)}; sigs = {(d["Company ID"], d["Event category"], str(d["Event date"])[:10]) for _, d in b.rows(SG)}; queued = {d["Company ID"]: r for r, d in b.rows(RQ)}; by_sector = {}
    for it in pack["companies"]:
        c = dict(it["company"]); row, cid, sure, why = match(b, c); syn = it.get("synthetic"); new = sure != "same"; s = by_sector.setdefault(c.get("Primary sector"), [0, 0, 0])
        if new:
            cid = b.next_id(DB, "Company ID", "DS-"); b.add(DB, {**c, "Company ID": cid, "Discovery date": today, "Last updated": today, "Data type": it.get("data_type") or ("Synthetic" if syn else "Live research")}); res["new"].append(c["Company name"]); s[0] += 1
            if sure == "possible": res["possible"].append(f"{c['Company name']} may be {row and b.wb[DB].cell(row, b.h[DB]['Company name']).value}: {why}")
        else:
            old = dict(b.rows(DB))[row]; s[1] += 1; ch = {}
            for k, v in c.items():
                if v in (None, "") or k in ("Company name", "Discovery source", "Discovery source category"): continue
                o = old.get(k, ""); weak = str(o) in ("", "Not verified", "Not disclosed", "None disclosed", "Unknown")
                if weak and str(v) not in ("Not verified", "Unknown"): ch[k] = v
                elif not weak and norm(o) != norm(v) and str(v) not in ("Not verified", "Not disclosed", "Unknown") and day(v) != (o.date() if isinstance(o, datetime) else o):
                    if k in VOLATILE and it.get("replace"): ch[k] = v
                    if k in VOLATILE or k in ("Founder names", "Headquarters", "Founding year"): res["conflicts"].append(f"{old['Company name']}, {k}: '{o}' on file, '{v}' found" + (", updated" if k in ch else ""))
            b.write(DB, row, {**ch, "Last updated": today}); res["updated"].append(old["Company name"])
        for e in it.get("evidence", []):
            key = (cid, norm(e["Claim"]), e.get("Source URL or document", ""))
            if key in evid: continue
            evid.add(key); b.add(EV, {**e, "Evidence ID": b.next_id(EV, "Evidence ID", "EV-", 5), "Company ID": cid}); res["evidence"] += 1
        if it.get("score"): add_score(b, cid, it["score"], today, ver); s[2] += 1
        for g in it.get("signals", []):
            k = (cid, g["Event category"], str(g.get("Event date", ""))[:10])
            if k in sigs: continue
            sigs.add(k); prev = latest_score(b, cid); b.add(SG, {**g, "Signal ID": b.next_id(SG, "Signal ID", "SG-"), "Company ID": cid, "Discovery date": today, "Material": g.get("Material", "Yes")})
            if not new and queued.get(cid) and g.get("Material", "Yes") == "Yes" and it.get("replace"): b.write(RQ, queued[cid], {"What changed": f"{today}: {g['Event description']}"})
        for m in it.get("meetings", []):
            if not any(m.get("Source item ID") and d["Source item ID"] == m["Source item ID"] for _, d in b.rows(MT)): b.add(MT, {**m, "Meeting ID": b.next_id(MT, "Meeting ID", "MT-"), "Company ID": cid, "Data type": "Synthetic" if syn else "Private"})
        if it.get("review"):
            if cid not in queued: queued[cid] = b.add(RQ, {**it["review"], "Company ID": cid, "Added on": today})
            else: b.write(RQ, queued[cid], it["review"])
        it["_id"] = cid
    label = pack.get("run", {}).get("label", "Update")
    for x in pack.get("runs") or [{"Sector": k or "All", "Research status": "Complete"} for k in by_sector]:
        n = by_sector.get(x["Sector"], [0, 0, 0]); b.add(RL, {**x, "Run ID": b.next_id(RL, "Run ID", "RUN-", 3), "Run date": today, "Companies discovered": n[0], "Duplicates identified": n[1], "Companies enriched": n[2], "High-priority opportunities": 0, "Run type": label})
    used = {e.get("Publisher") for i in pack["companies"] for e in i.get("evidence", [])} | {i["company"].get("Discovery source") for i in pack["companies"]}
    for r, d in b.rows(SR):
        if d["Source name"] in used and not all(i.get("synthetic") for i in pack["companies"]): b.write(SR, r, {"Last successful research date": today, "Currently accessible": f"Used on {today}"})
    return res

def latest_score(b, cid):
    rows = [d for _, d in b.rows(SC) if d["Company ID"] == cid]; return max(rows, key=lambda d: d["Score number"], default=None)
def add_score(b, cid, s, today, ver):
    old = latest_score(b, cid); r = {RATING[k]: v for k, v in s.get("ratings", {}).items()}; why = {f"{k} evidence and reason": v for k, v in s.get("reasons", {}).items()}
    if any(v is not None and not s.get("reasons", {}).get(k) for k, v in s.get("ratings", {}).items()): raise ValueError(f"{cid}: every rating needs a written reason")
    if old and str(old["Mandate version"]) == ver and all((old[RATING[k]] if old[RATING[k]] != "" else None) == s.get("ratings", {}).get(k) for k in RATING): return False
    n = max([int(d["Score number"]) for _, d in b.rows(SC) if d["Score number"] != ""], default=0) + 1
    extra = {k: v for k, v in s.items() if k not in ("ratings", "reasons")}; b.add(SC, {"Score number": n, "Company ID": cid, "Scoring date": today, "Mandate version": ver, **r, **why, **extra}); return True

def valid(b, d):
    """Mirror of the 'Decision check' formula."""
    dec, who = d["Human decision"], str(d["Reviewer name"]).strip(); t = b.team()
    if dec in ("", "Pending Review"): return None
    if not who or not d["Decision date"] or who not in t: return None
    return dec if dec != "Approve as Lead" or t[who] == "Yes" else None
def sync_decisions(b, today=None):
    today = today or date.today().isoformat(); out = dict(approved=[], watchlist=[], rejected=[], not_counted=[]); have = {t: {d["Company ID"] for _, d in b.rows(t)} for t in (PL, WL, RJ)}; name = {d["Company ID"]: d["Company name"] for _, d in b.rows(DB)}
    for r, d in b.rows(RQ):
        v, cid = valid(b, d), d["Company ID"]
        if not v:
            if d["Human decision"] not in ("", "Pending Review"): out["not_counted"].append(f"{name.get(cid)}: '{d['Human decision']}' needs a date and a reviewer who is allowed in Settings")
            continue
        s = compute(b, cid); sc = None if s is None or s["score"] is None else round(s["score"], 1)
        if d["Score at decision"] == "" and sc is not None: b.write(RQ, r, {"Score at decision": sc})
        if v == "Approve as Lead" and cid not in have[PL]: b.add(PL, {"Company ID": cid, "Current pipeline stage": "Approved", "Next action": "Arrange introduction", "Follow-up date": d["Follow-up date"]}); out["approved"].append(name[cid])
        if v == "Watchlist" and cid not in have[WL]: b.add(WL, {"Company ID": cid, "Reason for watchlisting": d["Reviewer comments"] or "Added by reviewer", "Previous score": sc, "Monitoring frequency": "Monthly", "Next review date": d["Follow-up date"], "Recommended action": "Look for new evidence"}); out["watchlist"].append(name[cid])
        if v == "Reject" and cid not in have[RJ]: b.add(RJ, {"Company ID": cid, "Conditions for reconsideration": "A material new development"}); out["rejected"].append(name[cid])
    return out

def record(b, items):
    """Transcribes a person's own decisions. The reviewer must be on the team list, so Deal Discovery Agent cannot name itself."""
    t = b.team(); done = []; q = {d["Company ID"]: (r, d) for r, d in b.rows(RQ)}; ids = {norm(d["Company name"]): d["Company ID"] for _, d in b.rows(DB)}
    for i in items:
        if i.get("stated_by_user") is not True: raise ValueError("Only record decisions that the user stated themselves")
        cid = i.get("Company ID") or ids.get(norm(i.get("Company name")))
        if cid not in q: raise ValueError(f"{i.get('Company name') or cid} is not in the review queue")
        if i.get("Reviewer name") not in t: raise ValueError(f"Reviewer '{i.get('Reviewer name')}' is not in the Settings team list")
        if i["Human decision"] == "Approve as Lead" and t[i["Reviewer name"]] != "Yes": raise ValueError(f"{i['Reviewer name']} may not approve leads")
        r, old = q[cid]; prev = f"{str(old['Decision date'])[:10]} {old['Human decision']} by {old['Reviewer name']}. {old['Reviewer comments']}".strip() if old["Human decision"] not in ("", "Pending Review") else ""
        if prev: b.write(RQ, r, {"Earlier decisions": (str(old["Earlier decisions"]) + " | " if old["Earlier decisions"] else "") + prev})
        for h in ("Rejection reason", "Reviewer comments", "Follow-up date"): b.wb[RQ].cell(r, b.h[RQ][h]).value = None
        b.write(RQ, r, {k: i.get(k) for k in ("Human decision", "Reviewer name", "Rejection reason", "Reviewer comments", "Follow-up date")} | {"Decision date": i.get("Decision date") or date.today().isoformat()}, human=True); done.append(f"{i['Human decision']}: {i.get('Company name') or cid}")
    return done

def compute(b, cid):
    """Same arithmetic as the Investment Scoring tab, for use before a spreadsheet program recalculates."""
    s = latest_score(b, cid); c = next((d for _, d in b.rows(DB) if d["Company ID"] == cid), None); ws = b.wb[ST]
    if not s or not c: return None
    w = next(([ws[f"{x}{r}"].value or 0 for x in "FGHIJKL"] for r in range(26, 34) if str(ws[f"D{r}"].value) == str(s["Mandate version"])), None)
    if not w: return None
    fit = [5 if c["Country"].lower() in str(ws["B6"].value).lower() else 0] if c["Country"] else []; sec = {ws[f"D{r}"].value: ws[f"F{r}"].value for r in (6, 7, 8)}; stg = {ws[f"D{r}"].value: ws[f"E{r}"].value for r in range(13, 22)}
    if c["Primary sector"]: fit.append(sec.get(c["Primary sector"], 1))
    if c["Investment stage"] in stg: fit.append(5 if stg[c["Investment stage"]] == "Yes" else 1)
    r = [round(sum(fit) / len(fit) + 1e-9, 1) if len(fit) >= 2 else None] + [None if s[RATING[k]] == "" else float(s[RATING[k]]) for k in "BCDEFG"]; pts = sum(x / 5 * y for x, y in zip(r, w) if x is not None); cov = sum(y for x, y in zip(r, w) if x is not None)
    if all(x is None for x in r[1:]): return dict(score=None, coverage=cov / sum(w), ratings=r)
    calc = pts / cov * 100; ov = s["Override score"] if s["Override score"] != "" and s["Override reason"] and str(s["Override by"]) in b.team() else None
    return dict(score=ov if ov is not None else calc, calculated=calc, coverage=cov / sum(w), low=pts / sum(w) * 100, high=(pts / sum(w) + 1 - cov / sum(w)) * 100, ratings=r)

def check(b):
    out = []; ids = {}; names = {}; doms = {}
    for r, d in b.rows(DB):
        if not d["Company ID"]: out.append(f"{DB} row {r}: no Company ID")
        if d["Company ID"] in ids: out.append(f"{DB} row {r}: ID {d['Company ID']} is used twice")
        ids[d["Company ID"]] = d["Company name"]
        for m, k in ((names, norm(d["Company name"])), (doms, domain(d["Website"]))):
            if k and k in m: out.append(f"Possible duplicate: {d['Company name']} and {m[k]}")
            if k: m[k] = d["Company name"]
    for t in (RQ, PL, WL, RJ, MT, SC, SG, EV):
        seen = set()
        for r, d in b.rows(t):
            if d["Company ID"] not in ids: out.append(f"{t} row {r}: unknown Company ID {d['Company ID'] or '(blank)'}")
            if t in (RQ, PL, WL, RJ) and d["Company ID"] in seen: out.append(f"{t} row {r}: {d['Company ID']} appears twice")
            seen.add(d["Company ID"])
    ok = {d["Company ID"] for _, d in b.rows(RQ) if valid(b, d) == "Approve as Lead"}
    out += [f"{PL}: {ids.get(d['Company ID'])} has no valid human approval" for _, d in b.rows(PL) if d["Company ID"] not in ok]
    for r, d in b.rows(EV):
        if not d["Source URL or document"]: out.append(f"{EV} row {r}: no source")
    w = b.wb[ST]
    for r in range(26, 34):
        if w[f"D{r}"].value and abs(sum(w[f"{x}{r}"].value or 0 for x in "FGHIJKL") - 100) > .01: out.append(f"Settings: weights for version {w[f'D{r}'].value} do not total 100")
    return out

def export(b, label="", asof=None):
    f = lambda v: v.date().isoformat() if isinstance(v, datetime) else v.isoformat() if isinstance(v, date) else v; tabs = {}
    for t in b.h: tabs[t] = [{k: f(v) for k, v in d.items() if v not in ("", None)} for _, d in b.rows(t)]
    ws = b.wb[ST]; st = {f"{c.column_letter}{c.row}": f(c.value) for row in ws["A1:O70"] for c in row if c.value is not None and not str(c.value).startswith("=")}
    return dict(label=label, refreshed=asof or datetime.now().strftime("%Y-%m-%d %H:%M"), settings=st, tabs=tabs)

def main(a):
    if len(a) < 2: sys.exit(__doc__)
    b = Book(a[1])
    if a[0] == "add": r = add_pack(b, json.load(open(a[2], encoding="utf-8"))); r["checks"] = check(b); b.wb.save(a[3]); print(json.dumps(r, indent=1, ensure_ascii=False))
    elif a[0] == "decisions": r = sync_decisions(b); b.wb.save(a[2]); print(json.dumps(r, indent=1, ensure_ascii=False))
    elif a[0] == "record": r = record(b, json.load(open(a[2], encoding="utf-8"))); b.wb.save(a[3]); print("\n".join(r))
    elif a[0] == "check": print("\n".join(check(b)) or "No problems found")
    elif a[0] == "export": print(json.dumps(export(b), ensure_ascii=False, default=str))
    elif a[0] == "dashboard":
        d = json.dumps(export(b, a[4] if len(a) > 4 else ""), ensure_ascii=False, default=str).replace("<", "\\u003c"); h = open(a[2], encoding="utf-8").read(); n = re.sub(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m[1] + d + m[2], h, flags=re.S)
        open(a[3], "w", encoding="utf-8").write(n); print(f"{a[3]}: {len(d) // 1024} KB of data")
    else: sys.exit(__doc__)
if __name__ == "__main__": main(sys.argv[1:])

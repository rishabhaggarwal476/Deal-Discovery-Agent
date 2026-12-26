"""Kinds of run, batches, resuming, coverage and several schedules. Invented records only. Run: python3 tests/test_batches.py"""
import json,os,subprocess,sys,tempfile,copy
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","skill-source","deal-discovery-agent","scripts","")
if not os.path.isdir(S): S=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","skill","deal-discovery-agent","scripts","")
sys.path.insert(0,S); sys.dont_write_bytecode=True
import deal_discovery_runs as H, deal_discovery_store as D
from datetime import datetime,timezone,timedelta
T=tempfile.mkdtemp(); os.makedirs(T+"/st"); ok=[]
def t(n,c,x=""): ok.append(bool(c)); print("PASS" if c else "FAIL",n,"" if c else str(x)[:900])
def run(*a,fail=False):
    p=subprocess.run([sys.executable,"-B",*a],capture_output=True,text=True)
    if p.returncode and not fail: print(p.stderr[-1500:])
    return p
DB={}; V={}
def save(): [json.dump([{"id":i.split("/")[1],"data":x,"version":V[i]} for i,x in DB.items() if i.split("/")[0]==c],open(f"{T}/st/{c}.json","w")) for c in("settings","companies","reviews","requests","runs","themes","sources","registry","jobs","schedules")]
def put(p,x): DB[p]=x; V[p]=V.get(p,0)+1; save()
def apply(out):
    for b in json.load(open(out+"/plan.json"))["batches"]:
        for w in b:
            if w.get("ifVersion",None)!=V.get(w["path"]): raise SystemExit("version refused "+w["path"])
            put(w["path"],json.load(open(w["file_path"])))
d=D.defaults(); put("settings/main",d["settings"]); put("reviews/DS-0001",{"decision":"Pass","opinion":"mine"})
NOW=datetime(2027,1,3,21,35,tzinfo=timezone.utc)
def begin(job,now,*x): r=run(S+"deal_discovery_runs.py","begin",T+"/st",T+"/b","--job",job,"--now",now.isoformat(),*x,fail=True); return (json.loads(r.stdout) if r.returncode==0 else None),r.stderr
def work(job,B,n0,part=None,stop=None):
    import re; ar=[]; k=0
    for x in B["plan"][:stop]: q,n,sec=re.match(r"(\d+) × (.*) \((.*)\)$",x).groups(); ar.append({"n":n,"sec":sec,"planned":int(q),"searches":int(q),"sources":3,"found":1,"status":"Companies found"})
    reg={i:x for i,x in json.load(open(os.path.join(S,"..","installation","Source-Registry.json")))["items"].items()}
    log=[{"id":i.split(" | ")[0],"result":"none","pages":[{"url":(reg[i.split(" | ")[0]].get("u") or "https://a.example")+"/x"}]} for i in B["sources"]]
    pk={"run":{"type":"Sourcing","job":job,"save":B["save"]},"areas":ar,"sectors":[{"sector":a["sec"],"queries":["q "+a["n"]]} for a in ar[:1]],"sourceLog":log,"angles":[{"k":a.split(" | ")[0],"searches":1} for a in B["angles"]],"calls":{"searches":sum(a["searches"] for a in ar),"reads":5},"companies":[{"name":f"Testco {n0+i}","website":f"https://t{n0+i}.example.org","sector":"DeepTech and Industrial","evidence":[{"claim":"c","url":"https://n.example.org"}]} for i in range(3)]}
    json.dump(pk,open(T+"/p.json","w")); r=run(S+"deal_discovery_store.py","merge",T+"/st",T+"/p.json",T+"/m",fail=True)
    if r.returncode==0: apply(T+"/m")
    return r
def end(job,now,**x): json.dump(x,open(T+"/r.json","w")); r=json.loads(run(S+"deal_discovery_runs.py","end",T+"/st",T+"/e","--job",job,"--result",T+"/r.json","--now",now.isoformat()).stdout); apply(T+"/e"); return r
def job(i,rm,**x): sp={"run":rm,"mode":"all","budget":d["modes"][rm]["budget"],**x}; put("jobs/"+i,{"type":"full","status":"queued","spec":sp,"plan":H.allot(sp,d["settings"],{}),"at":"2027-01-03T21:00:00Z"})
job("RUN-d","deep"); B,_=begin("RUN-d",NOW); apply(T+"/b"); t("deep run: five batches of at most 50",sum(int(x.split(" ")[0]) for x in B["plan"])==50 and "4 more" in B["batch"],B["batch"]); t("a batch stays inside 100 web calls",50+len(B["sources"])<=100 and len(B["sources"])<=32); e=len(DB["jobs/RUN-d"]["sources"]["eligible"]); t("all sources that are on count as eligible",e>=300,e); s=DB["jobs/RUN-d"]["plan"]["sectors"]; t("shares stay 45, 25, 30",[round(x["q"]/2.5) for x in s]==[45,25,30],s)
t("a second session cannot take a running job",begin("RUN-d",NOW+timedelta(minutes=5))[0] is None)
r=work("RUN-d",B,0); t("the same part cannot be saved twice",work("RUN-d",B,0).returncode!=0); E=end("RUN-d",NOW+timedelta(minutes=20)); t("after a batch the run waits for the next one, it is not finished",E["status"]=="waiting" and E["left"]["searches"]==200 and not DB["jobs/RUN-d"]["finishedAt"],E)
done={a["n"]:a["searches"] for a in DB["runs/RUN-d"]["areas"]}; seen=set(); n=3; k=1; now=NOW+timedelta(hours=1); allsrc=[*B["sources"]]; an=[*B["angles"]]
B,_=begin("RUN-d",now); apply(T+"/b"); work("RUN-d",B,n,stop=1); n+=3; allsrc+=B["sources"]; an+=B["angles"]
t("a crash in batch 2: not taken over at once",begin("RUN-d",now+timedelta(minutes=30))[0] is None); now+=timedelta(hours=2); q1=B["plan"][0]; B,_=begin("RUN-d",now); t("later it resumes",B is not None); t("without repeating the saved area",sum(u["q"] for u in H.left(DB["jobs/RUN-d"],DB["runs/RUN-d"])["units"])==250-sum(a["searches"] for a in DB["runs/RUN-d"]["areas"]) and B["plan"][0]!=q1,(q1,B["plan"][:2])); apply(T+"/b"); t("no source is checked twice",not set(B["sources"])&set(allsrc))
while True:
    work("RUN-d",B,n); n+=3; allsrc+=B["sources"]; an+=B["angles"]; E=end("RUN-d",now)
    if E["status"]!="waiting": break
    now+=timedelta(hours=1); B,_=begin("RUN-d",now); apply(T+"/b")
R=DB["runs/RUN-d"]; t("the run ends completed with every search done once",E["status"]=="done" and E["coverage"]["done"]==E["coverage"]["planned"]==250,E); t("one record for the whole run",[x for x in DB if x.startswith("runs/")]==["runs/RUN-d"] and R["saves"]==len(R["parts"])); t("sources: no repeats, minimum reached",len(allsrc)==len(set(allsrc)) and E["coverage"]["srcPct"]>=40,E["coverage"]); t("every kind of deep search had its turn",len(R["angles"])==21,len(R["angles"])); t("counts add up",R["counts"]["new"]==n==len(R["newIds"])==len([x for x in DB if x.startswith("companies/")]),R["counts"]); t("the investor's records are untouched",DB["reviews/DS-0001"]=={"decision":"Pass","opinion":"mine"})
Q0={i for i,x in json.load(open(os.path.join(S,"..","installation","Source-Registry.json")))["items"].items() if x["g"] in d["modes"]["quick"]["cats"]}
# limit reached is not complete
put("settings/main",{**d["settings"],"modes":{"general":{"maxBatches":1}}}); job("RUN-g","general"); B,_=begin("RUN-g",now); apply(T+"/b"); work("RUN-g",B,500); E=end("RUN-g",now); t("limit reached: partly completed, never completed",E["status"]=="partial" and "Still to search" in E["error"],E); B,_=begin("RUN-g",now); t("and it can be resumed",B and sum(int(x.split(" ")[0]) for x in B["plan"])==50)
job("RUN-f","quick"); B,_=begin("RUN-f",now); apply(T+"/b"); E=end("RUN-f",now,error="No web search in this session"); t("nothing saved means failed",E["status"]=="failed"); t("quick: news sources only",all(x.split(" | ")[0] in Q0 for x in B["sources"]) and len(B["sources"])<=12 and B["lookbackDays"]==3,B["sources"])
job("RUN-s","quick"); B,_=begin("RUN-s",now); apply(T+"/b"); B["sources"]=[]; work("RUN-s",B,600); E=end("RUN-s",now,error=""); t("missing sources keep it open",E["status"]=="waiting")
# saturation
job("RUN-x","quick",mode="only",areas=["u:Semiconductors"]); B,_=begin("RUN-x",now); apply(T+"/b"); json.dump({"run":{"type":"S","job":"RUN-x","save":1},"areas":[{"n":"Semiconductors","sec":"DeepTech and Industrial","searches":3,"sat":True,"status":"No eligible company"}],"companies":[],"sourceLog":[{"id":i.split(" | ")[0],"result":"restricted"} for i in B["sources"]]},open(T+"/p.json","w")); run(S+"deal_discovery_store.py","merge",T+"/st",T+"/p.json",T+"/m"); apply(T+"/m"); E=end("RUN-x",now); t("saturated area is finished, but restricted sources are not coverage",E["status"]=="waiting" and E["coverage"]["read"]==0 and E["left"]["searches"]==0,E); b1=set(x.split(" | ")[0] for x in B["sources"]); B,_=begin("RUN-x",now); apply(T+"/b"); t("so the next batch plans other sources, and no search again",not B["plan"] and B["sources"] and not b1&set(x.split(" | ")[0] for x in B["sources"]),B); json.dump({"run":{"type":"S","job":"RUN-x","save":B["save"]},"areas":[],"companies":[],"sourceLog":[{"id":i.split(" | ")[0],"result":"failed"} for i in B["sources"]]},open(T+"/p.json","w")); run(S+"deal_discovery_store.py","merge",T+"/st",T+"/p.json",T+"/m"); apply(T+"/m"); E=end("RUN-x",now); t("batch limit reached below the minimum: partly completed",E["status"]=="partial" and "Sources read: 0%" in E["error"],E)
# schedules
sch=lambda **x:{"state":"active","name":"S","tz":"Asia/Kolkata","time":"03:00","start":"2027-01-03","scope":{"run":"general","mode":"all","areas":[],"budget":100},**x}
put("schedules/SCH-g",sch(n=2,unit="days",time="02:00")); put("schedules/SCH-w",sch(n=1,unit="weeks",days=[7],scope={"run":"deep","mode":"all","areas":[],"budget":250})); put("schedules/SCH-m",sch(n=1,unit="months",start="2027-01-31")); put("schedules/SCH-15",sch(n=15,unit="days"))
u=lambda *a:datetime(2027,*a,tzinfo=timezone.utc); IST=lambda x:[(z+timedelta(hours=5.5)).strftime("%d %b %H:%M") for z in x]
t("monthly on the last day uses the 28th",IST(H.occurrences(DB["schedules/SCH-m"],u(1,1),u(4,1)))==["28 Jan 03:00","28 Feb 03:00","28 Mar 03:00"],IST(H.occurrences(DB["schedules/SCH-m"],u(1,1),u(4,1)))); t("every 15 days",IST(H.occurrences(DB["schedules/SCH-15"],u(1,1),u(2,5)))==["03 Jan 03:00","18 Jan 03:00","02 Feb 03:00"]); t("deep on Sundays",IST(H.occurrences(DB["schedules/SCH-w"],u(1,1),u(1,20)))==["03 Jan 03:00","10 Jan 03:00","17 Jan 03:00"])
for k in list(DB):
    if k.startswith(("jobs/","runs/")): DB.pop(k); V.pop(k)
put("settings/main",d["settings"]); x=u(1,4,20,31); w=json.loads(run(S+"deal_discovery_runs.py","due",T+"/st","SCH-g","--now",x.isoformat()).stdout); t("general is due on its day",w["due"],w); B,_=begin(w["job"],x,"--schedule","SCH-g"); apply(T+"/b"); work(w["job"],B,700); end(w["job"],x+timedelta(minutes=20)); w2=json.loads(run(S+"deal_discovery_runs.py","due",T+"/st","SCH-g","--now",(x+timedelta(hours=1)).isoformat()).stdout); t("the next wake-up continues the same run",w2.get("continue") and w2["job"]==w["job"],w2); w3=json.loads(run(S+"deal_discovery_runs.py","due",T+"/st","SCH-g","--now",(x+timedelta(hours=23)).isoformat()).stdout); t("not due the day after",not w3["due"])
B,e=begin(w["job"],x+timedelta(hours=1),"--schedule","SCH-g"); t("claimed under the same ID",B and B["save"]==2,e); apply(T+"/b"); work(w["job"],B,800); end(w["job"],x+timedelta(hours=1,minutes=20))
DB["runs/"+w["job"]]["finished"]="2027-01-04T21:50:00Z"; save()
put("schedules/SCH-q",sch(n=1,unit="days",start="2027-01-05",time="08:00",scope={"run":"quick","mode":"all","areas":[],"budget":30})); y=u(1,5,2,31); w=json.loads(run(S+"deal_discovery_runs.py","due",T+"/st","SCH-q","--now",y.isoformat()).stdout); B,_=begin(w["job"],y,"--schedule","SCH-q"); t("a schedule whose areas were all searched hours ago does not repeat them","Not needed" in B.get("stop","") and json.load(open(T+"/b/jobs__"+w["job"]+".json"))["status"]=="cancelled",B); DB["runs/"+[k for k in DB if k.startswith("runs/")][0][5:]]["areas"]=[a for a in DB["runs/"+[k for k in DB if k.startswith("runs/")][0][5:]]["areas"] if a["sec"]!="DeepTech and Industrial"]; save(); B,_=begin(w["job"],y,"--schedule","SCH-q"); t("with some areas open, only those are searched",len(B["searchedElsewhereToday"])==7 and all("DeepTech" in x for x in B["plan"]),B["plan"][:3]); t("earlier search words are handed over",len(B["searchedBefore"])>0)
print(sum(ok),"of",len(ok)); sys.exit(not all(ok))

"""Research sources: the list, the plan of a run, the log and the upgrade. Invented records only. Run: python3 tests/test_sources.py"""
import json,os,subprocess,sys,tempfile
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","skill-source","deal-discovery-agent","scripts","")
if not os.path.isdir(S): S=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","skill","deal-discovery-agent","scripts","")
sys.dont_write_bytecode=True; os.environ["PYTHONDONTWRITEBYTECODE"]="1"; sys.path.insert(0,S); T=tempfile.mkdtemp(); os.makedirs(T+"/st"); ok=[]
def t(n,c,x=""): ok.append(bool(c)); print("PASS" if c else "FAIL",n,"" if c else str(x)[:900])
def run(*a,fail=False):
    p=subprocess.run([sys.executable,*a],capture_output=True,text=True); 
    if not fail and p.returncode: print(p.stderr[-900:])
    return p
W=lambda c,d:json.dump([{"id":i,"data":x,"version":"v-"+i} for i,x in d.items()],open(f"{T}/st/{c}.json","w"))
run(S+"deal_discovery_store.py","start",T+"/new"); L=json.load(open(T+"/new/plan.json")); ps=[p["path"] for b in L["batches"] for p in b]; t("a new workspace gets the full list",ps.count("registry/defaults")==1)
g=lambda p:json.load(open(f"{T}/new/{p}.json")); W("settings",{"main":g("settings__main")}); W("companies",{}); W("reviews",{}); W("requests",{}); W("runs",{}); W("themes",{}); W("sources",{})
D=g("registry__defaults"); t("at least the 249 earlier sources and the new ones",len(D["items"])>=310,len(D["items"]))
import deal_discovery_sources as Z
u={"n":"Hospital Times Test","u":"https://hospitaltimes.example.org/startups","g":"Healthcare and life sciences","s":["Healthcare and Life Sciences"],"k":"ongoing","on":True,"user":True,"p":1}
W("registry",{"defaults":D,"S-abc":u,"entrackr":{"on":False}}); R=Z.registry(T+"/st"); t("your source is on, the paused one is off",R["S-abc"]["on"] and not R["entrackr"]["on"])
W("jobs",{"RUN-t1":{"type":"full","status":"queued","spec":{"mode":"all","budget":40},"plan":json.loads(run(S+"deal_discovery_runs.py","plan",T+"/st",(json.dump({"mode":"all","budget":40},open(T+"/spec.json","w")),T+"/spec.json")[1]).stdout),"at":"2026-12-26T00:00:00Z"}})
o=json.loads(run(S+"deal_discovery_runs.py","begin",T+"/st",T+"/b","--job","RUN-t1").stdout); t("run start lists sources, yours first",o["sources"][0].startswith("S-abc") and len(o["sources"])==24,(len(o["sources"]),o["sources"][:3])); t("the paused source is not in the plan",not any(x.startswith("entrackr ") for x in o["sources"])); J=json.load(open(T+"/b/jobs__RUN-t1.json")); t("the job keeps the source plan",J["sources"]["check"][0]=="S-abc" and "entrackr" not in J["sources"]["eligible"]); secs={s for x in J["sources"]["check"] for s in R[x]["s"]}; t("all three sectors and general sources are covered",len(secs)==3 and any(not R[x]["s"] for x in J["sources"]["check"]))
W("jobs",{"RUN-t1":J}); a,b,c=J["sources"]["check"][1:4]
pack={"run":{"type":"Sourcing","job":"RUN-t1"},"areas":[],"sectors":[],"companies":[{"name":"Testline Bio","website":"https://testline.example.org","sector":"Healthcare and Life Sciences","source":"Hospital Times Test","sourceCat":"Healthcare and life sciences","evidence":[{"claim":"Raised a seed round","url":"https://hospitaltimes.example.org/startups/testline","pub":"Hospital Times Test"}]}],
 "sourceLog":[{"id":"S-abc","result":"found","pages":[{"url":"https://hospitaltimes.example.org/startups/testline","title":"T"}],"names":["Testline Bio"]},{"id":a,"result":"none","pages":[]},{"id":b,"result":"restricted","note":"Sign-in needed"},{"id":c,"result":"none","pages":[{"url":"https://elsewhere.example.net/x"}]}]}
json.dump(pack,open(T+"/p.json","w")); r=run(S+"deal_discovery_store.py","merge",T+"/st",T+"/p.json",T+"/m"); X=json.load(open(T+"/m/runs__RUN-t1.json")); by={x["id"]:x for x in X["sourceLog"]}
t("company is traced to the source",by["S-abc"]["ids"]==["DS-0001"],by["S-abc"]); t("no page read means failed, never 'nothing relevant'",by[a]["result"]=="failed"); t("a page of another site does not count",by[c]["result"]=="failed"); t("restricted stays restricted",by[b]["result"]=="restricted" and not by[b]["pages"]); import deal_discovery_runs as H; t("sources not reached stay in the queue",len(H.left(J,X)["sources"])==len(J["sources"]["check"])-4)
st=json.load(open(T+"/m/registry__status.json"))["items"]; t("success date only for a real success",st["S-abc"].get("ok") and not st[a].get("ok") and st[a]["try"]); t("deferred sources keep no attempt date",len(st)==4)
W("registry",{"defaults":D,"S-abc":u,"entrackr":{"on":False},"status":{"items":st}}); p=json.loads(run(S+"deal_discovery_sources.py","plan",T+"/st","--budget","40").stdout); t("the next run starts with sources not tried yet",not {x["id"] for x in p["check"]}&set(st)); t("the paused source is still skipped",all(x["id"]!="entrackr" for x in p["check"]))
old={"items":{**D["items"]},"version":1}; [old["items"].pop(k) for k in("openai","ubs")]; W("registry",{"defaults":old,"S-abc":u,"entrackr":{"on":False}}); R=Z.registry(T+"/st"); t("an older stored list is completed, choices stay",("openai" in R) and not R["entrackr"]["on"] and "S-abc" in R)
W("registry",{}); W("sources",{"x":{"cat":"Old","items":[{"name":"My Old Gazette","url":"https://gazette.example.org","sector":"All","sub":"No"}]}}); t("a source saved by an earlier version is kept","my-old-gazette" in Z.registry(T+"/st"))
json.dump([{"id":"nope","result":"none"}],open(T+"/bad.json","w")); t("an unknown source is refused",run(S+"deal_discovery_sources.py","check",T+"/st",T+"/x",T+"/bad.json",fail=True).returncode!=0)
json.dump([{"id":"openai","result":"none","pages":[{"url":"https://openai.com/news/a"}]}],open(T+"/g.json","w")); t("an access check saves a status only",json.loads(run(S+"deal_discovery_sources.py","check",T+"/st",T+"/y",T+"/g.json").stdout)["documents"]==1)
p=Z.plan(T+"/st",60,["DeepTech and Industrial"]); t("a DeepTech run takes no healthcare-only source",all(not x.get("s") or "DeepTech and Industrial" in x["s"] for x in p["check"]))
print(sum(ok),"of",len(ok)); sys.exit(not all(ok))

"""Rebuilds the workspace page from its parts. Run from this folder: python3 build.py"""
import json
S = "../skill-source/deal-discovery-agent/"; read = lambda p: open(p, encoding="utf-8").read(); demo = json.loads(read(S + "demo/demo-records.json")); demo["expected"] = json.loads(read(S + "demo/expected-results.json"))
block = lambda i, x: f'<script type="application/json" id="{i}">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + "</script>\n"
a = read("a.html").replace("/*FONT*/", read("fonts/inter.css")).replace("/*THEME*/", read("theme.css")); k = a.rindex("<script>")
open("index.html", "w", encoding="utf-8").write(a[:k] + block("defaults", json.loads(read(S + "installation/Default-Configuration.json"))) + block("registry", json.loads(read(S + "installation/Source-Registry.json"))) + block("demo-data", demo) + a[k:] + "".join(read(x + ".js") for x in "bcdfghijkle"))
print("Wrote index.html. Copy it over " + S + "installation/Deal-Discovery-Agent-Workspace.html")

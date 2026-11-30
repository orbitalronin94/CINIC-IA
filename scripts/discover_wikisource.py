#!/usr/bin/env python3
"""Discover Spanish Wikisource candidates; never promotes rights automatically."""
from __future__ import annotations
import json, re, time
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "corpus" / "discovery"
API = "https://es.wikisource.org/w/api.php"
CATEGORIES = [
    "Categoría:Filosofía", "Categoría:Filósofos", "Categoría:Anarquismo",
    "Categoría:Anarquistas", "Categoría:Política", "Categoría:Filósofos políticos",
    "Categoría:Ética", "Categoría:Lógica", "Categoría:Epistemología",
    "Categoría:Religión", "Categoría:Ensayos", "Categoría:Literatura filosófica",
    "Categoría:Socialismo", "Categoría:Liberalismo", "Categoría:Estoicismo",
    "Categoría:Epicureísmo", "Categoría:Nihilismo", "Categoría:Existencialismo",
]
HEADERS = {"User-Agent": "CINIC-IA-corpus-discovery/0.2 (open cultural corpus research)"}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session(); s.headers.update(HEADERS)
    found = {}
    errors = []
    for category in CATEGORIES:
        params = {"action":"query","format":"json","list":"categorymembers",
                  "cmtitle":category,"cmnamespace":0,"cmlimit":"max"}
        try:
            while True:
                r=s.get(API,params=params,timeout=60); r.raise_for_status()
                payload=r.json()
                for page in payload.get("query",{}).get("categorymembers",[]):
                    title=page["title"]
                    if title not in found:
                        found[title]={"title":title,"pageid":page.get("pageid"),
                                      "discovered_in":[category],
                                      "rights_status":"review_required",
                                      "download":False,
                                      "philosophical_relation":"unclassified",
                                      "review_note":"Discovery only. Verify author death date, translator, edition, source and Spanish public-domain status before approval."}
                    elif category not in found[title]["discovered_in"]:
                        found[title]["discovered_in"].append(category)
                cont=payload.get("continue")
                if not cont: break
                params.update(cont)
                time.sleep(0.15)
            print(f"DISCOVERED category={category} total={len(found)}")
        except Exception as e:
            errors.append({"category":category,"error":str(e)})
            print(f"WARNING category={category}: {e}")
        time.sleep(0.4)
    rows=sorted(found.values(),key=lambda x:x["title"].casefold())
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    payload={"generated_at":datetime.now(timezone.utc).isoformat(),
             "source":"es.wikisource.org MediaWiki categorymembers API",
             "candidate_count":len(rows),"accepted_count":0,
             "policy":"Candidates are NOT accepted documents. No rights inference or automatic training inclusion.",
             "categories":CATEGORIES,"errors":errors,"candidates":rows}
    path=OUT/f"wikisource-candidates-{stamp}.json"
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"CANDIDATES={len(rows)} ACCEPTED=0 ERRORS={len(errors)} FILE={path}")
    return 0 if rows else 1

if __name__=="__main__":
    raise SystemExit(main())

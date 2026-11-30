#!/usr/bin/env python3
"""Discover Spanish Wikisource works recursively; discovery never grants rights."""
from __future__ import annotations
import json, time
from collections import deque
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
    "Categoría:Historia de la filosofía", "Categoría:Filosofía antigua",
    "Categoría:Filosofía moderna", "Categoría:Filosofía política",
    "Categoría:Pensamiento político", "Categoría:Ateísmo", "Categoría:Humanismo",
    "Categoría:Ilustración", "Categoría:Sociología", "Categoría:Psicología",
    "Categoría:Ciencia", "Categoría:Economía", "Categoría:Derecho",
]
MAX_CATEGORIES = 2500
HEADERS = {"User-Agent": "CINIC-IA-corpus-discovery/0.3 (open cultural corpus research)"}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session(); s.headers.update(HEADERS)
    queue = deque((name, 0) for name in CATEGORIES)
    visited = set()
    found = {}
    errors = []
    while queue and len(visited) < MAX_CATEGORIES:
        category, depth = queue.popleft()
        if category in visited or depth > 3:
            continue
        visited.add(category)
        params = {"action":"query","format":"json","list":"categorymembers",
                  "cmtitle":category,"cmtype":"page|subcat","cmlimit":"max"}
        try:
            while True:
                r=s.get(API,params=params,timeout=60); r.raise_for_status()
                payload=r.json()
                if "error" in payload:
                    raise RuntimeError(payload["error"])
                for member in payload.get("query",{}).get("categorymembers",[]):
                    title=member["title"]
                    if member.get("ns")==14:
                        if depth < 3 and title not in visited:
                            queue.append((title,depth+1))
                        continue
                    if member.get("ns") != 0:
                        continue
                    if title not in found:
                        found[title]={"title":title,"pageid":member.get("pageid"),
                                      "discovered_in":[category],
                                      "rights_status":"review_required","download":False,
                                      "philosophical_relation":"unclassified",
                                      "review_note":"Discovery only. Verify author death date, translator, edition, source and Spanish public-domain status before approval."}
                    elif category not in found[title]["discovered_in"]:
                        found[title]["discovered_in"].append(category)
                cont=payload.get("continue")
                if not cont: break
                params.update(cont)
                time.sleep(0.1)
            print(f"CATEGORY_OK {category} depth={depth} candidates={len(found)}")
        except Exception as e:
            errors.append({"category":category,"error":str(e)})
            print(f"CATEGORY_ERROR {category}: {e}")
        time.sleep(0.2)
    rows=sorted(found.values(),key=lambda x:x["title"].casefold())
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    payload={"generated_at":datetime.now(timezone.utc).isoformat(),
             "source":"es.wikisource.org MediaWiki categorymembers API",
             "candidate_count":len(rows),"accepted_count":0,
             "visited_categories":len(visited),"max_categories":MAX_CATEGORIES,
             "policy":"Candidates are NOT accepted documents. No rights inference or automatic training inclusion.",
             "root_categories":CATEGORIES,"errors":errors,"candidates":rows}
    path=OUT/f"wikisource-candidates-{stamp}.json"
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"CANDIDATES={len(rows)} ACCEPTED=0 CATEGORIES={len(visited)} ERRORS={len(errors)} FILE={path}")
    return 0 if rows else 1

if __name__=="__main__":
    raise SystemExit(main())

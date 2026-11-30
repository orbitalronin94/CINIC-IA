#!/usr/bin/env python3
"""Discover Spanish Wikisource works recursively; discovery never grants rights."""
from __future__ import annotations
import json,time,sys
from collections import deque
from datetime import datetime,timezone
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"corpus"/"discovery"
API="https://es.wikisource.org/w/api.php"
CATEGORIES=[
"Categoría:Filosofía","Categoría:Filósofos","Categoría:Anarquismo","Categoría:Anarquistas",
"Categoría:Política","Categoría:Filósofos políticos","Categoría:Ética","Categoría:Lógica",
"Categoría:Epistemología","Categoría:Religión","Categoría:Ensayos","Categoría:Literatura filosófica",
"Categoría:Socialismo","Categoría:Liberalismo","Categoría:Estoicismo","Categoría:Epicureísmo",
"Categoría:Nihilismo","Categoría:Existencialismo","Categoría:Historia de la filosofía",
"Categoría:Filosofía antigua","Categoría:Filosofía moderna","Categoría:Filosofía política",
"Categoría:Pensamiento político","Categoría:Ateísmo","Categoría:Humanismo","Categoría:Ilustración",
"Categoría:Sociología","Categoría:Psicología","Categoría:Ciencia","Categoría:Economía","Categoría:Derecho"]
MAX_CATEGORIES=180; MAX_DEPTH=3
HEADERS={"User-Agent":"CINIC-IA corpus discovery bot (open research; contact via repository issues)"}
def get_json(s,params,retries=7):
    for attempt in range(retries):
        r=s.get(API,params=params,timeout=90)
        if r.status_code==429 or r.status_code>=500:
            raw=r.headers.get("Retry-After")
            delay=float(raw) if raw and raw.isdigit() else min(180,20*(2**attempt))
            print(f"HTTP {r.status_code}; backoff {delay:.0f}s",file=sys.stderr)
            r.close();time.sleep(delay);continue
        r.raise_for_status();p=r.json()
        if "error" in p:
            if p["error"].get("code")=="maxlag":time.sleep(20*(attempt+1));continue
            raise RuntimeError(p["error"])
        return p
    raise RuntimeError("retry budget exhausted")
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    s=requests.Session();s.headers.update(HEADERS)
    q=deque((x,0) for x in CATEGORIES);seen=set();found={};errors=[]
    while q and len(seen)<MAX_CATEGORIES:
        cat,depth=q.popleft()
        if cat in seen or depth>MAX_DEPTH:continue
        seen.add(cat);params={"action":"query","format":"json","list":"categorymembers",
            "cmtitle":cat,"cmtype":"page|subcat","cmlimit":"max","maxlag":5}
        try:
            while True:
                p=get_json(s,params)
                for m in p.get("query",{}).get("categorymembers",[]):
                    title=m["title"]
                    if m.get("ns")==14:
                        if depth<MAX_DEPTH and title not in seen:q.append((title,depth+1))
                    elif m.get("ns")==0:
                        row=found.setdefault(title,{"title":title,"pageid":m.get("pageid"),
                            "discovered_in":[],"rights_status":"review_required","download":False,
                            "philosophical_relation":"unclassified",
                            "review_note":"Discovery only: verify author, translator, edition and Spanish public-domain status."})
                        if cat not in row["discovered_in"]:row["discovered_in"].append(cat)
                cont=p.get("continue")
                if not cont:break
                params.update(cont);time.sleep(1)
            print(f"CATEGORY_OK {cat} depth={depth} candidates={len(found)}")
        except Exception as e:
            errors.append({"category":cat,"error":str(e)})
            print(f"CATEGORY_ERROR {cat}: {e}",file=sys.stderr)
        time.sleep(5)
    rows=sorted(found.values(),key=lambda x:x["title"].casefold())
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report={"generated_at":datetime.now(timezone.utc).isoformat(),"source":"es.wikisource.org MediaWiki API",
        "candidate_count":len(rows),"accepted_count":0,"visited_categories":len(seen),
        "max_categories":MAX_CATEGORIES,"errors":errors,"candidates":rows,
        "policy":"Discovery is not approval; no candidate is automatically downloaded or used for training."}
    path=OUT/f"wikisource-candidates-{stamp}.json"
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"CANDIDATES={len(rows)} ACCEPTED=0 CATEGORIES={len(seen)} ERRORS={len(errors)} FILE={path}")
    return 0 if rows else 1
if __name__=="__main__":raise SystemExit(main())

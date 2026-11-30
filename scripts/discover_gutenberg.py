#!/usr/bin/env python3
"""Discover Spanish-language philosophy and political thought ebooks via Gutendex.
Project Gutenberg's US public-domain status is NOT automatically valid in Spain.
"""
from __future__ import annotations
import json,re,time
from datetime import datetime,timezone
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"corpus"/"discovery"/"gutenberg-candidates.json"
API="https://gutendex.com/books/"
SEARCHES=["filosofía","filosofia","ética","etica","política","politica","anarquismo",
          "sociología","sociologia","psicología","psicologia","lógica","logica",
          "religión","religion","derecho","economía","economia","estoicismo",
          "epicureísmo","Platón","Aristóteles","Séneca","Cicerón","Spinoza",
          "Kant","Rousseau","Hobbes","Locke","Maquiavelo","Nietzsche"]
HEADERS={"User-Agent":"CINIC-IA research corpus discovery (contact via GitHub repository)"}
def norm(s): return re.sub(r"[^a-z0-9]+"," ",s.casefold()).strip()
def main():
    s=requests.Session();s.headers.update(HEADERS)
    found={};errors=[]
    for term in SEARCHES:
        url=API;params={"languages":"es","search":term}
        try:
            pages=0
            while url and pages<5:
                r=s.get(url,params=params if pages==0 else None,timeout=60);r.raise_for_status()
                payload=r.json()
                for book in payload.get("results",[]):
                    formats=book.get("formats",{})
                    text_url=formats.get("text/plain; charset=utf-8") or formats.get("text/plain")
                    if not text_url: continue
                    key=str(book.get("id"))
                    row=found.setdefault(key,{
                      "source_id":"gutenberg:"+key,"gutenberg_id":book.get("id"),
                      "title":book.get("title"),"authors":book.get("authors",[]),
                      "translators":book.get("translators",[]),"languages":book.get("languages",[]),
                      "subjects":book.get("subjects",[]),"bookshelves":book.get("bookshelves",[]),
                      "download_count":book.get("download_count"),"text_url":text_url,
                      "catalogue_url":f"https://www.gutenberg.org/ebooks/{key}",
                      "source":"Project Gutenberg via Gutendex API",
                      "rights_status":"review_required","download":False,
                      "philosophical_relation":"unclassified",
                      "review_note":"Gutenberg generally asserts US public-domain status. Verify Spanish/EU copyright term, author death date, translator and edition before download/training."
                    })
                url=payload.get("next");pages+=1;time.sleep(0.35)
            print(f"SEARCH_OK {term!r} total_candidates={len(found)}")
        except Exception as e:
            errors.append({"term":term,"error":str(e)})
            print(f"SEARCH_ERROR {term!r}: {e}")
        time.sleep(0.5)
    rows=sorted(found.values(),key=lambda x:(x.get("title") or "").casefold())
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps({
      "generated_at":datetime.now(timezone.utc).isoformat(),
      "source":"Gutendex API / Project Gutenberg",
      "searches":SEARCHES,"candidate_count":len(rows),"downloaded_count":0,"accepted_count":0,
      "errors":errors,"policy":"Discovery only. US public-domain status does not establish Spanish/EU public-domain status.",
      "candidates":rows
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"GUTENBERG_CANDIDATES={len(rows)} DOWNLOADED=0 ACCEPTED=0 ERRORS={len(errors)}")
    return 0 if rows else 1
if __name__=="__main__": raise SystemExit(main())

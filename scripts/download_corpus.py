#!/usr/bin/env python3
"""Batch-download only rights-approved Wikisource entries, with polite retry and provenance."""
from __future__ import annotations
import hashlib, json, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"corpus"/"sources.json"; OUT=ROOT/"corpus"/"raw"/"wikisource"; RECORDS=ROOT/"corpus"/"manifests"
API="https://es.wikisource.org/w/api.php"
HEADERS={"User-Agent":"CINIC-IA corpus acquisition bot (open research; contact via repository issues)"}
def get_json(session,params,retries=8):
    for attempt in range(retries):
        response=session.get(API,params=params,timeout=90)
        if response.status_code==429 or response.status_code>=500:
            raw=response.headers.get("Retry-After")
            delay=float(raw) if raw and raw.isdigit() else min(180,15*(2**attempt))
            print(f"HTTP {response.status_code}; backoff {delay:.0f}s",file=sys.stderr)
            response.close(); time.sleep(delay); continue
        response.raise_for_status(); payload=response.json()
        if "error" in payload:
            if payload["error"].get("code")=="maxlag":
                time.sleep(min(120,10*(attempt+1))); continue
            raise RuntimeError(payload["error"])
        return response,payload
    raise RuntimeError("Retry budget exhausted after rate limits/server errors")
def slug(value):
    return re.sub(r"[^a-z0-9]+","-",value.lower()).strip("-") or "document"
def main():
    data=json.loads(MANIFEST.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True,exist_ok=True); RECORDS.mkdir(parents=True,exist_ok=True)
    approved=[x for x in data["sources"] if x.get("download") and x.get("rights_status")=="approved_pd_es"]
    print(f"APPROVED_BY_MANIFEST={len(approved)}")
    records=[]; failures=[]; session=requests.Session(); session.headers.update(HEADERS)
    for offset in range(0,len(approved),20):
        batch=approved[offset:offset+20]
        params={"action":"query","format":"json","prop":"extracts|revisions","rvprop":"ids",
            "rvlimit":1,"explaintext":1,"redirects":1,"exchars":1000000,"maxlag":5,
            "titles":"|".join(x["page_title"] for x in batch)}
        try:
            response,payload=get_json(session,params)
            query=payload.get("query",{})
            pages=query.get("pages",{})
            by_title={}
            for p in pages.values():
                by_title[p.get("title","").replace(" ","_").casefold()]=p
            aliases={}
            for group in (query.get("normalized",[]),query.get("redirects",[])):
                for entry in group:
                    aliases[entry.get("from","").replace(" ","_").casefold()] = entry.get("to","").replace(" ","_").casefold()
            for item in batch:
                key=item["page_title"].replace(" ","_").casefold()
                resolved=aliases.get(key,key)
                page=by_title.get(resolved) or by_title.get(key)
                try:
                    body=(page.get("extract") or "").strip() if page else ""
                    if not body or page.get("missing") is not None:
                        raise RuntimeError(f"Page missing or empty: {item['page_title']}")
                    body=re.sub(r"\n{3,}","\n\n",body).strip()+"\n"
                    path=OUT/(slug(item["id"])+".txt"); path.write_text(body,encoding="utf-8")
                    digest=hashlib.sha256(body.encode("utf-8")).hexdigest()
                    records.append({"id":item["id"],"title":item["title"],"author":item["author"],
                        "translator":item.get("translator"),"source_url":item["url"],"retrieved_url":response.url,
                        "page_id":page.get("pageid"),"revision_id":page.get("revisions",[{}])[0].get("revid") if page.get("revisions") else None,
                        "rights_status":item["rights_status"],"rights_note":item.get("rights_note"),
                        "sha256":digest,"characters":len(body),"file":str(path.relative_to(ROOT)),
                        "retrieved_at":datetime.now(timezone.utc).isoformat()})
                    print(f"OK {item['id']} chars={len(body)} sha256={digest[:16]}")
                except Exception as exc:
                    failures.append({"id":item["id"],"error":str(exc)})
                    print(f"ERROR {item['id']}: {exc}",file=sys.stderr)
            time.sleep(8)
        except Exception as exc:
            for item in batch: failures.append({"id":item["id"],"error":str(exc)})
            print(f"BATCH_ERROR offset={offset}: {exc}",file=sys.stderr)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report={"documents":records,"failures":failures,"approved_manifest_count":len(approved),
        "downloaded_count":len(records),"failed_count":len(failures)}
    (RECORDS/f"wikisource-{stamp}.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"DOWNLOAD_SUMMARY downloaded={len(records)} failed={len(failures)}")
    return 0 if records and not failures else 1
if __name__=="__main__": raise SystemExit(main())

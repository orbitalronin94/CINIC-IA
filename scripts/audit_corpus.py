#!/usr/bin/env python3
"""Audit downloaded corpus artifacts; accepted count requires provenance and quality gates."""
from __future__ import annotations
import hashlib, json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"corpus"/"raw"/"wikisource"
MANIFESTS=ROOT/"corpus"/"manifests"
REPORTS=ROOT/"corpus"/"audit"
MIN_CHARS=500

def main():
    REPORTS.mkdir(parents=True,exist_ok=True)
    records=[]
    for mp in sorted(MANIFESTS.glob("wikisource-*.json")):
        try:
            payload=json.loads(mp.read_text(encoding="utf-8"))
            records.extend(payload.get("documents",[]))
        except Exception as e:
            print(f"BAD_MANIFEST {mp.name}: {e}")
    latest={}
    for row in records:
        # Keep newest record per source id; manifests are append-only.
        key=row.get("id")
        if key: latest[key]=row
    by_hash=defaultdict(list)
    audited=[]
    for sid,row in sorted(latest.items()):
        rel=row.get("file","")
        path=ROOT/rel
        problems=[]
        if not path.is_file():
            problems.append("missing_file")
            text=""
        else:
            text=path.read_text(encoding="utf-8",errors="replace").strip()
        chars=len(text)
        digest=hashlib.sha256((text+"\n").encode("utf-8")).hexdigest() if text else None
        if chars<MIN_CHARS: problems.append("too_short")
        if not row.get("page_id"): problems.append("missing_page_id")
        if not row.get("revision_id"): problems.append("missing_revision_id")
        if not row.get("source_url"): problems.append("missing_source_url")
        if not row.get("author"): problems.append("missing_author")
        if digest: by_hash[digest].append(sid)
        audited.append({"id":sid,"title":row.get("title"),"author":row.get("author"),
                        "file":rel,"characters":chars,"sha256":digest,
                        "source_url":row.get("source_url"),
                        "page_id":row.get("page_id"),"revision_id":row.get("revision_id"),
                        "rights_status":row.get("rights_status"),
                        "quality_status":"pending","problems":problems})
    duplicates={h:ids for h,ids in by_hash.items() if len(ids)>1}
    duplicate_ids={sid for ids in duplicates.values() for sid in ids}
    accepted=0
    for row in audited:
        if row["id"] in duplicate_ids: row["problems"].append("duplicate_content")
        # This is an automated quality/provenance pass, not a legal determination.
        if not row["problems"] and row["rights_status"]=="approved_pd_es":
            row["quality_status"]="quality_pass_rights_status_unverified"
            accepted+=1
        elif not row["problems"]:
            row["quality_status"]="quality_pass_rights_review_required"
    report={"documents_seen":len(audited),"quality_pass_with_manifest_rights_flag":accepted,
            "unique_sha256":len(by_hash),"duplicate_groups":len(duplicates),
            "minimum_characters":MIN_CHARS,
            "important":"A quality pass does NOT independently establish copyright status. Human review of author, translator, edition and jurisdiction remains mandatory.",
            "duplicates":duplicates,"documents":audited}
    out=REPORTS/"latest-audit.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"SEEN={len(audited)} QUALITY_PASS={accepted} DUPLICATE_GROUPS={len(duplicates)} REPORT={out}")
    # Do not fail the workflow just because candidates fail quality; report all failures.
    return 0
if __name__=="__main__": raise SystemExit(main())

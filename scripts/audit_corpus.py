#!/usr/bin/env python3
"""Audit all acquired corpus texts (Wikisource and BNE), hashes, length and duplicates."""
from __future__ import annotations
import hashlib,json
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFESTS=ROOT/"corpus"/"manifests"; REPORTS=ROOT/"corpus"/"audit"
MIN_CHARS=500

def main():
    REPORTS.mkdir(parents=True,exist_ok=True)
    records=[]
    for pattern,key in (("wikisource-*.json","documents"),("bne-*.json","records")):
        for mp in sorted(MANIFESTS.glob(pattern)):
            try:
                payload=json.loads(mp.read_text(encoding="utf-8"))
                records.extend(payload.get(key,[]))
            except Exception as e: print(f"BAD_MANIFEST {mp.name}: {e}")
    latest={}
    for row in records:
        sid=row.get("id")
        if sid: latest[sid]=row
    by_hash=defaultdict(list); audited=[]
    for sid,row in sorted(latest.items()):
        rel=row.get("file",""); path=ROOT/rel; problems=[]
        if not path.is_file():
            problems.append("missing_file"); body=""
        else:
            body=path.read_text(encoding="utf-8",errors="replace").strip()
        chars=len(body)
        digest=hashlib.sha256((body+"\n").encode("utf-8")).hexdigest() if body else None
        if chars<MIN_CHARS: problems.append("too_short")
        expected=row.get("sha256")
        if expected and digest and expected!=digest: problems.append("sha256_mismatch")
        if not expected: problems.append("missing_sha256")
        if not row.get("source_url"): problems.append("missing_source_url")
        if not row.get("author"): problems.append("missing_author")
        if row.get("source","").casefold()=="wikisource":
            if not row.get("page_id"): problems.append("missing_page_id")
            if not row.get("revision_id"): problems.append("missing_revision_id")
        if digest: by_hash[digest].append(sid)
        audited.append({"id":sid,"title":row.get("title"),"author":row.get("author"),
            "file":rel,"characters":chars,"sha256":digest,"source_url":row.get("source_url"),
            "rights_status":row.get("rights_status",row.get("work_rights")),
            "philosophical_relation":row.get("philosophical_relation","unclassified"),
            "quality_status":"pending","problems":problems})
    duplicates={h:ids for h,ids in by_hash.items() if len(ids)>1}
    duplicate_ids={sid for ids in duplicates.values() for sid in ids}
    quality_pass=0
    for row in audited:
        if row["id"] in duplicate_ids: row["problems"].append("duplicate_content")
        if not row["problems"]:
            row["quality_status"]="quality_pass_rights_review_still_required"; quality_pass+=1
    report={"documents_seen":len(audited),"quality_pass":quality_pass,
      "unique_sha256":len(by_hash),"duplicate_groups":len(duplicates),
      "minimum_characters":MIN_CHARS,
      "important":"Quality pass confirms file integrity and minimum text length only. It is not a legal determination or final semantic curation; review rights, OCR quality, subject relevance and fe_personal/adversario_intelectual classification before training.",
      "duplicates":duplicates,"documents":audited}
    out=REPORTS/"latest-audit.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"SEEN={len(audited)} QUALITY_PASS={quality_pass} DUPLICATE_GROUPS={len(duplicates)} REPORT={out}")
    return 0
if __name__=="__main__": raise SystemExit(main())

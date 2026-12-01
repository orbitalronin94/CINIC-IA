#!/usr/bin/env python3
"""Merge generated block manifests and technical audit into the 151-card registry."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--registry",default="game/cards/MARPERWORLD-151-MASTER-REGISTRY-V1.json")
    p.add_argument("--candidates",default="candidates")
    p.add_argument("--audit",default="output/card_review/candidate_audit.json")
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    registry_path=Path(a.registry); root=Path(a.candidates)
    registry=load_json(registry_path)
    by_id={c["id"]:c for c in registry["cards"]}
    audit_path=Path(a.audit)
    audit={}
    if audit_path.exists():
        for row in load_json(audit_path).get("candidates",[]):
            if row.get("block") is not None:
                audit[(row.get("card_id","").split("_",1)[0],int(row["block"]))]=row
    merged=0; missing=0; qa_pass=0; qa_review=0; failures=0
    for manifest_path in sorted(root.glob("**/manifest.json")):
        try: report=load_json(manifest_path)
        except Exception: continue
        block=int(report.get("block",0))
        if not 1<=block<=20: continue
        batch=int(report.get("batch",0))
        for item in report.get("assets",[]):
            card_key=str(item.get("id","")).split("_",1)[0]
            card=by_id.get(card_key)
            if card is None: continue
            candidate=card["candidates"][block-1]
            image_path=manifest_path.parent/Path(item.get("file","")).name
            if not image_path.is_file():
                missing+=1
                candidate.update({"status":"MISSING_FILE","artifact_batch":batch,
                                  "manifest":str(manifest_path)})
                continue
            audit_row=audit.get((card_key,block),{})
            flags=audit_row.get("technical_flags",[])
            candidate.update({
                "status":"GENERATED","artifact_batch":batch,
                "artifact":str(manifest_path.relative_to(root).parent),
                "file":str(image_path.relative_to(root)),
                "sha256":sha256(image_path),
                "width":item.get("width"),"height":item.get("height"),
                "bytes":item.get("bytes"),"seconds":item.get("seconds"),
                "guidance_scale":report.get("guidance_scale"),
                "model_id":report.get("model_id"),
                "model_revision_requested":report.get("model_revision_requested"),
                "torch_version":report.get("torch_version"),
                "technical_qa":"PASS" if not flags else "REVIEW",
                "technical_flags":flags
            })
            if flags: qa_review+=1
            else: qa_pass+=1
            merged+=1
        if report.get("status") not in ("success","starting"):
            failures+=1
    # Keep card-level state conservative: a card is ready for visual review only
    # after all 20 blocks are represented and at least one candidate passes tech QA.
    for card in registry["cards"]:
        done=[x for x in card["candidates"] if x["status"] in ("GENERATED","MISSING_FILE")]
        if len(done)==20 and any(x.get("technical_qa")=="PASS" for x in done):
            card["status"]="VISUAL_REVIEW"
        elif done and card["status"]=="IDEA":
            card["status"]="GENERATED"
    registry["last_ingestion"]={
        "candidate_manifests_scanned":len(list(root.glob("**/manifest.json"))),
        "candidate_images_merged":merged,"missing_files":missing,
        "technical_pass":qa_pass,"technical_review":qa_review,
        "failed_or_incomplete_manifests":failures,
        "source_candidates_directory":str(root),
        "policy":"No automatic artistic approval; visual selection remains manual."
    }
    output=json.dumps(registry,ensure_ascii=False,indent=2)+"\n"
    if a.write:
        registry_path.write_text(output,encoding="utf-8")
    print(json.dumps({"merged":merged,"missing_files":missing,"technical_pass":qa_pass,
                      "technical_review":qa_review,"failed_manifests":failures,
                      "cards_visual_review_ready":sum(c["status"]=="VISUAL_REVIEW" for c in registry["cards"]),
                      "write":a.write},ensure_ascii=False))
if __name__=="__main__": main()

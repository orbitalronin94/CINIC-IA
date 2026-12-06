#!/usr/bin/env python3
"""Build a strict preference-training manifest from individually approved human pairs.

Draft identity-reference comparisons are deliberately excluded. This tool never
promotes draft pairs and never treats generated negatives as positive images.
"""
from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "training/marperworld_v1/identity_preference_pairs_v1.jsonl"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=Path, default=DEFAULT)
    ap.add_argument("--output", type=Path, default=ROOT / "training/marperworld_v1/approved_preference_pairs_v1.jsonl")
    ap.add_argument("--summary", type=Path, default=ROOT / "training/marperworld_v1/preference_training_readiness.json")
    args = ap.parse_args()
    approved, excluded, errors = [], 0, []
    seen = set()
    for line_no, line in enumerate(args.pairs.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            pair = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_no}: invalid JSON: {exc}")
            continue
        if pair.get("status") != "approved" or pair.get("reviewer") not in {"user", "user_confirmed"}:
            excluded += 1
            continue
        required = ("pair_id", "preferred", "rejected", "human_rationale", "prompt_id", "category")
        missing = [key for key in required if not pair.get(key)]
        if missing:
            errors.append(f"line {line_no}: missing {', '.join(missing)}")
            continue
        if pair["preferred"] == pair["rejected"]:
            errors.append(f"line {line_no}: preferred and rejected paths are identical")
            continue
        if pair["pair_id"] in seen:
            errors.append(f"line {line_no}: duplicate pair_id {pair['pair_id']}")
            continue
        paths = {}
        for role in ("preferred", "rejected"):
            p = (ROOT / pair[role]).resolve()
            if ROOT not in p.parents or not p.is_file():
                errors.append(f"line {line_no}: missing or unsafe {role} image path {pair[role]}")
            else:
                paths[role] = p
        if any(f"line {line_no}:" in e for e in errors):
            continue
        seen.add(pair["pair_id"])
        approved.append({
            "pair_id": pair["pair_id"],
            "prompt_id": pair["prompt_id"],
            "category": pair["category"],
            "preferred": pair["preferred"],
            "rejected": pair["rejected"],
            "human_rationale": pair["human_rationale"],
            "reviewer": pair["reviewer"],
            "preferred_sha256": hashlib.sha256(paths["preferred"].read_bytes()).hexdigest(),
            "rejected_sha256": hashlib.sha256(paths["rejected"].read_bytes()).hexdigest(),
        })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in approved), encoding="utf-8")
    summary = {
        "dataset_id": "MARPERWORLD-APPROVED-PREFERENCES-V1",
        "status": "ready_for_small_preference_pilot" if approved and not errors else "waiting_for_individual_human_pair_approval",
        "approved_pairs": len(approved),
        "excluded_draft_or_unreviewed_pairs": excluded,
        "errors": errors,
        "training_allowed": bool(approved) and not errors,
        "policy": "Only individually approved user-reviewed pairs are exported. Draft identity-reference comparisons and unreviewed generated negatives are excluded. This manifest is not a DPO training run."
    }
    args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())

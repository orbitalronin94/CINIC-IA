#!/usr/bin/env python3
"""Audit the Marper preference dataset manifest without modifying source assets."""
from __future__ import annotations
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "training/marper_preference_v1/manifest.json"
DEFAULT_PAIRS = ROOT / "training/marperworld_v1/identity_preference_pairs_v1.jsonl"

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--pairs", type=Path, default=DEFAULT_PAIRS)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    items = data.get("items", [])
    paths = [item["path"] for item in items]
    duplicates = [path for path, count in Counter(paths).items() if count > 1]
    missing = [path for path in paths if not (ROOT / path).is_file()]
    labels = Counter(item.get("curation_label", "unreviewed") for item in items)
    pair_errors = []
    if args.pairs.exists():
        for line_no, line in enumerate(args.pairs.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                pair = json.loads(line)
            except json.JSONDecodeError as exc:
                pair_errors.append(f"line {line_no}: invalid JSON ({exc})")
                continue
            for key in ("pair_id", "category", "prompt_id", "preferred", "rejected", "human_rationale", "reviewer", "status"):
                if not pair.get(key):
                    pair_errors.append(f"line {line_no}: missing {key}")
            if pair.get("preferred") == pair.get("rejected"):
                pair_errors.append(f"line {line_no}: preferred and rejected paths are identical")
            for key in ("preferred", "rejected"):
                value = pair.get(key)
                if value and not (ROOT / value).is_file():
                    pair_errors.append(f"line {line_no}: {key} asset missing: {value}")
    print(f"dataset={data.get('dataset_id')}")
    print(f"status={data.get('status')}")
    print(f"assets={len(items)}")
    print(f"labels={dict(sorted(labels.items()))}")
    print(f"duplicate_paths={len(duplicates)}")
    print(f"missing_files={len(missing)}")
    print(f"pair_errors={len(pair_errors)}")
    if duplicates:
        print("DUPLICATES:", *duplicates, sep="\n- ")
    if missing:
        print("MISSING:", *missing, sep="\n- ")
    if pair_errors:
        print("PAIR_ERRORS:", *pair_errors, sep="\n- ")
    return 1 if duplicates or missing or pair_errors else 0

if __name__ == "__main__":
    raise SystemExit(main())

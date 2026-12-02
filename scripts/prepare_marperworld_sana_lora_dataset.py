#!/usr/bin/env python3
"""Prepare a conservative, reproducible Sana LoRA style pilot dataset.

Revision 1.1: manifests record the shared-prompt DreamBooth training mode.

The consuming workflow checks the pinned Diffusers/Hub/Transformers API stack before training.

Only 23 manually selected legacy MarperWorld artworks and the first 10
Sana environment concepts are included. Repeated environment tournament
blocks, user identity-reference JPEGs, hard negatives and unreviewed candidates
are deliberately excluded.
"""
from __future__ import annotations
import argparse, hashlib, json, math, re, shutil, urllib.request, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "training/marperworld_v1"
SOURCE = BASE / "train_candidates.jsonl"
OUT_TRAIN = BASE / "sana_lora_train_manifest.jsonl"
OUT_VAL = BASE / "sana_lora_validation_manifest.jsonl"
OUT_SUMMARY = BASE / "sana_lora_dataset_summary.json"

STYLE = (
    "MarperWorld dark gothic seinen fantasy game illustration, hand-painted "
    "ink contours and tactile painterly surfaces, charcoal black, weathered "
    "bone, aged parchment, oxidised copper, dark teal and restrained candle "
    "amber, cinematic motivated lighting, atmospheric depth, mature serious "
    "tone, no chibi, no kawaii, no mascot proportions."
)

def humanize(path: str) -> str:
    stem = Path(path).stem
    stem = re.sub(r"^\d+_", "", stem)
    stem = re.sub(r"(?<=[a-záéíóúñ])(?=[A-ZÁÉÍÓÚÑ])", " ", stem)
    stem = stem.replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", stem).strip()

def load_rows(fetch_missing: bool = False):
    if not SOURCE.exists():
        raise SystemExit(f"Missing {SOURCE}; run the curation builder first.")
    rows = [json.loads(x) for x in SOURCE.read_text(encoding="utf-8").splitlines() if x.strip()]
    chosen = []
    for r in rows:
        p = r["path"]
        if r.get("source_group") == "legacy_root_art":
            chosen.append(r)
        elif r.get("source_group") == "sana_sprint_1_6b" and "/BLOCK-01/" in p:
            chosen.append(r)
    # Exact duplicate protection, stable canonical order.
    seen = set()
    unique = []
    for r in sorted(chosen, key=lambda x: x["path"]):
        h = r.get("sha256")
        if h and h in seen:
            continue
        if h:
            seen.add(h)
        source_file = ROOT / r["path"]
        if not source_file.is_file() and fetch_missing:
            source_file.parent.mkdir(parents=True, exist_ok=True)
            encoded = urllib.parse.quote(r["path"], safe="/")
            url = "https://raw.githubusercontent.com/orbitalronin94/CINIC-IA/main/" + encoded
            try:
                urllib.request.urlretrieve(url, source_file)
            except Exception as exc:
                raise SystemExit(f"Could not fetch {r['path']} from repository: {exc}")
        if not source_file.is_file():
            raise SystemExit(f"Missing source image: {r['path']}")
        unique.append(r)
    roots = sum(x["source_group"] == "legacy_root_art" for x in unique)
    envs = sum(x["source_group"] == "sana_sprint_1_6b" for x in unique)
    if roots != 23 or envs != 10 or len(unique) != 33:
        raise SystemExit(f"Unexpected pilot pool: total={len(unique)}, legacy_art={roots}, sana_block01={envs}; expected 33/23/10")
    return unique

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-dir", type=Path, default=Path("output/marperworld_sana_lora_dataset"))
    ap.add_argument("--fetch-missing", action="store_true", help="Download only the 33 selected source images from this repository if sparse checkout omitted them.")
    args = ap.parse_args()
    rows = load_rows(fetch_missing=args.fetch_missing)
    groups = {}
    for r in rows:
        groups.setdefault(r["source_group"], []).append(r)
    validation_paths = set()
    for group, items in groups.items():
        ranked = sorted(items, key=lambda x: hashlib.sha256((x["path"] + x.get("sha256", "")).encode()).hexdigest())
        n_val = max(1, math.ceil(len(ranked) * 0.20))
        validation_paths.update(x["path"] for x in ranked[:n_val])

    train, val = [], []
    export = args.export_dir.resolve()
    for r in rows:
        path = r["path"]
        subject = humanize(path)
        is_environment = r["source_group"] == "sana_sprint_1_6b"
        caption = f"{STYLE} Subject: {subject}. " + (
            "Environment concept art; architecture and spatial storytelling are the focal point."
            if is_environment else
            "MarperWorld lore artwork; preserve the depicted subject's distinctive silhouette and concept."
        )
        split = "validation" if path in validation_paths else "train"
        record = {
            "asset_id": r["asset_id"], "image": path, "caption": caption,
            "split": split, "source_group": r["source_group"],
            "sha256": r.get("sha256"), "subject": subject,
            "caption_mode": "shared_instance_prompt_style_lora"
        }
        (val if split == "validation" else train).append(record)
        target_dir = export / ("validation" if split == "validation" else "train")
        target_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(path).suffix.lower()
        target = target_dir / f"{r['asset_id']}{suffix}"
        shutil.copy2(ROOT / path, target)

    def write_jsonl(path, items):
        path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    write_jsonl(OUT_TRAIN, train)
    write_jsonl(OUT_VAL, val)
    summary = {
        "dataset_id": "MARPERWORLD-SANA-LORA-STYLE-PILOT-V1",
        "status": "prepared_not_trained",
        "base_family": "SANA-Sprint 1.6B teacher-compatible SanaTransformer",
        "source_count": len(rows), "train_count": len(train), "validation_count": len(val),
        "legacy_root_art": sum(x["source_group"] == "legacy_root_art" for x in rows),
        "unique_sana_environment_block01": sum(x["source_group"] == "sana_sprint_1_6b" for x in rows),
        "identity_reference_images_excluded": 23,
        "v1_hard_negatives_excluded": 151,
        "repeated_sana_tournament_blocks_excluded": True,
        "validation_grouped_by_source_family": True,
        "export_dir": str(export),
        "training_note": "Style-only pilot. Identity references need background cleanup and separate identity-conditioned training; negatives are evaluation/preference-only."
    }
    OUT_SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == "__main__":
    main()

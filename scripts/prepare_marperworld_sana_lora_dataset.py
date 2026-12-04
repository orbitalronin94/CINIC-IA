#!/usr/bin/env python3
"""Prepare a conservative, reproducible Sana LoRA style pilot dataset.

Revision 2.0:
- Keeps the frozen 33-image split (23 legacy Marper artworks + 10 BLOCK-01
  environment concepts; 26 train / 7 validation).
- Uses Marper's neon-gothic cyberpunk palette in every training caption.
- Exports metadata.jsonl for the marker-checked local-caption trainer patch.

Only manually selected positive images are included. Repeated tournament
blocks, identity-reference JPEGs, hard negatives and unreviewed candidates
remain excluded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "training/marperworld_v1"
SOURCE = BASE / "train_candidates.jsonl"
OUT_TRAIN = BASE / "sana_lora_train_manifest.jsonl"
OUT_VAL = BASE / "sana_lora_validation_manifest.jsonl"
OUT_SUMMARY = BASE / "sana_lora_dataset_summary.json"

STYLE = (
    "MarperWorld signature neon-gothic cyberpunk dark fantasy game illustration, "
    "mature seinen dark fantasy atmosphere, naturalistic anatomy and expressive faces, "
    "painterly semi-realism, precise tactile ink contours, richly rendered materials, "
    "monumental Gothic architecture, layered cinematic composition, "
    "deep petroleum blue and midnight indigo shadows, electric turquoise and cyan "
    "stained-glass illumination, ultraviolet violet and hot magenta dimensional glow, "
    "crimson neon corruption, emerald and acidic lime accents, incandescent orange sparks, "
    "spectral ivory and white-gold highlights, motivated light sources, reflected neon "
    "on wet stone and metal, controlled bloom, atmospheric depth, strong silhouette "
    "hierarchy, coherent visual storytelling; no random rainbow lighting, no chibi, "
    "no kawaii, no mascot proportions."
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
        raise SystemExit(
            f"Unexpected pilot pool: total={len(unique)}, legacy_art={roots}, "
            f"sana_block01={envs}; expected 33/23/10"
        )
    return unique

def write_jsonl(path: Path, items):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items),
        encoding="utf-8",
    )

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--export-dir",
        type=Path,
        default=Path("output/marperworld_sana_lora_dataset"),
    )
    ap.add_argument(
        "--fetch-missing",
        action="store_true",
        help="Download only the 33 selected source images from this repository if sparse checkout omitted them.",
    )
    args = ap.parse_args()
    rows = load_rows(fetch_missing=args.fetch_missing)

    groups = {}
    for r in rows:
        groups.setdefault(r["source_group"], []).append(r)

    validation_paths = set()
    for group, items in groups.items():
        ranked = sorted(
            items,
            key=lambda x: hashlib.sha256(
                (x["path"] + x.get("sha256", "")).encode()
            ).hexdigest(),
        )
        n_val = max(1, math.ceil(len(ranked) * 0.20))
        validation_paths.update(x["path"] for x in ranked[:n_val])

    train, val = [], []
    train_metadata, val_metadata = [], []
    export = args.export_dir.resolve()

    for r in rows:
        path = r["path"]
        subject = humanize(path)
        is_environment = r["source_group"] == "sana_sprint_1_6b"
        if is_environment:
            caption = (
                f"{STYLE} Environment concept: {subject}. "
                "Show a complete architectural environment with readable foreground, "
                "midground and background, coherent Gothic construction, motivated "
                "neon sources and spatial storytelling."
            )
        else:
            caption = (
                f"{STYLE} MarperWorld lore artwork featuring {subject}. "
                "Preserve the depicted subject's distinctive silhouette, anatomy, "
                "costume, materials and mythological identity; do not redesign it "
                "as a generic fantasy character."
            )

        split = "validation" if path in validation_paths else "train"
        target_dir = export / split
        target_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(path).suffix.lower()
        target_name = f"{r['asset_id']}{suffix}"
        target = target_dir / target_name
        shutil.copy2(ROOT / path, target)

        record = {
            "asset_id": r["asset_id"],
            "image": path,
            "file_name": target_name,
            "caption": caption,
            "split": split,
            "source_group": r["source_group"],
            "sha256": r.get("sha256"),
            "subject": subject,
            "caption_mode": "per_image_metadata_jsonl",
        }
        metadata_row = {"file_name": target_name, "prompt": caption}
        if split == "validation":
            val.append(record)
            val_metadata.append(metadata_row)
        else:
            train.append(record)
            train_metadata.append(metadata_row)

    write_jsonl(OUT_TRAIN, train)
    write_jsonl(OUT_VAL, val)
    write_jsonl(export / "train" / "metadata.jsonl", train_metadata)
    write_jsonl(export / "validation" / "metadata.jsonl", val_metadata)

    summary = {
        "dataset_id": "MARPERWORLD-SANA-LORA-STYLE-PILOT-V2-NEON",
        "status": "prepared_not_trained",
        "base_family": "SANA-Sprint 0.6B teacher-compatible SanaTransformer",
        "source_count": len(rows),
        "train_count": len(train),
        "validation_count": len(val),
        "legacy_root_art": sum(x["source_group"] == "legacy_root_art" for x in rows),
        "unique_sana_environment_block01": sum(
            x["source_group"] == "sana_sprint_1_6b" for x in rows
        ),
        "identity_reference_images_excluded": 23,
        "v1_hard_negatives_excluded": 151,
        "repeated_sana_tournament_blocks_excluded": True,
        "validation_grouped_by_source_family": True,
        "caption_mode": "per_image_metadata_jsonl",
        "style_palette": [
            "petroleum blue",
            "midnight indigo",
            "electric turquoise",
            "cyan",
            "ultraviolet",
            "hot magenta",
            "crimson neon",
            "emerald",
            "acidic lime",
            "incandescent orange",
            "spectral ivory",
            "white-gold",
        ],
        "export_dir": str(export),
        "training_note": (
            "Conservative style pilot only. Identity references need background "
            "cleanup and separate identity-conditioned training; negatives are "
            "evaluation/preference-only. Validation images are never passed to the trainer."
        ),
    }
    OUT_SUMMARY.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

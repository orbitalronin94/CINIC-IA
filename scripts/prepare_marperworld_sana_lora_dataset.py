#!/usr/bin/env python3
"""Prepare the complete curated positive MarperWorld set for Sana-Sprint 0.6B LoRA.

All unique positive_selected records are used. Negative, rejected, external,
unreviewed and identity-reference-only images are intentionally excluded.
The validation split is deterministic and stratified by source family.
"""
from __future__ import annotations
import argparse, hashlib, json, math, shutil, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "training/marperworld_v1"
SOURCE = BASE / "train_candidates.jsonl"
OUT_TRAIN = BASE / "sana_lora_train_manifest.jsonl"
OUT_VAL = BASE / "sana_lora_validation_manifest.jsonl"
OUT_SUMMARY = BASE / "sana_lora_dataset_summary.json"

STYLE = (
    "MarperWorld dark gothic cyberpunk seinen fantasy game artwork, extremely "
    "ornate dark mythological worldbuilding, hand-painted ink contours, tactile "
    "painterly surfaces, charcoal black, weathered bone, aged parchment, oxidised "
    "copper, toxic magenta, electric cyan and ultraviolet neon as dominant integrated light sources in architecture, anatomy, armour, machinery, stained glass, inscriptions, water, smoke and reflections; strong volumetric neon lighting visible at thumbnail scale; candle amber reserved for human memory and fire, "
    "dramatic cinematic motivated lighting, dense atmospheric depth, brutal "
    "baroque detail, mature serious tone, coherent visual identity, no chibi, "
    "no kawaii, no mascot proportions."
)

def humanize(path: str) -> str:
    import re
    curated_names = {
        "scene_01_four_testimonies": "The Abbey of Four Testimonies",
        "scene_03_corrupted_saints": "The Procession of the Corrupted Saints",
        "1796372403017": "The Bell of the Unfinished Cathedral",
        "1796372419378": "The Child Beneath the Broken Moon",
        "1796372465213": "The Throne of the Tithe",
        "1796372474784": "The Price of Sanctuary",
        "1796372480906": "The Cage of the Penitents",
        "1796372486476": "The Hunter and the Last Vial",
        "1796372583614": "The Scribe Before the Colossus",
        "1796372587956": "The King of the Shattered Cathedral",
    }
    stem = Path(path).stem
    if stem in curated_names:
        return curated_names[stem]
    stem = re.sub(r"^\d+_", "", stem)
    stem = re.sub(r"(?<=[a-záéíóúñ])(?=[A-ZÁÉÍÓÚÑ])", " ", stem)
    stem = stem.replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", stem).strip()

def kind_for(name: str) -> str:
    s = name.lower()
    if any(k in s for k in ("arena", "hub", "abbey", "abad", "convent", "convento", "scriptorium", "cloister", "celda", "cell", "consola", "temple", "templo", "procession", "procesion")):
        return "environment concept; architecture, scale, spatial storytelling and lighting are the focal points"
    if any(k in s for k in ("bell", "campana", "scroll", "pergamino", "token", "feather", "pluma", "pomegranate", "granada", "lyre", "lira", "ankh", "mirror", "espejo", "ink", "tinta", "relic", "reliquia")):
        return "artifact and prop concept; preserve material design, silhouette, ornament and readable construction"
    if any(k in s for k in ("fenrir", "thor", "osiris", "maat", "prometheus", "prometeo", "hades", "isis", "orfeo", "amaterasu", "tsukuyomi", "izanagi", "pers")):
        return "mythic character or creature concept; preserve iconic silhouette, anatomy, costume, materials and mythic identity"
    return "character, creature or lore concept artwork; preserve distinctive silhouette, anatomy, costume, materials and signature props"

def load_rows(fetch_missing: bool):
    if not SOURCE.is_file():
        raise SystemExit(f"Missing curated positive manifest: {SOURCE}")
    rows = [json.loads(x) for x in SOURCE.read_text(encoding="utf-8").splitlines() if x.strip()]
    rows = [r for r in rows if r.get("curation_label") == "positive_selected" and r.get("split") == "train_candidate"]
    if not rows:
        raise SystemExit("No positive_selected train_candidate rows found.")
    seen = set()
    unique = []
    for r in sorted(rows, key=lambda x: x["path"]):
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
                raise SystemExit(f"Could not fetch {r['path']}: {exc}")
        if not source_file.is_file():
            raise SystemExit(f"Missing source image: {r['path']}")
        unique.append(r)
    if len(unique) != len(seen):
        raise SystemExit("Unique positive manifest count validation failed.")
    return unique

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-dir", type=Path, default=Path("output/marperworld_sana_06b_full_dataset"))
    ap.add_argument("--fetch-missing", action="store_true")
    args = ap.parse_args()
    rows = load_rows(args.fetch_missing)

    groups = {}
    for r in rows:
        groups.setdefault(r.get("source_group", "unknown"), []).append(r)
    validation_paths = set()
    for group, items in groups.items():
        ranked = sorted(items, key=lambda x: hashlib.sha256((x["path"] + x.get("sha256", "")).encode()).hexdigest())
        n_val = max(1, math.ceil(len(ranked) * 0.20))
        validation_paths.update(x["path"] for x in ranked[:n_val])

    train, val = [], []
    export = args.export_dir.resolve()
    imagefolder_metadata = {"train": [], "validation": []}
    for r in rows:
        path = r["path"]
        subject = humanize(path)
        kind = kind_for(subject)
        caption = f"{STYLE} Subject: {subject}. {kind}."
        split = "validation" if path in validation_paths else "train"
        record = {
            "asset_id": r["asset_id"], "image": path, "caption": caption,
            "split": split, "source_group": r.get("source_group"),
            "category": r.get("category"), "sha256": r.get("sha256"),
            "subject": subject, "asset_kind": kind,
            "caption_mode": "shared_style_prompt_with_subject_caption"
        }
        (val if split == "validation" else train).append(record)
        target_dir = export / split
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f'{r["asset_id"]}{Path(path).suffix.lower()}'
        shutil.copy2(ROOT / path, target)
        imagefolder_metadata[split].append({"file_name": target.name, "caption": caption})

    # Hugging Face ImageFolder consumes per-image prompts from metadata.jsonl.
    for split_name, records in imagefolder_metadata.items():
        metadata_path = export / split_name / "metadata.jsonl"
        metadata_path.write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in records),
            encoding="utf-8",
        )

    def write_jsonl(path, items):
        path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")
    write_jsonl(OUT_TRAIN, train)
    write_jsonl(OUT_VAL, val)
    summary = {
        "dataset_id": "MARPERWORLD-SANA-SPRINT-0.6B-FULL-CURATED-V1",
        "status": "prepared_for_full_curated_positive_lora_training",
        "base_model": "Efficient-Large-Model/Sana_Sprint_0.6B_1024px_teacher_diffusers",
        "source_count": len(rows), "train_count": len(train), "validation_count": len(val),
        "source_groups": {k: len(v) for k, v in sorted(groups.items())},
        "negative_and_rejected_images_included": 0,
        "identity_reference_only_images_included": 0,
        "exact_duplicates_included": 0,
        "split_method": "deterministic 20 percent validation, stratified by source family",
        "export_dir": str(export),
        "training_note": f"All {len(rows)} manually curated positive unique images are included. Rejected, negative, unreviewed and external assets are excluded. Canonical identity references remain a separate future identity-conditioning stage."
    }
    OUT_SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    if len(train) + len(val) != len(rows) or not train or not val:
        raise SystemExit("Dataset export count validation failed.")

if __name__ == "__main__":
    main()

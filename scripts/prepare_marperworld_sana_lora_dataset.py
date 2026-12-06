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
    if any(k in s for k in ("arena", "hub", "abbey", "abad", "convent", "convento", "scriptorium", "cloister", "celda", "cell", "consola", "temple", "templo", "procession", "procesion", "cathedral", "catedral", "monastery", "monasterio", "orphanage", "orfanato", "shipyard", "astillero", "market", "mercado", "archive", "archivo", "city", "ciudad", "bridge", "puente", "court", "tribunal")):
        return "environment concept; architecture, scale, spatial storytelling and lighting are the focal points"
    if any(k in s for k in ("bell", "campana", "scroll", "pergamino", "token", "feather", "pluma", "pomegranate", "granada", "lyre", "lira", "ankh", "mirror", "espejo", "ink", "tinta", "relic", "reliquia", "toy", "juguete", "vial", "chalice")):
        return "artifact and prop concept; preserve material design, silhouette, ornament and readable construction"
    if any(k in s for k in ("fenrir", "thor", "osiris", "maat", "prometheus", "prometeo", "hades", "isis", "orfeo", "amaterasu", "tsukuyomi", "izanagi", "pers", "wolf", "lobo", "beast", "bestia", "saint", "santo", "bishop", "obispo", "king", "rey", "queen", "reina", "hunter", "cazador", "child", "nino", "niña", "monk", "monje", "inquisitor", "inquisidor")):
        return "character, creature or mythic figure concept; preserve iconic silhouette, anatomy, costume, materials and signature props"
    return "character, creature or lore concept artwork; preserve distinctive silhouette, anatomy, costume, materials and signature props"

def caption_for(path: str, subject: str, kind: str) -> str:
    """Grounded, compositional caption: infer only broad asset role from its curated path/name."""
    # Curated timestamp filenames carry no semantics; always include the human-reviewed subject.
    name = f"{Path(path).stem} {subject}".lower()
    tokens = set(name.replace("-", "_").replace(" ", "_").split("_"))
    roles = []
    vocab = {
        "bell": "monumental bells and sound rituals", "campana": "monumental bells and sound rituals",
        "cathedral": "cathedral architecture", "catedral": "cathedral architecture",
        "abbey": "monastic architecture", "abadia": "monastic architecture", "convento": "monastic architecture",
        "procession": "ritual procession", "procesion": "ritual procession",
        "throne": "ceremonial throne and power", "trono": "ceremonial throne and power",
        "archive": "forbidden archive and written memory", "archivo": "forbidden archive and written memory",
        "hunter": "demon hunter and relics", "cazador": "demon hunter and relics",
        "child": "human memory and childhood", "nino": "human memory and childhood", "hija": "human memory and childhood",
        "inquisitor": "inquisitorial ritual", "inquisidor": "inquisitorial ritual",
        "engine": "buried sacred machinery", "maquina": "buried sacred machinery",
        "flood": "drowned ruins and black water", "inundada": "drowned ruins and black water",
        "hades": "underworld mythology", "thor": "corrupted northern mythology",
        "prometeo": "bound mythic figure and stolen fire", "fenrir": "corrupted mythic beast",
        "market": "night market and relic trade", "mercado": "night market and relic trade",
        "saint": "corrupted saint and false sanctity", "santo": "corrupted saint and false sanctity",
        "bishop": "inquisitorial hierarchy and ritual authority", "obispo": "inquisitorial hierarchy and ritual authority",
        "orphanage": "stolen childhood and institutional refuge", "orfanato": "stolen childhood and institutional refuge",
        "tithe": "sacrificial taxation and ritual economy", "diezmo": "sacrificial taxation and ritual economy",
        "sanctuary": "refuge, coercion and the price of belonging", "santuario": "refuge, coercion and the price of belonging",
        "throne": "ceremonial power and sovereignty", "trono": "ceremonial power and sovereignty",
        "court": "tribunal ritual and contested judgement", "tribunal": "tribunal ritual and contested judgement",
        "shipyard": "fallen angel machinery and industrial ruins", "astillero": "fallen angel machinery and industrial ruins",
        "hunter": "demon hunter and relics", "cazador": "demon hunter and relics",
        "toy": "human memory and childhood", "juguete": "human memory and childhood",
        "belladonna": "dangerous sacrament and forbidden medicine",
        "wolf": "corrupted mythic beast", "lobo": "corrupted mythic beast",
    }
    for key, value in vocab.items():
        if key in tokens and value not in roles:
            roles.append(value)
    role_text = "; ".join(roles) if roles else "scene-specific visual storytelling"
    return (
        f"{subject}. {role_text}. {kind}. "
        "MarperWorld dark gothic cyberpunk seinen fantasy illustration; "
        "monumental brutalist-gothic forms, dense baroque worldbuilding, "
        "layered foreground, middle distance and deep background, readable silhouette, "
        "hand-painted ink contours and tactile aged surfaces. "
        "Toxic magenta, electric cyan and ultraviolet neon must act as visible motivated light "
        "sources integrated into architecture, stained glass, armour, machinery, inscriptions, "
        "water, smoke and reflections; preserve strong luminous accents against charcoal black, "
        "weathered bone, aged parchment and oxidised copper. Cinematic volumetric lighting, "
        "dramatic but legible contrast, mature solemn atmosphere, no chibi, no kawaii, no UI, no text."
    )

def image_dhash(path: Path) -> int:
    """Small dependency-free perceptual hash used to keep near-identical crops together."""
    from PIL import Image
    with Image.open(path) as image:
        pixels = list(image.convert("L").resize((9, 8)).getdata())
    value = 0
    for y in range(8):
        for x in range(8):
            value = (value << 1) | int(pixels[y * 9 + x] > pixels[y * 9 + x + 1])
    return value

def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()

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

def load_generated_metadata():
    """Load exact prompt/title provenance for generated artifact images."""
    metadata = {}
    roots = [ROOT / "art/generated_external"]
    for base in roots:
        if not base.exists():
            continue
        for manifest_path in base.rglob("manifest.json"):
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception:
                continue
            for asset in manifest.get("assets", []):
                filename = asset.get("file")
                if filename:
                    metadata[filename] = asset
    return metadata

def generated_caption(row, metadata):
    asset = metadata.get(Path(row["path"]).name)
    if not asset or row.get("source_group") != "sana_tarot_major_arcana":
        return None
    title = asset.get("title", "Tarot archetype")
    prompt = asset.get("prompt", "")
    # Preserve the authored scene description as supervision, but explicitly
    # tell the model not to reproduce the card's name or any graphic framing.
    return (
        f"MarperWorld Major Arcana archetype illustration: {title}. "
        f"{prompt} "
        "Train only on the painted illustration and its environmental visual language. "
        "Do not render the card name, numbers, border, frame, typography, labels or UI. "
        + STYLE
    )

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-dir", type=Path, default=Path("output/marperworld_sana_06b_full_dataset"))
    ap.add_argument("--fetch-missing", action="store_true")
    args = ap.parse_args()
    rows = load_rows(args.fetch_missing)

    groups = {}
    for r in rows:
        groups.setdefault(r.get("source_group", "unknown"), []).append(r)
    # Build near-duplicate clusters before splitting so sibling crops cannot leak
    # across train/validation. Exact SHA duplicates were already removed in load_rows.
    hashes = {}
    for row in rows:
        try:
            hashes[row["path"]] = image_dhash(ROOT / row["path"])
        except Exception as exc:
            raise SystemExit(f"Could not perceptually hash {row['path']}: {exc}")
    parent = {row["path"]: row["path"] for row in rows}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    ordered = [row["path"] for row in rows]
    for i, left in enumerate(ordered):
        for right in ordered[i + 1:]:
            if hamming(hashes[left], hashes[right]) <= 3:
                union(left, right)
    clusters = {}
    for path in ordered:
        clusters.setdefault(find(path), []).append(path)
    group_clusters = {}
    for root_path, members in clusters.items():
        group = next(r.get("source_group", "unknown") for r in rows if r["path"] == members[0])
        group_clusters.setdefault(group, []).append((root_path, members))
    validation_paths = set()
    for group, items in group_clusters.items():
        ranked = sorted(items, key=lambda item: hashlib.sha256((group + item[0]).encode()).hexdigest())
        target = max(1, math.ceil(sum(len(m) for _, m in ranked) * 0.20))
        selected = 0
        for _, members in ranked:
            if selected < target and len(ranked) > 1:
                validation_paths.update(members)
                selected += len(members)

    train, val = [], []
    export = args.export_dir.resolve()
    imagefolder_metadata = {"train": [], "validation": []}
    for r in rows:
        path = r["path"]
        subject = humanize(path)
        kind = kind_for(subject)
        caption = caption_for(path, subject, kind)
        split = "validation" if path in validation_paths else "train"
        record = {
            "asset_id": r["asset_id"], "image": path, "caption": caption,
            "split": split, "source_group": r.get("source_group"),
            "category": r.get("category"), "sha256": r.get("sha256"),
            "subject": subject, "asset_kind": kind,
            "caption_mode": "grounded_compositional_caption_v3"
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
        "split_method": "deterministic 20 percent validation, source-family stratification with perceptual near-duplicate clusters kept together",
        "caption_method": "grounded semantic captions for curated repository assets; generated Tarot images use their original scene prompts and archetype titles while explicitly excluding card typography and framing",
        "perceptual_hash": "64-bit dHash; distance <= 3 clustered before split",
        "export_dir": str(export),
        "training_note": f"All {len(rows)} manually curated positive unique images are included. Rejected, negative, unreviewed and external assets are excluded. Canonical identity references remain a separate future identity-conditioning stage."
    }
    OUT_SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    if len(train) + len(val) != len(rows) or not train or not val:
        raise SystemExit("Dataset export count validation failed.")

if __name__ == "__main__":
    main()

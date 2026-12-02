#!/usr/bin/env python3
"""Generate one V3 prompt per MarperWorld card with unmodified Sana-Sprint.

This is text-only base-model inference: no LoRA, no fine-tuning, no optimizer,
no reference-image conditioning, and no weight updates. Outputs are candidates.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
from pathlib import Path

import torch
from diffusers import SanaPipeline
from huggingface_hub import snapshot_download

MODEL_ID = "Efficient-Large-Model/SANA_Sprint_1.6B_1024px_teacher_diffusers"
BUILDER_PATH = Path("scripts/build_marper_card_prompts_v3.py")
MANIFEST_PATH = Path("runtime_manifest.json")
OUT_ROOT = Path("image_benchmarks/marper_pretrain_sweep")
BATCH_SIZE = 47
VARIANT = 1
HEIGHT = 512
WIDTH = 768
STEPS = 20
GUIDANCE = 4.5


def load_builder():
    spec = importlib.util.spec_from_file_location("marper_prompt_builder", BUILDER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load V3 prompt builder")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def baseline_prompt(prompt: str) -> str:
    prompt, n_identity = re.subn(
        r"IDENTITY LOCK: use the supplied canonical source image as an actual visual conditioning reference\. "
        r"Preserve its recognisable face/head, silhouette, body proportions, anatomy, costume, materials, "
        r"signature props, palette and exact pure/corrupt state\. The reference controls character design; "
        r"the written lore and environment control staging and background\. Change the scene, not the identity\. "
        r"If the generation system cannot ingest this source image, abort this card rather than falling back "
        r"to text-only generation\.",
        "BASE-MODEL BASELINE: no reference image is supplied and no identity preservation is being tested. "
        "Interpret the written character description as a fresh text-to-image design candidate. Do not claim "
        "this is the canonical design and do not treat it as approved card art.",
        prompt,
        count=1,
    )
    prompt, n_design = re.subn(
        r"DESIGN STATUS: no canonical user-approved image is registered for this card\. This prompt is a "
        r"visual development brief only; do not generate or approve final character art until a design sheet "
        r"is approved and registered\.",
        "BASE-MODEL DEVELOPMENT BASELINE: no canonical user-approved image exists for this card. "
        "Generate one exploratory text-to-image concept candidate from the written brief only. "
        "It is not a canonical design, not final art and not approved for positive training.",
        prompt,
        count=1,
    )
    if n_identity + n_design != 1:
        raise RuntimeError(
            "Expected exactly one identity/design gate to replace; refusing unsafe prompt fallback "
            f"(identity={n_identity}, design={n_design})"
        )
    return prompt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=int, required=True, choices=(1, 2, 3, 4))
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("status") != "PREPARED" or not manifest.get("model_revision"):
        raise RuntimeError("Frozen runtime is not prepared; run the runtime preparation workflow first")
    revision = manifest["model_revision"]
    if manifest.get("model_id") != MODEL_ID:
        raise RuntimeError("Runtime manifest model ID does not match the generator")

    builder = load_builder()
    cards = builder.parse_catalog(builder.CATALOGS[0]) + builder.parse_catalog(builder.CATALOGS[1])
    cards.sort(key=lambda c: c["number"])
    if len(cards) != 151 or [c["number"] for c in cards] != list(range(1, 152)):
        raise RuntimeError("Expected exactly cards 001–151")

    start = (args.batch - 1) * BATCH_SIZE
    selected = cards[start:start + BATCH_SIZE]
    if not selected:
        raise RuntimeError(f"Batch {args.batch} is empty")

    torch.set_num_threads(4)
    torch.set_num_interop_threads(2)
    dtype = torch.bfloat16
    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface"))
    snapshot_download(repo_id=MODEL_ID, revision=revision, cache_dir=str(hf_home / "hub"), local_files_only=True)

    pipe = SanaPipeline.from_pretrained(
        MODEL_ID,
        revision=revision,
        torch_dtype=dtype,
        cache_dir=str(hf_home / "hub"),
        local_files_only=True,
    )
    pipe.to("cpu")
    pipe.set_progress_bar_config(disable=False)

    out_dir = OUT_ROOT / f"batch_{args.batch:02d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = out_dir / "metadata.jsonl"
    generated = []
    for card in selected:
        card_id = f"{card['number']:03d}"
        record = builder.make_prompt(card, VARIANT)
        prompt = baseline_prompt(record["prompt"])
        seed = 20271201 + card["number"] * 1009 + VARIANT
        generator = torch.Generator(device="cpu").manual_seed(seed)
        with torch.inference_mode():
            result = pipe(
                prompt=prompt,
                negative_prompt=(
                    "chibi, kawaii, mascot proportions, childlike redesign, glossy 3D, "
                    "photorealism, plastic surfaces, sci-fi armour, random neon, pink or magenta sky, "
                    "generic castle, floating runes, illegible text, collage, watermark, extra limbs, "
                    "duplicate subjects"
                ),
                height=HEIGHT,
                width=WIDTH,
                num_inference_steps=STEPS,
                guidance_scale=GUIDANCE,
                generator=generator,
                max_sequence_length=128,
            )
        filename = f"{card_id}_{re.sub(r'[^a-z0-9]+', '_', card['name'].lower()).strip('_')}_v{VARIANT:02d}.jpg"
        image_path = out_dir / filename
        result.images[0].convert("RGB").save(image_path, format="JPEG", quality=94, optimize=True)
        item = {
            "card_id": card_id,
            "card_name": card["name"],
            "family": card["family"],
            "variant": VARIANT,
            "model_id": MODEL_ID,
            "model_revision": revision,
            "adapter": None,
            "training": False,
            "conditioning": "text_only_no_reference_image",
            "seed": seed,
            "width": WIDTH,
            "height": HEIGHT,
            "steps": STEPS,
            "guidance_scale": GUIDANCE,
            "prompt": prompt,
            "image": image_path.as_posix(),
            "status": "UNREVIEWED_PRETRAIN_BASELINE_CANDIDATE",
            "positive_training_eligible": False,
        }
        with metadata_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        generated.append(filename)
        print(f"GENERATED {card_id} {card['name']} -> {image_path}", flush=True)

    summary = {
        "batch": args.batch,
        "cards_expected": len(selected),
        "images_generated": len(generated),
        "model_id": MODEL_ID,
        "model_revision": revision,
        "adapter": None,
        "training": False,
        "variant": VARIANT,
        "resolution": f"{WIDTH}x{HEIGHT}",
        "steps": STEPS,
        "files": generated,
        "status": "BATCH_GENERATED_UNREVIEWED",
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if len(list(out_dir.glob("*.jpg"))) != len(selected):
        raise RuntimeError("Generated JPEG count does not match selected cards")
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

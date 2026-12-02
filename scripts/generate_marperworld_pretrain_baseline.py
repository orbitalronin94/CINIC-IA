#!/usr/bin/env python3
"""Generate one text-only PRE-TRAIN baseline image with the unmodified Sana-Sprint teacher.

This is deliberately not an identity-conditioned test and must never be treated as
approved MarperWorld card art. It records the exact prompt, seed and model settings.
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import torch
from diffusers import SanaPipeline

ROOT = Path(".")
BUILDER = ROOT / "scripts/build_marper_card_prompts_v3.py"
MODEL_ID = "Efficient-Large-Model/SANA_Sprint_1.6B_1024px_teacher_diffusers"
CARD_ID = "001"
VARIANT = 1
SEED = 20261202
OUT = ROOT / "image_benchmarks/marper_pretrain_baseline"
OUT.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location("marper_prompt_builder", BUILDER)
builder = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(builder)

catalog = []
for path in builder.CATALOGS:
    catalog.extend(builder.parse_catalog(path))
matches = [card for card in catalog if f"{card['number']:03d}" == CARD_ID]
if len(matches) != 1:
    raise RuntimeError(f"Expected exactly one catalog entry for {CARD_ID}, found {len(matches)}")

record = builder.make_prompt(matches[0], VARIANT)
prompt = record["prompt"]
# Remove the explicit image-conditioning gate for this baseline only. This run
# tests the base model's text-to-image style response, not preservation of identity.
prompt, removed = re.subn(
    r"IDENTITY LOCK: use the supplied canonical source image as an actual visual conditioning reference\\. "
    r"Preserve its recognisable face/head, silhouette, body proportions, anatomy, costume, materials, "
    r"signature props, palette and exact pure/corrupt state\\. The reference controls character design; "
    r"the written lore and environment control staging and background\\. Change the scene, not the identity\\. "
    r"If the generation system cannot ingest this source image, abort this card rather than falling back "
    r"to text-only generation\\.",
    "BASELINE LIMITATION: this is text-only pre-training baseline generation. No reference image is supplied; "
    "character identity preservation is not being tested and this output is not eligible for approval.",
    prompt,
    count=1,
)
if removed != 1:
    raise RuntimeError("Could not safely replace the V3 identity-lock clause; refusing ambiguous prompt.")

negative = (
    "chibi, kawaii, mascot proportions, childlike redesign, glossy 3D, photorealism, "
    "plastic surfaces, sci-fi armour, random neon, pink or magenta sky, generic castle, "
    "floating runes, illegible text, collage, watermark, extra limbs, duplicate subjects"
)

dtype = torch.bfloat16 if hasattr(torch, "bfloat16") else torch.float32
pipe = SanaPipeline.from_pretrained(MODEL_ID, torch_dtype=dtype)
pipe.to("cpu")
pipe.set_progress_bar_config(disable=False)
generator = torch.Generator(device="cpu").manual_seed(SEED)
with torch.inference_mode():
    result = pipe(
        prompt=prompt,
        negative_prompt=negative,
        height=512,
        width=768,
        num_inference_steps=20,
        guidance_scale=4.5,
        generator=generator,
        max_sequence_length=128,
    )

image_path = OUT / "pretrain_001.png"
result.images[0].save(image_path)
metadata = {
    "status": "GENERATED_TEXT_ONLY_BASELINE_NOT_IDENTITY_TEST",
    "card_id": CARD_ID,
    "card_name": matches[0]["name"],
    "variant": VARIANT,
    "model_id": MODEL_ID,
    "adapter": None,
    "conditioning": "text_only_no_reference_image",
    "seed": SEED,
    "height": 512,
    "width": 768,
    "num_inference_steps": 20,
    "guidance_scale": 4.5,
    "dtype": str(dtype),
    "prompt": prompt,
    "negative_prompt": negative,
    "image": image_path.as_posix(),
    "approval": "NOT_REVIEWED_NOT_FINAL_NOT_A_POSITIVE_TRAINING_EXAMPLE",
}
(OUT / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
print(json.dumps({"image": str(image_path), "metadata": str(OUT / "metadata.json"), "status": metadata["status"]}, ensure_ascii=False))

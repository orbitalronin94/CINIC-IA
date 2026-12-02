#!/usr/bin/env python3
"""Controlled CPU benchmark: original BF16 Sana vs dynamic INT8 Transformer."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import time
from pathlib import Path

import torch
from diffusers import SanaPipeline
from huggingface_hub import snapshot_download

MODEL_ID = "Efficient-Large-Model/SANA_Sprint_1.6B_1024px_teacher_diffusers"
MANIFEST = Path("runtime_manifest.json")
OUT = Path("image_benchmarks/marper_quantization_benchmark")
HEIGHT, WIDTH, DEFAULT_STEPS, GUIDANCE = 512, 768, 8, 4.5
SEED = 20271201 + 1 * 1009 + 1


def load_builder():
    path = Path("scripts/build_marper_card_prompts_v3.py")
    spec = importlib.util.spec_from_file_location("marper_prompt_builder", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load V3 prompt builder")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_prompt() -> tuple[str, str]:
    builder = load_builder()
    cards = builder.parse_catalog(builder.CATALOGS[0]) + builder.parse_catalog(builder.CATALOGS[1])
    cards.sort(key=lambda c: c["number"])
    card = next(c for c in cards if c["number"] == 1)
    record = builder.make_prompt(card, 1)
    prompt = record["prompt"]
    import re
    prompt, n_identity = re.subn(
        r"IDENTITY LOCK: use the supplied canonical source image as an actual visual conditioning reference\\. "
        r"Preserve its recognisable face/head, silhouette, body proportions, anatomy, costume, materials, "
        r"signature props, palette and exact pure/corrupt state\\. The reference controls character design; "
        r"the written lore and environment control staging and background\\. Change the scene, not the identity\\. "
        r"If the generation system cannot ingest this source image, abort this card rather than falling back "
        r"to text-only generation\\.",
        "BASE-MODEL BENCHMARK: no reference image is supplied; this is an exploratory text-only candidate, "
        "not canonical or approved card art.",
        prompt, count=1)
    prompt, n_design = re.subn(
        r"DESIGN STATUS: no canonical user-approved image is registered for this card\\. This prompt is a "
        r"visual development brief only; do not generate or approve final character art until a design sheet "
        r"is approved and registered\\.",
        "BASE-MODEL BENCHMARK: generate an exploratory text-only concept, not final or approved art.",
        prompt, count=1)
    if n_identity + n_design != 1:
        raise RuntimeError(f"Prompt gate replacement mismatch: identity={n_identity}, design={n_design}")
    return card["name"], prompt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("bf16", "int8_dynamic"), required=True)
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS)
    args = parser.parse_args()
    if args.steps < 1:
        raise ValueError("--steps must be positive")

    manifest = json.loads(MANIFEST.read_text())
    if manifest.get("status") != "PREPARED" or manifest.get("model_id") != MODEL_ID:
        raise RuntimeError("Missing or incompatible frozen Sana runtime manifest")
    revision = manifest["model_revision"]

    torch.set_num_threads(4)
    torch.set_num_interop_threads(2)
    torch.backends.quantized.engine = "x86" if "x86" in torch.backends.quantized.supported_engines else "fbgemm"
    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface"))
    snapshot_download(repo_id=MODEL_ID, revision=revision, cache_dir=str(hf_home / "hub"), local_files_only=True)

    card_name, prompt = build_prompt()
    dtype = torch.bfloat16 if args.mode == "bf16" else torch.float32
    load_started = time.perf_counter()
    pipe = SanaPipeline.from_pretrained(
        MODEL_ID, revision=revision, torch_dtype=dtype,
        cache_dir=str(hf_home / "hub"), local_files_only=True,
    )
    pipe.to("cpu")
    load_seconds = time.perf_counter() - load_started

    quantized_linear_count = 0
    original_linear_count = 0
    quantize_seconds = 0.0
    if args.mode == "int8_dynamic":
        transformer = pipe.transformer
        original_linear_count = sum(isinstance(m, torch.nn.Linear) for m in transformer.modules())
        if original_linear_count == 0:
            raise RuntimeError("No torch.nn.Linear modules found in Sana Transformer")
        qstart = time.perf_counter()
        torch.ao.quantization.quantize_dynamic(
            transformer, {torch.nn.Linear}, dtype=torch.qint8, inplace=True
        )
        quantize_seconds = time.perf_counter() - qstart
        quantized_linear_count = sum(
            isinstance(m, torch.ao.nn.quantized.dynamic.Linear) for m in transformer.modules()
        )
        if quantized_linear_count == 0:
            raise RuntimeError("Dynamic INT8 conversion produced zero quantized Linear modules")
        print(f"INT8 converted {quantized_linear_count}/{original_linear_count} Linear modules", flush=True)

    pipe.set_progress_bar_config(disable=False)
    generator = torch.Generator(device="cpu").manual_seed(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    suffix = f"{args.mode}_{args.steps}steps"
    image_path = OUT / f"card_001_{suffix}.jpg"

    # Cold first-image benchmark; same prompt, seed, resolution and guidance.
    started = time.perf_counter()
    with torch.inference_mode():
        result = pipe(
            prompt=prompt,
            negative_prompt=(
                "chibi, kawaii, mascot proportions, childlike redesign, glossy 3D, "
                "photorealism, plastic surfaces, sci-fi armour, random neon, pink or magenta sky, "
                "generic castle, floating runes, illegible text, collage, watermark, extra limbs, duplicate subjects"
            ),
            height=HEIGHT, width=WIDTH, num_inference_steps=args.steps,
            guidance_scale=GUIDANCE, generator=generator, max_sequence_length=300,
        )
    generation_seconds = time.perf_counter() - started
    result.images[0].convert("RGB").save(image_path, format="JPEG", quality=94, optimize=True)

    metrics = {
        "mode": args.mode, "model_id": MODEL_ID, "model_revision": revision,
        "card_id": "001", "card_name": card_name, "seed": SEED,
        "resolution": f"{WIDTH}x{HEIGHT}", "steps": args.steps, "guidance_scale": GUIDANCE,
        "dtype_at_load": str(dtype), "load_seconds": round(load_seconds, 3),
        "quantize_seconds": round(quantize_seconds, 3),
        "original_transformer_linear_modules": original_linear_count,
        "quantized_transformer_linear_modules": quantized_linear_count,
        "generation_seconds": round(generation_seconds, 3),
        "seconds_per_step": round(generation_seconds / args.steps, 3),
        "image": image_path.as_posix(),
        "status": "UNREVIEWED_QUANTIZATION_BENCHMARK",
        "positive_training_eligible": False,
        "training": False,
    }
    (OUT / f"metrics_{suffix}.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\\n")
    print(json.dumps(metrics, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

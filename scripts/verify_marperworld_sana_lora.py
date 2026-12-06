#!/usr/bin/env python3
"""Compare the MarperWorld Sana 0.6B LoRA against the untouched teacher."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
from PIL import Image, ImageOps, ImageDraw
from diffusers import SanaPipeline

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_0.6B_1024px_teacher_diffusers"


def find_adapter(root: Path) -> Path:
    candidates = sorted(root.rglob("pytorch_lora_weights.safetensors"))
    candidates = [p for p in candidates if "checkpoint-" not in str(p)]
    if not candidates:
        raise FileNotFoundError(f"No final pytorch_lora_weights.safetensors under {root}")
    return candidates[0].parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact-dir", type=Path, required=True)
    ap.add_argument("--prompt-file", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--scenes", default="scene_01_the_orphanage_of_stolen_shadows,scene_02_the_market_of_dead_gods,scene_03_the_saint_under_the_skin,scene_04_the_court_of_empty_thrones,scene_05_the_shipyard_of_broken_angels,scene_06_the_child_who_hears_the_silent_bell,scene_07_the_monument_that_walks_at_night,scene_08_the_room_where_the_sun_is_kept")
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--width", type=int, default=384)
    ap.add_argument("--height", type=int, default=576)
    ap.add_argument("--seed", type=int, default=202612041)
    ap.add_argument("--threads", type=int, default=4)
    args = ap.parse_args()

    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    prompts = json.loads(args.prompt_file.read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in prompts}
    scene_ids = [x.strip() for x in args.scenes.split(",") if x.strip()]
    missing = [x for x in scene_ids if x not in by_id]
    if missing:
        raise SystemExit(f"Unknown scene ids: {missing}")

    adapter_dir = find_adapter(args.artifact_dir)
    print(f"BASE_MODEL={MODEL_ID}", flush=True)
    print(f"ADAPTER_DIR={adapter_dir}", flush=True)
    print(f"SCENES={scene_ids}", flush=True)
    print(f"SIZE={args.width}x{args.height} STEPS={args.steps}", flush=True)

    pipe = SanaPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        use_safetensors=True,
        low_cpu_mem_usage=True,
    )
    pipe.to("cpu")
    pipe.set_progress_bar_config(disable=False)

    report = {
        "status": "running",
        "base_model": MODEL_ID,
        "adapter": str(adapter_dir),
        "adapter_file": "pytorch_lora_weights.safetensors",
        "comparison": "same prompt, seed, dimensions and scheduler settings; base first, LoRA second",\n        "evaluation_scope": "all eight held-out V4 narrative scene prompts; human review required",
        "width": args.width,
        "height": args.height,
        "steps": args.steps,
        "guidance_scale": 4.5,
        "seed_base": args.seed,
        "results": [],
    }
    contact_tiles = []

    for index, scene_id in enumerate(scene_ids):
        item = by_id[scene_id]
        seed = args.seed + index
        prompt = item["prompt"]
        print(f"BASE_GENERATE {scene_id} seed={seed}", flush=True)
        generator = torch.Generator(device="cpu").manual_seed(seed)
        with torch.inference_mode():
            base_image = pipe(
                prompt=prompt,
                height=args.height,
                width=args.width,
                num_inference_steps=args.steps,
                guidance_scale=4.5,
                max_sequence_length=128,
                generator=generator,
            ).images[0]
        base_path = args.output_dir / f"{scene_id}__base.png"
        base_image.save(base_path)

        print(f"LOAD_LORA {adapter_dir}", flush=True)
        # Load the adapter only for this paired sample. Always unload it before
        # generating the next BASE image, otherwise later pairs are contaminated.
        pipe.load_lora_weights(str(adapter_dir), weight_name="pytorch_lora_weights.safetensors")

        print(f"LORA_GENERATE {scene_id} seed={seed}", flush=True)
        generator = torch.Generator(device="cpu").manual_seed(seed)
        with torch.inference_mode():
            lora_image = pipe(
                prompt=prompt,
                height=args.height,
                width=args.width,
                num_inference_steps=args.steps,
                guidance_scale=4.5,
                max_sequence_length=128,
                generator=generator,
            ).images[0]
        lora_path = args.output_dir / f"{scene_id}__marperworld_lora.png"
        lora_image.save(lora_path)

        # Lightweight paired-image diagnostics. These do not replace human review,
        # but quantify whether the adapter changes pixels and shifts the neon palette.
        import numpy as np
        base_rgb = np.asarray(base_image.convert("RGB"), dtype=np.int16)
        lora_rgb = np.asarray(lora_image.convert("RGB"), dtype=np.int16)
        delta = np.abs(base_rgb - lora_rgb)
        def palette_stats(rgb):
            arr = rgb.astype(np.uint8)
            hi = arr.max(axis=2)
            lo = arr.min(axis=2)
            neon = (hi >= 150) & ((hi - lo) >= 70) & (lo <= 110)
            return {
                "mean_rgb": [round(float(v), 2) for v in arr.mean(axis=(0, 1))],
                "neon_pixel_fraction": round(float(neon.mean()), 5),
                "mean_luminance": round(float((0.2126*arr[:,:,0] + 0.7152*arr[:,:,1] + 0.0722*arr[:,:,2]).mean()), 2),
            }
        report["results"].append({
            "scene_id": scene_id,
            "title": item["title"],
            "seed": seed,
            "base_image": base_path.name,
            "lora_image": lora_path.name,
            "base_bytes": base_path.stat().st_size,
            "lora_bytes": lora_path.stat().st_size,
            "paired_pixel_diagnostics": {
                "mean_absolute_rgb_difference": round(float(delta.mean()), 3),
                "fraction_pixels_changed_over_20": round(float((delta.max(axis=2) > 20).mean()), 5),
                "base_palette": palette_stats(base_rgb),
                "lora_palette": palette_stats(lora_rgb),
            },
        })
        for label, image in (("BASE", base_image), ("MARPERWORLD LORA", lora_image)):
            tile = ImageOps.contain(image.convert("RGB"), (384, 576))
            canvas = Image.new("RGB", (400, 620), "white")
            canvas.paste(tile, ((400 - tile.width) // 2, 28))
            ImageDraw.Draw(canvas).text((12, 8), f"{item['title']} - {label}", fill="black")
            contact_tiles.append(canvas)

        pipe.unload_lora_weights()
        del base_image, lora_image

    sheet = Image.new("RGB", (800, 620 * len(scene_ids)), "white")
    for i, tile in enumerate(contact_tiles):
        x = (i % 2) * 400
        y = (i // 2) * 620
        sheet.paste(tile, (x, y))
    sheet_path = args.output_dir / "base_vs_lora_contact_sheet.jpg"
    sheet.save(sheet_path, quality=92)

    report["status"] = "generated"
    report["contact_sheet"] = sheet_path.name
    report["completed_unix"] = time.time()
    (args.output_dir / "verification_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()

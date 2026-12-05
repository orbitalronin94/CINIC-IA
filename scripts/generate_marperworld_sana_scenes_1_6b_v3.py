#!/usr/bin/env python3
"""Generate twelve new long-form MarperWorld scenes with Sana Sprint 1.6B (collection V3)."""
from __future__ import annotations

import argparse
import json
import os
import platform
import time
import traceback
from pathlib import Path

import torch
from PIL import Image, ImageOps
from diffusers import SanaSprintPipeline

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
PROMPT_FILE = Path("image_benchmarks/sana_sprint_1_6b/marperworld_scenes_v3.json")


def rss_mb() -> float:
    try:
        import psutil
        return round(psutil.Process().memory_info().rss / (1024 * 1024), 1)
    except Exception:
        return -1.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=512)
    ap.add_argument("--height", type=int, default=768)
    ap.add_argument("--steps", type=int, default=2, choices=(2,))
    ap.add_argument("--guidance-scale", type=float, default=4.5)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--scenes", default="all")
    args = ap.parse_args()

    if args.width % 32 or args.height % 32:
        raise SystemExit("Sana width and height must be divisible by 32.")
    if round(args.width / args.height, 3) != round(2 / 3, 3):
        raise SystemExit("This scene collection is canonically portrait 2:3.")

    all_scenes = json.loads(PROMPT_FILE.read_text(encoding="utf-8"))
    if len(all_scenes) != 12:
        raise SystemExit(f"Expected twelve new scenes; found {len(all_scenes)}")
    if args.scenes == "all":
        scenes = all_scenes
    else:
        requested = {x.strip() for x in args.scenes.split(",") if x.strip()}
        scenes = [item for item in all_scenes if item["id"] in requested]
        if len(scenes) != len(requested):
            raise SystemExit("One or more requested scene IDs are missing.")

    out = Path("output/marperworld_sana_scenes_1_6b_v3")
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)

    report = {
        "status": "starting",
        "model_id": MODEL_ID,
        "pipeline": "SanaSprintPipeline",
        "runtime": "PyTorch CPU",
        "dtype": "bfloat16",
        "device": "cpu",
        "width": args.width,
        "height": args.height,
        "steps": args.steps,
        "guidance_scale": args.guidance_scale,
        "prompt_source": str(PROMPT_FILE),
        "scene_count_expected": len(scenes),
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "cpu_threads": args.threads,
        "memory_rss_mb_before_load": rss_mb(),
        "start_unix": time.time(),
        "assets": [],
    }
    started = time.time()
    try:
        print(f"LOADING {MODEL_ID} dtype=bfloat16 CPU", flush=True)
        pipe = SanaSprintPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.bfloat16,
            use_safetensors=True,
            low_cpu_mem_usage=True,
        )
        pipe.to("cpu")
        pipe.set_progress_bar_config(disable=False)
        report["memory_rss_mb_after_load"] = rss_mb()
        print(f"PIPELINE_READY rss_mb={report['memory_rss_mb_after_load']}", flush=True)

        for index, item in enumerate(scenes, start=1):
            tick = time.time()
            seed = int(item["seed"])
            generator = torch.Generator(device="cpu").manual_seed(seed)
            print(f"GENERATE {index}/{len(scenes)} id={item['id']} seed={seed}", flush=True)
            with torch.inference_mode():
                result = pipe(
                    prompt=item["prompt"],
                    height=args.height,
                    width=args.width,
                    num_inference_steps=args.steps,
                    guidance_scale=args.guidance_scale,
                    max_sequence_length=300,
                    generator=generator,
                )
            image = result.images[0].convert("RGB")
            target = out / f"{item['id']}.png"
            image.save(target, format="PNG", optimize=True)
            asset = {
                "id": item["id"],
                "title": item["title"],
                "category": item["category"],
                "seed": seed,
                "prompt": item["prompt"],
                "file": target.name,
                "width": image.width,
                "height": image.height,
                "seconds": round(time.time() - tick, 2),
                "bytes": target.stat().st_size,
                "memory_rss_mb_after": rss_mb(),
            }
            report["assets"].append(asset)
            (out / "manifest.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print(f"SAVED {target} seconds={asset['seconds']} rss_mb={asset['memory_rss_mb_after']}", flush=True)

        report["status"] = "success" if len(report["assets"]) == len(scenes) else "incomplete"
    except Exception as exc:
        report["status"] = "failed"
        report["error"] = repr(exc)
        report["traceback"] = traceback.format_exc()
        print(report["traceback"], flush=True)
    finally:
        report["total_seconds"] = round(time.time() - started, 2)
        report["memory_rss_mb_final"] = rss_mb()
        report["finish_unix"] = time.time()
        (out / "manifest.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        if report["assets"]:
            tiles = []
            for asset in report["assets"]:
                source = out / asset["file"]
                im = Image.open(source).convert("RGB")
                tiles.append(ImageOps.contain(im, (320, 480)))
            sheet = Image.new("RGB", (640, 480 * ((len(tiles) + 1) // 2)), "black")
            for i, tile in enumerate(tiles):
                x = (i % 2) * 320
                y = (i // 2) * 480
                sheet.paste(tile, (x, y))
            sheet.save(out / "contact_sheet.jpg", quality=92)
        (out / "README.md").write_text(
            "# MarperWorld — Sana Sprint 1.6B — Twelve New Scenes — Collection V3\n\n"
            f"- Status: {report['status']}\n"
            f"- Images: {len(report['assets'])}/{len(scenes)}\n"
            f"- Resolution: {args.width}x{args.height} (portrait 2:3)\n"
            f"- Steps: {args.steps}\n"
            f"- Guidance: {args.guidance_scale}\n"
            f"- Runtime: {report['total_seconds']:.1f}s\n",
            encoding="utf-8",
        )
    return 0 if report["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())

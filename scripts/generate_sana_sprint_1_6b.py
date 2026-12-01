#!/usr/bin/env python3
"""Generate one reproducible 47-image Marper block with Sana-Sprint 1.6B."""
from __future__ import annotations
import argparse
import json
import os
import platform
import time
import traceback
from pathlib import Path

import torch
from diffusers import SanaSprintPipeline

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
MODEL_REVISION = os.environ.get("MODEL_REVISION", "main")
PROMPT_FILE = Path("image_benchmarks/sana_sprint_1_6b/prompts.json")

def rss_mb() -> float:
    try:
        import psutil
        return round(psutil.Process().memory_info().rss / (1024 * 1024), 1)
    except Exception:
        return -1.0

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--block", type=int, required=True, choices=range(1, 21))
    parser.add_argument("--guidance-scale", type=float, default=None)
    parser.add_argument("--steps", type=int, default=2, choices=(2,))
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=1024)
    args = parser.parse_args()
    if args.guidance_scale is None:
        args.guidance_scale = round(4.30 + 0.02 * (args.block - 1), 2)

    prompts = json.loads(PROMPT_FILE.read_text(encoding="utf-8"))
    if len(prompts) != 47:
        raise RuntimeError(f"Expected exactly 47 fixed prompts; found {len(prompts)}")
    out = Path(f"output/sana_sprint_1_6b/block_{args.block:02d}")
    out.mkdir(parents=True, exist_ok=True)
    threads = int(os.environ.get("TORCH_NUM_THREADS", "4"))
    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)

    report = {
        "status": "starting",
        "block": args.block,
        "expected_images": 47,
        "model_id": MODEL_ID,
        "model_revision_requested": MODEL_REVISION,
        "pipeline": "SanaSprintPipeline",
        "runtime": "PyTorch CPU",
        "dtype": "bfloat16",
        "device": "cpu",
        "steps": args.steps,
        "guidance_scale": args.guidance_scale,
        "width": args.width,
        "height": args.height,
        "seed_policy": "same fixed per-prompt seed in every block",
        "prompt_source": str(PROMPT_FILE),
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "cpu_threads": threads,
        "start_unix": time.time(),
        "memory_rss_mb_before_load": rss_mb(),
        "assets": [],
    }
    started = time.time()
    try:
        print(f"LOADING {MODEL_ID} revision={MODEL_REVISION} dtype=bfloat16 CPU", flush=True)
        pipe = SanaSprintPipeline.from_pretrained(
            MODEL_ID,
            revision=MODEL_REVISION,
            torch_dtype=torch.bfloat16,
            use_safetensors=True,
            low_cpu_mem_usage=True,
        )
        pipe.to("cpu")
        pipe.set_progress_bar_config(disable=False)
        report["memory_rss_mb_after_load"] = rss_mb()
        print(f"PIPELINE_READY rss_mb={report['memory_rss_mb_after_load']}", flush=True)

        for index, item in enumerate(prompts, start=1):
            tick = time.time()
            seed = int(item["seed"])
            generator = torch.Generator(device="cpu").manual_seed(seed)
            print(f"GENERATE block={args.block:02d} {index}/47 id={item['id']} seed={seed}", flush=True)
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
                "name": item["name"],
                "category": item["category"],
                "seed": seed,
                "prompt": item["prompt"],
                "file": str(target),
                "width": image.width,
                "height": image.height,
                "seconds": round(time.time() - tick, 2),
                "bytes": target.stat().st_size,
                "memory_rss_mb_after": rss_mb(),
            }
            report["assets"].append(asset)
            (out / "manifest.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"SAVED {target} seconds={asset['seconds']} rss_mb={asset['memory_rss_mb_after']}", flush=True)

        report["status"] = "success" if len(report["assets"]) == 47 else "incomplete"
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
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (out / "README.md").write_text(
            f"# Marper Sana-Sprint 1.6B — Block {args.block:02d}\n\n"
            f"- Status: {report['status']}\n"
            f"- Images: {len(report['assets'])}/47\n"
            f"- Guidance: {args.guidance_scale}\n"
            f"- Steps: {args.steps}\n"
            f"- Resolution: {args.width}x{args.height}\n"
            f"- Runtime: {report['total_seconds']:.1f}s\n",
            encoding="utf-8",
        )
    return 0 if report["status"] == "success" else 1

if __name__ == "__main__":
    raise SystemExit(main())

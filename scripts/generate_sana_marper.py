#!/usr/bin/env python3
"""Generate the first ten canonical Marper images with pretrained Sana-Sprint 0.6B."""
from __future__ import annotations
import argparse, json, os, platform, resource, sys, time, traceback
from pathlib import Path
import torch
from diffusers import SanaSprintPipeline
from PIL import Image

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers"
MODEL_REVISION = os.environ.get("MODEL_REVISION", "main")
PROMPT_FILE = Path("image_benchmarks/marper_v1/prompts.json")
OUT = Path(os.environ.get("OUTPUT_DIR", "output/sana-sprint-marper-v1"))

def rss_mb() -> float:
    try:
        import psutil
        return round(psutil.Process().memory_info().rss / (1024 * 1024), 1)
    except Exception:
        return -1.0

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="Generate only the first N prompts (0 = all).")
    parser.add_argument("--steps", type=int, default=1, choices=(1, 2, 3, 4))
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=1024)
    args = parser.parse_args()

    prompts = json.loads(PROMPT_FILE.read_text(encoding="utf-8"))
    if args.limit:
        prompts = prompts[:args.limit]
    OUT.mkdir(parents=True, exist_ok=True)

    threads = int(os.environ.get("TORCH_NUM_THREADS", "4"))
    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    torch.backends.mkldnn.enabled = True
    torch.manual_seed(20261201)

    report = {
        "status": "starting",
        "model_id": MODEL_ID,
        "model_revision_requested": MODEL_REVISION,
        "pipeline": "SanaSprintPipeline",
        "runtime": "PyTorch CPU",
        "dtype": "bfloat16",
        "device": "cpu",
        "steps": args.steps,
        "guidance_scale": 4.5,
        "width": args.width,
        "height": args.height,
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "cpu_threads": threads,
        "start_unix": time.time(),
        "memory_rss_mb_before_load": rss_mb(),
        "assets": [],
    }
    started = time.time()
    try:
        print(f"LOADING {MODEL_ID} revision={MODEL_REVISION} dtype=bfloat16 on CPU", flush=True)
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
        report["model_commit_hash"] = getattr(getattr(pipe, "config", None), "_commit_hash", None)
        print(f"PIPELINE_READY rss_mb={report['memory_rss_mb_after_load']}", flush=True)

        for index, item in enumerate(prompts, start=1):
            tick = time.time()
            seed = int(item["seed"])
            generator = torch.Generator(device="cpu").manual_seed(seed)
            prompt = item["prompt"]
            token_count = None
            try:
                encoded = pipe.tokenizer(prompt, add_special_tokens=True, truncation=False)
                token_count = len(encoded["input_ids"])
            except Exception:
                pass
            print(f"GENERATE {index}/{len(prompts)} id={item['id']} seed={seed} tokens={token_count}", flush=True)
            with torch.inference_mode():
                result = pipe(
                    prompt=prompt,
                    height=args.height,
                    width=args.width,
                    num_inference_steps=args.steps,
                    guidance_scale=4.5,
                    max_sequence_length=300,
                    generator=generator,
                    clean_caption=False,
                    use_resolution_binning=False,
                )
            image = result.images[0].convert("RGB")
            target = OUT / f"{item['id']}.png"
            image.save(target, format="PNG", optimize=True)
            elapsed = round(time.time() - tick, 2)
            asset = {
                "id": item["id"],
                "name": item["name"],
                "category": item["category"],
                "seed": seed,
                "prompt": prompt,
                "prompt_token_count": token_count,
                "max_sequence_length": 300,
                "file": str(target),
                "width": image.width,
                "height": image.height,
                "seconds": elapsed,
                "bytes": target.stat().st_size,
                "memory_rss_mb_after": rss_mb(),
            }
            report["assets"].append(asset)
            (OUT / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"SAVED {target} seconds={elapsed} rss_mb={asset['memory_rss_mb_after']}", flush=True)

        report["status"] = "success"
    except Exception as exc:
        report["status"] = "failed"
        report["error"] = repr(exc)
        report["traceback"] = traceback.format_exc()
        print(report["traceback"], flush=True)
    finally:
        report["total_seconds"] = round(time.time() - started, 2)
        report["memory_rss_mb_final"] = rss_mb()
        report["finish_unix"] = time.time()
        (OUT / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "README.md").write_text(
            "# Sana-Sprint — Marper V1\n\n"
            f"- Status: {report['status']}\n"
            f"- Model: {MODEL_ID}\n"
            f"- Revision requested: {MODEL_REVISION}\n"
            f"- Pipeline: SanaSprintPipeline / PyTorch CPU / bfloat16\n"
            f"- Images completed: {len(report['assets'])}/{len(prompts)}\n"
            f"- Steps: {args.steps}; resolution: {args.width}x{args.height}; guidance: 4.5\n"
            f"- Runtime: {report['total_seconds']:.1f}s\n"
            "- Marper canon constraint: Marper itself is not depicted.\n",
            encoding="utf-8",
        )
    return 0 if report["status"] == "success" else 1

if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Generate full-scene neon Marper candidates with the fast Sana-Sprint 0.6B student.

This is text-to-image inference only. It does not train, modify weights or
produce approved training examples. Every result remains unreviewed until a
human selects it.
"""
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
from huggingface_hub import snapshot_download
from PIL import Image, ImageDraw

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers"
PROMPT_FILE = Path("image_benchmarks/marper_sana_06b_neon_pilot/prompts.json")
OUT = Path(os.environ.get("OUTPUT_DIR", "output/sana-sprint-marper-neon-pilot"))
MAX_SEQUENCE_LENGTH = 300
GUIDANCE_SCALE = 4.5
STYLE_PREFIX = (
    "MarperWorld neon-gothic cyberpunk dark fantasy key art, brutal mature seinen atmosphere, "
    "painterly semi-realism, naturalistic anatomy, expressive faces, precise hand-inked contours, "
    "extreme tactile material detail, cinematic three-plane composition. Deep petroleum blue and "
    "midnight indigo shadows; electric turquoise and cyan stained-glass illumination; ultraviolet "
    "violet and hot magenta dimensional glow; crimson neon corruption; emerald and acidic lime "
    "accents; incandescent orange sparks; spectral ivory and white-gold highlights. Neon has "
    "visible architectural or supernatural sources and reflects on wet stone, metal, feathers "
    "and water. Full-bleed vertical 2:3 composition with complete environment extending to all "
    "four edges, foreground, midground and background depth. Not a card, poster, character sheet, "
    "studio cutout, chroma-key or empty void."
)

def rss_mb() -> float:
    try:
        import psutil
        return round(psutil.Process().memory_info().rss / (1024 * 1024), 1)
    except Exception:
        return -1.0

def make_contact_sheet(paths: list[Path], destination: Path) -> None:
    if not paths:
        return
    tile_w, tile_h = 300, 470
    columns = 2
    rows = (len(paths) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * tile_w, rows * tile_h), (18, 20, 28))
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(paths):
        image = Image.open(path).convert("RGB")
        image.thumbnail((tile_w - 16, tile_h - 54), Image.Resampling.LANCZOS)
        x = (index % columns) * tile_w
        y = (index // columns) * tile_h
        sheet.paste(image, (x + (tile_w - image.width) // 2, y + 6))
        draw.text((x + 8, y + tile_h - 40), path.stem[:38], fill=(240, 240, 245))
    sheet.save(destination, format="JPEG", quality=92, optimize=True)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=2, choices=(1, 2, 3, 4))
    parser.add_argument("--width", type=int, default=768)
    parser.add_argument("--height", type=int, default=1152)
    parser.add_argument("--limit", type=int, default=0, help="Generate only the first N prompts (0 = all).")
    args = parser.parse_args()

    prompts = json.loads(PROMPT_FILE.read_text(encoding="utf-8"))
    if args.limit:
        prompts = prompts[:args.limit]
    if not prompts:
        raise SystemExit("Prompt file is empty")

    OUT.mkdir(parents=True, exist_ok=True)
    threads = int(os.environ.get("TORCH_NUM_THREADS", "4"))
    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    torch.backends.mkldnn.enabled = True

    report = {
        "status": "starting",
        "experiment": "MARPER-SANA-SPRINT-0.6B-NEON-FULL-SCENE-PILOT",
        "model_id": MODEL_ID,
        "model_revision_requested": os.environ.get("MODEL_REVISION", "main"),
        "adapter": None,
        "training": False,
        "pipeline": "SanaSprintPipeline",
        "runtime": "PyTorch CPU",
        "dtype": "bfloat16",
        "device": "cpu",
        "steps": args.steps,
        "guidance_scale": GUIDANCE_SCALE,
        "width": args.width,
        "height": args.height,
        "max_sequence_length": MAX_SEQUENCE_LENGTH,
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "cpu_threads": threads,
        "start_unix": time.time(),
        "memory_rss_mb_before_load": rss_mb(),
        "assets": [],
    }

    started = time.time()
    saved_paths: list[Path] = []
    try:
        print(f"RESOLVING {MODEL_ID} revision={report['model_revision_requested']}", flush=True)
        snapshot = snapshot_download(
            repo_id=MODEL_ID,
            revision=report["model_revision_requested"],
            cache_dir=os.environ.get("HF_HOME"),
        )
        report["model_revision"] = Path(snapshot).name
        print(f"LOADING exact snapshot {report['model_revision']} on CPU", flush=True)
        pipe = SanaSprintPipeline.from_pretrained(
            snapshot,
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
            scene_prompt = item["prompt"]
            prompt = f"{STYLE_PREFIX} {scene_prompt}"
            token_count = len(pipe.tokenizer(prompt, add_special_tokens=True, truncation=False)["input_ids"])
            if token_count > MAX_SEQUENCE_LENGTH:
                raise ValueError(
                    f"Prompt {item['id']} has {token_count} tokens; limit is {MAX_SEQUENCE_LENGTH}"
                )
            generator = torch.Generator(device="cpu").manual_seed(seed)
            print(
                f"GENERATE {index}/{len(prompts)} id={item['id']} seed={seed} tokens={token_count}",
                flush=True,
            )
            # SanaSprintPipeline does not expose a negative_prompt argument.
            # The prompts therefore encode scene exclusions as explicit positive
            # composition constraints: full-bleed environment, no chroma cutout.
            with torch.inference_mode():
                result = pipe(
                    prompt=prompt,
                    height=args.height,
                    width=args.width,
                    num_inference_steps=args.steps,
                    guidance_scale=GUIDANCE_SCALE,
                    generator=generator,
                    max_sequence_length=MAX_SEQUENCE_LENGTH,
                    clean_caption=False,
                    use_resolution_binning=True,
                )
            image = result.images[0].convert("RGB")
            target = OUT / f"{item['id']}.jpg"
            image.save(target, format="JPEG", quality=95, optimize=True)
            saved_paths.append(target)
            elapsed = round(time.time() - tick, 2)
            asset = {
                "id": item["id"],
                "name": item["name"],
                "category": item["category"],
                "seed": seed,
                "prompt": prompt,
                "scene_prompt": scene_prompt,
                "prompt_token_count": token_count,
                "file": str(target),
                "width": image.width,
                "height": image.height,
                "seconds": elapsed,
                "bytes": target.stat().st_size,
                "memory_rss_mb_after": rss_mb(),
                "status": "UNREVIEWED_CANDIDATE_NOT_TRAINING_DATA",
            }
            report["assets"].append(asset)
            (OUT / "manifest.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print(f"SAVED {target} seconds={elapsed} rss_mb={asset['memory_rss_mb_after']}", flush=True)

        report["status"] = "success"
        report["candidate_status"] = "GENERATED_UNREVIEWED_NOT_APPROVED_FOR_TRAINING"
    except Exception as exc:
        report["status"] = "failed"
        report["error"] = repr(exc)
        report["traceback"] = traceback.format_exc()
        print(report["traceback"], flush=True)
    finally:
        report["total_seconds"] = round(time.time() - started, 2)
        report["memory_rss_mb_final"] = rss_mb()
        report["finish_unix"] = time.time()
        if saved_paths:
            make_contact_sheet(saved_paths, OUT / "contact_sheet.jpg")
        (OUT / "manifest.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (OUT / "README.md").write_text(
            "# Sana-Sprint 0.6B — Marper neon full-scene pilot\n\n"
            f"- Status: {report['status']}\n"
            f"- Model: {MODEL_ID}\n"
            f"- Frozen revision: {report.get('model_revision', 'not resolved')}\n"
            f"- Adapter: none; pretrained student only\n"
            f"- Training: false\n"
            f"- Images: {len(report['assets'])}/{len(prompts)}\n"
            f"- Steps: {args.steps}; resolution: {args.width}x{args.height}; guidance: {GUIDANCE_SCALE}\n"
            f"- Runtime: {report['total_seconds']:.1f}s\n"
            "- All images are unreviewed candidates, not positive training data.\n",
            encoding="utf-8",
        )
    return 0 if report["status"] == "success" else 1

if __name__ == "__main__":
    raise SystemExit(main())

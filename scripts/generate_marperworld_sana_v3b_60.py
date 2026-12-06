#!/usr/bin/env python3
"""Generate 60 additional, lore-grounded MarperWorld images on an independent Sana runner with alternate camera pass."""
from __future__ import annotations
import json, re, time, traceback
from pathlib import Path
import torch
from PIL import Image, ImageOps, ImageDraw
from diffusers import SanaSprintPipeline

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
SOURCE = Path("training/marperworld_v1/PROMPT_EXPANSION_V3_60_SCENES.md")
OUT = Path("output/marperworld_sana_v3b_60")
VIEWS = [
    "monumental low-angle establishing shot, architecture dwarfs human figures",
    "street-level witness perspective, camera embedded among residents and foreground objects",
    "intimate character moment, expressive hands and face with the environment still legible",
    "high balcony view, layered platforms, stairs, bridges and crowd geography",
    "dynamic diagonal action, foreground event connected to a deep architectural background",
    "symmetrical ceremonial composition, severe ritual axis and uneasy negative space",
]
PALETTE = ("structural neon magenta, electric cyan, fuchsia and bruised violet, "
           "with restrained toxic green and tarnished brass; neon must come from "
           "stained glass, cables, ritual machinery, wet stone, bioluminescence or reflected light")
STYLE = ("Gothic cyberpunk dark fantasy, brutalist sacred architecture, dirty sacred decay, "
         "seinen intensity, beautiful but sinister, painterly material detail, lived-in spaces, "
         "monumental scale, strong silhouette hierarchy, physically coherent perspective. "
         "Build a distinct foreground clue, active middle-ground interaction and deep background geography. "
         "Portrait 2:3 composition. No card frame, no UI, no typography, no letters, no pseudo-writing, "
         "no logo, no watermark, no chibi, no generic fantasy castle, no empty backdrop. "
         "Never depict Marper or explain whether Marper exists.")

def build_prompts():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    scenes = []
    for line in lines:
        m = re.match(r"^\d+\. \*\*(.*?)\*\* — (.*)$", line.strip())
        if m:
            scenes.append((m.group(1), m.group(2)))
    if len(scenes) != 60:
        raise RuntimeError(f"Expected 60 scene briefs, found {len(scenes)}")
    prompts = []
    for i, (title, scene) in enumerate(scenes):
        view = VIEWS[(i + 3) % len(VIEWS)]
        prompts.append({
            "id": f"MWV3-{i+1:03d}",
            "title": title,
            "seed": 10361207 + i * 104729,
            "prompt": (
                f"Scene: {scene}. Camera: {view}. "
                f"Colour direction: {PALETTE}. "
                f"Visual direction: {STYLE}"
            )
        })
    return prompts

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    prompts = build_prompts()
    (OUT / "prompt_bank_v3.json").write_text(json.dumps(prompts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    report = {"model_id": MODEL_ID, "runtime": "CPU", "dtype": "bfloat16", "resolution": [512, 768],
              "steps": 2, "threads": 4, "expected": len(prompts), "assets": [], "errors": []}
    started = time.time()
    try:
        pipe = SanaSprintPipeline.from_pretrained(
            MODEL_ID, torch_dtype=torch.bfloat16, use_safetensors=True, low_cpu_mem_usage=True
        )
        pipe.to("cpu")
        pipe.set_progress_bar_config(disable=True)
        for n, item in enumerate(prompts, 1):
            t = time.time()
            try:
                gen = torch.Generator(device="cpu").manual_seed(item["seed"])
                with torch.inference_mode():
                    result = pipe(prompt=item["prompt"], height=768, width=512,
                                  num_inference_steps=2, guidance_scale=4.5,
                                  max_sequence_length=300, generator=gen)
                image = result.images[0].convert("RGB")
                filename = item["id"] + ".jpg"
                image.save(OUT / filename, quality=94, optimize=True, progressive=True)
                report["assets"].append({"id": item["id"], "title": item["title"], "file": filename,
                                         "seconds": round(time.time()-t, 2)})
                del image, result
            except Exception as exc:
                report["errors"].append({"id": item["id"], "error": repr(exc)})
            if n % 5 == 0 or n == len(prompts):
                report.update(completed=len(report["assets"]), failed=len(report["errors"]),
                              elapsed_seconds=round(time.time()-started, 1))
                (OUT / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(f"CHECKPOINT {n}/{len(prompts)} success={len(report['assets'])} failed={len(report['errors'])}", flush=True)
    except Exception as exc:
        report["fatal_error"] = repr(exc)
        report["traceback"] = traceback.format_exc()
    report["status"] = "success" if len(report["assets"]) == len(prompts) else ("partial" if report["assets"] else "failed")
    report["total_seconds"] = round(time.time()-started, 1)
    (OUT / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for offset in range(0, len(report["assets"]), 30):
        batch = report["assets"][offset:offset+30]
        sheet = Image.new("RGB", (5*160, ((len(batch)+4)//5)*270), (12, 10, 18))
        draw = ImageDraw.Draw(sheet)
        for j, asset in enumerate(batch):
            im = Image.open(OUT / asset["file"]).convert("RGB")
            im = ImageOps.fit(im, (160, 240))
            x, y = (j % 5)*160, (j // 5)*270
            sheet.paste(im, (x, y))
            draw.text((x+4, y+247), asset["id"], fill=(240, 230, 245))
        sheet.save(OUT / f"contact_{offset+1:03d}_{offset+len(batch):03d}.jpg", quality=88)
    print(json.dumps({"status": report["status"], "generated": len(report["assets"]),
                      "failed": len(report["errors"]), "seconds": report["total_seconds"]}))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Five-image CPU feasibility/speed pilot for latentdivergence/sdxl-lightning-4step-int8."""
import json, os, time, traceback
from pathlib import Path
from PIL import Image, ImageDraw

MODEL_DIR = Path("pilot-model")
OUT = Path("output/sdxl-lightning-4step-int8-pilot")
OUT.mkdir(parents=True, exist_ok=True)

PROMPTS = [
    ("character-dreamer", "Full body original dark gothic seinen cyberpunk RPG protagonist, tired expressive eyes, black technical clothing, parchment cloak with copper circuit embroidery, teal accents, centered isolated character, perfectly flat solid chroma key magenta background, no floor, no shadow, clean readable silhouette, polished anime concept art"),
    ("character-monk", "Full body seated cross-legged elderly monk glossator, black monastic habit, copper rosary of twelve tokens, parchment patches, translucent teal holographic scroll above lap, isolated on perfectly flat solid chroma key magenta background, no floor, no shadow, detailed dark seinen anime concept art"),
    ("enemy-prometheus", "Enormous chained mythic titan, muscular, torn parchment waist cloth, black chains with corrupted purple neon links, copper circuitry, dramatic fierce expression, isolated full body on perfectly flat solid chroma key magenta background, no floor, no shadow, dark seinen cyberpunk fantasy character design"),
    ("object-token", "Three separate circular ancient copper game tokens in a clean horizontal triptych, equal spacing, intricate tiny engraved numerals, dark gothic cyberpunk inventory prop, isolated on perfectly flat solid chroma key magenta background, no text outside the tokens"),
    ("environment-arena", "Empty ancient Greek myth combat arena, broken marble columns fused with subtle neon circuitry, cracked marble floor with faint purple fissures, distant classical ruins, dramatic copper dusk sky, broad empty lower-center combat floor, no characters, no creatures, no text, gothic cyberpunk seinen game background"),
]

def main():
    report = {
        "model": "latentdivergence/sdxl-lightning-4step-int8",
        "model_format": "ONNX INT8",
        "runtime": "Optimum ONNX Runtime CPU",
        "steps": 4,
        "guidance_scale": 1.0,
        "scheduler": "EulerDiscreteScheduler with trailing timestep spacing",
        "resolution": "512x512 pilot (model card supports native 1024)",
        "thread_env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")},
        "images": [],
    }
    t0 = time.time()
    try:
        from optimum.onnxruntime import ORTStableDiffusionXLPipeline
        from diffusers import EulerDiscreteScheduler
        print("LOADING_ORT_SDXL_PIPELINE", flush=True)
        pipe = ORTStableDiffusionXLPipeline.from_pretrained(
            str(MODEL_DIR), provider="CPUExecutionProvider", use_io_binding=False
        )
        pipe.scheduler = EulerDiscreteScheduler.from_config(
            pipe.scheduler.config, timestep_spacing="trailing"
        )
        print("PIPELINE_READY", flush=True)
        load_seconds = round(time.time() - t0, 2)
        for i, (name, prompt) in enumerate(PROMPTS, 1):
            start = time.time()
            print(f"GENERATE {i}/5 {name}", flush=True)
            result = pipe(
                prompt=prompt,
                negative_prompt="blurry, low quality, text, watermark, signature, malformed anatomy, extra limbs",
                width=512,
                height=512,
                num_inference_steps=4,
                guidance_scale=1.0,
                num_images_per_prompt=1,
            )
            image = result.images[0].convert("RGB")
            path = OUT / f"{i:02d}-{name}.png"
            image.save(path)
            elapsed = round(time.time() - start, 2)
            report["images"].append({
                "name": name, "file": str(path), "seconds": elapsed,
                "size_bytes": path.stat().st_size, "width": image.width, "height": image.height
            })
            print(f"SAVED={path} SECONDS={elapsed}", flush=True)
        report["model_load_seconds"] = load_seconds
        report["generation_seconds"] = round(sum(x["seconds"] for x in report["images"]), 2)
        report["mean_seconds_per_image"] = round(report["generation_seconds"] / len(report["images"]), 2)
        report["total_seconds"] = round(time.time() - t0, 2)
        report["status"] = "success"
    except Exception as exc:
        report["status"] = "failed"
        report["error"] = repr(exc)
        report["traceback"] = traceback.format_exc()
        report["total_seconds"] = round(time.time() - t0, 2)
        print(report["traceback"], flush=True)
    (OUT / "pilot-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("PILOT_REPORT=" + json.dumps({k:v for k,v in report.items() if k != "traceback"}, ensure_ascii=False), flush=True)
    if report["status"] != "success":
        raise SystemExit(1)

if __name__ == "__main__":
    main()

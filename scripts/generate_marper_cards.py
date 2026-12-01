#!/usr/bin/env python3
"""Generate one reproducible Marper full-background card-art tournament block."""
from __future__ import annotations
import argparse, json, os, platform, time, traceback
from pathlib import Path
import torch
from diffusers import SanaSprintPipeline

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
MODEL_REVISION = os.environ.get("MODEL_REVISION", "main")
def rss_mb():
    try:
        import psutil
        return round(psutil.Process().memory_info().rss/(1024*1024),1)
    except Exception:
        return -1.0
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--batch",type=int,required=True,choices=range(1,5))
    p.add_argument("--block",type=int,required=True,choices=range(1,21))
    p.add_argument("--steps",type=int,default=2,choices=(2,))
    p.add_argument("--width",type=int,default=768)
    p.add_argument("--height",type=int,default=1152)
    p.add_argument("--guidance-scale",type=float,default=None)
    a=p.parse_args()
    prompt_file=Path(f"image_benchmarks/marper_cards/prompts_batch_{a.batch:02d}.json")
    prompts=json.loads(prompt_file.read_text(encoding="utf-8"))
    if not prompts: raise RuntimeError(f"No prompts in {prompt_file}")
    expected=len(prompts)
    if a.guidance_scale is None: a.guidance_scale=round(4.30+0.02*(a.block-1),2)
    out=Path(f"output/marper_cards/batch_{a.batch:02d}/block_{a.block:02d}")
    out.mkdir(parents=True,exist_ok=True)
    threads=int(os.environ.get("TORCH_NUM_THREADS","4"))
    torch.set_num_threads(threads); torch.set_num_interop_threads(1)
    report={"status":"starting","batch":a.batch,"block":a.block,"expected_images":expected,
      "model_id":MODEL_ID,"model_revision_requested":MODEL_REVISION,"pipeline":"SanaSprintPipeline",
      "runtime":"PyTorch CPU","dtype":"bfloat16","device":"cpu","steps":a.steps,
      "guidance_scale":a.guidance_scale,"width":a.width,"height":a.height,
      "seed_policy":"same fixed per-card seed in every block","prompt_source":str(prompt_file),
      "torch_version":torch.__version__,"python_version":platform.python_version(),
      "cpu_threads":threads,"start_unix":time.time(),"memory_rss_mb_before_load":rss_mb(),"assets":[]}
    started=time.time()
    try:
        pipe=SanaSprintPipeline.from_pretrained(MODEL_ID,revision=MODEL_REVISION,
          torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True)
        pipe.to("cpu"); pipe.set_progress_bar_config(disable=False)
        report["memory_rss_mb_after_load"]=rss_mb()
        for index,item in enumerate(prompts,1):
            tick=time.time(); seed=int(item["seed"])
            gen=torch.Generator(device="cpu").manual_seed(seed)
            print(f"GENERATE batch={a.batch:02d} block={a.block:02d} {index}/{expected} id={item['id']} seed={seed}",flush=True)
            with torch.inference_mode():
                result=pipe(prompt=item["prompt"],height=a.height,width=a.width,
                  num_inference_steps=a.steps,guidance_scale=a.guidance_scale,
                  max_sequence_length=300,generator=gen)
            image=result.images[0].convert("RGB")
            target=out/f"{item['id']}.jpg"; image.save(target,format="JPEG",quality=94,optimize=True,progressive=True)
            report["assets"].append({"id":item["id"],"name":item["name"],"category":item["category"],
              "seed":seed,"prompt":item["prompt"],"file":str(target),"width":image.width,
              "height":image.height,"seconds":round(time.time()-tick,2),"bytes":target.stat().st_size,
              "memory_rss_mb_after":rss_mb()})
            (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        report["status"]="success" if len(report["assets"])==expected else "incomplete"
    except Exception as exc:
        report["status"]="failed"; report["error"]=repr(exc); report["traceback"]=traceback.format_exc()
        print(report["traceback"],flush=True)
    finally:
        report["total_seconds"]=round(time.time()-started,2); report["memory_rss_mb_final"]=rss_mb()
        report["finish_unix"]=time.time()
        (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        (out/"README.md").write_text(f"# Marper card-art tournament — batch {a.batch:02d}, block {a.block:02d}\n\n"
          f"- Status: {report['status']}\n- Images: {len(report['assets'])}/{expected}\n"
          f"- Guidance: {a.guidance_scale}\n- Steps: {a.steps}\n- Resolution: {a.width}x{a.height}\n"
          f"- Runtime: {report['total_seconds']:.1f}s\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1
if __name__=="__main__": raise SystemExit(main())

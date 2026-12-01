#!/usr/bin/env python3
"""Generate a V2 Marper prompt-composition pilot block on CPU."""
from __future__ import annotations
import argparse,json,os,platform,time,traceback
from pathlib import Path
import torch
from diffusers import SanaSprintPipeline

MODEL_ID="Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
def rss_mb():
 try:
  import psutil
  return round(psutil.Process().memory_info().rss/1048576,1)
 except Exception: return -1.0
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--batch",type=int,default=1,choices=range(1,5))
 p.add_argument("--block",type=int,required=True,choices=range(1,21))
 p.add_argument("--card-ids",required=True,help="Comma-separated numeric IDs, e.g. 001,013,020")
 p.add_argument("--steps",type=int,default=2,choices=(2,))
 p.add_argument("--width",type=int,default=768); p.add_argument("--height",type=int,default=1152)
 p.add_argument("--output-root",default="output/marper_cards_v2/pilot")
 a=p.parse_args()
 prompts=json.loads(Path(f"image_benchmarks/marper_cards_v2/prompts_batch_{a.batch:02d}.json").read_text())
 wanted={x.strip().zfill(3) for x in a.card_ids.split(",") if x.strip()}
 selected=[x for x in prompts if x["id"].split("_",1)[0] in wanted]
 found={x["id"].split("_",1)[0] for x in selected}
 if found!=wanted: raise SystemExit(f"Unknown card IDs for batch {a.batch}: {sorted(wanted-found)}")
 out=Path(a.output_root)/f"batch_{a.batch:02d}"/f"block_{a.block:02d}"; out.mkdir(parents=True,exist_ok=True)
 threads=int(os.environ.get("TORCH_NUM_THREADS","4"))
 torch.set_num_threads(threads); torch.set_num_interop_threads(1)
 report={"status":"starting","batch":a.batch,"block":a.block,"expected_images":len(selected),
  "model_id":MODEL_ID,"model_revision_requested":os.environ.get("MODEL_REVISION","main"),
  "pipeline":"SanaSprintPipeline","runtime":"PyTorch CPU","dtype":"bfloat16",
  "steps":a.steps,"width":a.width,"height":a.height,"guidance_scale":selected[0]["prompt_variants"][a.block-1]["guidance_scale"],"seed_policy":"fixed per card across variants",
  "prompt_revision":"MARPER-CARD-FULL-BG-V2","torch_version":torch.__version__,
  "python_version":platform.python_version(),"cpu_threads":threads,"assets":[]}
 started=time.time()
 try:
  pipe=SanaSprintPipeline.from_pretrained(MODEL_ID,revision=report["model_revision_requested"],
   torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True)
  pipe.to("cpu"); pipe.set_progress_bar_config(disable=False)
  for i,item in enumerate(selected,1):
   variant=item["prompt_variants"][a.block-1]; seed=int(item["seed"]); tick=time.time()
   gen=torch.Generator(device="cpu").manual_seed(seed)
   print(f"V2 PILOT block={a.block:02d} {i}/{len(selected)} id={item['id']} variant={variant['variant']} cfg={variant['guidance_scale']}",flush=True)
   with torch.inference_mode():
    result=pipe(prompt=variant["prompt"],height=a.height,width=a.width,
      num_inference_steps=a.steps,guidance_scale=float(variant["guidance_scale"]),
      max_sequence_length=300,generator=gen,complex_human_instruction=[])
   image=result.images[0].convert("RGB"); target=out/f"{item['id']}.jpg"
   image.save(target,format="JPEG",quality=94,optimize=True,progressive=True)
   report["assets"].append({"id":item["id"],"name":item["name"],"category":item["category"],
    "seed":seed,"prompt":variant["prompt"],"prompt_revision":item["prompt_revision"],
    "variant":variant["variant"],"camera":variant["camera"],"lighting":variant["lighting"],
    "guidance_scale":variant["guidance_scale"],"file":str(target),"width":image.width,
    "height":image.height,"seconds":round(time.time()-tick,2),"bytes":target.stat().st_size})
   (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
  report["status"]="success" if len(report["assets"])==len(selected) else "incomplete"
 except Exception as exc:
  report["status"]="failed"; report["error"]=repr(exc); report["traceback"]=traceback.format_exc()
  print(report["traceback"],flush=True)
 finally:
  report["total_seconds"]=round(time.time()-started,2); report["memory_rss_mb_final"]=rss_mb()
  (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 return 0 if report["status"]=="success" else 1
if __name__=="__main__": raise SystemExit(main())

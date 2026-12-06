#!/usr/bin/env python3
"""Generate MarperWorld candidate art with Iris-3B Turbo INT8/OpenVINO on CPU."""
from __future__ import annotations
import argparse, ast, base64, json, os, subprocess, sys, time
from pathlib import Path
from io import BytesIO
import requests
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PROMPT_SOURCE=ROOT/"scripts/generate_marperworld_sana_500.py"
OUT=ROOT/"output/marperworld_iris3b_cpu"

def load_prompt_bank():
    tree=ast.parse(PROMPT_SOURCE.read_text(encoding="utf-8"))
    names={"THEMES","VIEWS","LIGHT","MATERIALS","CATS","AVOID"}
    nodes=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in node.targets):
            nodes.append(node)
        elif isinstance(node,ast.FunctionDef) and node.name=="build_prompts":
            nodes.append(node)
    module=ast.Module(body=nodes,type_ignores=[])
    scope={}
    exec(compile(module,str(PROMPT_SOURCE),"exec"),scope)
    return scope["build_prompts"]()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,default=0)
    ap.add_argument("--count",type=int,default=4)
    ap.add_argument("--width",type=int,default=1024)
    ap.add_argument("--height",type=int,default=1024)
    ap.add_argument("--steps",type=int,default=4)
    ap.add_argument("--api",default="http://127.0.0.1:8000")
    args=ap.parse_args()
    if args.width!=1024 or args.height!=1024:
        raise SystemExit("Iris-3B OpenVINO export is fixed at 1024x1024.")
    bank=load_prompt_bank()
    selected=bank[args.start:args.start+args.count]
    if len(selected)!=args.count: raise SystemExit("Prompt slice outside 500-item bank.")
    OUT.mkdir(parents=True,exist_ok=True)
    report={"status":"starting","model_id":"rupeshs/iris-3b-int8-ov","runtime":"FastSD CPU / OpenVINO INT8 / CPU",
      "resolution":[args.width,args.height],"steps":args.steps,"prompt_bank_size":len(bank),"start":args.start,
      "expected":len(selected),"assets":[],"errors":[]}
    started=time.time()
    for n,item in enumerate(selected,1):
        tick=time.time()
        payload={"openvino_lcm_model_id":"rupeshs/iris-3b-int8-ov","use_openvino":True,"use_lcm_lora":False,
          "prompt":item["prompt"],"negative_prompt":"","image_height":args.height,"image_width":args.width,
          "inference_steps":args.steps,"guidance_scale":1.0,"number_of_images":1,"seed":int(item["seed"]),
          "use_seed":True,"use_tiny_auto_encoder":False,"use_safety_checker":False,"diffusion_task":"text_to_image",
          "rebuild_pipeline":False}
        print(f"GENERATE {n}/{len(selected)} {item['id']} {item['title']}",flush=True)
        try:
            response=requests.post(args.api+"/api/generate",json=payload,timeout=3600)
            response.raise_for_status()
            body=response.json()
            if body.get("error"): raise RuntimeError(str(body["error"]))
            images=body.get("images") or []
            if not images: raise RuntimeError("API returned no images")
            raw=base64.b64decode(images[0])
            with Image.open(BytesIO(raw)) as im:
                im=im.convert("RGB")
                target=OUT/f"{item['id']}.jpg"
                im.save(target,"JPEG",quality=95,optimize=True)
            row={"id":item["id"],"title":item["title"],"category":item["category"],"seed":item["seed"],
              "prompt":item["prompt"],"file":target.name,"width":args.width,"height":args.height,
              "seconds":round(time.time()-tick,2),"api_latency":body.get("latency"),"bytes":target.stat().st_size}
            report["assets"].append(row)
            print(f"OK {item['id']} seconds={row['seconds']} api_latency={row['api_latency']}",flush=True)
        except Exception as exc:
            report["errors"].append({"id":item["id"],"error":repr(exc)})
            print(f"FAILED {item['id']}: {exc}",flush=True)
        report["completed"]=len(report["assets"]); report["failed"]=len(report["errors"])
        report["elapsed_seconds"]=round(time.time()-started,2)
        (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report["status"]="success" if len(report["assets"])==len(selected) else ("partial" if report["assets"] else "failed")
    report["total_seconds"]=round(time.time()-started,2)
    (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    assets=report["assets"]
    if assets:
        cols=2; cw,ch=384,384; rows=(len(assets)+cols-1)//cols
        sheet=Image.new("RGB",(cols*cw,rows*(ch+28)),(12,10,18)); draw=ImageDraw.Draw(sheet)
        for i,a in enumerate(assets):
            with Image.open(OUT/a["file"]) as im:
                thumb=ImageOps.fit(im.convert("RGB"),(cw,ch))
            x=(i%cols)*cw; y=(i//cols)*(ch+28); sheet.paste(thumb,(x,y))
            label=(a["id"]+" - "+a["title"][:42]).encode("ascii","replace").decode("ascii")
            draw.text((x+6,y+ch+5),label,fill=(240,230,245))
        sheet.save(OUT/"contact_sheet.jpg",quality=90)
    (OUT/"README.md").write_text("# MarperWorld — Iris-3B Turbo CPU test\n\n"
      f"- Status: {report['status']}\n- Generated: {len(assets)}/{len(selected)}\n"
      f"- Model: rupeshs/iris-3b-int8-ov (Apache-2.0)\n- Runtime: FastSD CPU / OpenVINO INT8 / CPU\n"
      f"- Resolution: {args.width}x{args.height}; steps: {args.steps}\n"
      "- Outputs are unreviewed candidates; curate before adding to training data.\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1

if __name__=="__main__": raise SystemExit(main())

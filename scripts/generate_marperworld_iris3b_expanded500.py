#!/usr/bin/env python3
"""Generate the expanded MarperWorld 500 prompts with Iris-3B Turbo INT8/OpenVINO CPU."""
from __future__ import annotations
import argparse, ast, base64, importlib.util, json, os, time
from pathlib import Path
from io import BytesIO
import requests
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PROMPT_SOURCE=ROOT/"scripts/generate_marperworld_expanded500.py"
OUT=ROOT/"output/marperworld_iris3b_expanded500"

def load_prompt_bank():
    spec=importlib.util.spec_from_file_location("mw_expanded",PROMPT_SOURCE)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    bank=mod.make_prompts()
    if len(bank)!=500 or len({x["prompt"] for x in bank})!=500:
        raise RuntimeError("Expanded prompt bank must contain exactly 500 unique prompts")
    return bank

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,required=True)
    ap.add_argument("--count",type=int,default=50)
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
    batch_dir=OUT/f"batch_{args.start:03d}_{args.start+args.count:03d}"
    batch_dir.mkdir(parents=True,exist_ok=True)
    report={"status":"starting","model_id":"rupeshs/iris-3b-int8-ov","runtime":"FastSD CPU / OpenVINO INT8 / CPU",
      "resolution_generated":[args.width,args.height],"resolution_saved":[683,1024],"steps":args.steps,
      "prompt_bank_size":len(bank),"start":args.start,"expected":len(selected),"assets":[],"errors":[]}
    started=time.time()
    for n,item in enumerate(selected,1):
        tick=time.time()
        prompt=item["prompt"].replace(
          "Retrato vertical 2:3, 512x768, imagen completa sin marco, sin texto, sin tipografía, sin interfaz.",
          "Composición vertical 2:3 diseñada dentro de un lienzo cuadrado de generación; conserva rostro, manos y objeto narrativo dentro de la franja central vertical, con arquitectura extendida arriba y abajo para permitir recorte vertical sin perder la escena."
        )
        prompt += " La composición debe funcionar como ilustración vertical de carta: el personaje y la acción principal quedan en la zona central, sin cortar cabeza, manos ni objeto narrativo."
        payload={"openvino_lcm_model_id":"rupeshs/iris-3b-int8-ov","use_openvino":True,"use_lcm_lora":False,
          "prompt":prompt,"negative_prompt":"","image_height":args.height,"image_width":args.width,
          "inference_steps":args.steps,"guidance_scale":1.0,"number_of_images":1,"seed":int(item["seed"]),
          "use_seed":True,"use_tiny_auto_encoder":False,"use_safety_checker":False,"diffusion_task":"text_to_image",
          "rebuild_pipeline":False}
        print(f"GENERATE {n}/{len(selected)} {item['id']} {item['title']}",flush=True)
        try:
            response=requests.post(args.api+"/api/generate",json=payload,timeout=3600)
            response.raise_for_status(); body=response.json()
            if body.get("error"): raise RuntimeError(str(body["error"]))
            images=body.get("images") or []
            if not images: raise RuntimeError("API returned no images")
            raw=base64.b64decode(images[0])
            with Image.open(BytesIO(raw)) as im:
                im=im.convert("RGB")
                # Center crop to 2:3 after square 1024 generation.
                target_w=683; left=(im.width-target_w)//2
                im=im.crop((left,0,left+target_w,1024))
                fn=f"{item['id']}.jpg"; im.save(batch_dir/fn,"JPEG",quality=95,optimize=True)
            row={"id":item["id"],"title":item["title"],"faction":item["faction"],"scene":item["scene"],
              "seed":item["seed"],"prompt":prompt,"file":fn,"width":683,"height":1024,
              "seconds":round(time.time()-tick,2),"api_latency":body.get("latency"),
              "bytes":(batch_dir/fn).stat().st_size,"axes":item["axes"]}
            report["assets"].append(row)
            print(f"OK {item['id']} seconds={row['seconds']} api_latency={row['api_latency']}",flush=True)
        except Exception as exc:
            report["errors"].append({"id":item["id"],"error":repr(exc)})
            print(f"FAILED {item['id']}: {exc}",flush=True)
        report["completed"]=len(report["assets"]); report["failed"]=len(report["errors"])
        report["elapsed_seconds"]=round(time.time()-started,2)
        (batch_dir/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report["status"]="success" if len(report["assets"])==len(selected) else ("partial" if report["assets"] else "failed")
    report["total_seconds"]=round(time.time()-started,2)
    (batch_dir/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    assets=report["assets"]
    if assets:
        cols=5; cw,ch=137,205; rows=(len(assets)+cols-1)//cols
        sheet=Image.new("RGB",(cols*cw,rows*(ch+24)),(12,10,18)); draw=ImageDraw.Draw(sheet)
        for i,a in enumerate(assets):
            with Image.open(batch_dir/a["file"]) as im: thumb=ImageOps.fit(im.convert("RGB"),(cw,ch))
            x=(i%cols)*cw; y=(i//cols)*(ch+24); sheet.paste(thumb,(x,y))
            draw.text((x+4,y+ch+4),a["id"],fill=(240,230,245))
        sheet.save(batch_dir/"contact_sheet.jpg",quality=90)
    (batch_dir/"README.md").write_text("# MarperWorld Iris-3B Expanded500 batch\n\n"
      f"- Status: {report['status']}\n- Generated: {len(assets)}/{len(selected)}\n"
      "- Model: rupeshs/iris-3b-int8-ov\n- Runtime: FastSD CPU / OpenVINO INT8 / CPU\n"
      "- Native generation: 1024x1024; center-cropped deliverable: 683x1024 (2:3)\n"
      f"- Steps: {args.steps}\n- Runtime seconds: {report['total_seconds']}\n"
      "- Outputs are unreviewed candidates; curate before training.\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1

if __name__=="__main__": raise SystemExit(main())

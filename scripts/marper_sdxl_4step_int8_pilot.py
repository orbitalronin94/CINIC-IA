#!/usr/bin/env python3
"""Generate all 47 canonical Marper assets in one seed using SDXL-Lightning 4-step INT8."""
import importlib.util, json, os, time, traceback
from pathlib import Path
from PIL import Image, ImageDraw

MODEL_DIR=Path("pilot-model")
OUT=Path("output/sdxl-lightning-4step-int8-pilot")
OUT.mkdir(parents=True,exist_ok=True)
BASE=Path("scripts/marper_sprite_tournament.py")
spec=importlib.util.spec_from_file_location("marper_catalog",BASE)
catalog=importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

def contact_sheet(paths,target,columns):
    w,h,label=192,192,28
    rows=(len(paths)+columns-1)//columns
    sheet=Image.new("RGB",(columns*w,rows*(h+label)),(28,27,35))
    draw=ImageDraw.Draw(sheet)
    for i,path in enumerate(paths):
        im=Image.open(path).convert("RGB")
        im.thumbnail((w-8,h-8),Image.Resampling.LANCZOS)
        x=(i%columns)*w+(w-im.width)//2
        y=(i//columns)*(h+label)+(h-im.height)//2
        sheet.paste(im,(x,y))
        draw.text(((i%columns)*w+5,(i//columns)*(h+label)+h+3),path.stem[:26],fill=(235,225,195))
    sheet.save(target,quality=90)

def main():
    groups=[
      ("characters",catalog.CHARACTERS,catalog.COMMON+catalog.CHAR_BG,3),
      ("objects",catalog.OBJECTS,catalog.COMMON+catalog.OBJECT_BG,4),
      ("backgrounds",catalog.BACKGROUNDS,catalog.COMMON+catalog.BG_RULE,4),
    ]
    total=sum(len(x[1]) for x in groups)
    report={"model":"latentdivergence/sdxl-lightning-4step-int8","runtime":"Optimum ONNX Runtime + OpenVINO CPU Execution Provider",
      "steps":4,"guidance_scale":1.0,"scheduler":"EulerDiscreteScheduler / trailing",
      "seed_block":"MARPER-SEED-01","base_seed":20261130+10000,
      "generated_resolution":"1024x1024","delivered_resolution":"1024x1024","assets":[]}
    started=time.time()
    try:
        import onnxruntime as ort
        import onnxruntime_ep_openvino as openvino_ep
        from optimum.onnxruntime import ORTStableDiffusionXLPipeline
        from transformers import CLIPTokenizer
        from diffusers import EulerDiscreteScheduler
        print("LOADING_RAW_ONNX_SESSIONS",flush=True)
        so=ort.SessionOptions()
        so.intra_op_num_threads=int(os.environ.get("OMP_NUM_THREADS","4"))
        so.inter_op_num_threads=1
        so.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        # The UNet contains quantized ConvInteger nodes unsupported by the generic CPU EP.
        ort.register_execution_provider_library("openvino_ep",openvino_ep.get_library_path())
        ep_name=openvino_ep.get_ep_name()
        all_devices=ort.get_ep_devices()
        print("ORT_AVAILABLE_PROVIDERS="+str(ort.get_available_providers()),flush=True)
        print("ORT_EP_DEVICES="+str([(d.ep_name,d.ep_metadata) for d in all_devices]),flush=True)
        # Plugin metadata keys vary by release; select by EP name, not a guessed key.
        ov_devices=[d for d in all_devices if d.ep_name==ep_name]
        if ov_devices:
            so.add_provider_for_devices(ov_devices,{"load_config":json.dumps({"CPU":{"INFERENCE_NUM_THREADS":"4"}})})
            print("OPENVINO_EP_REGISTERED devices="+str([(d.ep_name,d.ep_metadata) for d in ov_devices]),flush=True)
        elif ep_name in ort.get_available_providers():
            so.append_execution_provider(ep_name,{"device_type":"CPU","INFERENCE_NUM_THREADS":"4"})
            print("OPENVINO_EP_REGISTERED via provider fallback="+ep_name,flush=True)
        else:
            raise RuntimeError(f"OpenVINO EP unavailable after registration: ep={ep_name}, providers={ort.get_available_providers()}")
        sessions={}
        for name in ("text_encoder","text_encoder_2","unet","vae_decoder"):
            model_path=MODEL_DIR/name/"model.onnx"
            if not model_path.exists():
                raise FileNotFoundError(f"Missing ONNX component: {model_path}")
            sessions[name]=ort.InferenceSession(str(model_path),sess_options=so)
            print("ONNX_IO "+name+" inputs="+str([(x.name,x.shape,x.type) for x in sessions[name].get_inputs()])+" outputs="+str([(x.name,x.shape,x.type) for x in sessions[name].get_outputs()]),flush=True)
        tokenizer=CLIPTokenizer(vocab_file=str(MODEL_DIR/"tokenizer"/"vocab.json"),
            merges_file=str(MODEL_DIR/"tokenizer"/"merges.txt"),model_max_length=77,
            bos_token="<|startoftext|>",eos_token="<|endoftext|>",pad_token="<|endoftext|>")
        scheduler=EulerDiscreteScheduler(num_train_timesteps=1000,beta_start=0.00085,beta_end=0.012,
            beta_schedule="scaled_linear",prediction_type="epsilon",timestep_spacing="trailing")
        print("BUILDING_ORT_PIPELINE_FROM_EXPLICIT_COMPONENTS",flush=True)
        pipe=ORTStableDiffusionXLPipeline(
            text_encoder_session=sessions["text_encoder"],
            text_encoder_2_session=sessions["text_encoder_2"],
            unet_session=sessions["unet"],
            vae_decoder_session=sessions["vae_decoder"],
            scheduler=scheduler,tokenizer=tokenizer,tokenizer_2=tokenizer,
            use_io_binding=False,model_save_dir=str(MODEL_DIR))
        pipe.set_progress_bar_config(disable=False)
        print("PIPELINE_READY",flush=True)
        report["model_load_seconds"]=round(time.time()-started,2)
        idx=0
        for category,items,prefix,columns in groups:
            target_dir=OUT/category
            target_dir.mkdir(parents=True,exist_ok=True)
            for slug,description in items:
                idx+=1
                prompt=prefix+description+" "+catalog.STYLES[0]+". Maintain the exact closed palette and cohesive Marper art direction."
                seed=report["base_seed"]+idx*37
                tick=time.time()
                print(f"GENERATE {idx}/{total} {category}/{slug} seed={seed}",flush=True)
                result=pipe(prompt=prompt,negative_prompt="photorealistic, 3d render, extra limbs, extra fingers, duplicate characters, cropped feet, cropped head, text, watermark, logo, signature, UI, border, frame, busy background, gradient background, shadow on backdrop, muddy colors",
                  width=1024,height=1024,num_inference_steps=4,guidance_scale=1.0,num_images_per_prompt=1)
                image=result.images[0].convert("RGB")
                delivered=image.resize((1024,1024),Image.Resampling.LANCZOS) if image.size!=(1024,1024) else image
                path=target_dir/(slug+".png")
                delivered.save(path,format="PNG",optimize=True)
                elapsed=round(time.time()-tick,2)
                report["assets"].append({"category":category,"name":slug,"seed":seed,"file":str(path),"seconds":elapsed,"bytes":path.stat().st_size,"prompt":prompt})
                print(f"SAVED={path} SECONDS={elapsed} PROGRESS={idx}/{total}",flush=True)
            contact_sheet(sorted(target_dir.glob("*.png")),OUT/"contact-sheets"/(category+".jpg"),columns)
        report["completed_assets"]=len(report["assets"])
        report["generation_seconds"]=round(sum(x["seconds"] for x in report["assets"]),2)
        report["mean_seconds_per_image"]=round(report["generation_seconds"]/max(1,len(report["assets"])),2)
        report["total_seconds"]=round(time.time()-started,2)
        report["status"]="success"
    except Exception as exc:
        report["status"]="failed"; report["error"]=repr(exc); report["traceback"]=traceback.format_exc()
        report["total_seconds"]=round(time.time()-started,2)
        print(report["traceback"],flush=True)
    (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT/"README.md").write_text("# MARPER — SDXL-Lightning 4-step INT8 — SEED 01\n\n- Canonical assets: 21 characters, 15 object plates, 11 backgrounds (47 total).\n- Generated natively at 1024x1024.\n- Model: latentdivergence/sdxl-lightning-4step-int8 (ONNX INT8).\n- Review manifest.json for per-image timing, seed and prompt.\n",encoding="utf-8")
    print("PILOT_REPORT="+json.dumps({k:v for k,v in report.items() if k!="traceback"},ensure_ascii=False),flush=True)
    if report["status"]!="success" or report.get("completed_assets")!=total: raise SystemExit(1)

if __name__=="__main__": main()

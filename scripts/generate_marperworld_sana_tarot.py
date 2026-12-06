#!/usr/bin/env python3
"""Generate the 22 MarperWorld Major Arcana with Sana Sprint 1.6B."""
from __future__ import annotations
import argparse, json, time, traceback
from pathlib import Path
import torch
from PIL import Image, ImageOps, ImageDraw
from diffusers import SanaSprintPipeline
MODEL_ID="Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
OUT=Path("output/marperworld_tarot_major_arcana")
STYLE=("MarperWorld: gothic brutalism, dark seinen fantasy, corrupted sacred iconography, monumental architecture, ritual horror. Toxic magenta, electric cyan and ultraviolet violet are structural light sources in stained glass, armour seams, cables, relics, wet stone, smoke and reflected water. Anchor with charcoal black, aged bone, parchment, oxidised copper and restrained blood red. Painterly high-detail illustration, severe chiaroscuro, layered depth, readable iconic silhouette, rich environmental storytelling, beautiful but sinister. ")
AVOID="No typography, letters, numerals, card border, UI, watermark, chibi, cute anime, generic fantasy castle, clean steampunk, isolated subject on empty background. Portrait 2:3."
ARCANA=[
("00_The_Fool","The Fool","A barefoot plague-orphan pilgrim steps from a broken cathedral ledge toward a bridge made of suspended bells; a tiny wooden toy hangs from the pilgrim's belt, a pale hound made of smoke follows, and a vast city opens beneath a violet dawn. Dangerous innocence and the first step."),
("01_The_Magician","The Magician","A masked inquisitorial artificer stands at a black altar between four instruments: a copper blade, a chalice of belladonna, a chain-bound book and a burning lantern; cables connect them to a circular machine beneath the floor. Will, craft and manipulation."),
("02_The_High_Priestess","The High Priestess","A veiled archivist sits between two immense doors, one bone-white and one black copper; behind her a curtain of cyan water hides contradictory manuscripts, while a thin ultraviolet moon shines through fractured stained glass. Silence and hidden knowledge."),
("03_The_Empress","The Empress","A crowned mother-figure in weathered ceremonial robes presides over a lush underground garden growing through a ruined basilica; copper roots cradle children's shoes, magenta flowers bloom from cracked reliquaries, cyan rain falls from the ceiling. Creation and grief."),
("04_The_Emperor","The Emperor","An iron sovereign sits rigidly upon a throne built from confiscated bells and vertebrae, overlooking a brutalist city divided by ritual walls; four armoured wardens stand below, tiny against the architecture. Order and domination."),
("05_The_Hierophant","The Hierophant","A high priest of the Satanic Inquisition performs a false communion before ranks of masked penitents; the upper gallery reveals hidden dream-symbols known only to the hooded cúpula, while the congregation sees familiar infernal iconography. Doctrine and institutional deception."),
("06_The_Lovers","The Lovers","Two exhausted figures reach toward each other across a flooded nave, separated by a vertical blade of magenta light; above them two enormous angelic mechanisms turn away from one another, and a child's drawing floats between their hands. Choice and sacrifice."),
("07_The_Chariot","The Chariot","A battle-scarred hunter drives a funeral chariot pulled by two mismatched beasts, one bone-white and one black iron, through a collapsing neon cathedral avenue; torn banners and sparks stream behind. Discipline and motion."),
("08_Strength","Strength","A small hooded penitent calmly places one hand upon the muzzle of a colossal armoured wolf beneath a cathedral; the beast's ribs glow cyan and violet, while the figure's other hand protects a tiny wooden toy. Compassion mastering terror."),
("09_The_Hermit","The Hermit","An aged scribe stands alone on a narrow bridge high above a drowned city, holding a lantern whose magenta flame reveals a second impossible staircase in the fog; countless windows remain dark. Solitude and searching."),
("10_Wheel_of_Fortune","Wheel of Fortune","A gigantic wheel made of bells, gears and bone turns above a city square; kings, beggars, hunters and masked saints are carried around its rim while a flood of violet light spills from its axle. Cycles and reversal."),
("11_Justice","Justice","A blind tribunal judge balances a child's wooden toy against a heavy iron reliquary on enormous scales; behind the judge, two contradictory shadows accuse the same kneeling hunter. Consequence and moral uncertainty."),
("12_The_Hanged_Man","The Hanged Man","A penitent hangs upside down by woven copper cables beneath a vast inverted bell, serene rather than tortured; the city skyline appears above and below him in impossible reflection. Surrender and altered perspective."),
("13_Death","Death","A silent skeletal ferryman in corroded ceremonial armour crosses a flooded avenue carrying a black banner; behind him a ruined district collapses while tiny magenta flowers emerge from the cracks. Ending and renewal."),
("14_Temperance","Temperance","A masked physician pours luminous cyan water from one copper vessel into another filled with violet belladonna beneath a shattered observatory; streams meet in midair as a delicate halo of glass forms. Balance and dangerous mixture."),
("15_The_Devil","The Devil","A colossal horned idol forged from chains and cathedral iron presides over kneeling worshippers; close inspection reveals its shadow is not the idol's shape but an empty doorway filled with ultraviolet stars. Bondage and false certainty; do not depict Marper."),
("16_The_Tower","The Tower","A monumental cathedral tower is split by violent magenta-cyan lightning; bells, statues and masked figures fall through rain while a hidden chamber opens in the tower's heart. Collapse and revelation."),
("17_The_Star","The Star","A lone survivor kneels beside a black-water pool beneath a ruined aqueduct, pouring cyan water from two vessels; above, ultraviolet stars pierce the smoke and magenta reflections make a path across the flood. Fragile hope."),
("18_The_Moon","The Moon","Two ruined watchtowers flank a flooded road leading toward an enormous fractured moon of stained glass; a pale hound and a black wolf howl from opposite banks as a tiny figure walks between them. Fear, dreams and uncertainty."),
("19_The_Sun","The Sun","A child stands in a devastated cathedral garden beneath a blazing artificial sun suspended in chains; the child's shadow holds a different pose, while magenta flowers and cyan water illuminate the broken stones. Clarity and uneasy innocence."),
("20_Judgement","Judgement","A colossal cracked bell rings above a city of tomb roofs; the dead rise from open crypts not as monsters but as witnesses, while a hunter lowers his weapon and listens. Reckoning and awakening."),
("21_The_World","The World","A veiled dancer stands inside an oval wreath of copper cables, bones and stained glass, surrounded by four colossal witnesses carved into the corners of a ruined cosmic cathedral; beyond the arch lies an unfinished city, with no central deity or revealed face. Completion without explanation.")
]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--width",type=int,default=512); ap.add_argument("--height",type=int,default=768)
    ap.add_argument("--steps",type=int,default=2,choices=(2,)); ap.add_argument("--guidance-scale",type=float,default=4.5)
    ap.add_argument("--threads",type=int,default=4); a=ap.parse_args()
    if a.width%32 or a.height%32 or round(a.width/a.height,3)!=round(2/3,3): raise SystemExit("Use 2:3 portrait dimensions divisible by 32")
    OUT.mkdir(parents=True,exist_ok=True); prompts=[]
    for i,(slug,title,scene) in enumerate(ARCANA):
        prompts.append({"id":f"MW-TAROT-{i:02d}","number":i,"slug":slug,"title":title,"seed":261206+i*7919,
          "prompt":STYLE+f"Create a singular finished tarot archetype illustration for {title}. Scene: {scene} Compose as a vertical sacred tableau with one unmistakable symbolic action, ornate but coherent details, monumental depth and strong silhouette. Artwork only, no card frame. "+AVOID})
    (OUT/"prompt_bank_major_arcana.json").write_text(json.dumps(prompts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    torch.set_num_threads(a.threads); torch.set_num_interop_threads(1)
    report={"status":"starting","model_id":MODEL_ID,"runtime":"PyTorch CPU","dtype":"bfloat16","device":"cpu","width":a.width,"height":a.height,"steps":a.steps,"guidance_scale":a.guidance_scale,"expected":22,"assets":[],"errors":[]}
    start=time.time()
    try:
        pipe=SanaSprintPipeline.from_pretrained(MODEL_ID,torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True)
        pipe.to("cpu"); pipe.set_progress_bar_config(disable=True)
        for i,item in enumerate(prompts,1):
            t=time.time()
            try:
                gen=torch.Generator(device="cpu").manual_seed(item["seed"])
                with torch.inference_mode():
                    res=pipe(prompt=item["prompt"],height=a.height,width=a.width,num_inference_steps=a.steps,guidance_scale=a.guidance_scale,max_sequence_length=300,generator=gen)
                im=res.images[0].convert("RGB"); path=OUT/(item["id"]+".jpg")
                im.save(path,"JPEG",quality=95,optimize=True,progressive=True)
                report["assets"].append({"id":item["id"],"number":item["number"],"title":item["title"],"slug":item["slug"],"seed":item["seed"],"prompt":item["prompt"],"file":path.name,"width":im.width,"height":im.height,"seconds":round(time.time()-t,2),"bytes":path.stat().st_size})
                del im,res; print(f"OK {i}/22 {item['title']}",flush=True)
            except Exception as e:
                report["errors"].append({"id":item["id"],"error":repr(e),"traceback":traceback.format_exc()}); print(f"FAILED {item['id']}: {e}",flush=True)
            report["completed"]=len(report["assets"]); report["failed"]=len(report["errors"]); report["elapsed_seconds"]=round(time.time()-start,2)
            (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    except Exception as e:
        report["status"]="failed"; report["fatal_error"]=repr(e); report["traceback"]=traceback.format_exc()
    finally:
        report["status"]="success" if len(report["assets"])==22 else ("partial" if report["assets"] else "failed")
        report["total_seconds"]=round(time.time()-start,2); (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        assets=report["assets"]; cols=4; cw,ch=160,240; rows=(len(assets)+cols-1)//cols
        if assets:
            sheet=Image.new("RGB",(cols*cw,rows*(ch+26)),(12,10,18)); draw=ImageDraw.Draw(sheet)
            for j,item in enumerate(assets):
                im=Image.open(OUT/item["file"]).convert("RGB"); im=ImageOps.fit(im,(cw,ch))
                x=(j%cols)*cw; y=(j//cols)*(ch+26); sheet.paste(im,(x,y)); draw.text((x+4,y+ch+4),f"{item['number']:02d} {item['title']}",fill=(240,230,245))
            sheet.save(OUT/"contact_major_arcana.jpg",quality=90)
        (OUT/"README.md").write_text(f"# MarperWorld Tarot — Major Arcana\n\n- Model: {MODEL_ID}\n- Status: {report['status']}\n- Generated: {len(assets)}/22\n- Resolution: {a.width}x{a.height}\n- Steps: {a.steps}\n- Runtime seconds: {report['total_seconds']:.1f}\n- Unreviewed candidates only; separate from training dataset.\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1
if __name__=="__main__": raise SystemExit(main())

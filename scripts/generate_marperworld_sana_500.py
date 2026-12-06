#!/usr/bin/env python3
"""Build 500 distinct prompts and generate MarperWorld candidates with Sana Sprint 1.6B."""
from __future__ import annotations
import argparse, json, platform, time, traceback
from pathlib import Path
import torch
from PIL import Image, ImageOps, ImageDraw
from diffusers import SanaSprintPipeline

MODEL_ID="Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
OUT=Path("output/marperworld_sana_1_6b_500")
PROMPT_PATH=OUT/"prompt_bank_500.json"

THEMES=[
("The Bell That Remembers No Name","A colossal cracked bronze bell hangs upside down above a drowned district; masked penitents pull its chains while pale figures climb from flooded crypts."),
("The Bishop Inside the Beast","A cathedral-sized armoured beast kneels in a ruined nave, its opened ribcage revealing a bishop conducting a mass for the dead."),
("The Procession That Eats the City","A mile-long funeral procession advances through a vertical city, swallowing bridges, markets and towers beneath banners of black silk."),
("The Orphanage of Stolen Shadows","Children stand in a ruined orphanage courtyard as their detached shadows gather beneath a stained-glass moon."),
("The Throne of the Tithe","A ruler made of reliquaries receives the city's final offerings in a throne room built from confiscated bells and bones."),
("The Hunter and the Wooden Child","A weary demon hunter protects a tiny wooden toy in one hand while a vast procession of corrupted saints closes around him."),
("The Archive of Unfinished Deaths","Blind scribes catalogue names that keep rewriting themselves in a subterranean library of chained books and suspended coffins."),
("The Bride of the Buried Engine","A veiled bride stands before an ancient subterranean machine whose copper pistons pump violet light through a ruined basilica."),
("The Saint Beneath the Skin","A penitent tears open an ornate ceremonial vestment to reveal a second luminous anatomy of cables, runes and stained glass."),
("The Court of Empty Thrones","Seven vacant thrones face a single witness in a black marble tribunal while unseen judges cast enormous shadows."),
("The Shipyard of Broken Angels","Workers dismantle fallen mechanical angels in a shipyard beneath a magenta storm, while one wing begins to move."),
("The Child Who Hears the Silent Bell","A child listens to a bell that produces no sound; every window in the surrounding city fractures in concentric patterns."),
("The Monument That Walks at Night","A colossal funerary statue walks through narrow streets, carrying a burning chapel on its back."),
("The Room Where the Sun Is Kept","A small artificial sun hangs in chains inside a ruined observatory, guarded by exhausted nuns and blind engineers."),
("The Last Tax of a Dead God","Collectors weigh memories, teeth and wedding rings beneath the corpse of a forgotten deity suspended over the square."),
("The Widow of the Copper Furnace","A veiled widow tends a furnace that burns names instead of coal, surrounded by molten reliquaries and grieving workers."),
("The Court of Two Kings","Two rival sovereigns meet on a bridge of black bone, one crowned in frost and one in burning copper, as the city watches."),
("The Bridge of Unreturned Names","Pilgrims cross a broken bridge above an abyss filled with floating name tablets and drowned bells."),
("The Executioner of the Undying Saints","An immense executioner raises a ceremonial blade before a row of saints whose severed heads continue to sing."),
("The Market of Dead Gods","Vendors sell relics from extinct gods in a crowded night bazaar beneath tangled neon cables and ruined statues."),
("The Monastery of Four Testimonies","Four rival chapels occupy one impossible monastery, each depicting a contradictory account of the same martyrdom."),
("The Kingdom Beneath the Black Tide","A submerged royal court gathers beneath a ceiling of seawater, illuminated by cyan algae and violet funeral lamps."),
("The Saint Who Ate the Bells","A gaunt saint with a crown of bell clappers devours the bronze bells of a city while acolytes kneel in terror."),
("The House of Borrowed Shadows","A crooked mansion contains rooms where strangers wear the shadows of missing family members."),
("The Hunter and the Buried Prayer","A scarred hunter kneels in a collapsed chapel, holding a child's drawing while armoured inquisitors search the crypt."),
("The Cathedral of the Rusted Choir","A choir of faceless metal figures sings from balconies in a cathedral whose pillars are enormous corroded organ pipes."),
("The Pilgrims of the Violet Wound","A caravan of pilgrims crosses a salt desert toward a wound-shaped portal glowing ultraviolet between ruined pylons."),
("The Inquisitor's False Communion","A high inquisitor offers communion from a black chalice as the congregation's halos split into mechanical rings."),
("The Reliquary That Breathes","A gigantic reliquary expands and contracts like a sleeping lung beneath a monastery floor."),
("The Garden of Copper Martyrs","Metal trees grow from the graves of forgotten martyrs, their leaves reflecting magenta lightning and cyan rain."),
("The Bellfounder's Last Workshop","An elderly craftsperson forges a bell from melted crowns while tiny figures watch from the rafters."),
("The Ossuary of the Unforgiven","A procession descends through a spiral ossuary where skull niches glow like a ruined constellation."),
("The Saint with the Borrowed Face","A masked saint removes one porcelain face to reveal another beneath it, while witnesses disagree about what they saw."),
("The Drowned King's Coronation","A drowned monarch is crowned beneath a flooded dome as spectral courtiers hold their breath in the water."),
("The Cathedral That Turns Its Back","A monumental cathedral rotates on buried machinery, exposing a second façade covered in sealed doors."),
("The Black Orchard of Vows","Trees grow from iron cages in a nocturnal orchard; each fruit contains a tiny illuminated chapel."),
("The Last Vial of Belladonna","A hunter and a physician dispute over a glowing vial in a plague ward filled with candle smoke and neon reflections."),
("The Choir Beneath the Guillotine","A hidden choir sings below a monumental execution platform as condemned statues turn their heads."),
("The Ferryman of the Glass Abyss","A skeletal ferryman guides a small boat through a canyon of black glass and floating funeral lanterns."),
("The Engine That Dreams of Rain","A buried machine leaks violet rain into a city whose rooftops are covered with prayer wheels."),
("The Feast of the Unremembered","A long banquet is served to empty chairs in a palace whose walls are covered with erased portraits."),
("The Chapel of the Seven Lies","Seven confessionals surround a single altar, each casting a different shadow of the same kneeling figure."),
("The Wolf Beneath the Cathedral","A vast armoured wolf sleeps beneath a cathedral floor while its breath makes the stained glass pulse."),
("The Lantern Bearer of the Plague Road","A lone lantern bearer leads survivors through a plague-struck avenue of shuttered houses and collapsed statues."),
("The Iron Nuns of the Floodgate","Armoured nuns operate a colossal floodgate as drowned saints press against the other side."),
("The Emperor of the Hollow Choir","An emperor sits among empty choir stalls while thousands of tiny bells hang from his crown."),
("The Staircase of Returning Ash","A spiral staircase rises through a burned tower; every step leaves behind a human silhouette in ash."),
("The Cartographer of Forbidden Dreams","A cartographer maps impossible streets on translucent skin-like parchment beneath a ceiling of suspended stars."),
("The Last Witness at the Red Altar","A solitary witness stands before a red altar as two incompatible histories appear in the architecture around them."),
("The Reliquary Train of the Nameless","An armoured funeral train crawls across a viaduct of bones, carrying sealed shrines through a storm of ash."),
]
VIEWS=[
("monumental low-angle view","make the foreground immense and the figures small, with towering architecture dominating the vertical frame"),
("intimate human-scale viewpoint","place the camera close to the principal figures, preserving the monumental environment in layered depth"),
("extreme wide establishing composition","show the entire ritual geography, multiple architectural layers and tiny readable silhouettes"),
("dynamic diagonal action composition","use a forceful diagonal from lower foreground to upper background, with debris and fabric caught in motion"),
("symmetrical ceremonial composition","build a severe central axis, balanced processional ranks and deliberate visual tension"),
("over-the-shoulder witness composition","frame the scene through a partial foreground silhouette, revealing the central event beyond"),
("high balcony perspective","look down across platforms, staircases, bridges and crowds while keeping the main subject legible"),
("close portrait embedded in a vast scene","give the principal face and gesture emotional clarity while the cathedral-scale event remains visible behind"),
("deep corridor perspective","lead the eye through arches, gates and successive chambers toward a distant supernatural focal point"),
("storm-lashed exterior composition","place the action outdoors beneath violent weather, with architecture and banners cutting through the sky"),
]
LIGHT=[
"toxic magenta and electric cyan neon are structural light sources in stained glass, armour seams, cables, wet stone, smoke and reflected water; ultraviolet violet fills the shadows",
"ultraviolet violet pours from ritual machinery, cyan edge light cuts the silhouettes, and hot fuchsia burns through stained glass; keep blacks deep and textured",
"magenta lightning illuminates the architecture from behind while cyan lamps and violet inscriptions define faces, metalwork and scene depth",
"electric cyan floods the lower planes and toxic pink light burns overhead; violet volumetric shafts connect ritual figures to monumental architecture",
"neon fuchsia, ultraviolet and cold cyan are integrated into the environment itself, never isolated decorative accents; aged bone, oxidised copper and charcoal black anchor the palette",
]
MATERIALS=[
"Render intricate hand-worked metal, cracked enamel, oxidised copper, aged bone, wet stone, embroidered vestments, engraved reliquaries and layered architectural ornament.",
"Use dense but controlled detail: readable silhouettes, foreground relics, midground characters and a monumental background with believable spatial depth.",
"Every object should imply history and use: repaired armour, wax-sealed documents, worn steps, corroded pipes, votive fragments and patched ceremonial cloth.",
"Give the scene severe dark-fantasy graphic-novel intensity, painterly material rendering, brutalist scale and psychologically unsettling ritual symbolism.",
"Keep the image coherent rather than ornamental noise: one dominant action, secondary narrative clues and a clear hierarchy of light.",
]
CATS=["ritual","architecture","character","procession","relic","mythic_encounter","inquisition","plague","underworld","dream_logic"]
AVOID="Absolutely no text of any kind: no letters, words, pseudo-writing, glyph-like typography, logos, signatures, watermarks, labels, title lettering, card frame or UI. No chibi, cute anime, generic fantasy dungeon, clean steampunk showroom or isolated character on an empty background."

def build_prompts():
    result=[]
    for i in range(500):
        title,scene=THEMES[i//10]; view,composition=VIEWS[i%10]
        light=LIGHT[(i*3+i//10)%len(LIGHT)]
        material=MATERIALS[(i*7+i//10)%len(MATERIALS)]
        prompt=(f"Create a finished dark-fantasy scene, not a character sheet or promotional logo. The image is pure environmental concept art with absolutely no writing. Scene: {scene} "
          f"Composition: {composition}. Camera language: {view}; preserve a strong focal silhouette and readable action across foreground, middle distance and background. "
          "Visual identity: gothic brutalism, corrupted sacred architecture, seinen-scale violence and solemn ritual horror; the world must feel inhabited, ancient, damaged and internally consistent. "
          f"Lighting and palette: {light}. Material and atmosphere: {material} "
          "Add drifting ash, rain, incense, torn banners, suspended dust or water reflections only where they reinforce the action. "
          "The image must feel beautiful, sinister, monumental and narratively specific, with rich environmental storytelling and no generic fantasy shorthand. Portrait 2:3 composition. "+AVOID)
        result.append({"id":f"MW16B-{i+1:03d}","title":f"{title} — {view}","category":CATS[(i//50)],"seed":160000+i*7919,"prompt":prompt})
    assert len(result)==500 and len({x["prompt"] for x in result})==500
    return result

def rss_mb():
    try:
        import psutil
        return round(psutil.Process().memory_info().rss/(1024*1024),1)
    except Exception: return -1.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--width",type=int,default=512); ap.add_argument("--height",type=int,default=768)
    ap.add_argument("--steps",type=int,default=2,choices=(2,)); ap.add_argument("--guidance-scale",type=float,default=4.5)
    ap.add_argument("--threads",type=int,default=4); ap.add_argument("--start",type=int,default=0); ap.add_argument("--count",type=int,default=500)
    args=ap.parse_args()
    if args.width%32 or args.height%32 or round(args.width/args.height,3)!=round(2/3,3): raise SystemExit("Use portrait 2:3 resolution divisible by 32.")
    prompts=build_prompts(); OUT.mkdir(parents=True,exist_ok=True)
    PROMPT_PATH.write_text(json.dumps(prompts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    selected=prompts[args.start:args.start+args.count]
    if not selected or len(selected)!=args.count: raise SystemExit("Requested prompt slice is outside the bank.")
    torch.set_num_threads(args.threads); torch.set_num_interop_threads(1)
    report={"status":"starting","model_id":MODEL_ID,"runtime":"PyTorch CPU","dtype":"bfloat16","device":"cpu",
      "width":args.width,"height":args.height,"steps":args.steps,"guidance_scale":args.guidance_scale,
      "prompt_bank_size":len(prompts),"unique_prompts":len({p["prompt"] for p in prompts}),
      "start":args.start,"expected":len(selected),"cpu_threads":args.threads,"torch_version":torch.__version__,"assets":[],"errors":[]}
    started=time.time()
    try:
        print(f"LOADING {MODEL_ID} dtype=bfloat16 CPU",flush=True)
        pipe=SanaSprintPipeline.from_pretrained(MODEL_ID,torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True)
        pipe.to("cpu"); pipe.set_progress_bar_config(disable=True)
        report["memory_rss_mb_after_load"]=rss_mb()
        for n,item in enumerate(selected,1):
            tick=time.time(); generator=torch.Generator(device="cpu").manual_seed(int(item["seed"]))
            print(f"GENERATE {n}/{len(selected)} {item['id']} {item['title']}",flush=True)
            try:
                with torch.inference_mode():
                    result=pipe(prompt=item["prompt"],height=args.height,width=args.width,num_inference_steps=args.steps,
                      guidance_scale=args.guidance_scale,max_sequence_length=300,generator=generator)
                image=result.images[0].convert("RGB"); target=OUT/f"{item['id']}.jpg"
                image.save(target,format="JPEG",quality=94,optimize=True,progressive=True)
                report["assets"].append({"id":item["id"],"title":item["title"],"category":item["category"],"seed":item["seed"],
                  "prompt":item["prompt"],"file":target.name,"width":image.width,"height":image.height,
                  "seconds":round(time.time()-tick,2),"bytes":target.stat().st_size})
                del image,result
            except Exception as exc:
                report["errors"].append({"id":item["id"],"error":repr(exc),"traceback":traceback.format_exc()})
                print(f"FAILED {item['id']}: {exc}",flush=True)
            if n%10==0 or n==len(selected):
                report["completed"]=len(report["assets"]); report["failed"]=len(report["errors"])
                report["elapsed_seconds"]=round(time.time()-started,2); report["rss_mb"]=rss_mb()
                (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
                print(f"CHECKPOINT completed={report['completed']} failed={report['failed']} elapsed={report['elapsed_seconds']} rss={report['rss_mb']}",flush=True)
        report["status"]="success" if len(report["assets"])==len(selected) else ("partial" if report["assets"] else "failed")
    except Exception as exc:
        report["status"]="failed"; report["fatal_error"]=repr(exc); report["traceback"]=traceback.format_exc()
        print(report["traceback"],flush=True)
    finally:
        report["total_seconds"]=round(time.time()-started,2); report["finished_unix"]=time.time()
        (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        assets=report["assets"]
        for offset in range(0,len(assets),50):
            batch=assets[offset:offset+50]; cw,ch,cols=128,192,5; rows=(len(batch)+cols-1)//cols
            sheet=Image.new("RGB",(cols*cw,rows*(ch+22)),(12,10,18)); draw=ImageDraw.Draw(sheet)
            for j,a in enumerate(batch):
                im=Image.open(OUT/a["file"]).convert("RGB"); im=ImageOps.fit(im,(cw,ch))
                x=(j%cols)*cw; y=(j//cols)*(ch+22); sheet.paste(im,(x,y)); draw.text((x+3,y+ch+3),a["id"],fill=(240,230,245))
            sheet.save(OUT/f"contact_{offset+1:03d}_{offset+len(batch):03d}.jpg",quality=88)
        (OUT/"README.md").write_text("# MarperWorld — Sana Sprint 1.6B — 500 prompts\n\n"
          f"- Status: {report['status']}\n- Generated: {len(assets)}/{len(selected)}\n- Resolution: {args.width}x{args.height}\n"
          f"- Steps: {args.steps}\n- Runtime seconds: {report['total_seconds']:.1f}\n"
          "- Every output is an unreviewed candidate, not an approved training positive.\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1

if __name__=="__main__": raise SystemExit(main())

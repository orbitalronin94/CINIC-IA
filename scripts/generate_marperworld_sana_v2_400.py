#!/usr/bin/env python3
"""MarperWorld V2: 400 lore-grounded Sana Sprint 1.6B CPU candidates."""
# V2 generation is serialized behind the existing Sana CPU run.
from __future__ import annotations
import argparse, json, time, traceback
from pathlib import Path
import torch
from PIL import Image, ImageOps, ImageDraw
from diffusers import SanaSprintPipeline

MODEL_ID="Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers"
OUT=Path("output/marperworld_sana_v2_400")
PALETTES=[
("Inquisition / False Communion","arterial crimson, bruised wine and tarnished ecclesiastical gold, with bone ivory; poisonous chartreuse only in sacramental machinery and a thin cyan intrusion for surveillance","black wax, blood-dark velvet, old brass, cracked porcelain, soot and damp limestone","crimson votive lamps and chartreuse sacramental mechanisms"),
("Belladonna / Delirium","ultraviolet, electric orchid, phosphorescent acid green and petrol blue, with spectral turquoise and rare hot-pink refractions","wet glass, translucent petals, iridescent oil, smoke, dew and warped mirrors","ultraviolet vapour, acid-green glass and refracted turquoise"),
("Dream / Lucidity","deep indigo, black violet, opalescent pearl and moonlit cyan, with spectral rose and prismatic silver","mirror water, black glass, ash, translucent stone and luminous fractures","moonlit cyan seams and impossible prismatic reflections"),
("Human Memory / Lost Child","ember amber, candle gold, faded rose, warm ivory and smoke brown; one restrained cold-blue intrusion","carved wood, worn wool, paper drawings, soot, old toys, candle wax and cracked plaster","small candle flames and fragile amber window light"),
("Drowned Kingdom","abyssal teal, oxidised copper, bioluminescent turquoise and deep sea blue, with algae green and cold pearl","waterlogged velvet, barnacled bronze, salt crust, black coral, drowned stone and suspended silt","refracted light through deep water and isolated violet funeral lamps"),
("Corrupted Saints / Relic Machinery","bone white, oxidised copper, surgical cyan and sickly lime; ultraviolet anatomy and magenta power-source accents","enamel, cables, reliquaries, mechanical joints, cracked ceramic, tarnished silver and stitched vestments","surgical cyan work-lamps and unstable magenta power leaks"),
("Black Orchard / Rural Heresy","poisonous green, black plum, fungal turquoise and moonlit silver, with fuchsia spores and phosphor yellow-green","wet bark, iron cages, thorn roots, wax fruit, fungal membranes and old bone","bioluminescent spores, dim blue fire and moonlight"),
("Brutalist Ruins / Common City","concrete grey, rust orange, sodium amber and dirty cyan, with magenta ambient light and emergency red","rebar, cracked concrete, wet asphalt, patched cloth, cables, market tarps and broken transit infrastructure","sodium street lamps, dirty cyan electrical glow and violet arcs"),
("Contradictory Testimonies","chalk white, ink black, desaturated lilac and pale gold; exactly one incompatible accent chosen from carmine, cyan, green or violet","erased frescoes, scratched stone, layered parchment, mismatched tiles, sealed doors and broken mirrors","one incompatible colored light isolated to one testimony"),
("Mythic Invocations","entity-specific obsidian and funerary violet; storm cyan and bruised cobalt; furnace amber and ember red; or copper and ultraviolet","obsidian, funerary silver, storm-wet iron, furnace slag, copper cables and monumental stone","weather and terrain react to the invocation; never rely on a colored aura alone"),
]
SCENES=[
("Census of the Unbaptised District","clerks record residents in a flooded market while masked inquisitors inspect doorways; families hide names beneath floorboards and a distant bell tower is sealed with iron",0),
("Procession of Borrowed Haloes","penitents carry empty halo frames through a working-class avenue; children watch from rooftops as the procession passes a shuttered plague hospital",0),
("Trial of the Empty Cradle","a tribunal questions a grieving witness before an empty cradle; murals behind the judges depict mutually exclusive versions of the same event",0),
("Communion Tax","officials collect rings, teeth, medicine and family keepsakes at a public altar while hungry residents queue beneath surveillance balconies",0),
("Confessionals Open Outward","rows of confession booths unfold into the street, their doors facing the crowd while unseen clergy watch from a suspended gallery",0),
("Apothecary Beneath Plague Bridge","a clandestine physician distils belladonna in a cellar beneath a crowded bridge; roots pierce the ceiling and colored vapour leaks into the river",1),
("Ward of Duplicate Patients","nurses move between beds occupied by patients whose reflections lie differently; a weary hunter recognizes a small wooden toy on a bedside table",1),
("Orchard Inside the Lungs","a patient sits in a ruined greenhouse as translucent branches appear through window glass and their shadow grows leaves",1),
("Last Vial at the Floodgate","two rival healers argue over a vial while an armoured floodgate opens behind them and the drowned district begins to rise",1),
("Feast Seen Through Pollen","a banquet in a derelict refectory appears luxurious from one side and diseased from the other; guests disagree about what is being served",1),
("Shelter of the Unclaimed","exhausted survivors share soup in a converted chapel; a hunter repairs a small wooden toy while a recruiter offers him a place by the fire",3),
("Drawing Beneath Floorboards","during a raid, a hunter finds a child's drawing hidden under a loose plank; boots and searchlights pass above as dust falls around his hands",3),
("Song at the Empty Window","a solitary figure hums beside a plague-house window; across the street, a curtain moves in a room officially declared empty",3),
("Toymaker's Last Workshop","an old craftsperson carves tiny animals among broken furniture and ration ledgers while a procession passes outside without stopping",3),
("Road Where Names Were Burned","survivors walk through a rural quarantine line carrying bundles; every milestone has been scraped blank except one child's handprint",3),
("Court Beneath the Reservoir","a drowned king receives petitions from fishers in a submerged palace; a cracked dome reveals moving lights from the city above",4),
("Ferryman's Tollhouse","boats queue at a stone checkpoint built into a flooded viaduct; the ferryman weighs memories against corroded coins",4),
("Cathedral of the Silt Choir","divers enter a sunken nave where drowned statues have turned toward a sealed side chapel; silt hangs like incense",4),
("Harbour of Unfinished Ships","workers dismantle half-submerged vessels while a funeral barge arrives carrying a throne wrapped in wet cloth",4),
("Staircase Below the Tide","a procession descends a staircase that should be underwater, yet each landing contains a different weather system",4),
("Surgery of Saint Copper","mechanics and nuns replace the arm of a wounded saint on a surgical altar; the discarded limb continues to grip a prayer chain",5),
("Reliquary Engine Maintenance","workers crawl through the ribs of a breathing machine, repairing leaks while a choir above keeps time with the pistons",5),
("Angel Salvage Yard","scavengers strip a fallen mechanical angel in a concrete yard; one wing twitches and throws a shadow shaped like a cathedral",5),
("Procession of Unfinished Bodies","half-repaired saints are carried through a workshop district; residents offer spare parts, cloth and old family medals",5),
("Bell Tower Camera","the Gárgola del Campanario watches a crowded square from a broken cornice; copper cables descend into the bell mechanism and its violet gaze changes the crowd",5),
("Market During Blackout","vendors trade by improvised lamps as a monumental statue blocks the avenue; a violet electrical storm crawls through overhead cables",7),
("Village That Locks Its Wells","villagers barricade communal wells while outsiders approach through fields of black orchard trees",6),
("Monastery of Four Testimonies","four chapels share one impossible structure; from each doorway the central martyr appears to have a different face and posture",8),
("Bridge of Two Histories","two armies meet on a bridge whose left half is newly built and right half centuries old; neither side sees the same river below",8),
("Tenement of Borrowed Shadows","residents hang lamps outside their doors to compare shadows; one apartment casts the silhouette of a missing family",8),
("Workshop of the Last Bellfounder","a foundry crew melts confiscated household metal into a bell while workers argue over which names should be engraved; show no lettering",7),
("Funeral of the Unremembered District","an entire neighbourhood carries its own empty doorframes through the streets before demolition crews arrive",7),
("Rain Market of Blind Cartographers","mapmakers trade routes that change when spoken aloud; customers test them against alleys that visibly rearrange",8),
("Floodgate of the Iron Nuns","armoured nuns operate a monumental gate while families evacuate across catwalks and something presses against the water from below",4),
("Orchard of the Seven Cages","each iron cage contains a different weather pattern; villagers gather fruit glowing with the color of a forbidden memory",6),
("Hades at the Black Ferry","Hades stands at the prow of a funeral vessel as the dead restrain its chains; a drowned city recedes behind violet rain",9),
("The Hammer That Would Not Fall","corrupted Thor raises his hammer while spectral hands and ghostly chains hold it above a shattered battlefield; storm light reveals ruined statues",9),
("Prometheus in the Furnace Cathedral","the chained titan stands inside a foundry-basilica, fire illuminating machinery that harvests heat from his body",9),
("Wolf Beneath the Nave","an armoured wolf wakes under a cathedral while the congregation flees through side aisles; its breath makes stained glass pulse",9),
("Gargoyle's Third Bell","the cathedral guardian unfolds from its tower as the third bell rings silently; copper cables pull taut across rooftops and every window turns violet",9),
]
VIEWS=[
("monumental low angle","towering architecture dominates while human figures remain small"),
("street-level witness","camera stands among residents and foreground objects, close enough to read gestures"),
("extreme wide geography","show the entire location, multiple architectural layers and tiny but legible silhouettes"),
("dynamic diagonal action","a forceful diagonal connects foreground action to the distant environment, with fabric and debris in motion"),
("symmetrical ceremonial axis","balanced processional ranks and severe central architecture create ritual tension"),
("over-the-shoulder observer","a partial foreground silhouette frames the event beyond"),
("high balcony perspective","look down across platforms, staircases, bridges, crowds and connected spaces"),
("intimate character moment","emotional face and hand gesture remain clear while the monumental environment stays visible"),
("deep corridor perspective","arches, gates and successive chambers lead toward a distant supernatural focal point"),
("storm-lashed exterior","weather, banners and architecture cut across the sky around the main action"),
]
def build_prompts():
    out=[]
    for si,(name,scene,pi) in enumerate(SCENES):
        pname,hues,mats,light=PALETTES[pi]
        for vi,(view,comp) in enumerate(VIEWS):
            seed=260000+(si*10+vi)*7919
            prompt=(f"Create a finished environmental dark-fantasy illustration, not a character sheet. Event: {scene}. "
              f"Location and lived-in world: show workers, residents, repairs, trade, personal objects or evidence of recent passage. "
              f"Camera: {view}; {comp}. Build distinct foreground clue, active middle-ground interaction and deep background geography. "
              f"Lore palette — {pname}: {hues}. Materials: {mats}. Light sources: {light}. "
              "Visual language: gothic brutalism, solemn corrupted sacred architecture, seinen intensity, beautiful but sinister, "
              "painterly material detail, monumental scale, strong silhouette hierarchy, physically coherent perspective and narrative clarity. "
              "Use rain, ash, incense, pollen, silt, smoke or reflections only when motivated by this location. "
              "No generic fantasy shorthand; no isolated subject or empty backdrop. Portrait 2:3 composition. "
              "Absolutely no text, letters, pseudo-writing, glyph typography, logos, signatures, watermarks, labels, card frames or UI. "
              "Never depict Marper or resolve whether Marper exists.")
            out.append({"id":f"MWV2-{si*10+vi+1:03d}","title":f"{name} — {view}","category":pname,"palette":pname,"seed":seed,"prompt":prompt})
    assert len(out)==400 and len({x["prompt"] for x in out})==400
    return out
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,default=0); ap.add_argument("--count",type=int,default=400)
    ap.add_argument("--width",type=int,default=512); ap.add_argument("--height",type=int,default=768)
    ap.add_argument("--steps",type=int,default=2); ap.add_argument("--threads",type=int,default=4)
    a=ap.parse_args()
    prompts=build_prompts()
    if a.start<0 or a.count<1 or a.start+a.count>len(prompts): raise SystemExit("Invalid prompt slice")
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"prompt_bank_v2.json").write_text(json.dumps(prompts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    torch.set_num_threads(a.threads); torch.set_num_interop_threads(1)
    report={"status":"starting","model_id":MODEL_ID,"runtime":"CPU","dtype":"bfloat16","resolution":[a.width,a.height],"steps":a.steps,"threads":a.threads,"prompt_count":len(prompts),"start":a.start,"expected":a.count,"assets":[],"errors":[]}
    started=time.time()
    try:
        pipe=SanaSprintPipeline.from_pretrained(MODEL_ID,torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True)
        pipe.to("cpu"); pipe.set_progress_bar_config(disable=True)
        for n,item in enumerate(prompts[a.start:a.start+a.count],1):
            t=time.time()
            try:
                g=torch.Generator(device="cpu").manual_seed(item["seed"])
                with torch.inference_mode():
                    res=pipe(prompt=item["prompt"],height=a.height,width=a.width,num_inference_steps=a.steps,guidance_scale=4.5,max_sequence_length=300,generator=g)
                im=res.images[0].convert("RGB"); file=OUT/(item["id"]+".jpg")
                im.save(file,quality=94,optimize=True,progressive=True)
                report["assets"].append({"id":item["id"],"title":item["title"],"palette":item["palette"],"file":file.name,"seconds":round(time.time()-t,2)})
                del im,res
            except Exception as e:
                report["errors"].append({"id":item["id"],"error":repr(e)})
            if n%10==0 or n==a.count:
                report.update(completed=len(report["assets"]),failed=len(report["errors"]),elapsed_seconds=round(time.time()-started,1))
                (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
                print(f"CHECKPOINT {n}/{a.count} success={len(report['assets'])} failed={len(report['errors'])}",flush=True)
    except Exception as e:
        report["fatal_error"]=repr(e); report["traceback"]=traceback.format_exc()
    report["status"]="success" if len(report["assets"])==a.count else ("partial" if report["assets"] else "failed")
    report["total_seconds"]=round(time.time()-started,1)
    (OUT/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for off in range(0,len(report["assets"]),50):
        batch=report["assets"][off:off+50]; sheet=Image.new("RGB",(5*128,((len(batch)+4)//5)*214),(12,10,18)); d=ImageDraw.Draw(sheet)
        for j,x in enumerate(batch):
            im=Image.open(OUT/x["file"]).convert("RGB"); im=ImageOps.fit(im,(128,192))
            xx=(j%5)*128; yy=(j//5)*214; sheet.paste(im,(xx,yy)); d.text((xx+3,yy+194),x["id"],fill=(240,230,245))
        sheet.save(OUT/f"contact_{off+1:03d}_{off+len(batch):03d}.jpg",quality=88)
    print(json.dumps({"status":report["status"],"generated":len(report["assets"]),"failed":len(report["errors"]),"seconds":report["total_seconds"]}))
if __name__=="__main__": main()

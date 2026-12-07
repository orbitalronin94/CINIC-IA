#!/usr/bin/env python3
"""MarperWorld Iris-3B Turbo INT8: 500 baroque, combat-heavy, neon-saturated scenes."""
from __future__ import annotations
import argparse, importlib.util, json, time, base64
from pathlib import Path
from io import BytesIO
import requests
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"scripts/generate_marperworld_expanded500.py"
OUT=ROOT/"output/marperworld_iris3b_baroque_battle500"

def load_base():
    spec=importlib.util.spec_from_file_location("mw_axes",BASE)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def make_prompts():
    b=load_base()
    # 500 battle-first scenes: 10 factions x 10 locations x 5 distinct dramatic variations.
    EVENTS=[
      "a Belladonna strike team breaches a fortified inquisitorial altar while defenders countercharge down the nave",
      "a chain bridge collapses during a duel between two rival commanders, forcing fighters to battle on falling fragments",
      "a masked executioner swings a monumental ritual hammer as three defenders attempt to stop its descent",
      "a toxic greenhouse erupts into combat when an armored patrol discovers prisoners hidden among the roots",
      "a street uprising spills into a cathedral square as barricades, banners and mechanical statues are torn apart",
      "a desperate rearguard holds a narrow stairway against a larger force while civilians escape through a side crypt",
      "two armored champions collide beneath a shattered rose window as smaller skirmishes rage across the balconies",
      "a squad fights across the roof of a moving industrial convoy while sparks and rain whip through the night",
      "a harbor battle erupts between drowned soldiers and copper-clad salvagers among cranes, chains and flooded chapels",
      "a masked duelist cuts through a ceremonial procession that has turned into an ambush",
      "a prison break becomes a running battle through stacked galleries, locked bridges and suspended cages",
      "a veteran captain shields a wounded rival from a volley while still fighting off the attackers",
      "a colossal bell crashes through the floor as combatants leap between broken supports and falling masonry",
      "a pair of twin-blade assassins attack from opposite sides of a mechanical reliquary guarded by inquisitors",
      "a siege engine breaches an outer wall and the defenders counterattack through smoke-filled workshops",
      "a rooftop pursuit becomes a blade fight above a neon-lit market during a violent electrical storm",
      "a group of exhausted fighters defend a tiny refuge and its improvised medical station against a final assault",
      "a battle erupts around a transport carrying sealed botanical specimens that both factions refuse to surrender",
      "a ritual combat is interrupted by a third faction attacking from the organ loft and upper transepts",
      "a lone fighter confronts a towering armored guardian while the surrounding battlefield fractures into smaller duels",
    ]
    CASTS=[
      "an adult female Belladonna swordmaster in thorn-engraved black armor, an adult scarlet inquisitor with a reliquary harness, and several distinct adult fighters in the middle distance",
      "an adult masked executioner wielding a massive mechanical hammer, opposed by two agile adult assassins with hooked blades",
      "a veteran female commander with a damaged cape leading three adult soldiers whose silhouettes, weapons and expressions are clearly different",
      "two adult rival champions in ornate asymmetrical armor, surrounded by combatants fighting on multiple architectural levels",
      "an adult exiled mercenary with a broken polearm protecting a wounded adult archivist while attackers close in",
      "a group of adult industrial workers turned defenders, using heavy tools, shields and improvised weapons against armored intruders",
      "an adult drowned captain in layered oilskin and corroded plate fighting a copper-armored salvage leader",
      "an adult masked priest directing armed retainers from a raised pulpit while a duelist climbs toward him",
      "three adult sisters from opposing orders, each with a distinct weapon, costume language and conflicting combat objective",
      "a solitary adult warrior in elaborate ceremonial armor facing a formation of distinct opponents, with no duplicated silhouettes",
    ]
    ARCH=[
      "a cathedral nave with clustered pillars, flying buttresses, ribbed vaults, carved choir stalls, broken rose windows and stacked galleries",
      "a gigantic poisonous conservatory with iron tracery, glass domes, hanging roots, thorn trellises and flooded stone channels",
      "a vertical archive fortress with suspended bridges, spiral staircases, iron balconies, chained shelves and monumental book lifts",
      "an industrial harbor basilica with dry docks, cranes, chain winches, flooded chapels and ships visible through broken arches",
      "a factory-temple combining furnace chapels, pipe organs, pressure valves, smoke stacks, reliquary engines and ornate foundries",
      "a monumental ossuary court with bone-carved columns, layered catacombs, funerary balconies and cracked marble stairways",
      "a night market built beneath gothic viaducts, with crowded stalls, suspended signs, awnings, shrine-machines and narrow fighting lanes",
      "a cliffside fortress with switchback battlements, immense gatehouses, wind-torn banners, bridges and exposed machinery",
      "a drowned urban district with submerged arcades, half-flooded chapels, leaning towers, rooftop walkways and submerged neon",
      "an astronomical observatory cathedral with brass armillary structures, enormous lenses, rotating galleries and a shattered dome",
    ]
    ACTION=[
      "capture the exact instant of weapon impact: bodies twist with believable weight, armor deforms, sparks and fragments burst along the collision line",
      "use a powerful airborne attack with clear foreshortening, a readable weapon silhouette and a convincing landing trajectory",
      "show a defensive formation breaking apart under pressure, shields overlapping and fighters reacting to the same threat",
      "depict a close-quarters exchange with crossed blades, visible grip tension, bent knees, grounded footwork and expressive faces",
      "show a fighter vaulting over a fallen column while another attacks from a higher balcony; preserve clear spatial continuity",
      "make the battle flow diagonally across the frame, with foreground impact, midground duel and background reinforcements",
      "depict a heavy weapon smashing stone while nearby fighters recoil from the shockwave and debris",
      "show a desperate rescue under fire: one combatant drags an injured ally while another holds the attackers back",
      "stage a multi-directional ambush with distinct attackers entering from stairs, balconies and broken doorways",
      "show a grappling struggle beside a dangerous drop, with strained posture, gripping hands and visible environmental risk",
    ]
    NEON=[
      "dominant faction reds: blood crimson, scarlet, furnace orange and ember gold, opposed by toxic lime, poisonous green and deep emerald; violet glass and cyan machinery split the shadows",
      "acid green botanical emitters illuminate armor and wet stone, while fuchsia stained glass and cold cyan machinery create separate colored reflections",
      "ultraviolet and electric violet dominate the upper architecture, fuchsia smoke catches the light, and aged gold glints on damaged ceremonial metal",
      "spectral white and ice blue surveillance lamps cut through crimson emergency beacons, with steel-blue shadows and sharp silver reflections",
      "copper-orange furnace light and amber welding arcs clash with electric cyan conduits and magenta warning lamps",
      "abyssal navy and petroleum blue water reflect turquoise and cyan lamps, while isolated scarlet signals burn through the mist",
      "sulfur yellow lamps and pale rose fabric contrast with petrol blue shadows, oxidized red metal and acid-green emergency lights",
      "bone ivory candles and muted red funeral cloth are interrupted by ultraviolet niches, violet-gray shadows and emerald weapon emissions",
      "theatrical fuchsia and cobalt blue market lighting collide with acid-yellow signage and crimson sparks from the fighting",
      "storm cyan and pale green beacons cut through rust-red rain, with violet lightning reflecting in wet black stone",
    ]
    DETAILS=[
      "shattered stained glass, torn velvet banners, broken reliquaries, carved grotesques, scattered candles and rainwater reflecting the battle",
      "glowing thorn vines, cracked cultivation tanks, alchemical glass, severed irrigation pipes and luminous pollen suspended in the air",
      "falling folios, chained ladders, broken archive lifts, brass indexing wheels and torn paper spiraling through the fight",
      "mooring chains, wet ropes, corroded anchors, cargo hooks, floating candles and waves entering through fractured arches",
      "furnace sparks, pressure gauges, riveted pipes, molten runoff, mechanical censers and damaged organ-pipe exhausts",
      "bone fragments, cracked sarcophagi, carved nameplates, funerary masks and dust illuminated by colored lamps",
      "overturned stalls, torn awnings, spilled fruit, hanging cables, broken neon lanterns and frightened market crowds",
      "splintered battlements, snapped chains, torn standards, siege hooks, shattered gargoyles and debris falling into the abyss",
      "floating debris, submerged mosaics, algae-covered statues, rippling reflections, leaking conduits and air bubbles",
      "broken lenses, rotating brass rings, star charts, damaged observatory instruments and fractured glass catching neon light",
    ]
    MATERIALS=[
      "blackened silver, engraved steel, aged gold, lacquered crimson armor, thorn-shaped filigree and translucent emerald glass",
      "oxidized copper, riveted iron, wet stone, stained glass, velvet, embroidered silk and black enamel",
      "bone ivory, tarnished brass, cracked marble, corroded chains, dark leather and translucent ritual ceramics",
      "petroleum-blue water, rusted steel, oilskin, barnacled bronze, wet rope and glass tubes",
      "charcoal iron, furnace-black steel, copper pipes, amber glass, scorched stone and glowing ceramic",
      "violet glass, old gold leaf, dark velvet, silver wire, lacquered wood and polished obsidian",
      "acid-green botanical resin, blackened metal, translucent leaves, cracked glass and engraved armor",
      "weathered concrete, oxidized steel, faded banners, ceramic tiles, wet cobbles and patched fabric",
      "pitted silver, scarlet enamel, mechanical joints, dark silk, hammered brass and ash-coated stone",
      "black stone, turquoise glass, copper mesh, spectral ceramic, tarnished silver and rain-darkened cloth",
    ]
    CAMERA=[
      "low-angle wide shot from behind broken foreground masonry, making the combatants and architecture tower over the viewer",
      "dynamic three-quarter view with a strong diagonal from lower left to upper right and multiple readable depth layers",
      "high oblique view looking down across balconies, staircases and the central melee without flattening the characters",
      "close cinematic action framing with the principal clash large in frame and the monumental environment still legible behind it",
      "wide establishing action shot with a foreground fighter partially entering the frame and the battle spreading into the distance",
    ]
    NEG="deformed anatomy, malformed hands, fused fingers, extra fingers, missing fingers, extra limbs, duplicated limbs, twisted joints, asymmetrical eyes, melted faces, broken perspective, cloned characters, child proportions, chibi, moe, giant eyes, low-detail faces, blurry lineart, 3D render, CGI, photorealism, western hyperrealistic concept art, generic fantasy castle, generic cyberpunk city, clean steampunk, static portrait, passive posing, empty background, flat monochrome lighting, weak neon, global neon color filter, excessive bloom, random glowing outlines, text, letters, logo, watermark, UI, card border."
    out=[]
    for fi,f in enumerate(b.FACTIONS):
      for si,s in enumerate(b.SCENES):
       for vi in range(5):
        n=len(out)+1
        role=b.ROLES[(n*7+fi*3+si)%len(b.ROLES)]
        event=EVENTS[(n*9+si*3+vi)%len(EVENTS)]
        cast=CASTS[(n*3+fi+vi)%len(CASTS)]
        arch=ARCH[(si+fi*3+vi)%len(ARCH)]
        action=ACTION[(n*3+vi+fi)%len(ACTION)]
        neon=NEON[(fi+si+vi*3)%len(NEON)]
        detail=DETAILS[(n*7+fi+si)%len(DETAILS)]
        mats=MATERIALS[(n*5+fi+vi)%len(MATERIALS)]
        camera=CAMERA[(n+si+vi)%len(CAMERA)]
        weather=b.WEATHER[(n*3+si+vi)%len(b.WEATHER)]
        shape=b.SHAPE[(n*3+si+fi)%len(b.SHAPE)]
        p=(
          f"MARPERWORLD / BAROQUE NEON BATTLE SCENE {n:03d} OF 500. Create a fully realized original Japanese seinen anime battle illustration, not a portrait, not a poster and not a generic fantasy scene. "
          f"FACTION: {f[1]}. Its beliefs, hierarchy and visual identity must be expressed through costume construction, insignia, weapons, behavior and the built environment: {f[3]}. "
          f"FACTION COLOR IDENTITY: {f[2]}. Preserve this faction's recognizable palette while allowing secondary neon colors to clash and interact. "
          f"LOCATION: {s[1]}. Ground the scene in this specific environment: {s[2]}. Architectural direction: {arch}. "
          f"CHARACTER FOCUS: {role}. Silhouette language: {shape}. Supporting cast and combat relationships: {cast}. "
          f"THE BATTLE: {event}. Choreography: {action}. The fight must be the unmistakable subject of the image. "
          f"BAROQUE EXCESS: towering pointed arches, clustered columns, ribbed vaults, flying buttresses, rose windows, sculpted saints, grotesque gargoyles, monumental altarpieces, carved choir stalls, reliquaries, chandeliers, spiral staircases, suspended bells, layered balconies, processional bridges and extravagant ornament. "
          f"NEON COLOR SCRIPT: {neon}. Neon is intense, saturated and physically integrated into the scene, never a global filter. Show multiple visible emissive sources and colored bounce light on faces, armor, stone, water, smoke, glass and fabric. "
          f"ENVIRONMENTAL STORYTELLING: {detail}. MATERIALS: {mats}. Weather and atmosphere: {weather}. Every surface should show use, age, repairs, scratches, water, soot, dust or battle damage. "
          f"CAMERA AND COMPOSITION: {camera}. Build a strong foreground, active middle ground and monumental background. Use dynamic diagonals, foreshortening, readable silhouettes, environmental depth and clear spatial continuity. "
          "The image should feel like a climactic battle from an ambitious dark Japanese animated series: violent, operatic, intricate, emotionally charged and visually unforgettable. "
          "CHARACTER DESIGN: adult proportions, mature expressive faces, convincing skulls and jaws, clearly drawn noses, strong shoulders, articulated elbows and wrists, believable hips and knees, anatomically coherent hands and physically plausible grips. "
          "WEAPON DESIGN: ornate but functional swords, hooked blades, polearms, hammers, shields and ritual machinery; elaborate engraved surfaces, asymmetrical construction and visible mechanical details. "
          "2D ART DIRECTION: unmistakable hand-drawn Japanese seinen anime, deliberate inked contours with varied line weight, crisp facial linework, expressive eyes of realistic size, multi-level cel shading, painterly but controlled backgrounds, graphic shadow shapes, textured brushwork and sharp readable details. "
          "Do not drift into 3D, CGI, photorealism or western hyperrealistic concept art. Maintain a coherent 2D anime identity across characters and architecture. "
          "LIGHTING PHYSICS AND COLOR INTENSITY: push contrast and saturation to an extreme, matching a high-impact hand-inked seinen battle illustration. Use near-black ink shadows, dense charcoal blacks, hard shadow shapes, brilliant white-hot highlights and sharp specular reflections. Intensely saturated scarlet, blood red, acid lime, poisonous emerald, electric violet, hot fuchsia, brilliant cyan and incandescent orange must remain vivid and clearly separated; never pastel, dusty, greyed-out, muted or washed out. Build aggressive complementary clashes (crimson versus toxic green, violet versus cyan, orange versus blue-black). Each color comes from a distinct visible emitter and produces strong colored bounce light on faces, armor, stone, water, smoke, glass and fabric. Make sparks, blade impacts, stained glass and furnace apertures flare with near-white cores and saturated colored halos. Preserve readable forms and color separation: deep blacks must not swallow anatomy, faces or weapon silhouettes. Strong local contrast, punchy midtones, crisp edge definition, dramatic chiaroscuro and controlled bloom; no flat global color overlay. "
          "MARPER LORE: preserve institutional contradictions, ritual violence, factional conflict and melancholy. Marper must never appear, speak or be confirmed or denied; no avatar, face, statue, emblem or direct representation. "
          f"NEGATIVE QUALITY CONTROL: {NEG} No text or typography. Vertical 2:3 composition, safe central framing for later card crop; preserve the full action silhouette and environmental battle damage, keep faces, hands and weapon impacts away from the extreme edges."
        )
        out.append({"id":f"MW-IRIS3-{n:03d}","title":f"{f[1]} / {s[1]} / battle variation {vi+1}","faction":f[1],"scene":s[1],
          "seed":202612100+n,"prompt":p,"negative_prompt":NEG,
          "axes":{"event":event,"cast":cast,"architecture":arch,"action_choreography":action,"neon_color_script":neon,"environment_detail":detail,"materials":mats,"camera":camera}})
    assert len(out)==500 and len({x["prompt"] for x in out})==500
    assert min(len(x["prompt"]) for x in out)>2000, min(len(x["prompt"]) for x in out)
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,required=True); ap.add_argument("--count",type=int,default=50)
    ap.add_argument("--api",default="http://127.0.0.1:8000"); ap.add_argument("--steps",type=int,default=4)
    a=ap.parse_args(); bank=make_prompts(); items=bank[a.start:a.start+a.count]
    if len(items)!=a.count: raise SystemExit("Invalid batch slice")
    folder=OUT/f"batch_{a.start:03d}_{a.start+a.count:03d}"; folder.mkdir(parents=True,exist_ok=True)
    (OUT/"prompts_500.json").parent.mkdir(parents=True,exist_ok=True)
    (OUT/"prompts_500.json").write_text(json.dumps(bank,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report={"status":"running","model":"rupeshs/iris-3b-int8-ov (Iris 3B Turbo INT8)","runtime":"FastSD CPU / OpenVINO INT8","start":a.start,
      "expected":len(items),"resolution_generated":"1024x1024","resolution_saved":"683x1024","steps":a.steps,"assets":[],"errors":[]}
    started=time.time()
    for item in items:
      tick=time.time()
      payload={"openvino_lcm_model_id":"rupeshs/iris-3b-int8-ov","use_openvino":True,"use_lcm_lora":False,
        "prompt":item["prompt"],"negative_prompt":item["negative_prompt"],"image_height":1024,"image_width":1024,
        "inference_steps":a.steps,"guidance_scale":1.0,"number_of_images":1,"seed":item["seed"],"use_seed":True,
        "use_tiny_auto_encoder":False,"use_safety_checker":False,"diffusion_task":"text_to_image","rebuild_pipeline":False}
      try:
        r=requests.post(a.api+"/api/generate",json=payload,timeout=3600); r.raise_for_status(); body=r.json()
        if body.get("error"): raise RuntimeError(str(body["error"]))
        imgs=body.get("images") or []
        if not imgs: raise RuntimeError("API returned no images")
        raw=base64.b64decode(imgs[0])
        with Image.open(BytesIO(raw)) as im:
          im=im.convert("RGB"); left=(im.width-683)//2
          im=im.crop((left,0,left+683,1024)); fn=item["id"]+".jpg"; im.save(folder/fn,"JPEG",quality=95,optimize=True)
        report["assets"].append({"id":item["id"],"title":item["title"],"faction":item["faction"],"scene":item["scene"],
          "seed":item["seed"],"prompt":item["prompt"],"axes":item["axes"],"file":fn,"width":683,"height":1024,
          "seconds":round(time.time()-tick,2),"bytes":(folder/fn).stat().st_size})
        print("OK",item["id"],"seconds",round(time.time()-tick,1),flush=True)
      except Exception as e:
        report["errors"].append({"id":item["id"],"error":repr(e)}); print("FAILED",item["id"],repr(e),flush=True)
      report["completed"]=len(report["assets"]); report["failed"]=len(report["errors"]); report["elapsed_seconds"]=round(time.time()-started,1)
      (folder/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report["status"]="success" if len(report["assets"])==len(items) else ("partial" if report["assets"] else "failed")
    report["total_seconds"]=round(time.time()-started,1)
    (folder/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if report["assets"]:
      cols=5; cw,ch=137,205; rows=(len(report["assets"])+cols-1)//cols
      sheet=Image.new("RGB",(cols*cw,rows*(ch+22)),(12,10,18)); draw=ImageDraw.Draw(sheet)
      for i,row in enumerate(report["assets"]):
        with Image.open(folder/row["file"]) as im: thumb=ImageOps.fit(im.convert("RGB"),(cw,ch))
        x=(i%cols)*cw; y=(i//cols)*(ch+22); sheet.paste(thumb,(x,y)); draw.text((x+3,y+ch+3),row["id"],fill=(240,230,245))
      sheet.save(folder/"contact_sheet.jpg",quality=90)
    (folder/"README.md").write_text(f"# MarperWorld Iris second campaign\nStatus: {report['status']}\nGenerated: {len(report['assets'])}/{len(items)}\nPrompts are unreviewed candidates.\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1

if __name__=="__main__": raise SystemExit(main())

#!/usr/bin/env python3
"""Small reference-led Iris 3B Turbo pilot for MarperWorld."""
import argparse, base64, json, time
from pathlib import Path
from io import BytesIO
import requests
from PIL import Image, ImageOps, ImageDraw

OUT = Path("output/marperworld_iris3b_reference_pilot")
API = "http://127.0.0.1:8000"
PROMPTS = [
("MW-PILOT-01", "A scarlet shield-bearer is driven backward as a toxic-green polearm punches through the shield rim; behind them, a second defender countercharges down a broken spiral stair. The entire battle takes place inside one immense ruined cathedral nave, with clustered pillars, ribbed vaults, shattered rose glass, hanging chains and layered balconies. Frame the instant of impact from a low three-quarter angle; foreground fighters collide diagonally while a separate skirmish unfolds on the upper gallery. Poisonous emerald weapon light cuts across blood-red brazier fire and violet stained glass, reflecting sharply on black steel and wet stone. Dark Japanese seinen manga illustration, dense deliberate black ink contours, scratchy cross-hatching, engraved detail, adult anatomy, expressive angular faces, hard cel-shaded shadows, crisp sparks and painterly debris. No lettering, no logo, no poster layout."),
("MW-PILOT-02", "A scarlet shield-bearer is hurled backward as a green-lit polearm punches through the shield rim; farther above, a second defender charges down a spiral stair beneath a suspended bronze bell. The fight stays inside a ruined bell tower with broken stair flights, massive chains, narrow landings and open arches above an abyss. Steep upward camera angle; fighters climb diagonally through the vertical architecture, with a second clash visible on a distant landing. Red brazier light burns across armor while poisonous lime light from the polearm casts sharp reflections on wet stone. Dark seinen manga inkwork, heavy black shadow masses, etched cross-hatching, adult proportions, strained faces, clear weapon contact and flying stone fragments. No lettering, no logo, no poster layout."),
("MW-PILOT-03", "A wounded archivist slides across a flooded crypt floor while a masked guardian intercepts a descending execution blade; another fighter hauls the archivist toward a half-submerged stair. The crypt is packed with cracked sarcophagi, bone-carved pillars, submerged mosaics and iron grates. Low water-level viewpoint, rescue in the foreground and a separate skirmish visible through the arches behind. Cold cyan reflections ripple across black armor; a crimson ritual blade and amber funeral lamps create sharp contrasting highlights. Dark seinen manga illustration, dense ink contours, cross-hatched shadows, intricate adult costumes, expressive strained faces, broken reflections and crisp debris. No lettering, no logo, no poster layout."),
("MW-PILOT-04", "A thorn-armored swordswoman vaults over a shattered cultivation tank as two inquisitors are dragged off balance by luminous vines; above them, a third fighter cuts through the glass canopy. One immense gothic conservatory: iron tracery, broken glass domes, hanging roots and flooded stone channels. High oblique camera through the fractured canopy; keep the airborne attack and struggle below distinct. Acid-lime botanical veins illuminate the scene from below; scarlet emergency braziers and violet glass create separate reflections across wet armor and leaves. Dark black-ink seinen drawing, etched cross-hatching, graphic shadow shapes, adult anatomy, sharp glass fragments and detailed baroque machinery. No lettering, no logo, no poster layout."),
("MW-PILOT-05", "A copper-clad salvager loops a hooked chain around an inquisitor's hammer arm and wrenches the weapon aside as molten metal erupts from a broken furnace channel. In the background, workers flee across an elevated iron gantry while a second duel blocks the only stair. One cathedral foundry with furnace chapels, pipe organs, riveted bridges, censers and reliquary machinery. Low camera beneath the gantry; the chain leads directly to the point of contact. Incandescent orange furnace light clashes with electric cyan conduits and a localized fuchsia warning lamp, reflecting on soot-black steel and scorched stone. Dark seinen manga inkwork, dense etched detail, heavy blacks, adult faces, physical strain and crisp sparks. No lettering, no logo, no poster layout."),
("MW-PILOT-06", "A bone-masked defender braces a shield against a charging executioner as the staircase beneath them splits apart; a second fighter leaps between falling landings carrying a wounded ally. The battle occupies one monumental ossuary court with bone-carved columns, stacked funerary balconies, cracked marble steps and hanging iron lamps. Wide vertical composition from a low side angle; the collapsing stair forms a strong diagonal. Ivory funeral lamps and muted crimson cloth are cut by ultraviolet niches and one emerald weapon glow, catching dust and broken marble. Dark seinen manga illustration, scratchy cross-hatching, bold ink silhouettes, adult proportions, elaborate funerary armor and readable falling motion. No lettering, no logo, no poster layout."),
("MW-PILOT-07", "A masked duelist slides beneath an overturned market cart while a pursuer's blade tears through the awning above; farther back, a barricade collapses and a crowd escapes beneath a gothic viaduct. One crowded night market with narrow lanes, hanging cables, shrine-machines, stalls and towering pointed arches. Fast lateral street-level viewpoint, sliding fighter in the foreground and collapsing barricade receding into depth. Hot fuchsia and cobalt lanterns clash with acid-yellow signs and scarlet weapon sparks, reflecting on rain-soaked cobbles and black armor. Dark inked seinen manga art, etched cross-hatching, angular adult faces, heavy shadow blocks, clear motion and debris. No lettering, no logo, no poster layout."),
("MW-PILOT-08", "A siege hook tears a section of a fortress gate outward as defenders leap from the battlements onto the attackers' ladder; below, a Belladonna fighter cuts a chain and drops a suspended bridge. One exposed cliffside fortress with switchback battlements, immense gatehouses, broken gargoyles and chains over a deep abyss. Extreme wide low-angle view; a foreground fighter enters from the edge and the breach dominates the middle distance. Storm cyan light cuts through rust-red rain while toxic green weapon light flashes across wet black stone. Dark seinen manga linework, heavy ink blacks, engraved armor detail, cross-hatched storm shadows, adult anatomy and clear multi-level action. No lettering, no logo, no poster layout."),
("MW-PILOT-09", "A drowned captain catches a salvage leader's axe against a corroded shield as a surge of water bursts through basilica doors, sweeping loose weapons and candles across the floor. In the distance, two figures fight along a half-submerged balcony. One flooded basilica with leaning columns, submerged mosaics, broken choir stalls and cables hanging into dark water. Compose just above waterline, using the wave as a diagonal leading toward the shield impact. Petroleum-blue water reflects turquoise lamps; a single scarlet signal burns through the spray and catches armor edges. Dense seinen manga inkwork, cross-hatching, deep blacks, expressive adult faces, intricate corroded armor and sharp water movement. No lettering, no logo, no poster layout."),
("MW-PILOT-10", "An exiled fighter wedges a broken spear into a rotating brass lens while an armored sentinel swings down from an upper ring; a companion scrambles across the mechanism to sever its drive chain. One astronomical observatory with a shattered dome, concentric galleries, enormous lenses and brass armillary rings. Steep diagonal view through rotating machinery; keep spear, chain and descending weapon clearly separated. Ultraviolet light spills through fractured glass while amber instrument lamps and cyan electrical arcs illuminate blackened metal. Dark Japanese seinen manga inkwork, scratchy cross-hatching, heavy graphic shadows, adult anatomy, precise mechanical detail and readable action. No lettering, no logo, no poster layout.")
]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--count',type=int,default=len(PROMPTS))
    args=parser.parse_args()
    selected=PROMPTS[args.start:args.start+args.count]
    if len(selected)!=args.count: raise SystemExit('Invalid pilot slice')
    folder = OUT
    folder.mkdir(parents=True, exist_ok=True)
    manifest = {"model":"rupeshs/iris-3b-int8-ov","runtime":"FastSD CPU / OpenVINO INT8","steps":4,"resolution":"1024x1024 center-cropped to 683x1024","assets":[],"errors":[]}
    for idx, (name, prompt) in enumerate(selected, start=args.start):
        payload = {"openvino_lcm_model_id":"rupeshs/iris-3b-int8-ov","use_openvino":True,"use_lcm_lora":False,"prompt":prompt,"image_height":1024,"image_width":1024,"inference_steps":4,"guidance_scale":1.0,"number_of_images":1,"seed":202612700+idx,"use_seed":True,"use_tiny_auto_encoder":False,"use_safety_checker":False,"diffusion_task":"text_to_image","rebuild_pipeline":False}
        started=time.time()
        try:
            response=requests.post(API+"/api/generate",json=payload,timeout=3600); response.raise_for_status()
            body=response.json()
            if body.get("error"): raise RuntimeError(str(body["error"]))
            images=body.get("images") or []
            if not images: raise RuntimeError("API returned no images")
            raw=base64.b64decode(images[0])
            with Image.open(BytesIO(raw)) as im:
                im=im.convert("RGB")
                left=max(0,(im.width-683)//2)
                im=im.crop((left,0,left+683,min(1024,im.height)))
                path=folder/(name+".jpg"); im.save(path,"JPEG",quality=95,optimize=True)
            manifest["assets"].append({"id":name,"file":path.name,"prompt":prompt,"seconds":round(time.time()-started,1),"bytes":path.stat().st_size})
            print("OK",name,flush=True)
        except Exception as exc:
            manifest["errors"].append({"id":name,"error":repr(exc)})
            print("FAILED",name,repr(exc),flush=True)
        (folder/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    if manifest["assets"]:
        thumbs=[]
        for item in manifest["assets"]:
            with Image.open(folder/item["file"]) as im: thumbs.append(ImageOps.fit(im.convert("RGB"),(137,205)))
        cols=5; rows=(len(thumbs)+cols-1)//cols
        sheet=Image.new("RGB",(cols*137,rows*225),(12,10,18)); draw=ImageDraw.Draw(sheet)
        for i,im in enumerate(thumbs):
            x=(i%cols)*137; y=(i//cols)*225; sheet.paste(im,(x,y)); draw.text((x+3,y+207),manifest["assets"][i]["id"],fill=(240,230,245))
        sheet.save(folder/"contact_sheet.jpg",quality=90)
    manifest["status"]="success" if not manifest["errors"] else ("partial" if manifest["assets"] else "failed")
    (folder/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    print("RESULT",manifest["status"],len(manifest["assets"]),len(manifest["errors"]))

if __name__=="__main__": main()

# Pilot batch slicing verified.

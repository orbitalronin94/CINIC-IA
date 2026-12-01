#!/usr/bin/env python3
"""Build a V2 Marper prompt matrix: 20 materially distinct compositions per card."""
from __future__ import annotations
import json,re,unicodedata
from pathlib import Path

CATALOGS=[Path("game/cards/MARPER-80-CARD-CATALOG-V0.1.md"),
          Path("game/cards/MARPER-151-EXPANSION-081-151-V0.1.md")]
OUT=Path("image_benchmarks/marper_cards_v2")
BATCH_SIZE=47
BASE=(
 "Standalone vertical 2:3 game key art, a complete uninterrupted painted scene extending "
 "to all four image edges. Mature dark gothic seinen illustration, hand-drawn irregular ink "
 "contours, textured cel shading, tactile painted stone, aged parchment, oxidised copper, "
 "dark iron, bone and stained glass. Visual palette dominated by charcoal black, dark teal, "
 "weathered bone, muted parchment, copper orange, deep crimson and candle amber; keep the "
 "overall image dark and atmospheric, with no pink-toned sky or neon-magenta lighting. "
 "Strong readable focal subject, deliberate foreground, middle distance and deep background. "
 "The environment occupies at least two thirds of the composition and tells a specific story. "
 "Natural anatomy and physically coherent forms, precise silhouette, cinematic light motivated "
 "by visible sources. This is painted illustration, not a graphic layout or mockup: uninterrupted "
 "scene, no decorative border, no ornamental corners, no inset panel, no title plate, no labels, "
 "no symbols pretending to be writing, no watermark. Avoid glossy 3D, photorealism, chibi, "
 "kawaii, mascot proportions, generic anime-school styling, sci-fi power armour and random neon."
)
CAMERAS=[
 "Wide environmental establishing shot, subject small but unmistakable in the lower third; vast architecture and weather dominate.",
 "Medium three-quarter view, subject occupies the central third; layered architecture remains clearly visible behind it.",
 "Low camera angle looking upward, monumental scale, strong silhouette against a readable distant skyline.",
 "Side-profile composition with a strong foreground object framing the scene naturally; background remains open and detailed.",
 "Distant silhouette composition with large negative space, environmental storytelling and a clear path through the scene."
]
LIGHTS=[
 "Lighting: warm candle amber and oxidised copper against deep teal shadows; restrained, no pink hues.",
 "Lighting: cold moonlit teal, bone highlights and almost-black shadows; restrained, no pink hues.",
 "Lighting: storm-break daylight in muted parchment and copper, with deep charcoal architecture.",
 "Lighting: deep crimson embers and dark teal rain reflections, with very little saturated red.",
]
SUBJECT_RULES={
 "personaje":"Depict a clearly identifiable human character with clothing and props tied to the concept; do not turn the character into generic sci-fi armour.",
 "criatura":"Depict the named creature as a clearly nonhuman animal or monster with species-specific anatomy; do not replace it with a humanoid warrior.",
 "enemigo":"Depict the named antagonist with a distinctive silhouette and concept-specific materials, not a generic armoured knight.",
 "entidad mítica":"Depict a mythic presence or symbolic being that expresses the concept, not a generic humanoid boss.",
 "mítico":"Depict a mythic presence or symbolic being that expresses the concept, not a generic humanoid boss.",
 "lugar":"The location itself is the main subject; no large foreground character. Show architecture, geography and atmosphere.",
 "reliquia":"The named relic is the clear focal object, shown at a believable scale in its meaningful environment.",
 "anomalía":"The anomaly itself dominates the scene; show its impossible physical effect on the surrounding environment.",
 "sueño":"Show the dream as a coherent surreal environment with a clear visual metaphor, not a generic fantasy character.",
 "acontecimiento":"Show the event unfolding across the environment; do not personify it as a boss or character."
}
VISUAL_ANCHORS={
 "El Escriba Ciego":"An elderly human archivist in a worn ink-stained monastic robe, eyes completely veiled by black cloth and dried ink, holding a damaged manuscript; unmistakably a blind scholar, not a warrior.",
 "La Niña de las Velas":"A small young girl in a simple old-fashioned dress, carefully protecting one tiny lit candle with both hands inside a ruined chapel; fragile, solemn, clearly a child, not an adult warrior.",
 "Ciervo de las Cenizas":"A real four-legged deer with delicate branching antlers, ash-coated fur and ember-like eyes, standing in a burned northern forest; unmistakably cervid anatomy, never humanoid.",
 "Fenrir Corrupto":"A colossal monstrous wolf with four powerful legs, torn dark fur and broken chains embedded in the ice; unmistakably a wolf, not a werewolf or armoured person.",
 "Maat, Balanza Viviente":"A supernatural living balance of judgment: monumental bronze scales fused with a veiled funerary guardian form, visible counterweights and chains; the scales are the dominant silhouette."
}
def slug(v):
 v=unicodedata.normalize("NFKD",v).encode("ascii","ignore").decode().lower()
 return re.sub(r"[^a-z0-9]+","_",v).strip("_")
def parse(path):
 out=[]
 for line in path.read_text(encoding="utf-8").splitlines():
  if not line.startswith("|") or line.startswith("|---") or line.startswith("| #"): continue
  cols=[x.strip() for x in line.strip("|").split("|")]
  if len(cols)!=6: continue
  m=re.match(r"\d+",cols[0])
  if not m: continue
  n=int(m.group()); name=cols[1].replace("**","").strip()
  out.append({"n":n,"name":name,"family":cols[2],"region":cols[3],"lore":cols[4],"environment":cols[5]})
 return out
def main():
 cards=parse(CATALOGS[0])+parse(CATALOGS[1]); cards.sort(key=lambda x:x["n"])
 if len(cards)!=151 or [x["n"] for x in cards]!=list(range(1,152)):
  raise SystemExit("Catalog must contain IDs 001–151 exactly once")
 built=[]
 for c in cards:
  family=c["family"]
  rule=SUBJECT_RULES.get(family,"Depict the concept faithfully.")
  anchor=VISUAL_ANCHORS.get(c["name"],"")
  variants=[]
  for i in range(20):
   camera=CAMERAS[i%5]; light=LIGHTS[(i//5)%4]
   variation=f"COMPOSITION VARIANT {i+1:02d}: {camera} {light}"
   prompt=(f"{BASE} SUBJECT: {c['name']}. FAMILY: {family}. REGION: {c['region']}. "
           f"VISUAL IDENTITY: {anchor or rule} NARRATIVE: {c['lore']} "
           f"MANDATORY SETTING: {c['environment']} {variation} "
           "Keep the subject and setting faithful to the named concept. Surfaces are pictorial "
           "and unlettered. Preserve a clear subject silhouette and rich environmental depth.")
   variants.append({"variant":i+1,"guidance_scale":[4.0,4.5,5.0,5.5,6.0][i%5],
                    "camera":camera,"lighting":light,"prompt":prompt})
  built.append({"id":f"{c['n']:03d}_{slug(c['name'])}","name":c["name"],
    "category":family,"region":c["region"],"catalog_number":c["n"],
    "seed":20271201+c["n"]*1009,"prompt_revision":"MARPER-CARD-FULL-BG-V2",
    "prompt_variants":variants})
 OUT.mkdir(parents=True,exist_ok=True)
 master=OUT/"prompts_master.json"
 master.write_text(json.dumps(built,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 batches=[]
 for start in range(0,len(built),BATCH_SIZE):
  idx=start//BATCH_SIZE+1; name=f"prompts_batch_{idx:02d}.json"
  (OUT/name).write_text(json.dumps(built[start:start+BATCH_SIZE],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  batches.append({"file":name,"cards":len(built[start:start+BATCH_SIZE])})
 manifest={"revision":"MARPER-CARD-FULL-BG-V2","cards":151,"variants_per_card":20,
   "fixed_seed_per_card":True,"prompt_enhancement":"disabled in SanaSprint call",
   "batches":batches,"status":"PILOT_PROMPTS_NOT_APPROVED"}
 (OUT/"prompt_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
 print(json.dumps(manifest,ensure_ascii=False))
if __name__=="__main__": main()

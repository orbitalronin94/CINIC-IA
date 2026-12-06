#!/usr/bin/env python3
"""Build a reproducible MarperWorld image inventory and contact sheets."""
from __future__ import annotations
import argparse, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
EXTS={".png",".jpg",".jpeg",".webp",".gif",".bmp",".tif",".tiff"}
OLD=ROOT/"training/marper_preference_v1/manifest.json"
def classify(s):
 if s.startswith("cards/sprites/review/v1_selected/"):
  if Path(s).name=="GALLERY_151.jpg": return "derived_contact_sheet","contact_sheet","derived_not_training"
  if Path(s).suffix.lower() in {".jpg",".jpeg"}: return "marper_v1_rejected_identity","character_or_card_art","user_rejected_identity_mismatch"
  return "derived_contact_sheet","documentation","not_training"
 if s.startswith("cards/sprites/review/v2/"):
  if Path(s).suffix.lower() in {".jpg",".jpeg",".png",".webp"}: return "marper_v2_generated","generated_asset","unreviewed"
  return "derived_contact_sheet","documentation","not_training"
 if s.startswith("training/marperworld_v1/incoming_sprites/"):
  if "/01_personajes/" in s: return "incoming_mature_sprite","character","user_positive_candidate"
  if "/02_criaturas/" in s: return "incoming_mature_sprite","creature","user_positive_candidate"
  if "/03_enemigos/" in s: return "incoming_mature_sprite","enemy","user_positive_candidate"
  if "/04_miticos_especiales/" in s: return "incoming_mature_sprite","mythic_special","user_positive_candidate"
  return "incoming_sprite_documentation","documentation","not_training"
 if s.startswith("game/assets/"): return "external_game_asset","tileset_or_reference","external_reference"
 if "/MARPER-SANA-SPRINT-1.6B/" in s: return "sana_sprint_1_6b","generated_asset","unreviewed"
 if re.search(r"/MARPER-SEED-\d{2}/",s):
  if "/characters/" in s: return "legacy_seed_tournament","character","negative_candidate_prompt_legacy"
  if "/backgrounds/" in s: return "legacy_seed_tournament","environment","unreviewed"
  if "/objects/" in s: return "legacy_seed_tournament","object","unreviewed"
  if "/contact-sheets/" in s: return "derived_contact_sheet","contact_sheet","derived_not_training"
 if s.startswith("art/generated_external/iris3b/"): return "iris3b_generated","environment","unreviewed_generated_candidate"
 if s.startswith("art/generated_external/tarot/"): return "sana_tarot_major_arcana","environment","user_approved_style_reference"
 if s.startswith("art/") and Path(s).suffix.lower() in {".jpg",".jpeg"}: return "legacy_root_art","legacy_art","curated_in_legacy_manifest"
 if s.startswith("art/"): return "other_art","unknown","unreviewed"
 return "other_repository_image","unknown","external_reference"
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,default=ROOT); ap.add_argument("--output",type=Path,default=ROOT/"training/marperworld_v1"); a=ap.parse_args()
 root=a.root.resolve(); out=a.output.resolve(); out.mkdir(parents=True,exist_ok=True)
 old={}
 if OLD.exists():
  try: old={x["path"]:x for x in json.loads(OLD.read_text(encoding="utf-8")).get("items",[])}
  except Exception: pass
 assets=[]; hashes=defaultdict(list); formats=Counter(); dims=Counter(); groups=Counter(); problems=[]
 for p in sorted(root.rglob("*")):
  if (out == p or out in p.parents) and not (out/"incoming_sprites" in p.parents): continue
  if not p.is_file() or p.suffix.lower() not in EXTS: continue
  rel=p.relative_to(root).as_posix(); group,cat,label=classify(rel)
  row={"asset_id":hashlib.sha1(rel.encode()).hexdigest()[:12],"path":rel,"source_group":group,"category":cat,"curation_label":label,"review_status":"not_visually_audited","size_bytes":p.stat().st_size,"extension":p.suffix.lower()}
  prev=old.get(rel)
  if prev:
   row["curation_label"]=prev.get("curation_label",label); row["review_status"]=prev.get("review_status","legacy_label"); row["curation_reason"]=prev.get("reason")
  try:
   with Image.open(p) as im:
    row.update(width=im.width,height=im.height,format=im.format,mode=im.mode,has_alpha=("A" in im.getbands()) or (im.mode=="P" and "transparency" in im.info),frames=getattr(im,"n_frames",1),aspect_ratio=round(im.width/im.height,5) if im.height else None)
    formats[im.format or p.suffix.lower()]+=1; dims[(im.width,im.height)]+=1
    if im.width<64 or im.height<64: row["technical_flags"]=["very_small"]
   digest=hashlib.sha256(p.read_bytes()).hexdigest(); row["sha256"]=digest; hashes[digest].append(rel)
  except Exception as e:
   row["technical_flags"]=["unreadable"]; row["read_error"]=str(e)[:250]; problems.append({"path":rel,"problem":"unreadable","detail":str(e)[:250]})
  assets.append(row); groups[(group,cat,label)]+=1
 dup=[{"sha256":k,"paths":v} for k,v in hashes.items() if len(v)>1]
 (out/"image_inventory.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in assets),encoding="utf-8")
 summary={"dataset_id":"MARPERWORLD-IMAGE-INVENTORY-V1","status":"automated_inventory_complete_visual_review_incomplete","total_images":len(assets),"formats":dict(formats),"dimensions":{f"{w}x{h}":n for (w,h),n in dims.most_common(40)},"groups":[{"source_group":g,"category":c,"label":l,"count":n} for (g,c,l),n in sorted(groups.items())],"exact_duplicate_groups":dup,"technical_problems":problems,"policy":"Automated metadata/provenance only. No visual quality inferred from filenames, folders or prompts; unreviewed assets are excluded from positive training."}
 (out/"image_inventory_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 sheetdir=out/"contact_sheets"; sheetdir.mkdir(exist_ok=True); buckets=defaultdict(list)
 for row in assets:
  if row.get("technical_flags")!=["unreadable"]: buckets[(row["source_group"],row["category"])].append(row)
 for (g,c),items in buckets.items():
  items.sort(key=lambda x:x["path"])
  for page in range((len(items)+59)//60):
   batch=items[page*60:(page+1)*60]; cw,ch,cols=220,190,4; nr=(len(batch)+cols-1)//cols
   sheet=Image.new("RGB",(cols*cw,nr*ch),(25,25,32)); draw=ImageDraw.Draw(sheet)
   for i,it in enumerate(batch):
    try:
     with Image.open(root/it["path"]) as src: im=src.convert("RGBA")
     bg=Image.new("RGBA",im.size,(45,45,52,255)); bg.alpha_composite(im); im=ImageOps.contain(bg.convert("RGB"),(cw-12,ch-42))
     x=(i%cols)*cw+(cw-im.width)//2; y=(i//cols)*ch+4; sheet.paste(im,(x,y))
     draw.text(((i%cols)*cw+4,(i//cols)*ch+ch-31),it["path"][-34:],fill="white")
     draw.text(((i%cols)*cw+4,(i//cols)*ch+ch-16),it["curation_label"][:29],fill=(190,190,200))
    except Exception: pass
   safe=re.sub(r"[^a-zA-Z0-9_-]+","_",g+"_"+c); sheet.save(sheetdir/f"{safe}_{page+1:02d}.jpg",quality=88)
 print(json.dumps({"total_images":len(assets),"formats":dict(formats),"duplicate_groups":len(dup),"problems":len(problems),"contact_sheets":len(list(sheetdir.glob("*.jpg")))}))
if __name__=="__main__": main()

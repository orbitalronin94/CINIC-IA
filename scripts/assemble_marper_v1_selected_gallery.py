#!/usr/bin/env python3
import csv, json, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
CFG=json.loads(Path("cards/v1_selection_blocks.json").read_text())
blocks=CFG["selected_blocks"]
manifest=list(csv.DictReader(open("cards/manifest.csv",encoding="utf-8-sig")))
assert len(blocks)==151 and len(manifest)==151
tmp=Path("tmp_v1_selected"); shutil.rmtree(tmp,ignore_errors=True); tmp.mkdir()
needed={}
for i,row in enumerate(manifest):
    card=int(row["card_id"]); batch=(card-1)//47+1; block=int(blocks[i])
    needed[(batch,block)]=f"MARPERWORLD-151-BATCH-{batch:02d}-BLOCK-{block}"
for (batch,block),artifact in sorted(needed.items()):
    run=str(CFG["source_runs"]["batch_01"] if batch==1 else CFG["source_runs"]["batches_02_04"])
    dest=tmp/artifact; dest.mkdir(parents=True,exist_ok=True)
    subprocess.run(["gh","run","download",run,"--name",artifact,"--dir",str(dest)],check=True)
out=Path("cards/sprites/review/v1_selected"); out.mkdir(parents=True,exist_ok=True)
for old in out.glob("*.jpg"): old.unlink()
for i,row in enumerate(manifest):
    card=int(row["card_id"]); batch=(card-1)//47+1; block=int(blocks[i])
    artifact=f"MARPERWORLD-151-BATCH-{batch:02d}-BLOCK-{block}"
    matches=list((tmp/artifact).rglob(f"{card:03d}_*.jpg"))
    if len(matches)!=1: raise SystemExit(f"Expected one JPEG for {card:03d}; found {matches}")
    target=out/f"{card:03d}_{matches[0].name.split('_',1)[1]}"
    shutil.copy2(matches[0],target)
    row["v1_selected_jpeg"]=str(target); row["v1_selected_block"]=str(block)
    row["status"]="PROVISIONAL_V1_SHORTLIST_NOT_FINAL"
files=sorted(out.glob("*.jpg"))
if len(files)!=151: raise SystemExit(f"Expected 151 selected JPEGs, got {len(files)}")
tw,th,cols=160,220,10; rows=(len(files)+cols-1)//cols
sheet=Image.new("RGB",(cols*tw,rows*(th+28)),(24,22,30)); draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
    im=Image.open(p).convert("RGB"); im.thumbnail((tw-8,th-8))
    x=(i%cols)*tw+(tw-im.width)//2; y=(i//cols)*(th+28)+4
    sheet.paste(im,(x,y)); draw.text(((i%cols)*tw+5,(i//cols)*(th+28)+th+2),p.stem[:23],fill="white")
sheet.save(out/"GALLERY_151.jpg",quality=90,optimize=True)
(out/"README.md").write_text("# MarperWorld — 151 provisional V1 selections\n\nOne provisional JPEG candidate for each starter card, recovered from archived V1 tournament artifacts.\n\nIMPORTANT: technical shortlist only, NOT canon-approved or final art. Every image still needs manual review for anatomy, identity, lore fit, composition and duplicates. Never copy into cards/sprites/final without approval.\n\n151 numbered JPEG candidates; GALLERY_151.jpg is the contact sheet. Source runs: 46660064888 (batch 01), 46661387184 (batches 02–04).\n")
with open("cards/v1_selected_manifest.csv","w",newline="",encoding="utf-8") as f:
    fields=list(manifest[0].keys()); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(manifest)
print(f"Prepared {len(files)} JPEGs from {len(needed)} archived block artifacts")

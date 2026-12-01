#!/usr/bin/env python3
"""Build per-card visual review sheets and technical candidate audit from tournament artifacts."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="candidates")
    p.add_argument("--out",default="output/card_review")
    a=p.parse_args()
    root=Path(a.input); out=Path(a.out); sheets=out/"contact_sheets"
    sheets.mkdir(parents=True,exist_ok=True)
    grouped={}
    for manifest in root.glob("**/manifest.json"):
        try: data=json.loads(manifest.read_text(encoding="utf-8"))
        except Exception: continue
        block_dir=manifest.parent
        for item in data.get("assets",[]):
            path=block_dir/Path(item.get("file","")).name
            if not path.exists(): continue
            grouped.setdefault(item["id"],[]).append((data,item,path))
    rows=[]; summary={"cards_found":len(grouped),"candidate_images":0,"missing_images":0,
                      "duplicate_candidate_files":0,"status":"manual_visual_review_required"}
    font=ImageFont.load_default()
    for card_id, candidates in sorted(grouped.items()):
        candidates.sort(key=lambda x:x[0].get("block",0))
        seen={}; tiles=[]
        for run,item,path in candidates:
            raw=path.read_bytes(); sha=hashlib.sha256(raw).hexdigest()
            try:
                im=Image.open(path).convert("RGB")
                w,h=im.size; stats=ImageStat.Stat(im)
                luminance=ImageStat.Stat(im.convert("L"))
                contrast=round(luminance.stddev[0],2)
                mean=round(luminance.mean[0],2)
                flags=[]
                if (w,h)!=(768,1152): flags.append("unexpected_dimensions")
                if contrast<15: flags.append("very_low_contrast")
                if len(raw)<30000: flags.append("suspiciously_small_file")
                duplicate_of=seen.get(sha)
                if duplicate_of: flags.append("exact_duplicate")
                else: seen[sha]=f"block_{run.get('block',0):02d}"
                thumb=im.copy(); thumb.thumbnail((190,270),Image.Resampling.LANCZOS)
                tile=Image.new("RGB",(210,315),(28,25,31))
                x=(210-thumb.width)//2; tile.paste(thumb,(x,8))
                draw=ImageDraw.Draw(tile)
                draw.text((7,282),f"B{run.get('block',0):02d}  {w}x{h}",font=font,fill=(245,235,215))
                draw.text((7,297),f"{mean:.0f}L / {contrast:.0f}C",font=font,fill=(190,190,190))
                tiles.append(tile)
                rows.append({"card_id":card_id,"name":item.get("name"),"category":item.get("category"),
                  "block":run.get("block"),"guidance_scale":run.get("guidance_scale"),
                  "path":str(path),"sha256":sha,"bytes":len(raw),"width":w,"height":h,
                  "mean_luminance":mean,"luminance_stddev":contrast,"technical_flags":flags,
                  "exact_duplicate_of":duplicate_of,"seconds":item.get("seconds"),
                  "visual_selection":"pending_manual_review"})
                summary["candidate_images"]+=1
                if duplicate_of: summary["duplicate_candidate_files"]+=1
            except Exception as exc:
                summary["missing_images"]+=1
                rows.append({"card_id":card_id,"path":str(path),"technical_flags":["unreadable",repr(exc)]})
        cols=5; cellw,cellh=210,315; rows_n=max(1,(len(tiles)+cols-1)//cols)
        sheet=Image.new("RGB",(cols*cellw,rows_n*cellh),(12,12,16))
        for i,tile in enumerate(tiles): sheet.paste(tile,((i%cols)*cellw,(i//cols)*cellh))
        sheet.save(sheets/f"{card_id}.jpg",quality=88,optimize=True)
    (out/"candidate_audit.json").write_text(json.dumps({"summary":summary,"candidates":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"README.md").write_text(
      "# MarperWorld card candidate review\n\n"
      f"- Cards with candidates: {summary['cards_found']}\n"
      f"- Candidate images: {summary['candidate_images']}\n"
      f"- Exact duplicates within a card: {summary['duplicate_candidate_files']}\n"
      "- Contact sheets compare the same card across tournament blocks.\n"
      "- Technical flags are screening signals only; they do not rank artistic quality.\n"
      "- Final winners require visual review for lore, composition, anatomy, background, silhouette and card-size readability.\n",
      encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__": main()

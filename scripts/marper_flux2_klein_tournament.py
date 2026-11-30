#!/usr/bin/env python3
import os,re,json,subprocess,time
from pathlib import Path
from PIL import Image,ImageDraw
SPEC=Path('art/spec/MARPER-MD-TORNEO-EXTENSO-V3.md')
BLOCK=int(os.environ.get('SEED_BLOCK','1'))
BASE=2026113000+BLOCK*100000
OUT=Path('output')/f'MARPER-FLUX2-KLEIN-SEED-{BLOCK:02d}'
MODEL=Path('models/flux-2-klein-4b-q4_0.gguf'); LLM=Path('models/Qwen3-4B-Q4_K_S.gguf'); VAE=Path('models/flux2-vae.safetensors')
STYLE='MARPER-GOTHIC-SEINEN-CYBERPUNK-03'
PALETTE='Palette only: ink black #0a0a0f, bone white #e8d5a3, gothic parchment #c9b896, copper #c47b3a, blood red #8a2f2f, teal neon #00e5c7, purple corrupted #3a1a5a, gold #d9a441, gothic violet #2a1a3a, candle orange #ff8c2e.'
ARENAS=[
('Arena griega','Ancient Greek myth combat arena, broken marble columns fused with neon circuitry, cracked marble floor with subtle purple fissures, distant classical ruins, dramatic sky, broad empty lower-center combat floor.'),
('Arena nórdica','Norse myth combat arena, snow-covered stone landscape, enormous Yggdrasil tree in the distance with glowing circuit branches, purple aurora across a cold sky, broad empty lower-center snowfield.'),
('Arena egipcia','Egyptian myth combat arena, ancient temple court, distant pyramids threaded with fine circuits, monumental balance scale silhouette in the background, copper sun haze, broad empty lower-center stone floor.'),
('Arena japonesa','Japanese myth combat arena, ancient temple and torii gates fused with fine circuitry, separated sun and moon in the sky, restrained teal and gold light with distant purple corruption, broad empty lower-center courtyard.')]
def slug(s):
 return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:70]
def load_assets():
 text=SPEC.read_text(encoding='utf-8'); heads=list(re.finditer(r'(?m)^###\\s+(.+)$',text)); assets=[]
 for i,m in enumerate(heads):
  h=m.group(1).strip(); start=m.end(); end=heads[i+1].start() if i+1<len(heads) else len(text); chunk=text[start:end]
  section=int(h.split('.')[0]) if re.match(r'\\d+\\.',h) else 0
  keep=(section<=13 and 'Prompt' in h) or section in (14,15) or (section==16 and bool(re.match(r'16\\.[1-5]\\b',h)))
  if not keep: continue
  blocks=re.findall(r'```\\s*\\n(.*?)\\n```',chunk,re.S)
  if blocks:
   cat='characters' if section<=13 else ('enemies' if section==14 else ('objects' if section==15 else 'backgrounds'))
   assets.append({'category':cat,'name':slug(h),'heading':h,'prompt':blocks[0].strip()})
 for h,p in ARENAS:
  assets.append({'category':'backgrounds','name':slug(h),'heading':h,'prompt':f'STYLE SEED: {STYLE} - BACKGROUND. Gothic seinen cyberpunk, dark gothic cathedral cyberpunk, Victorian gothic decay + neon, detailed dark moody wide view. {p} Empty center for characters, no characters, no text. {PALETTE}'})
 if len(assets)!=40: raise RuntimeError(f'Expected 40 V3 assets, parsed {len(assets)}: '+', '.join(a['heading'] for a in assets))
 return assets
def contact(paths,target,cols=4):
 w=h=256; label=30; rows=(len(paths)+cols-1)//cols; im=Image.new('RGB',(cols*w,rows*(h+label)),(25,24,31)); d=ImageDraw.Draw(im)
 for i,p in enumerate(paths):
  a=Image.open(p).convert('RGB'); a.thumbnail((w-8,h-8)); x=(i%cols)*w+(w-a.width)//2; y=(i//cols)*(h+label)+(h-a.height)//2; im.paste(a,(x,y)); d.text(((i%cols)*w+4,(i//cols)*(h+label)+h+3),p.stem[:32],fill=(235,225,195))
 im.save(target,quality=90)
def main():
 for c in ('characters','enemies','objects','backgrounds','contact-sheets'): (OUT/c).mkdir(parents=True,exist_ok=True)
 assets=load_assets(); manifest={'tournament':'MARPER FLUX.2 Klein 4B CPU','seed_block':BLOCK,'base_seed':BASE,'model':'FLUX.2 Klein 4B GGUF q4_0','text_encoder':'Qwen3-4B Q4_K_S GGUF','vae':'flux2-vae.safetensors','engine':'stable-diffusion.cpp sd-cli CPU','spec':str(SPEC),'style_seed':STYLE,'resolution':'512x512','steps':4,'cfg':1.0,'assets':[]}; started=time.time()
 for i,a in enumerate(assets,1):
  seed=BASE+i*7919; prompt=a['prompt']
  if a['category'] in ('characters','enemies','objects'): prompt+='\\nOn a perfectly flat, uniform, solid magenta (#FF00FF) background, no shadow, no floor, no props, no ground line.'
  else: prompt+='\\nNo characters, no people, no creatures, no text. Wide environment composition with empty center.'
  prompt+='\\n'+PALETTE+' Maintain exact MARPER Gothic Seinen Cyberpunk visual identity.'
  target=OUT/a['category']/f"{i:02d}_{a['name']}.png"
  cmd=['./bin/sd-cli','--diffusion-model',str(MODEL),'--llm',str(LLM),'--vae',str(VAE),'-p',prompt,'--cfg-scale','1.0','--steps','4','--diffusion-fa','-W','512','-H','512','-s',str(seed),'-t',os.environ.get('OMP_NUM_THREADS','4'),'-o',str(target)]
  print(f"[{BLOCK:02d}] {i}/40 {a['category']}/{a['name']} seed={seed}",flush=True); subprocess.run(cmd,check=True)
  im=Image.open(target).convert('RGB')
  if im.size!=(1024,1024): im.resize((1024,1024),Image.Resampling.LANCZOS).save(target)
  manifest['assets'].append({'index':i,'category':a['category'],'name':a['name'],'heading':a['heading'],'seed':seed,'prompt':prompt,'file':str(target)})
  print(f'SAVED={target} elapsed={time.time()-started:.1f}s',flush=True)
 for c in ('characters','enemies','objects','backgrounds'):
  contact(sorted((OUT/c).glob('*.png')),OUT/'contact-sheets'/f'{c}.jpg',3 if c=='characters' else 4)
 manifest['completed_assets']=len(manifest['assets']); manifest['elapsed_seconds']=round(time.time()-started,1)
 (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (OUT/'README.md').write_text(f"# MARPER FLUX.2 Klein — Seed {BLOCK:02d}\\n\\n- Model: FLUX.2 Klein 4B GGUF q4_0\\n- Runtime: stable-diffusion.cpp CPU\\n- Specification: V3\\n- Assets: 40 (20 characters, 3 enemies, 8 objects, 9 backgrounds)\\n- Images: 512x512 native, 1024x1024 delivered\\n- Elapsed seconds: {manifest['elapsed_seconds']}\\n",encoding='utf-8')
 print(f'TOURNAMENT_SEED_DONE={BLOCK:02d} ASSETS=40 ELAPSED={manifest["elapsed_seconds"]}',flush=True)
if __name__=='__main__': main()

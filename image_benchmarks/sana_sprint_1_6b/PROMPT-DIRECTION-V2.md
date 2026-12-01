# MARPER Prompt Direction V2 — Mature Seinen

## Why V2 exists
The previous shared prompt prefix explicitly requested **"chibi-seinen"**, a 1:3 head-to-body ratio and large eyes. That directly contradicted the desired adult gothic seinen direction and is removed from every category.

## Global visual target
- Mature dark seinen, Victorian gothic decay fused with restrained cyberpunk technology.
- Hand-drawn irregular ink contours; textured cel shading; cinematic chiaroscuro; candlelight and selective teal neon.
- Controlled Marper palette: ink black, bone/parchment, copper, blood red, teal, corrupted purple, gold, gothic violet and candle orange.
- Serious, unsettling, adult tone. No cute mascot language, super-deformed bodies, oversized heads or oversized eyes.
- Human adults: natural mature anatomy, approximately 7–8 heads tall. Explicit child characters keep age-appropriate natural anatomy; never chibi.
- Preserve character identity, age, role, pose, costume, props and canon. Do not invent weapons, armor or extra accessories.
- Characters and isolated props: uniform #FF00FF chroma background, no ground or cast shadow.
- Environments: full-frame environment art, never magenta, no characters or UI.

## Category-specific prompting
- `characters`: anatomy, silhouette, age, pose, costume, face, props; full-body framing unless the asset is explicitly a portrait.
- `objects`: one prop or explicitly requested set, readable silhouette, controlled material detail, no scene clutter.
- `backgrounds`: architecture, perspective, playable negative space, lighting, atmosphere, no characters.

## Prompt iteration protocol
1. Keep the 47 IDs and fixed seeds unchanged for paired comparisons.
2. Change prompt version independently of model parameters. Do not simultaneously change guidance/steps and prompt text when measuring the prompt revision.
3. First test the same 47 prompts with the same model, 2 steps, resolution and guidance as a controlled baseline.
4. Review anatomy, canon, style, silhouette, background compliance and composition separately.
5. Record human-selected preferred/rejected pairs with a reason tag; never train on unreviewed outputs.
6. Keep V1 prompts archived at `prompts_v1_chibi_legacy.json`; V2 is the default for future generation.

## Critical prompt corrections
- Removed the accidental chibi/1:3 proportion instruction from all 47 prompts.
- Added separate style language for characters, objects and backgrounds; the old shared prefix incorrectly described every asset as a character.
- Added negative constraints for chibi, mascot proportions, oversized heads/eyes, baby-face styling and unwanted clutter.
- Preserved per-asset lore descriptions and IDs/seeds.

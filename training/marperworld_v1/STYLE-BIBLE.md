# MarperWorld Visual Style Bible — V1

## Core thesis
**Synthetic style with a soul.** A coherent visual language with deliberate asymmetry, atmosphere, material identity and emotional subtext. Never just slap purple neon onto generic anime.

## Visual grammar
- Mature dark seinen; restrained expressive faces and natural adult proportions.
- Victorian gothic decay fused with sacred/monastic architecture and carefully integrated cybernetics.
- Confident irregular ink contours, textured cel shading and selective painterly highlights.
- Strong silhouettes, intentional negative space and readable shapes at actual game sprite scale.
- Materials carry narrative: parchment, oxidised copper, cracked stone, dark iron, stained glass, bone, candle wax and living ink.
- Lighting is motivated: candles, ritual gold, teal script, corrupted violet, cold moonlight.
- Controlled detail density: focal point detailed, secondary forms simplified.

## Palette
- Ink black `#0a0a0f`
- Bone `#e8d5a3`
- Parchment `#c9b896`
- Copper `#c47b3a`
- Blood red `#8a2f2f`
- Teal `#00e5c7`
- Corrupted purple `#3a1a5a`
- Gold `#d9a441`
- Gothic violet `#2a1a3a`
- Candle orange `#ff8c2e`

## Asset-specific rules
### Characters and creatures
- Full-body readable design by default; consistent camera, scale and silhouette.
- Adults: believable mature anatomy, approximately 7–8 heads tall; never super-deformed.
- Lore-defined children remain age-appropriate, not kawaii mascots.
- No invented weapons, armor, extra limbs or decorative props.
- Isolated sprite: pure flat magenta `#FF00FF` until a validated alpha pipeline is used; no floor or cast shadow.

### Objects
- One readable object or explicitly specified paired set.
- Distinct silhouette and material response; no floating clutter.
- Isolated magenta background for sprite extraction.

### Environments
- Full-frame scene; never magenta.
- Clear perspective, readable navigation/gameplay space and layered depth.
- No characters unless the prompt explicitly requests them.
- Build modular visual motifs for reuse across rooms and tiles.

### Tiles and spritesheets
- Fixed grid, camera, scale and lighting across a set.
- Edges must tile cleanly when the asset is a tile.
- No baked-in labels, UI, watermarks or arbitrary borders.
- Test at native game scale, not only enlarged concept-art scale.

## Hard negatives
Chibi, super-deformed proportions, oversized heads, oversized eyes, baby-face styling, kawaii mascot design, generic glossy 3D, photorealism, random neon clutter, excessive ornament, unreadable silhouettes, inconsistent camera, broken anatomy, unwanted weapons, fake transparency checkerboards, text/watermarks.

## Prompt construction
Every prompt should state: asset type, identity/lore, silhouette, pose/view, material, palette, lighting, composition, intended game use, background/alpha requirements and exclusions. Do not rely on one generic prefix to describe characters, props and environments.

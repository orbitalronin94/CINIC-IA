# MarperWorld — Gothic Anime Neon Curation Standard v1

## Current diagnosis

The first 150 Sana expanded candidates show that the pipeline can produce attractive dark-fantasy portraits and some cyberpunk accents, but the three pillars are not yet reliably fused:

1. **Gothic** is often reduced to a generic arch, cathedral corridor, halo, or dark robe.
2. **Anime seinen** is inconsistent: some images read as illustrated game portraits or semi-realistic fantasy concept art rather than deliberately drawn Japanese 2D animation key art.
3. **Neon** is often only a colored rim light or background wash instead of a designed, physical part of the world.

These are separate failure modes. A beautiful image that satisfies only one or two pillars must not become a style anchor.

## Hard acceptance gates

A candidate can be considered for ANCHORS only if it passes all three gates:

### A. Gothic architecture and symbolism
- Distinctive verticality, pointed arches, rib vaults, flying buttresses, rose windows, reliquaries, ossuaries, cloisters, gargoyles, processional stairs, monumental nave or decayed ecclesiastical infrastructure.
- Gothic elements must shape the composition and world-building, not appear as a small decorative arch behind a character.
- Sacred decay: soot, damp stone, cracked enamel, oxidized metal, wax, ash, stained glass, overgrown masonry, ritual wear.
- Avoid generic fantasy castles, generic medieval halls, and interchangeable stone corridors.

### B. Japanese seinen 2D visual language
- Clearly intentional lineart/inking with controlled contour hierarchy.
- Adult character proportions and expressive, specific faces; eyes must remain proportionate, not moe/chibi.
- Graphic shadow design and multi-plane cel shading, supported by painterly atmosphere rather than replaced by photorealistic rendering.
- Dynamic staging, gesture, silhouette and readable action; avoid endless centered full-body character posters.
- Avoid 3D/CGI appearance, photorealism, western hyperreal concept art, plastic surfaces and painterly images with no readable linework.

### C. Neon as world-building
- At least two purposeful emissive materials integrated into the scene: e.g. stained glass, lit sigils, cable conduits, surgical implants, reliquary cores, wet stone reflections, belladonna veins, machinery, lanterns, ritual blades, water or smoke.
- Emissive light must cast colored light onto nearby surfaces and characters; it cannot be just a global color filter or rim light.
- Palette must be faction-specific and controlled. One dominant faction palette, one environmental support color, and at most one localized contrast accent.
- The neon must feel sacred, toxic, industrial, drowned, or ritualistic according to faction—not generic synthwave signage.

## Scoring rubric (0–5 per pillar)

Score Gothic, Anime 2D, Neon Integration, Composition/Action, Lore Specificity and Technical Quality independently.

- 5: defining example; strong enough to teach the model.
- 4: strong and usable, with one minor weakness.
- 3: useful secondary material; not an anchor.
- 2: weak or generic; hold only if it has a rare useful feature.
- 1: major failure.
- 0: unusable.

Promotion rules:
- ANCHOR: Gothic >=4, Anime 2D >=4, Neon >=4, and no score below 3.
- SECONDARY: at least two pillars >=3 and no severe technical defect.
- ENVIRONMENT_ONLY: strong Gothic/Neon environment but weak character/anime identity.
- HOLD: ambiguous, repetitive, or not yet inspected at full resolution.
- REJECT: severe anatomy/hand/text defects, unwanted age impression, incoherent composition, or irrecoverable style mismatch.

Do not infer a score from a contact sheet alone when the detail matters. Mark full-resolution inspection as pending.

## Composition diversity controls

Reject over-reliance on:
- single adult figure centered in a doorway;
- symmetrical portrait framed by a halo/window;
- hooded figure standing still in a corridor;
- repeated front-facing full-body character sheets.

Actively seek:
- low-angle cathedral scale with a small human figure;
- side-profile conversations and confrontations;
- groups in processions, tribunals, markets and workshops;
- action with readable contact and consequences;
- environmental storytelling without a dominant character;
- foreground occlusion, diagonals, asymmetry, depth layers and strong negative space;
- unusual places: flooded undercrofts, bell towers, ossuary foundries, vertical archives, cliffside basilicas, night markets beneath reliquary bridges, drowned stations and abandoned liturgical factories.

## Prompt revisions for future batches

Every prompt should explicitly specify:
1. the actual architectural feature and how it occupies the frame;
2. adult character age impression, gesture and interaction;
3. a distinct Japanese seinen 2D treatment with lineart and cel-shaded graphic shadows;
4. two or more emissive physical sources and their reflected/cast light;
5. the faction palette and the material receiving each color;
6. camera angle and depth staging;
7. a lore-specific action or prop.

Avoid vague prompt phrases such as “gothic cyberpunk atmosphere” without physical details. Use concrete objects, materials, lighting paths and action.

## Dataset policy

- Keep all candidates unapproved until their image IDs, provenance, duplicates and full-resolution checks are recorded.
- Never put a merely attractive painterly fantasy portrait into ANCHORS.
- Preserve unusual, distinctive MarperWorld traits even if they are imperfect; put them in HOLD/SECONDARY rather than flattening them into generic polish.
- Keep positive training split separate from holdout. Do not start LoRA training from an unverified mix.

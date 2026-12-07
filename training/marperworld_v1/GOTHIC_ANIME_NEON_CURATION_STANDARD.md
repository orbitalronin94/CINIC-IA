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

## Reference intensity target — Baroque Neon Battle

The user-approved cathedral battle reference establishes a stronger intensity target for combat artwork. Treat this as a visual direction, not a template to copy.

### Contrast and saturation
- Use dense ink-black shadows and near-black structural masses, with crisp separation between silhouettes and background.
- Push faction colors to high saturation: blood crimson, scarlet, acid lime, poisonous emerald, electric violet, hot fuchsia, brilliant cyan and incandescent orange.
- Prefer hard chiaroscuro, graphic shadow shapes, bright specular accents and near-white impact cores.
- Use aggressive complementary clashes where appropriate: crimson against toxic green, violet against cyan, orange against blue-black.
- Keep color sources distinct and legible. Do not muddy all colors into one global glow or monochrome wash.
- Highlights may be intense, but must preserve facial features, hands, weapon edges and armor construction. Avoid clipping the entire image into white bloom or burying anatomy in black.

### Combat energy
- Favor a decisive moment of physical contact: crossed blades, hammer impact, shield break, leap, grapple, rescue under fire, breach or countercharge.
- Make the action readable at thumbnail size through silhouette, weapon direction, body mechanics and impact point.
- Use multiple depth planes when the scene calls for a large battle: foreground clash, secondary duel or movement in the middle ground, and architecture/crowd/defenders in the distance.
- Battle damage should tell a story: fractured stone, severed chains, broken stained glass, sparks, torn banners, scattered weapons, debris and disturbed water.
- Avoid static posing disguised as combat. Weapons must connect or have a clear trajectory; bodies must show weight, balance and reaction.

### Baroque density without visual confusion
- Architecture should be extravagantly layered: pointed arches, clustered columns, ribbed vaults, rose windows, carved choir stalls, reliquaries, gargoyles, balconies, suspended bells, processional stairs and monumental altarpieces.
- Ornament should reinforce scale and faction identity, while the principal combatants remain readable.
- Neon should originate from visible emitters—stained glass, furnace apertures, botanical veins, ritual blades, machinery, censers, conduits, lanterns and water reflections—and visibly affect nearby materials.

### Additional intensity scoring
Record three supplementary 0–5 scores for combat candidates:
- **Contrast punch:** density of blacks, clarity of highlights and separation of forms.
- **Color saturation:** vividness and separation of faction colors without muddy clipping.
- **Combat impact:** readability, physical contact, movement and consequences.

These supplementary scores do not replace the three hard acceptance gates. A visually explosive image cannot become an ANCHOR if Gothic architecture, Japanese seinen 2D identity or physical neon integration is weak.

## New visual target — Baroque battle intensity (2026-12-07)

The current reference raises the target intensity. Do not interpret this as a simple saturation slider: the image must have hard value separation, deep ink blacks, bright emissive highlights and physically motivated colored bounce light.

### Contrast and color gates
- Deep, deliberate near-black shadow masses with preserved silhouette readability; avoid grey haze washing out the image.
- Strong highlight-to-shadow separation on faces, armor, architecture and foreground debris.
- High chroma faction colors: scarlet/crimson, acid lime/emerald, electric violet/fuchsia, cyan/turquoise, incandescent amber and abyssal blue. Keep each faction's palette legible while allowing controlled cross-faction color clashes.
- Multiple intense emissive sources with visible colored spill on adjacent materials, wet stone, smoke, metal, glass and skin.
- Specular sparks, weapon impacts, broken stained-glass reflections and furnace-like practical lights should create sharp local highlights.
- Bloom is controlled: luminous cores stay bright, but edges and lineart remain crisp. Reject flat global neon filters, pastel wash, grey fog and low-contrast color grading.

### Combat and composition gates
- Prefer a decisive action beat: impact, parry, charge, leap, breach, rescue under fire, retreat, ambush, collapsing bridge, siege or multi-front melee.
- Require clear body mechanics, weight, weapon contact or an unmistakable action trajectory. Static posing with decorative weapons is not combat.
- Favor layered battle staging: foreground clash, midground secondary duel or rescue, background faction conflict and architecture that actively shapes movement.
- Use varied camera placement and diagonals; avoid repeating centered duels, single hooded portraits and identical cathedral-nave compositions.
- Keep adult character silhouettes distinct and readable amid debris, smoke and luminous effects.

### Manual triage additions
Score separately (0–5): contrast punch, chroma intensity, combat readability and faction palette fidelity. These do not replace the three anchor pillars (Gothic, Anime 2D, Neon Integration). An image cannot become an anchor by being merely saturated or spectacular.
- **Anchor candidate:** all three core pillars >=4, no core score <3, and contrast/chroma/combat each >=4.
- **Secondary:** strong usable scene or character with at least two core pillars >=3; note what needs improvement.
- **Hold:** attractive but repetitive, weakly staged, muddy, low-contrast, or visually incoherent.
- **Reject:** broken anatomy, unreadable action, generic style, severe artifacts, or clear mismatch with MarperWorld.
- Inspect full-resolution files before final approval. Contact sheets are for triage only.

# MarperWorld — Baroque Seinen Reference Breakdown & Pilot v4

Date: 2026-12-07  
Status: prompt design only; no generation batch launched.

## 1. What the approved reference actually establishes

The reference is a dense vertical battle illustration. Its identity comes from the combination below; no single feature is sufficient.

### Drawing and rendering
- Dark seinen manga / graphic-novel illustration, not soft anime painting.
- Extremely deliberate black ink contours, scratchy cross-hatching, engraved micro-detail and sharp silhouette cuts.
- Strong line-weight hierarchy: heavy black masses in foreground armor and architecture; finer etched detail in faces, fabric, weapons and distant masonry.
- Graphic cel-like shadow blocks combined with fine ink texture and painterly debris. Do not smooth away the drawing.
- Adult proportions, angular expressive faces, physically strained poses, intricate but functional armor.
- No plastic 3D surfaces, glossy game-render finish, photorealism, chibi or moe proportions.

### Composition and storytelling
- Vertical, densely layered, diagonal composition.
- The principal clash occupies the lower foreground and has a clearly visible point of impact.
- Secondary combatants and a separate conflict occupy the middle distance.
- Monumental gothic architecture and additional figures establish scale in the upper background.
- The viewer can read several simultaneous events without mistaking the image for a character lineup.
- Use foreground occlusion, broken masonry, chains, weapons and debris to create depth. Keep the principal silhouettes readable.

### Architecture and props
- Monumental cathedral interior with extreme vertical scale: clustered columns, pointed arches, ribbed vaults, rose window, balconies, hanging chains, suspended bells, processional stairs and carved ritual furniture.
- Sacred decay is physical: fractured stone, soot, torn banners, broken stained glass, damaged metal, ash and debris.
- Architecture must shape the battle and provide multiple levels for combatants; it is not a decorative backdrop.

### Color and light
- Near-black ink shadows with bright, sharply bounded highlights.
- Strong opposing color systems in the same scene: poisonous green / acid lime against blood red / scarlet; violet and hot fuchsia stained glass; small cyan and orange fire accents.
- Color comes from identifiable emitters: stained glass, toxic weapon edges, burning braziers, ritual machinery, botanical growth and impact sparks.
- Emissive light spills onto armor, skin, stone, smoke and broken glass. Keep colored light local and directional.
- The impact point can reach near-white brilliance, but surrounding linework and anatomy remain visible.
- No global neon wash, pastel grading, grey haze or bloom that erases the ink drawing.

## 2. What must not be copied literally

The reference is a style anchor, not a scene template. Do not repeat the same cathedral, same two-character sword clash, same lower-left/lower-right placement or same exact color arrangement in every image. Vary location, faction, camera, scale and dramatic event while preserving the drawing language, density, contrast and layered storytelling.

## 3. Prompt architecture v4

Use this order. The first sentence describes the event, never the project or image genre.

1. One decisive physical event and its immediate consequence.
2. Principal combatants: adult, distinct silhouettes, exact action and body mechanics.
3. Secondary action in another depth plane, not a cast list.
4. One coherent location with architecture that shapes movement.
5. Vertical/diagonal camera composition and foreground-middle-background staging.
6. Faction costume and weapon identity.
7. Physically motivated color sources and their local light spill.
8. Compact style clause describing dense seinen inkwork, cross-hatching, graphic shadow masses and painterly debris.
9. Short negative prompt.

Target 110–170 words before the negative prompt. Never include the words MarperWorld, poster, title, scene number, card, character sheet or logo in the positive prompt.

## 4. Twelve-prompt pilot

Prompts are written in English for the generator. Generate only these 12 after selecting a model that supports the intended style and conditioning. Do not automatically scale to 500.

### P01 — Rose-window breach
A black-armored inquisitorial executioner brings a massive engraved hammer down toward a thorn-armored Belladonna duelist, who catches the blow on a hooked blade as the stone floor bursts beneath them. In the middle distance, two fighters struggle across a narrow choir bridge while a third falls through shattered rose-window glass. The battle fills a towering cathedral nave with clustered pillars, ribbed vaults, hanging chains and burning censers. Use a low three-quarter viewpoint and a hard diagonal from the foreground impact toward the upper balconies. Toxic emerald light from the duelist's weapon cuts across scarlet furnace fire and violet stained glass, reflecting sharply on black steel and wet stone. Dense dark seinen manga inkwork, etched cross-hatching, adult anatomy, intricate baroque armor, graphic black shadows, crisp impact sparks and layered painterly debris.

### P02 — Bell tower countercharge
A scarlet shield-bearer is hurled backward as a green-lit polearm punches through the shield rim; behind them, a second defender charges down a spiral stair beneath a suspended bronze bell. The fight takes place entirely inside a ruined bell tower, with broken stair flights, massive chains, narrow landings and open arches revealing the abyss outside. Frame the collision from a steep upward angle so the fighters climb diagonally through the vertical architecture. Red brazier light burns across the armor while poisonous lime sigils illuminate the polearm and cast sharp green reflections on the wet stone. Dense seinen manga linework, heavy ink blacks, engraved cross-hatching, angular adult faces, clear weapon contact and flying stone fragments.

### P03 — Flooded crypt rescue
A wounded archivist slides across a flooded crypt floor while a masked guardian turns to intercept a descending execution blade; another fighter hauls the archivist toward a half-submerged stair. The crypt is packed with cracked sarcophagi, bone-carved pillars, submerged mosaics and iron grates. Use a low water-level viewpoint, with the rescue in the foreground and a second skirmish visible through the arches behind it. Cold cyan reflections ripple across black armor, while a crimson ritual blade and a few amber funeral lamps create sharp contrasting highlights. Dark seinen manga illustration with dense ink contours, cross-hatched shadows, intricate adult costumes, expressive strained faces, broken reflections and crisp debris.

### P04 — Conservatory ambush
A thorn-armored swordswoman vaults over a shattered cultivation tank as two inquisitors are dragged off balance by luminous vines; a third fighter cuts through the glass canopy above them. The entire battle unfolds in one immense gothic conservatory of iron tracery, broken glass domes, hanging roots and flooded stone channels. Use a high oblique camera looking down through the fractured canopy, keeping the airborne attack and the struggle below distinct. Acid-lime botanical veins illuminate the scene from below; scarlet emergency braziers and violet glass create separate reflections across wet armor and leaves. Dense black-ink seinen drawing, etched cross-hatching, graphic shadow shapes, adult anatomy, sharp glass fragments and highly detailed baroque machinery.

### P05 — Reliquary foundry
A copper-clad salvager drives a hooked chain around an inquisitor's hammer arm, wrenching the weapon away as molten metal erupts from a broken furnace channel. In the background, workers flee across an elevated iron gantry while a second duel blocks the only stair. The location is a cathedral foundry with furnace chapels, pipe organs, riveted bridges, censers and reliquary machinery. Frame from below the gantry with a diagonal chain leading directly to the point of contact. Incandescent orange furnace light clashes with electric cyan conduits and a localized fuchsia warning lamp, each reflecting on soot-black steel and scorched stone. Dark seinen manga inkwork, dense etched detail, heavy blacks, adult faces, physical strain and crisp sparks.

### P06 — Osuary stair collapse
A bone-masked defender braces a shield against a charging executioner as the staircase beneath them splits apart; a second fighter leaps between falling landings carrying a wounded ally. The battle occupies a monumental ossuary court with bone-carved columns, stacked funerary balconies, cracked marble steps and hanging iron lamps. Use a wide vertical composition from a low side angle, making the collapsing stair a strong diagonal through the frame. Ivory funeral lamps and muted crimson cloth are cut by ultraviolet niches and a single emerald weapon glow, with colored light catching dust and broken marble. Dense dark seinen manga illustration, scratchy cross-hatching, bold ink silhouettes, adult proportions, elaborate funerary armor and readable falling motion.

### P07 — Market viaduct pursuit
A masked duelist slides beneath an overturned market cart while a pursuer's blade tears through the awning above; farther back, a barricade collapses and a crowd escapes beneath the gothic viaduct. The location is one crowded night market with narrow lanes, hanging cables, shrine-machines, stalls and towering pointed arches. Use a fast lateral viewpoint at street level, with the sliding fighter in the foreground and the collapsing barricade receding into depth. Hot fuchsia and cobalt lanterns clash with acid-yellow signs and scarlet weapon sparks, reflecting on rain-soaked cobbles and black armor. Dense inked seinen manga art, etched cross-hatching, angular adult faces, heavy shadow blocks, clear motion and debris.

### P08 — Cliff fortress breach
A siege hook tears a section of the fortress gate outward as defenders leap from the battlements onto the attackers' ladder; below, a Belladonna fighter cuts a chain to drop a suspended bridge. The entire scene takes place on one exposed cliffside fortress with switchback battlements, immense gatehouses, broken gargoyles and chains over a deep abyss. Use an extreme wide low-angle view with a foreground fighter entering from the edge and the breach dominating the middle distance. Storm cyan light cuts through rust-red rain while toxic green weapon light flashes across wet black stone. Dark seinen manga linework, heavy ink blacks, engraved armor detail, cross-hatched storm shadows, adult anatomy and clear multi-level action.

### P09 — Drowned basilica duel
A drowned captain catches a salvage leader's axe against a corroded shield as a surge of water bursts through the basilica doors, sweeping loose weapons and candles across the floor. In the distance, two figures fight along a half-submerged balcony. The location is a flooded basilica with leaning columns, submerged mosaics, broken choir stalls and cables hanging into dark water. Compose from just above the waterline, using the wave as a diagonal leading toward the shield impact. Petroleum blue water reflects turquoise lamps; a single scarlet signal burns through the spray and catches the armor edges. Dense seinen manga inkwork, cross-hatching, deep blacks, expressive adult faces, intricate corroded armor and sharp water movement.

### P10 — Observatory lens sabotage
An exiled fighter wedges a broken spear into a rotating brass lens while an armored sentinel swings down from an upper ring; a companion scrambles across the mechanism to sever its drive chain. The battle stays inside one astronomical observatory with a shattered dome, concentric galleries, enormous lenses and brass armillary rings. Use a steep diagonal view through the rotating machinery, keeping the spear, chain and descending weapon clearly separated. Ultraviolet light spills through fractured glass, cyan instrument lamps glint on steel, and small amber furnace points illuminate the brass teeth. Dark baroque seinen manga drawing, intricate black linework, cross-hatched shadows, adult anatomy, graphic silhouettes and detailed mechanical debris.

### P11 — Processional ambush
A masked priest is pulled from his raised litter as an exiled swordswoman breaks through the ceremonial guard; at the same instant, a shield wall turns to face an attacker descending from the choir balcony. The scene takes place in one immense processional nave lined with carved stalls, torn banners, reliquaries and clustered columns. Use a high three-quarter viewpoint with the guard line cutting diagonally across the image and the balcony attack visible behind it. Scarlet censers burn against violet stained glass, while a toxic green blade throws a narrow reflection across black armor. Dense dark seinen manga inkwork, scratchy etched detail, heavy black shadow masses, adult faces, clear action and layered battle staging.

### P12 — Bridge over the furnace
A Belladonna warrior severs the last suspension chain of an iron bridge while an inquisitor lunges across the buckling span; below them, trapped fighters scramble over furnace machinery to escape the falling structure. The location is a single vertical factory-temple with furnace pits, iron bridges, pipe organs, chains and immense soot-black pillars. Frame from below and to one side so the bridge cuts diagonally across the vertical image and the falling fighters remain readable. Acid green weapon light clashes with furnace orange and deep crimson warning lamps, casting sharp colored reflections on blackened iron and smoke. Dark seinen manga illustration, heavy ink contours, cross-hatched shadows, ornate adult armor, explosive debris and a brilliant but controlled impact highlight.

## 5. Pilot acceptance

Score every full-resolution image from 0–5:
- dark seinen inkwork / cross-hatching;
- baroque gothic architecture and sacred decay;
- vertical layered battle storytelling;
- action readability and body mechanics;
- high-contrast color separation;
- physical emissive light and local color spill;
- anatomy and technical integrity.

Pilot pass requires:
- at least 8/12 images read as an event in progress, not a lineup or poster;
- at least 6/12 visibly retain dense 2D inkwork and graphic shadow design;
- at least 6/12 have the required architectural depth;
- no repeated pseudo-text, logo or title failure;
- at least 4 distinct locations and 4 distinct palette identities represented.

No automatic promotion to positive dataset. Each candidate requires individual full-resolution approval. If the selected model cannot reproduce the linework and cross-hatching, stop and change model/conditioning rather than increasing prompt length or generation count.

# MarperWorld — visual audit of first 10 prompt sprites

Reviewed against the actual uploaded JPEGs in `incoming_sprites`. This is a visual suitability review, not pixel-perfect cleanup or training approval.

## Global observations
- All ten designs share a coherent mature gothic JRPG / seinen direction and read much closer to MarperWorld than the earlier chibi-heavy Sana character outputs.
- The magenta backgrounds are usable as chroma-key starting points, but are not perfectly uniform in every file. Several images contain visible ground shadows; do not run a naive global magenta removal and assume clean alpha.
- These are 768x768 JPEG illustrations, not yet production-ready game sprites. They need background segmentation, edge cleanup, transparent PNG export, consistent canvas/pivot, and downscaled readability tests.
- Preserve the original JPEGs. Work on derived PNG copies only.

## Per-asset review

| # | Asset | Visual result | Main issue | Recommendation |
|---:|---|---|---|---|
| 01 | El Escriba Ciego | Excellent identity, readable monk silhouette, chained books and skull pauldrons make him memorable. | Large floor shadow; book chains and shoulder details may merge at small scale. | Keep as strong positive; create transparent derivative and test at 96/128 px. |
| 02 | Caballera de la Herejía | Strong playable/elite silhouette, clear armor and red mantle, convincing adult proportions. | Sword is mostly obscured/reads as hilt; bottom cloth and shadow approach canvas edge. | Keep; consider a second pose with weapon fully readable. |
| 03 | Peregrino de las Cenizas | Very strong adventurer silhouette; spear and teal lantern add a distinct focal point. | Lower cloak has ragged edges close to canvas edge; visible ground shadow. | Keep; high-priority positive. |
| 04 | Médica del Silencio | Strong silhouette and memorable staff/medical satchel; teal vial reads well. | Long staff crosses much of the canvas and competes with the figure; shadow present. | Keep; create an alternate staff-resting pose for battle readability. |
| 05 | Monje del Glosario | Excellent thematic details: scroll, annotated robe, books, stylus; mature and grounded. | Dense details may collapse at small sprite sizes; lower edge is tight around footwear/shadow. | Keep; high-priority positive, test a simplified game-scale derivative. |
| 06 | Viuda del Campanario | Striking gothic silhouette, bells communicate the concept immediately. | Face is noticeably more anime-stylized than other adults; dress and weapon make a wide footprint. | Keep as conditional positive; consider a less youthful/more weathered face variant. |
| 07 | Astrónomo Hereje | Good elderly scholar silhouette and astrolabe-like brass equipment. | Equipment on the back and staff create visual clutter; feet/shadow sit close to bottom edge. | Keep; useful NPC, simplify secondary ornaments in a sprite derivative. |
| 08 | Heredera de la Máscara | Strong readable mask prop and red-black palette; clear character identity. | Figure is smaller within the canvas than most; face reads youthful; prop hand needs careful separation. | Keep as conditional positive; crop/scale consistently and test mask readability. |
| 09 | Gárgola del Campanario | Excellent monster design; muscular stone anatomy, wings and cyan eyes make a strong boss/enemy read. | Deliberately close action framing; lower body/feet are cropped, wings approach edges. | Keep as enemy/boss concept, but regenerate a full-body neutral sprite if intended for standard battle placement. |
| 10 | Fenrir Corrupto | Excellent creature identity, strong wolf anatomy, red fissures and cyan eye create a clear focal point. | Paws and tail sit close to canvas edges; silhouette may lose some cracks at small scale. | Keep as high-priority positive; make a full-margin version for sprite atlas use. |

## Curation decision
- Strong positives: 01, 02, 03, 04, 05, 10.
- Conditional positives / variant recommended: 06, 07, 08.
- Strong concept, regenerate framing for game sprite use: 09.
- None rejected. User preference is positive; preserve all originals.
- No image has been silently edited, cropped, background-removed, or promoted into the training dataset.

## Next processing requirements
1. Generate transparent PNG derivatives while retaining JPEG originals.
2. Inspect alpha edges manually, especially around chains, hair, cloth, wings, staff and weapon tips.
3. Remove ground shadows only if the intended asset style requires a floating sprite; otherwise keep a separate shadow layer.
4. Normalize character canvas and foot pivot; use a separate larger canvas class for bosses and wide-winged creatures.
5. Produce 96 px and 128 px previews before final training inclusion.

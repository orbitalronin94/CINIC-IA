# V1 tournament — visual audit of the archived contact sheets

Date: 2026-12-02
Scope: archived GitHub Actions artifacts from runs 46660064888 and 46661387184.
Method: inspected the 151 per-card contact sheets at overview scale and zoomed into representative sheets (001, 003, 017, 020, 043, 048, 080 and 151). This is a first-pass visual triage, not a final per-pixel approval of every source JPEG.

## What was recovered

- 151/151 card contact sheets recovered: batch 01 has 47; batches 02–04 have 104.
- The accompanying technical audits list 810 candidates in batch 01 and 1,917 in batches 02–04: 2,727 candidate files represented in the two audit manifests.
- The audits report 47 exact duplicate candidate files in batch 01 and 228 in batches 02–04 (275 exact duplicate copies in total).
- The old archive's original target was 3,020 (151 × 20). The recovered audit manifests account for 2,727 candidate files, not all 3,020. Do not claim full 3,020 recovery.
- All entries in the source audit remain `pending_manual_review`; no visual winners were registered.

## First-pass visual findings

1. **The 20 blocks are often not 20 meaningfully different compositions.** On inspected sheets, the same composition is repeated almost identically across many blocks, with small changes in crop, luminance or detail. The 20-way tournament should not be treated as 20 independent artistic alternatives.
2. **The card-frame treatment is baked into many images.** Decorative borders, faux lettering and occasional logo-like marks are visible inside the artwork. This limits use as full-bleed illustration and can become illegible at card size.
3. **Character identity frequently collapses into a generic distant cloaked silhouette.** This is especially clear in 003 and 043; Prometeo Corrupto's chained identity is not legible in the inspected sheet.
4. **Some named creatures are not visually literal enough.** 017 reads as a cloaked human in front of a cathedral rather than a stone gargoyle; 020 reads as an anthropomorphic bust/portrait rather than an ash deer.
5. **Atmospheric environments are the strongest reusable aspect.** 048 has a striking monumental archive/cathedral silhouette; 080 has a strong portal/cathedral composition; 151 has a coherent two-figure archive scene. These are environment/composition references only, not approved card masters.
6. **No candidate is promoted to final from a contact sheet.** Full-resolution inspection, canon check, anatomy/silhouette check, text/logo cleanup and card-size readability remain mandatory.

## Per-card triage

- `REWORK_REQUIRED`: current sheet does not communicate the named character/creature clearly, or has a serious mismatch (generic silhouette, missing signature prop, wrong creature anatomy).
- `ENVIRONMENT_REFERENCE_ONLY`: environment/composition has potential, but the subject is absent/too generic or the image contains baked-in frame/text.
- `FULL_RESOLUTION_REVIEW`: sheet suggests a potentially useful design; still not approved.
- `NOT_APPROVED`: none of the archived images is yet an approved final master.

The inspected examples are recorded below:

| Card | First-pass result | Reason |
|---|---|---|
| 003 Caballera de la Herejía | REWORK_REQUIRED | Generic cloaked silhouette; no legible armour or knight identity |
| 017 Gárgola del Campanario | REWORK_REQUIRED | Human-like cloaked figure, not a stone gargoyle |
| 020 Ciervo de las Cenizas | REWORK_REQUIRED | Portrait/bust treatment; deer anatomy and full creature silhouette absent |
| 043 Prometeo Corrupto | REWORK_REQUIRED | Tiny generic figure; chains/corruption not legible |
| 048 El Sueño Mayor | ENVIRONMENT_REFERENCE_ONLY | Strong tower/sky environment, but baked-in logo/text and no clear subject |
| 080 ¿Y si Marper eres tú? | ENVIRONMENT_REFERENCE_ONLY | Strong atmospheric gateway; central figure too small and identity unclear |
| 151 La Última Ficha del Archivo | ENVIRONMENT_REFERENCE_ONLY | Strong two-figure scene, but identities and story beats need confirmation |

## Production decision

Do not spend the next 19 blocks blindly on the old V1 prompts. First recover the original JPEG candidates from the individual block artifacts for the cards with promising environments or designs, inspect full-resolution winners/near-winners, then use V2 to correct the failure modes: unmistakable subject identity, signature props, true full-bleed environments, no faux lettering/logos, and composition variation that changes camera, pose and staging rather than only guidance scale.

This report does not change `cards/manifest.csv` to approved status. The V1 contact sheets and candidate audits are evidence for review, not final artwork.

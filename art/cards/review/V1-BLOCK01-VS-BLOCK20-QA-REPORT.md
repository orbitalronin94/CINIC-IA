# MarperWorld — Visual QA report: V1 block 01 vs block 20

**Date:** 2026-12-01  
**Scope:** 47 cards from prompt batch 01, same fixed per-card seeds, block 01 (CFG 4.30) compared with block 20 (CFG 4.68).  
**Decision:** baseline only; no card approved from this comparison.

## Technical comparison

- Both artifacts contained 47 JPEG candidates and 47 matching card IDs.
- Exact byte-identical duplicates: 0/47.
- Mean per-pixel Pearson correlation across matching images: **0.9789**.
- Mean absolute pixel difference: **4.82/255**.
- Interpretation: files are not exact duplicates, but the two block settings produce near-identical compositions. The current 0.02 guidance increments are too narrow to create a useful 20-way tournament.

## Visual observations from contact sheet and full-size spot checks

The batch has a recognisable dark gothic palette and atmospheric architectural environments. However, several systematic failures prevent approval:

| Card | Observed failure |
|---|---|
| 001 — El Escriba Ciego | Generic armoured/cybernetic figure instead of a blind archivist; pseudo-writing appears in the image |
| 013 — La Niña de las Velas | Back-facing generic figure; the defining candle/light interaction is not legible; decorative frame and pseudo-text |
| 018 — Fenrir Corrupto | Wolf-like silhouette is present, but the artwork uses a decorative card border and generic framing |
| 020 — Ciervo de las Cenizas | Humanoid/cybernetic portrait instead of a recognisable four-legged deer |
| 032 — Novicia sin Rostro | Architectural scene dominated by pseudo-typography and a title-like graphic element |
| 045 — Maat, Balanza Viviente | Strong central mythic silhouette, but decorative border and layout elements intrude |

These are representative examples, not a complete per-image defect count.

## Corrective action

V2 is deliberately separated from V1 and tests five representative cards across five widely spaced composition variants:

- 001 — El Escriba Ciego
- 013 — La Niña de las Velas
- 018 — Fenrir Corrupto
- 020 — Ciervo de las Cenizas
- 045 — Maat, Balanza Viviente

V2 keeps each card's seed fixed but changes camera, subject scale, environment dominance and lighting. It adds explicit visual anchors for the pilot subjects and disables Sana Sprint's automatic prompt enhancement so the original prompt is tested more directly.

**Do not use the V1 block 01/20 comparison as a winner-selection set.** Wait for the full V1 contact sheets and V2 pilot, then decide whether V2 becomes the new production prompt revision.

# MarperWorld card art

This folder stores the actual JPEG files used by the 151-card project.

- `sprites/review/`: imported source JPEGs awaiting art direction and final background work.
- `sprites/final/`: reserved for post-produced, approved master art. Do not copy candidates here automatically.
- `review_manifest.json`: card-ID mapping, source paths and visual-review notes.

## Current intake — 2026-12-02

24 JPEGs imported from `training/marperworld_v1/incoming_sprites/`:
- 23 mapped to existing catalogue IDs.
- 1 Marper Fragmento del Sueño held separately; it is not automatically card 000.
- All 24 remain `VISUAL_REVIEW`; none is marked final or released.

The vivid magenta backgrounds are a known production defect. The V2 generation workflow is designed to replace them with full-bleed environments. Do not train on or publish these review candidates as finished artwork.

## Full 151-card checklist

`manifest.csv` tracks every catalogue ID from 001 through 151. It distinguishes imported review candidates from cards still waiting for the first V2 full-background JPEG. The initial V2 foundation workflow generates one JPEG for each card, in four CPU batches (47 / 47 / 47 / 10), using composition block 01. The other 19 blocks remain available for iterative improvement.

Do not mark a card as final merely because a JPEG exists. Final approval requires visual identity, correct Marper lore, coherent environment, mature art direction, anatomy, and no duplicate composition. Approved masters belong in `sprites/final/`; generated outputs stay under `sprites/review/` until selected.


## Identity-first reset — 2026-12-02

The V1 151-image shortlist has been rejected for character-identity failure. Its JPEGs remain in `sprites/review/v1_selected/` only as an archived comparison/negative-evaluation set. They are not positive training data and are not card masters. See [IDENTITY-FIRST-RESET.md](IDENTITY-FIRST-RESET.md).

The user's original 24 reference JPEGs remain preserved under `training/marperworld_v1/incoming_sprites/`. The canonical index and rules are in [CANONICAL-REFERENCE-REGISTRY.md](../training/marperworld_v1/CANONICAL-REFERENCE-REGISTRY.md).

**Generation gate:** the existing Sana Sprint V2 generator is text-only and does not condition on a source image. Broad character generation is paused until a reference-conditioned path is implemented and passes side-by-side identity review. Do not treat name-only prompts as identity preservation.

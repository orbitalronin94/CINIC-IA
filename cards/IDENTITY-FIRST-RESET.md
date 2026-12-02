# MarperWorld — identity-first reset

Date: 2026-12-02

## Decision

The 151 images assembled from the V1 tournament are rejected as artwork because they fail character identity fidelity. The files are retained for audit/history and may be used only as negative or preference-evaluation examples. They are not positive training data, not provisional champions, and not final cards.

The V1 manifest has been changed to `ARCHIVED_REJECTED_IDENTITY_MISMATCH` for all 151 entries.

## What remains valid

The user's original 24 JPEG references remain intact under `training/marperworld_v1/incoming_sprites/`. They are the starting point for the identity bible. There are also older named original artwork files under `art/`; those are separate comparison references and must not be silently substituted for the user's later designs.

See [CANONICAL-REFERENCE-REGISTRY.md](../training/marperworld_v1/CANONICAL-REFERENCE-REGISTRY.md) for the source-of-truth index and generation/acceptance rules.

## Immediate pipeline change

The existing Sana Sprint V2 path is text-only. It does not condition generation on the source image, so it cannot reliably preserve an existing character design. Broad V2 generation is paused for identity-bearing characters until a reference-conditioned image-to-image or equivalent conditioning path is implemented and validated on a small pilot.

No bulk generation based on name-only text prompts. First build one approved reference pack per character, then generate controlled variations that preserve identity. The background/environment may change; the character design may not.

## Re-entry criteria

A card may re-enter active production only when:
- its canonical reference is recorded;
- its visual identity anchors are documented;
- the generation path consumes the actual reference image (not just its filename or a text description);
- a small pilot passes side-by-side human identity review;
- accepted derivatives are separately marked and traced to the source reference.

The target remains 151 cards, but count is not a quality metric. Unreferenced cards remain design-not-yet-established.

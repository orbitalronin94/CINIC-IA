# MarperWorld — 151-card continuous improvement loop

## Purpose

Keep a stable 151-card canon while improving the artwork through reproducible candidate batches. New generations are proposals, never automatic replacements for approved cards.

## Current generation design

- Model: Sana-Sprint 1.6B Diffusers.
- Runtime: PyTorch CPU on GitHub Actions.
- Output: JPEG, 768×1152, quality 94.
- Generation: 2 inference steps in the current low-cost baseline.
- Catalog: cards 001–151, split into four prompt batches (47 / 47 / 47 / 10).
- Prompt matrix: 20 materially different composition variants per card.
- Seed: fixed per card across variants, so composition changes can be compared without changing the seed.
- V2 prompt direction: full-bleed environment, mature gothic seinen, readable silhouette, controlled palette and no UI/card-frame elements.

## Run a candidate batch

Open Actions → MARPERWORLD — V2 card improvement batches (151) → Run workflow.

Choose:
- batch: 01–04 (which cards to generate).
- block: 01–20 (which composition variant to test).
- card_ids: optional comma-separated IDs such as 001,013,020. Leave empty to generate every card in the selected batch.

Each run generates one candidate for every selected card, creates contact sheets and a technical audit, and uploads a 90-day artifact named MARPERWORLD-V2-BATCH-XX-BLOCK-YY.

Run the same batch/block again to reproduce the experiment. Change only one controlled factor at a time when comparing prompt revisions.

## Review and promotion rules

1. Compare each candidate against the current approved image for the same card.
2. Keep identity, lore, silhouette, anatomy/species, region and visual canon intact.
3. Reject duplicates, accidental chibi/kawaii styling, generic designs, broken anatomy and backgrounds that contradict the card's setting.
4. Record the candidate run, prompt revision, block, seed and reviewer decision.
5. Promote a candidate only after explicit visual approval. Never overwrite the current champion automatically.
6. Keep rejected candidates and reasons for future preference data; do not mix them into positive training data.

## Suggested tournament cadence

- Pass A: run blocks 01, 05, 10, 15 and 20 across all four batches to compare broad composition directions.
- Pass B: identify the strongest composition family per card, then run adjacent blocks or a revised prompt only for those IDs.
- Pass C: compare finalists side by side against the current champion and approve at most one replacement per card.
- Repeat after a style-bible or prompt revision, preserving previous champions and run manifests.

## Existing V1 archive

The repository already contains a V1 151-card tournament design with 20 blocks across four batches (3,020 candidate images). Its outputs are historical candidates, not 3,020 approved cards. V2 is a separate controlled improvement track and must not silently overwrite V1 or the master registry.

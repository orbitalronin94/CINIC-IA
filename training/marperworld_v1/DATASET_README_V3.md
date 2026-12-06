# MarperWorld — Dataset status V3

Last verified build: 2026-12-06  
Build run: https://github.com/orbitalronin94/CINIC-IA/actions/runs/47669580432

## Inventory

- 2,232 image files inventoried.
- 2,112 unique SHA-256 assets.
- 120 exact duplicate files excluded from training.
- 167 positive training candidates: 145 previously curated assets plus 22 user-approved Major Arcana illustrations.
- Sana LoRA export: 124 train / 43 validation, deterministic split with perceptual near-duplicate clusters kept together.
- 448 negative/reject files kept in a separate lane.
- 887 review/holdout files remain excluded from positive training.
- 23 canonical user-authored character identity references remain isolated from style training.
- 23 identity preference comparisons are drafts; 0 are approved for DPO.

## Source-specific decisions

### User-approved Tarot Major Arcana

All 22 individual illustrations are included as positive style/environment candidates. Their original prompts and archetype titles are used as caption supervision. The caption explicitly says to learn the painted illustration only—not card names, numerals, borders, typography, labels or UI.

### Iris-3B Turbo — 200 candidates

All 200 images from four completed 50-image batches are inventoried. They are **not** positive training data yet. The contact sheet shows strong gothic-neon architecture but considerable repetition in cathedral framing. A separate 25-image shortlist prioritizes full-resolution review; seven are marked highest priority. See `iris3b_review_priority.jsonl`.

### Sana Sprint 1.6B earlier batches

The 557-image source family remains partitioned into environment/style candidates, object references, character-style mismatches, individual review holdouts and unclassified holdouts. Architecture/environment references are not used to teach character identity. Object references stay separate from character training.

### Original MarperWorld art and character references

The 145 positive candidates are retained. The 23 user-authored sprite/character references remain identity references and are not mixed into ordinary style LoRA training. Their backgrounds, canvas, pivots and small-size readability still need preprocessing before any identity-conditioning experiment.

### Rejected and legacy material

- The 151-image V1 identity-mismatch selection is hard-negative/evaluation-only.
- The 420 legacy chibi-prompt character outputs remain unconfirmed negative candidates/holdouts, not confirmed rejects.
- External game assets remain excluded until licensing and intended-use status is verified.
- Exact duplicates and generated contact sheets are never training examples.

## Training safeguards

1. Positive style images, character identity references, objects, hard negatives and review holdouts remain separate.
2. No unreviewed Iris image is promoted automatically.
3. No rejected image is mixed into ordinary positive diffusion training.
4. DPO/preference training remains disabled until each pair receives explicit individual approval.
5. The 167-image Sana dataset is a small-data pilot set, not evidence of a finished fine-tune. Compare against the base model on fixed holdout prompts and identity tests before accepting any adapter.
6. Generated artifact ZIPs are restored by the dataset and training workflows using their immutable GitHub Actions artifact IDs; large generated image binaries are not duplicated in Git history.

## Next curation work

- Inspect the 25 Iris priority images at full resolution and accept/reject each with a reason.
- Review remaining legacy environment/object tournament images; current inventory labels are not visual approval.
- Audit the incoming mature sprites for transparent-background cleanup, normalized scale/pivot and 96/128 px readability.
- Integrate the pending Sana V2 400-scene batch only after its artifact is complete, then review it independently.


### Sana Sprint 1.6B — 500-image batch (manual contact-sheet pass, 2026-12-06)

- Workflow run: https://github.com/orbitalronin94/CINIC-IA/actions/runs/47651241589
- Artifact ID: `15997281788`; generation completed successfully: 500/500, 500 unique prompts, 0 failures, CPU 512×768, 2 steps.
- Manual review: 51 visual shortlist candidates; 2 explicit rejects (visible watermark/pseudo-text); 447 remain unreviewed.
- **None of the 51 are promoted to positives yet.** They remain in a separate review lane pending full-resolution inspection, prompt/image match and duplicate checks.
- Full decision log: `SANA500_MANUAL_CONTACT_SHEET_REVIEW_V1.md`.

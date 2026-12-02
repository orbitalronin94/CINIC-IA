# MarperWorld curated dataset V2

Expanded curation covering the complete repository image inventory plus the 24 newly uploaded sprite concepts.

## Dataset outputs
- `image_inventory.jsonl`: full technical inventory, dimensions, format, alpha presence and SHA-256.
- `image_inventory_summary.json`: counts, source groups, exact duplicates and technical errors.
- `curation_manifest.jsonl`: one record per source image, curation decision, rationale, review status, exact-duplicate relationship and split.
- `train_candidates.jsonl`: positive candidate images only, with exact byte-identical copies removed.
- `negative_and_rejects.jsonl`: style rejects and negative candidates; never mix into ordinary positive supervised training.
- `review_queue.jsonl`: ambiguous or not-yet-approved images.
- `excluded_and_duplicates.jsonl`: reference-only, derived, external, lore-only and duplicate files.
- `curated_dataset_summary.json`: reproducible counts and policy.

## New sprite intake
The 24 user-selected uploads are indexed under `incoming_sprites/` in four categories:
- `01_personajes/`
- `02_criaturas/`
- `03_enemigos/`
- `04_miticos_especiales/`

Twenty-three are retained as canonical identity-positive references in a dedicated split; they are not yet finished-art positives. The Marper fragment is retained as lore reference only: Marper must remain an ambiguous hypothesis, not a visible character/avatar. The first ten sprites have a separate quality audit in `incoming_sprites/AUDIT-10-SPRITES.md`.

All new JPEG originals remain untouched. They are concept art, not yet production-ready sprite files. They require careful magenta-background segmentation, alpha-edge inspection, consistent canvas and foot pivot, and 96/128 px readability tests. Do not apply a naive global magenta removal. Preserve the originals and create derived PNGs only after validating the extraction.

## Existing curation decisions
- 23 root JPEG images were retained as positive references, 9 rejected, 3 held for review.
- Sana-Sprint environment images are candidate positives because their architecture, lighting and palette best express the target direction. They are environment concepts, not automatically sprite/tile-ready.
- Sana character outputs dominated by chibi/mascot proportions were rejected or held out. The seated Monk image remains a review candidate.
- Legacy seed tournament character outputs (420 files) are retained as unconfirmed negative candidates because their prompts explicitly requested chibi-seinen; they remain in the review queue, not confirmed rejects. Legacy environment/object outputs remain reference-only until reviewed.
- External game assets are excluded pending licence verification.
- Exact duplicate files are excluded from training candidates. Near-duplicates require a perceptual-deduplication pass.

## Training gate
This is an expanded curation dataset, not a training-ready release. Before fine-tuning:
1. Complete asset-level review of every candidate.
2. Create and inspect transparent PNG derivatives; retain original JPEG/PNG sources.
3. Normalize character scale, canvas, pivot and sprite margins by asset role.
4. Run 96 px and 128 px readability checks.
5. Add accurate image captions/prompts and preserve prompt/model/seed/provenance metadata.
6. Review perceptual near-duplicates and avoid leakage between train and holdout.
7. Verify licences for every external/reference asset.
8. Build matched preference pairs only from variants of the same prompt and category.

No weights are modified and no fine-tuning is started by this curation workflow. Loss alone is not an acceptance metric; evaluate fixed prompts, human preference, style consistency and actual game-asset usability.


## Identity learning expansion — 2026-12-02

The complete V1 gallery rejection is now represented as a separate hard-negative class:
- `cards/sprites/review/v1_selected/001..151`: 151 user-rejected identity-mismatch images. They are useful as **hard negatives / evaluation**, never ordinary positive diffusion targets.
- `identity_preference_pairs_v1.jsonl`: draft pairs for each of the 23 cards that have a canonical original sprite. The original source is the preferred identity reference and the V1 output is the rejected comparison. These are drafts pending pair-by-pair review, not approved preference-training labels.
- V2 text-only generations are indexed separately as `marper_v2_generated` and remain holdouts until individually reviewed.
- All existing repository image assets remain inventoried with SHA-256, source group, dimensions and exact-duplicate tracking. The inventory rebuild now runs before curation.

### Learning channels (keep them separate)

1. **Small supervised style/identity pilot:** only canonical/approved positives with accurate captions. Do not mix hard negatives into the denoising target set.
2. **Identity preference signal:** matched preferred/rejected comparisons, starting with the 23 original-reference/V1 draft pairs. Use only after pair review; do not pretend unmatched images share an identical prompt.
3. **Hard-negative evaluation:** the 151 rejected V1 images, plus the already-reviewed chibi/mascot rejects, form a fixed reject suite. This can score whether future generations repeat the same failure modes.
4. **Unreviewed pool:** V2 candidates, ambiguous assets and incomplete designs stay in review/holdout until a human decision exists.

A small dataset can be useful because the domain is narrow, but 23 identity references are not enough to teach all 151 cards independently. They can establish a style/identity anchor for a pilot; coverage of the remaining catalogue requires approved designs or carefully labelled examples. Keep a fixed holdout and compare generations at the same prompts/seeds. Do not use training loss alone as the success criterion.

### Rebuild

```bash
python scripts/audit_marperworld_assets.py
python scripts/build_marperworld_dataset.py
python scripts/audit_marper_preference_dataset.py
```

The GitHub workflow performs the first two steps and commits the refreshed inventory, curation splits, summary and identity preference drafts.


## Sana LoRA style pilot preparation — 2026-12-02

The reproducible pilot-preparation script selects a deliberately narrow set:
- 23 manually selected legacy MarperWorld artworks.
- 10 distinct Sana environment concepts from BLOCK-01 only (not the repeated variants from later tournament blocks).
- A deterministic 80/20 validation split grouped by source family.
- Per-image captions and exported train/validation image folders for a future GPU training job.

It explicitly excludes the 23 magenta-background canonical identity references until their backgrounds are safely segmented and reviewed, all 151 rejected V1 images, the 420 unconfirmed chibi-prompt candidates, and all unreviewed V2 outputs. The pilot is style-only; it is not yet a character-identity training set.

Run: `python scripts/prepare_marperworld_sana_lora_dataset.py --export-dir output/marperworld_sana_lora_dataset`

**Important model/training distinction:** the production inference checkpoint is SANA-Sprint 1.6B (SanaSprintPipeline with SCMScheduler). The Hugging Face Diffusers DreamBooth-LoRA example targets the regular SanaPipeline/FlowMatch training path, not the Sprint consistency-distillation objective. The matching SANA-Sprint teacher checkpoint uses SanaPipeline and shares the SanaTransformer2DModel architecture, so a teacher-LoRA is a plausible research pilot, but it must be validated on Sprint inference before adoption. Never label a teacher adapter as a trained Sprint checkpoint without that compatibility test.

The current GitHub-hosted free CPU runner (4 vCPU/16 GB RAM, no GPU) is not a credible training environment for this 1.6B model family. It can curate, prepare and validate the dataset; the actual LoRA update must run on a compatible GPU runner. No weights are changed by the dataset workflow.

The per-image captions are retained in the manifests for audit and future caption-conditioned training. The first 10-step DreamBooth-LoRA smoke pilot deliberately uses one shared MarperWorld style prompt; it does not consume those per-image captions, so this first experiment isolates style adaptation rather than teaching 33 separate identities.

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

Twenty-three are included as positive concept candidates. The Marper fragment is retained as lore reference only: Marper must remain an ambiguous hypothesis, not a visible character/avatar. The first ten sprites have a separate quality audit in `incoming_sprites/AUDIT-10-SPRITES.md`.

All new JPEG originals remain untouched. They are concept art, not yet production-ready sprite files. They require careful magenta-background segmentation, alpha-edge inspection, consistent canvas and foot pivot, and 96/128 px readability tests. Do not apply a naive global magenta removal. Preserve the originals and create derived PNGs only after validating the extraction.

## Existing curation decisions
- 23 root JPEG images were retained as positive references, 9 rejected, 3 held for review.
- Sana-Sprint environment images are candidate positives because their architecture, lighting and palette best express the target direction. They are environment concepts, not automatically sprite/tile-ready.
- Sana character outputs dominated by chibi/mascot proportions were rejected or held out. The seated Monk image remains a review candidate.
- Legacy seed tournament outputs are reference-only due to broad style/domain mismatch.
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

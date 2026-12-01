# MarperWorld curated dataset V1

This is a conservative first-pass visual curation built from the full 1,558-image repository audit.

## Files
- `curation_manifest.jsonl`: one record for every source image, including a reason, review status, exact-duplicate relationship and split.
- `train_candidates.jsonl`: selected positive candidates only, with exact byte-identical copies removed.
- `negative_and_rejects.jsonl`: rejected style examples. Do not mix these into ordinary positive fine-tuning.
- `review_queue.jsonl`: images that need further approval.
- `excluded_and_duplicates.jsonl`: legacy tournament material, external references, derived contact sheets and duplicate copies.
- `curated_dataset_summary.json`: counts and policy.

## Curation decisions
- 23 root JPEG images were retained as positive references, 9 rejected, 3 held for review.
- Sana-Sprint environment images were selected as positive *candidates* because their architecture, lighting and palette best express the target direction. They are environment concept images, not automatically sprite/tile-ready.
- Sana character outputs dominated by chibi/mascot proportions were rejected or held out. The seated Monk image remains a review candidate.
- Legacy seed tournament outputs are reference-only. They show broad style/domain mismatch and inconsistent content despite directory names; they are not silently treated as positive examples.
- External game assets are excluded pending licence verification.
- Exact duplicate files are excluded from training candidates. Near-duplicates remain pending a perceptual-deduplication pass.

## Important
This is not yet a final training-ready dataset. The positive set is a curated starting point, not enough data to justify a fine-tune by itself. Do not start training until the candidate images have a final per-file approval and enough varied, consistent examples exist for each asset category. No preference pairs have been fabricated.

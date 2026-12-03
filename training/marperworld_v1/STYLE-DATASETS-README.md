# MarperWorld — Sana visual-style partitions

These manifests partition the 517 Sana-Sprint assets by their existing contact-sheet curation decisions. They point to source files in `art/sprites/tournament/MARPER-SANA-SPRINT-1.6B/`; image files are not copied or recompressed.

## Partitions

- `sana_style_fit_environment_reference.jsonl`: architecture, scriptorium, cloister and arena images judged compatible with the mature MarperWorld palette and environmental language. These are **environment/style candidates only**, never character-identity positives.
- `sana_style_character_style_mismatch.jsonl`: character-focused outputs whose chibi/mascot treatment or design mismatch conflicts with the mature character direction. Keep isolated as negative/evaluation material; do not train as positive examples.
- `sana_style_object_auxiliary_reference.jsonl`: props, relics, ingredients and paired objects. Preserve for a separate object/artefact dataset; do not discard and do not mix into character training.
- `sana_style_individual_review_holdout.jsonl`: ambiguous, canon-sensitive or special compositions. Hold out until individually reviewed.
- Exact byte-identical duplicates are excluded from these four partitions and remain recorded in `excluded_and_duplicates.jsonl`.

## Review standard

The first pass is based on the existing contact-sheet review and filename-to-prompt mapping, not a claim that every individual variation has passed pixel-level inspection. The next curation pass must inspect each unique image at full resolution for composition, anatomy, silhouette, rendering, palette, background quality, card readability and lore/canon correctness. A good background does not rescue a mismatched character. A useful artefact can be retained in its own dataset even when it is unsuitable as card art.

## Current inventory baseline

The inventory has 517 Sana files across 11 batches of 47. Two batch pairs are byte-identical (BLOCK-01/BLOCK-02 and BLOCK-04/BLOCK-05), removing 94 repeated files and leaving 423 unique images. The current partitions contain 90 environment references, 216 character-style mismatches, 72 object references and 45 review holdouts. The build summary is authoritative if future inventory changes.

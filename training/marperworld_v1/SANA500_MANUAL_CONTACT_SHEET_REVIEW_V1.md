# Sana 1.6B — manual contact-sheet curation (500-image batch)

- Workflow run: https://github.com/orbitalronin94/CINIC-IA/actions/runs/47651241589
- Artifact ID: `15997281788` (500 JPGs, 500 unique prompts, 0 generation failures; Sana Sprint 1.6B, CPU, 512×768, 2 steps).
- Review method: all ten 50-image contact sheets visually inspected by a human-style visual pass at contact-sheet scale.
- Result: **51 shortlist candidates** for full-resolution inspection; **2 explicit rejects**; the remaining 447 images stay unreviewed/holdout.
- Important: shortlist means *candidate only*. None of these 51 is promoted into the positive training set yet. Full-resolution checks, prompt/image match, artefacts, text/watermarks, duplicates and caption quality remain required.

## Shortlist (51)

| IDs | Visual contribution |
|---|---|
| 012, 022, 034 | Creature scale, urban procession, orphanage/city scene |
| 051, 074, 082 | Hunter silhouette, ritual machinery, strong saint portrait |
| 101, 113, 121, 131, 141 | Shipyard, child/witness scene, walking monument, solar chamber, dead-god ritual |
| 152, 166, 174, 181 | Copper furnace, two-kings court, bridge, executioner |
| 191, 194, 211, 217 | Dead-god market, lived-in alley, drowned kingdom |
| 222, 233, 237, 241, 246, 248 | Bell saint, borrowed-shadow house, hunter/prayer interaction |
| 266, 291, 297, 301, 304 | Violet-wound pilgrims, black garden, bellfounder workshop |
| 311, 316, 321, 322, 324, 328 | Ossuary, borrowed-face saint and character portrait variants |
| 331, 334, 338 | Drowned king coronation and water-lit ritual |
| 351, 354, 358 | Black orchard, plague vegetation and garden figures |
| 361, 362, 364, 368 | Belladonna vial scenes and intimate exchanges |
| 381, 382, 384, 388 | Ferryman, boats and flooded urban geography |
| 391, 396, 397 | Dreaming rain-engine and industrial sacred architecture |
| 421, 423, 428 | Wolf beneath cathedral; creature/environment references |
| 431, 434, 438, 441, 444, 448 | Plague-road travelers and Iron Nuns |
| 491, 494, 497 | Reliquary train; strong non-cathedral environment variation |

## Explicit rejects

- `MW16B-262`: visible watermark/signature-like mark at lower left.
- `MW16B-294`: visible pseudo-text/lettering at upper left.

## Curation policy

Keep this batch in a separate review lane. Do not silently add the 51 candidates to the existing 167 positive candidates, do not use the 447 unreviewed files for training, and do not infer identity/style approval from a good contact-sheet thumbnail. Check selected originals at full resolution and run perceptual near-duplicate checks against the existing positive set before promotion.

The batch visibly contains useful new visual families (markets, bridges, drowned districts, plague gardens, belladonna scenes, ferries/boats, beasts, railways), but also substantial repetition of cathedral interiors. Preserve the variety; avoid over-weighting the repeated nave/corridor motif.

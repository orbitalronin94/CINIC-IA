# Iris-3B Turbo — generation and manual contact-sheet audit (2026-12-06)

## Generation status

Workflow: https://github.com/orbitalronin94/CINIC-IA/actions/runs/47651241645

At the latest check, the matrix run is still `in_progress`:
- 7 batch jobs completed with uploadable artifacts (350 images total, IDs MW16B-051 through MW16B-450, with gaps where other jobs are still running).
- 3 jobs remain in progress: batch 0–50, 150–200, and 450–500.
- Several completed batch jobs have a failed generation step but still uploaded partial batch artifacts. Treat only the actual image files present in those artifacts as generated; do not infer 50/50 success from an artifact's existence.

Downloaded and unpacked artifact IDs:
- 15998247652 — batch 50
- 15997818284 — batch 100
- 15991477577 — batch 200
- 15992360351 — batch 250
- 15992435146 — batch 300
- 15995951932 — batch 350
- 15992395086 — batch 400

## Manual contact-sheet observations

All 350 recovered images were assembled into seven contact sheets and visually inspected at thumbnail scale.

### Strong observations
- Palette is consistent with MarperWorld: saturated violet/magenta, cyan stained glass, wet reflective floors and dark silhouettes.
- The generation is heavily biased toward the same cathedral nave / central portal / lone cloaked figure composition. This is a diversity problem, not an automatic quality pass.
- Better deviations include tribunal or banquet tables, kneeling figures, wolf/large beast scenes, character portraits, reliquary machinery and groups in processional spaces.
- Many images are near-variations in composition, lighting and architecture; perceptual duplicate clustering is mandatory before selection.

### Preliminary review lane (not positive training approval)
Retain the existing Iris priority shortlist for full-resolution inspection: 281, 284, 288, 291, 294, 298, 313, 318, 321, 322, 328, 338, 344, 348, 408, 411, 418, 421, 423, 428, 430, 438, 441, 443, 448.
Highest-priority originals remain: 288, 322, 328, 338, 344, 428, 448.

The newly recovered IDs 051–200 are now available for manual review; they are not promoted to positives. The 350 images are candidate/holdout material until individual full-resolution checks, prompt/image match, artefact screening, and near-duplicate comparison against the existing positive set.

## Training decision

Do not add this Iris batch to the 167-image Sana positive set automatically. Iris is a separate generator family and currently over-represents repeated cathedral compositions. Select only a small, diverse subset after full-resolution review; keep the rest as holdout or reject according to individual evidence.

# Iris 3B Turbo — Second 500 Progress Audit (7 Dec 2026)

## Scope reviewed

Eight 50-image batches have published artifacts: 400 images total.

Reviewed in this pass:
- 000–050 — artifact 16055075877
- 100–150 — artifact 16064839706
- 250–300 — artifact 16055052835
- 300–350 — artifact 16062142392
- 450–500 — artifact 16064382979

Previously reviewed:
- 200–250 — artifact 16050209409
- 350–400 — artifact 16052755018
- 400–450 — artifact 16051279388

GitHub Actions run: https://github.com/orbitalronin94/CINIC-IA/actions/runs/47788324243

## Visual findings

The five newly reviewed contact sheets repeat the same structural failure seen in the earlier 150 images:

1. The model repeatedly turns the requested scene into a character lineup, faction roster, or promotional poster.
2. Large pseudo-lettering such as malformed MARPERWORLD/BARPERWORLD titles appears across the top of many images.
3. Characters stand facing the viewer in near-static poses; there is little readable action, physical interaction, or narrative progression.
4. Faction palettes are recognizable (red, blue, cyan, yellow, green), and gothic interiors are often present, but these ingredients do not combine into the requested dense seinen battle illustration.
5. The repeated centered cast and symmetrical cathedral staging produce low compositional diversity.

## Decision

**No positive training candidates identified in the 400 images reviewed so far.**

This is a batch-level contact-sheet triage, not a claim that every individual image is unusable for every purpose. Preserve the source artifacts, but exclude these batches from MarperWorld's positive fine-tuning set unless a later full-resolution review explicitly rescues an individual image.

Do not start fine-tuning from this campaign. The current output does not meet the visual reference standard: dense 2D seinen inkwork, dynamic narrative action, monumental gothic architecture, physically integrated chromatic lighting, and strong composition.

## Remaining work

At the time of this audit, batches 050–100 and 150–200 were still running and had not published artifacts. Audit them when available.

## Recommended next experiment

Do not launch another 500-image campaign with the same prompt architecture. First run a small controlled pilot with:
- no project name, title, logo, card, roster, lineup, or promotional-poster language;
- one coherent location per image;
- one clearly described physical event, not a character showcase;
- two or three characters with explicit positions, movement, contact, and trajectories;
- camera framing that captures the action and environment;
- concise prompt hierarchy: action and blocking, camera, environment, faction/costume, lighting, style;
- stronger explicit 2D seinen inkwork and hand-drawn line treatment.

The pilot must be judged against the user's supplied reference image before scaling.

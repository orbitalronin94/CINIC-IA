# Iris 3B Turbo — second 500 campaign: preliminary visual audit

Date: 2026-12-07  
Workflow run: [47788324243](https://github.com/orbitalronin94/CINIC-IA/actions/runs/47788324243)  
Model: `rupeshs/iris-3b-int8-ov` (Iris 3B Turbo INT8, FastSD CPU / OpenVINO)  
Review scope: 150 generated images from three completed batches: 200–250, 350–400, 400–450.

## Decision

**No image from these three batches is admitted to the positive training set at this stage.** All 150 are excluded from positive/anchor selection pending any later individual rescue review. This is a batch-level rejection for training suitability, not a claim that every file is technically corrupt.

The review used the three batch contact sheets plus a full-resolution inspection of `MW-IRIS3-401.jpg`. Contact sheets are used only for batch triage; they are not sufficient to approve an anchor.

## Findings by batch

| Range | Visual pattern | Main failure | Decision |
|---|---|---|---|
| 200–250 | Mostly orange/copper character groups, repeated frontal hero composition | Looks like a character-select poster or team lineup; weak action; repeated composition; prominent malformed pseudo-typography | Exclude from positives |
| 350–400 | Mostly purple faction variants, repeated central figures in gothic interiors | Palette is more coherent, but scenes still read as static faction portraits/lineups rather than battles; repeated staging and pseudo-text | Exclude from positives |
| 400–450 | High-saturation magenta/yellow/cobalt costumes and bright interiors | Strong chroma, but superhero/team-uniform appearance, static front-facing poses, weak battle choreography and large generated title text | Exclude from positives |

## Full-resolution spot check

`MW-IRIS3-401.jpg` confirms the contact-sheet concern: a large invented “BARPERWORLD” title dominates the top of the image; the central masked character and supporting figures pose frontally; the image reads as a superhero faction poster rather than an in-world battle. The image is technically sharp and saturated, but those qualities do not compensate for the failure of scene intent and visual identity.

## Systemic causes indicated by the prompts and outputs

1. **Brand leakage:** every prompt begins with the literal string `MARPERWORLD / BAROQUE NEON BATTLE SCENE...`. The model turns this into a large title/logo despite the negative instruction against text.
2. **Poster/card framing leakage:** repeated references to a named scene number, central framing and later card crop encourage title-card or character-card layouts.
3. **Character-lineup bias:** prompts repeatedly describe a “character focus”, “supporting cast” and named groups of fighters. The model resolves these as a centered hero with companions, not as a readable action event.
4. **Prompt contradiction:** some generated prompts pair the requested location with a different architectural direction (for example, a broken cathedral nave combined with a vertical archive fortress). This weakens scene specificity.
5. **Overloaded prompt:** long lists of baroque ornament, materials, lore, palette and anatomy compete with the action instruction. The model appears to preserve costume/palette and architecture more reliably than choreography.
6. **Turbo limitation:** the 4-step distilled INT8 model is useful for throughput, but this run demonstrates that prompt length and explicit action wording alone do not guarantee complex battle staging.

## Changes required before another large run

- Remove all literal project names, scene numbers, headings, card language and typography-like phrases from the positive prompt.
- Remove “character focus” and “supporting cast” as the primary scene structure. Start each prompt with one concrete physical event and the camera position that captures it.
- Use one coherent location description only; do not combine unrelated architectural sets.
- Reduce each prompt to a compact hierarchy: action and blocking first, camera second, location third, faction costume and palette fourth, style and rendering last.
- Require at least three distinct action roles (attacker, defender, endangered/rescued subject) with clear spatial positions and trajectories.
- Generate a small diagnostic pilot (e.g. 12–20 images across varied factions and locations) before authorizing another 500-image campaign.
- Evaluate the pilot at full resolution for actual combat readability, hand-drawn 2D identity, physical neon emitters, palette separation, anatomy and absence of text. Do not start fine-tuning from this batch.

## Dataset handling

- Keep the original ZIP artifacts and source images intact for traceability.
- Mark all 150 reviewed images as `reject_training_candidate` in the audit index; do not move or delete the source artifacts.
- Do not copy any of these images into `positive/` or `anchor/`.
- Reassess the remaining campaign batches independently when they finish; do not assume they share the same result, although the prompt-generation defects apply to the whole campaign.

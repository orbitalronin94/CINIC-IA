# MarperWorld Expanded500 — Prompt system

This generation is a new, independent 500-scene pass. It does not replace or overwrite the earlier Color500 outputs.

## Combinatorial design

The matrix contains 10 factions × 10 environment families × 5 narrative variants = 500 unique scene IDs.

Each scene additionally receives deterministic, balanced selections from independent prompt axes:

- 20 adult character archetypes and silhouettes
- 20 actions and micro-conflicts
- 12 lighting schemes
- 10 weather / atmosphere states
- 12 narrative props
- 10 camera and composition patterns
- 10 material palettes
- 10 costume construction patterns

The secondary axes rotate with coprime strides, so their distribution does not simply repeat in lockstep with the faction or location. Every generated record stores the selected axes, prompt, stable seed, and image metadata in its batch manifest.

## Visual direction

- Japanese dark seinen anime, explicitly hand-drawn 2D
- Visible deliberate lineart, varied inking, adult expressive faces, stylized but believable anatomy
- Multi-level cel shading combined with painterly backgrounds and cinematic perspective
- Gothic cyberpunk, sacred decay, brutalist baroque architecture
- Neon is embedded in physical sources: stained glass, machinery, prostheses, water, smoke, textiles and ritual objects
- Distinct faction palette; no global neon filter
- Marper is never represented or confirmed

## Generation

- Model: `Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers`
- Runtime: GitHub Actions Ubuntu CPU runners
- Resolution: 512 × 768 portrait
- Inference: 2 steps, bfloat16, 4 CPU threads
- Ten independent jobs, 50 images each
- Each job uploads its images, contact sheet, manifest, and dependency snapshot as a 30-day Actions artifact

## Quality control

Generation is not acceptance. Images remain unreviewed until inspected. Do not automatically place any image in the positive training set. Prioritize:
1. readable 2D seinen anime language and intentional lineart
2. character/faction identity and palette
3. narrative action and emotional readability
4. distinct environment and composition
5. physical integration of neon and material detail

Reject repetitive hooded silhouettes, generic western fantasy, empty backgrounds, accidental childlike proportions, global color haze, malformed anatomy, text/UI, and any literal depiction of Marper.

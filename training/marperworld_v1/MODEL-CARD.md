# MarperWorld — Model Card

## Identity
- Project/model name: **MarperWorld**
- Purpose: synthetic visual-style generation for game production, especially 2D RPG sprites and environments.
- Base lineage: **Sana-Sprint 1.6B** — `Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers`.
- Adaptation status: dataset and prompt curation in progress; no MarperWorld fine-tuning weights have yet been produced.
- Do not describe this project as trained from scratch or conceal the Sana-Sprint lineage.

## Intended use
- Character and creature concept sprites.
- Enemies, bosses and pure/corrupted variants.
- Game props, weapons, relics, inventory objects and icons.
- 2D RPG environments, arenas, rooms, architecture and modular visual motifs.
- Iterative art-direction exploration and consistent asset families.

## Out of scope for the first model
- Photorealistic general-purpose image generation.
- Generic anime/chibi mascot art.
- UI text rendering or typography-critical assets.
- Claiming production-ready animation consistency before temporal/multi-view tests.

## Visual identity
MarperWorld aims for a synthetic, recognisable visual grammar: mature gothic seinen, decayed sacred architecture, restrained cyberpunk, expressive silhouette design, tactile materials, ink contours, textured cel shading and a tightly controlled palette. It should feel like one authored universe, not a generic style filter.

## Data governance
- Positive: human-selected, canon-compatible and technically useful images.
- Negative: explicit rejects retained for preference training/evaluation only.
- Review: ambiguous images excluded from training.
- External/open-source assets: reference/game-use only unless their licence and intended role are explicitly verified.
- Generated images retain model, prompt, seed, guidance, steps, dimensions and source block.
- Preference pairs should compare the same prompt and category.
- No automatic positive label based on folder name or model provenance.

## Evaluation
Evaluate separately for:
1. visual identity and style consistency;
2. anatomy and character/canon fidelity;
3. silhouette readability at game scale;
4. sprite/background separation and alpha quality;
5. environment composition and playable negative space;
6. object readability and material coherence;
7. prompt adherence and repeatability;
8. preference win rate against the unadapted base.

Loss alone is not a sufficient quality metric. Use fixed prompts, seeds and evaluation sets; report human preference and asset usability.

## Known limitations
- The current prompt and dataset curation are preliminary.
- Existing tournament outputs were generated at two inference steps and should not be mistaken for final quality.
- The full repository image inventory includes generated outputs, contact sheets, external tileset references and legacy experiments; these are not all training examples.
- Fine-tuning method and compatibility with Sana-Sprint must be validated before training.

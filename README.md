# MarperWorld

**MarperWorld** is a synthetic visual-style model for creating coherent game assets: characters, creatures, enemies, props, objects, tiles, sprites and environments.

## Model lineage

MarperWorld is a fine-tune / adaptation of **Sana-Sprint 1.6B** (`Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers`). It is not trained from scratch and does not claim an independent base architecture. The project preserves this provenance while developing its own visual identity, prompts, curated data and evaluation process.

## Artistic objective: synthetic style with a soul

The target is not a generic gothic filter. MarperWorld should learn a coherent visual grammar that feels authored:
- mature gothic seinen fused with restrained cyberpunk and decayed sacred architecture;
- distinctive silhouettes, readable shapes and expressive but proportionate faces;
- tactile ink, parchment, oxidised copper, stone, candlelight and selective neon;
- a consistent palette and controlled contrast;
- strong separation between characters, props, tiles and environments;
- visual storytelling through material, pose, lighting and asymmetry.

The Marper universe is the first style laboratory and reference world. The model's practical purpose is game-asset production, especially 2D RPGs.

## Production categories

1. **Characters and creatures:** full-body designs, readable silhouettes, consistent costume and anatomy.
2. **Enemies and bosses:** shape language, corruption states, encounter variants.
3. **Objects and equipment:** isolated props with clean silhouettes and coherent materials.
4. **Sprites and animation-ready assets:** consistent scale, readable views, controlled backgrounds and transparent exports.
5. **Tiles and environments:** modular architecture, repeatable motifs, playable negative space, coherent lighting.
6. **UI and iconography:** symbols, inventory icons and interface ornament, kept as a separate domain.

## Data policy

- Positive examples are human-selected and canon-compatible.
- Negative examples are retained for preference learning and evaluation; they are never mixed into ordinary positive LoRA training.
- Ambiguous examples stay out of training until reviewed.
- Preference pairs compare the same prompt or a genuinely equivalent brief.
- Preserve source, model, prompt, seed, guidance, steps, dimensions and generation block.
- External/open-source game assets are references or game resources, not automatically Marper style-training data.
- Never label an image visually audited based only on its folder name or prompt.

## Current base and experiments

- Base model: Sana-Sprint 1.6B.
- Inference prototype: Diffusers pipeline on CPU GitHub Actions.
- Earlier Sana experiments and legacy prompt tournaments remain archived as provenance and comparison material.
- Prompt direction V2 removes the accidental chibi / 1:3 proportion instruction and separates character, object and environment language.

## Dataset and audit

See [training/marperworld_v1](training/marperworld_v1/):
- `image_inventory.jsonl`: all repository images with path, provenance, dimensions, format, alpha, hashes and curation label.
- `image_inventory_summary.json`: counts, duplicate hashes and technical issues.
- `contact_sheets/`: visual sheets partitioned by source and category.
- [Preference dataset V1](training/marper_preference_v1/): initial curated positive/negative/review set and pair schema.

Automated inventory is not the same as visual quality approval. The audit explicitly keeps unreviewed assets unreviewed.

## Repository layout

- `training/`: dataset manifests, curation and training preparation.
- `image_benchmarks/`: prompt sets and controlled generation experiments.
- `scripts/`: generation and audit utilities.
- `art/`: source art, generation tournaments and visual references.
- `design/`: Marper world bible, visual direction and game production documentation.
- `game/`: game prototype and external tileset references.

## Naming and provenance

The model/project name is **MarperWorld**. The first generation lineage remains Sana-Sprint 1.6B and must be stated in model cards, releases and technical documentation. Earlier folders named MARPER or Sana remain intact as historical experiment records; no source assets are renamed or discarded just to cosmetically rewrite history.

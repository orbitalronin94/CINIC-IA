# MarperWorld — Model Card

## Identity
- Project/model name: **MarperWorld**.
- Purpose: synthetic visual-style generation for game production, especially 2D RPG characters, props and environments.
- Main scene-generation lineage: **Sana-Sprint 1.6B** — `Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers`.
- Separate adaptation experiment: **Sana-Sprint 0.6B teacher** — `Efficient-Large-Model/Sana_Sprint_0.6B_1024px_teacher_diffusers`.
- The project is not trained from scratch. Preserve and disclose the Sana-Sprint lineage.

## Training status — 2026-12-04
- Curated positive set: **145 unique images**; deterministic stratified split: **115 train / 30 validation**.
- Negative/rejected images in positive training: **0**.
- Canonical identity-reference-only images in this LoRA run: **0**.
- Exact duplicates in the positive set: **0**.
- Sana-Sprint 0.6B BF16 LoRA pilot: **180 optimizer steps completed**; V2: **900 steps completed**; V3 caption-aware training is currently running on GitHub Actions CPU.
- LoRA adapter: `pytorch_lora_weights.safetensors` (6,237,512 bytes); checkpoints at steps 90 and 180 were also saved.
- Training run: [47303463388](https://github.com/orbitalronin94/CINIC-IA/actions/runs/47303463388).
- Downloadable artifact: [marperworld-sana-06b-lora-47303463388](https://github.com/orbitalronin94/CINIC-IA/actions/runs/47303463388).
- This is a **low-step pilot**, not a production-ready model. The adapter's visual effect still requires paired, fixed-seed base-versus-LoRA evaluation; a successful file-existence check is not a quality evaluation.
- The 0.6B adapter is not assumed to be compatible with the 1.6B model.

## Current scene-generation experiment
A separate four-scene prompt collection is maintained at `image_benchmarks/sana_sprint_1_6b/marperworld_scenes_v1.json`. It is independent of the legacy 47-prompt sprite tournament and uses native portrait 2:3 compositions:
1. The Abbey of Four Testimonies.
2. Hades, the King Who Burned His Own Kingdom.
3. The Procession of the Corrupted Saints.
4. The Hunter and the Wooden Child.

The dedicated Sana-Sprint 1.6B CPU workflow generates these four scenes separately. The prompts preserve the canon: Marper is never depicted or personified; the Glosa records but does not explain; contradictions remain unresolved. The hunter's wooden toy is the emotional centre of his daughter's memory, while the sect's practical care remains genuine even as it turns grief into doctrine.

## Intended use
- Character and creature concept art.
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
MarperWorld aims for a synthetic, recognisable visual grammar: mature gothic seinen, decayed sacred architecture, brutalist scale, psychedelic cyberpunk light, expressive silhouettes, tactile materials, ink contours and textured painterly surfaces. Neon is structural, not decorative: toxic magenta, electric cyan and ultraviolet violet must visibly illuminate architecture, anatomy, armour, machinery, stained glass, water, smoke and reflections. Charcoal black, weathered bone, aged parchment and oxidised copper ground the palette; amber is reserved for human memory and fire.

## Data governance
- Positive: human-selected, canon-compatible and technically useful images.
- Negative: explicit rejects retained for preference training/evaluation only; never mixed into ordinary positive diffusion training.
- Review: ambiguous images excluded from training.
- Canonical identity references remain a separate future identity-conditioning stage.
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
8. human preference against the unadapted base.

Loss alone is not a sufficient quality metric. Use fixed prompts, seeds and evaluation sets; report human preference and asset usability.

## Known limitations
- The 0.6B LoRA experiments use 256px training resolution and remain experimental; V2's paired visual check showed only a weak apparent change. V3 is testing per-image captions and is not production-ready until paired evaluation passes.
- The LoRA has not yet passed paired visual evaluation.
- The four-scene 1.6B test is a separate generation experiment, not evidence that the 0.6B LoRA works on 1.6B.
- Existing tournament outputs were generated at two inference steps and should not be mistaken for final quality.
- The full repository image inventory includes generated outputs, contact sheets, external tileset references and legacy experiments; these are not all training examples.

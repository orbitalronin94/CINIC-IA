# MarperWorld — Sana-Sprint 0.6B neon LoRA experiment

## Objective

Create a compact Marper visual-style adapter from pretrained diffusion weights. This is a separate experiment from the existing Sana-Sprint 1.6B tournament and its 1.6B teacher LoRA pilot; neither is overwritten.

The target visual identity is Marper's **neon-gothic cyberpunk dark fantasy** direction: mature seinen atmosphere, painterly semi-realism, natural anatomy, monumental Gothic environments, petroleum/indigo shadows, electric turquoise/cyan, ultraviolet, hot magenta, crimson neon corruption, emerald/acidic lime, incandescent orange and spectral ivory/white-gold accents. Neon must come from motivated architectural and supernatural light sources, not random rainbow grading.

## Base checkpoint

- **Teacher for LoRA training:** \`Efficient-Large-Model/Sana_Sprint_0.6B_1024px_teacher_diffusers\`
- **Student / fast inference reference:** \`Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers\`
- **Size:** 0.6B diffusion-transformer parameters.
- **Resolution family:** 1024px.
- **Training precision:** BF16.
- **License:** Apache-2.0 for the Sana model; Gemma 2 text encoder terms also apply.

The teacher is deliberately used for LoRA training. It is not the final one-step student. The trained adapter must be checked for structural compatibility with the distilled student before claiming that Marper style retains Sprint's 1–4-step inference. If compatibility fails, the adapter remains a teacher-side experiment and needs a supported transfer/distillation stage.

## Dataset V2 — frozen neon style pilot

Reuse the conservative, manually curated pool in \`training/marperworld_v1\`:

- 33 unique images total.
- 26 train / 7 validation.
- 23 manually selected legacy Marper artworks.
- 10 unique environment concepts from Sana-Sprint 1.6B tournament BLOCK-01.
- Repeated tournament blocks, identity-reference JPEGs, hard negatives and unreviewed candidates excluded.

The preparation script exports image files plus \`metadata.jsonl\` with a separate caption for every image. The captions share the neon-gothic style language but distinguish environment concepts from character/lore artwork.

The pinned Diffusers v0.35.2 Sana trainer's ordinary \`--instance_data_dir\` branch does not consume per-image captions. The workflow therefore applies a small, marker-checked patch to that trainer. It filters metadata files out of the image list, validates a one-to-one filename/caption mapping, and repeats captions consistently with the image repeat count. If the upstream code changes and the expected anchors disappear, the patch fails closed.

This is still a small style pilot, not a broad content or character-identity model. The 7-image validation split is never passed to the trainer.

## First run: CPU smoke test

Workflow: \`.github/workflows/train-marper-sana-06b-lora.yml\`

- Manual dispatch only.
- GitHub-hosted CPU runner, 4 threads.
- BF16, 256px, batch 1, gradient checkpointing.
- LoRA rank 8 / alpha 8, learning rate 5e-5.
- 10 steps by default; 20 steps is the largest smoke-test option.
- Output is an Actions artifact, not committed model weights.

**This is a plumbing test, not a meaningful style-training run.** A useful convergence run needs a GPU. Do not treat a successful 10–20-step artifact as a Marper model. The smoke workflow must first be available from the repository's default branch or otherwise dispatched from a supported Actions context.

## Evaluation gate before promotion

1. Preserve the untouched base teacher as the baseline.
2. Generate a fixed prompt/seed suite with base teacher and adapted teacher at the same resolution and sampler settings.
3. Compare style adherence, neon palette, subject fidelity, anatomy, composition, background completeness and prompt obedience—not loss alone.
4. Test the adapter against the distilled 0.6B student and confirm actual 1/2/4-step inference before making a speed claim.
5. Keep the 7-image validation split out of training and use it for qualitative overfit checks.
6. Do not merge adapter weights or replace the 1.6B baseline until the comparison is reviewed.

## Important caveats

- The Sana teacher and Sprint student are different checkpoints; student compatibility is a validation gate, not an assumption.
- The 33-image set is intentionally conservative and too small to claim comprehensive Marper concept coverage.
- The CPU workflow only verifies dependencies, dataset export, caption loading and adapter serialization. It is not a substitute for GPU training or visual evaluation.

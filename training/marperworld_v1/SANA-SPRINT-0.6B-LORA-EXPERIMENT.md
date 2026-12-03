# MarperWorld — Sana-Sprint 0.6B LoRA experiment

## Objective

Create a compact Marper visual-style adapter from pretrained diffusion weights. This is a separate experiment from the existing Sana-Sprint 1.6B tournament and its 1.6B teacher LoRA pilot; neither is overwritten.

## Base checkpoint

- **Teacher:** `Efficient-Large-Model/Sana_Sprint_0.6B_1024px_teacher_diffusers`
- **Student / fast inference reference:** `Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers`
- **Size:** 0.6B diffusion-transformer parameters.
- **Resolution family:** 1024px.
- **Precision:** BF16.
- **License:** Apache-2.0 for the Sana model; Gemma 2 text encoder terms also apply.

The teacher is deliberately used for LoRA training. It is not the final one-step student. The trained adapter must be checked for structural compatibility with the distilled student before claiming that the Marper adapter retains Sprint's 1–4-step inference. If compatibility fails, the adapter remains a teacher-side experiment and needs a supported transfer/distillation stage.

## Dataset V1

Reuse the frozen, conservative style pilot already curated in `training/marperworld_v1`:

- 33 unique images total.
- 26 train / 7 validation.
- 23 manually selected legacy Marper artworks.
- 10 unique environment concepts from Sana-Sprint 1.6B tournament BLOCK-01.
- Repeated tournament blocks, identity-reference JPEGs, hard negatives and unreviewed candidates excluded.

The existing preparation script writes stable train/validation manifests and checks the exact 33-image pool. Validation images are not passed to the trainer.

## First run: CPU smoke test

Workflow: `.github/workflows/train-marper-sana-06b-lora.yml`

- Manual dispatch only.
- GitHub-hosted CPU runner, 4 threads.
- BF16, 256px, batch 1, gradient checkpointing.
- LoRA rank 8 / alpha 8, learning rate 5e-5.
- 10 steps by default; 20 steps is the largest smoke-test option.
- Output is an Actions artifact, not committed model weights.

**This is a plumbing test, not a meaningful style-training run.** A useful convergence run needs a GPU. Do not treat a successful 10–20-step artifact as a Marper model.

## Evaluation gate before promotion

1. Preserve the untouched base model as the baseline.
2. Generate a fixed prompt/seed suite with base teacher and adapted teacher at the same resolution and sampler settings.
3. Compare style adherence, subject fidelity, anatomy, composition, background completeness and prompt obedience—not loss alone.
4. Test the adapter against the distilled 0.6B student and confirm actual 1/2/4-step inference before making a speed claim.
5. Keep the 7-image validation split out of training and use it for qualitative overfit checks.
6. Do not merge adapter weights or replace the 1.6B baseline until the comparison is reviewed.

## Important caveat

The model card describes the 0.6B teacher as a teacher model and the Sprint student as the few-step model. The adapter is trained on the teacher first. Student compatibility is an explicit validation gate, not an assumption.

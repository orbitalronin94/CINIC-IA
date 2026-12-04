# MARPER image model lab — status and next gates

Updated: 2026-12-03

This tracker separates inference baselines, training experiments, and unreviewed candidates. A generated image is not evidence that a model was trained, and a successful smoke test is not a quality result.

| Model line | Role | Verified state | Next gate |
|---|---|---|---|
| Sana-Sprint 0.6B student | Fast 1–4-step inference | Existing 2-step CPU run generated 10 images in 226.7s total, roughly 18s/image at 1024×1024. The prompts asked for magenta cutouts, so the images are not valid full-scene style evidence. | Run the six-image neon full-scene pilot at 768×1152; inspect composition and palette before using any output as training data. |
| Sana-Sprint 0.6B teacher | LoRA training base | Draft PR #2 now contains a frozen 33-image starter set, per-image caption loading and a CPU smoke workflow. The pool predates the full neon V2 palette and needs visual audit before meaningful convergence. No adapter weights have been produced. | Make the smoke workflow available from the default branch, validate the plumbing, then run meaningful training on a GPU. |
| Sana-Sprint 1.6B teacher | Higher-capacity base reference | Text-only pre-train sweep run 47058226832 produced 104 complete images plus 3 partial images. Model revision e0666fd31b8ee49946a1173d65088bf7a14ea87a; 768×512, 20 steps, no adapter, no training. All outputs are unreviewed candidates. | Keep as a baseline only; finish missing batch 2 only if that baseline is still useful, then compare with the neon prompt revision. |
| Sana-Sprint 1.6B teacher LoRA | Larger style-training experiment | A 10-step CPU pilot reached the training step and failed; no validated adapter is established. | Diagnose the actual training failure before repeating. Do not copy its old muted teal/amber caption style into the neon dataset. |
| FLUX.2 Klein 4B Q4 | Quality/architecture comparator, CPU inference | Tournament workflow and frozen Q4 model bundle exist; previous tournament attempts were failed or cancelled. No complete reviewed Marper result is established here. | Resume only as a small, single-seed diagnostic after the generator/runtime is checked. |
| Anima Turbo 1.1 Q4 | Alternative compact CPU inference | Q4 model bundle and persistent server workflow exist; prior tournament attempts were cancelled. | Run one seed and compare actual latency, prompt adherence and image quality before scaling. |
| SDXL-Lightning 4-step INT8 | Fast legacy comparator | Model preparation succeeded; full inference attempts failed or were cancelled. | Low priority until the failure is diagnosed. |
| Counterfeit V2.5 + SD1.5 LCM-LoRA | Legacy fast comparator | CPU tournament attempts failed. | Keep parked unless a specific compatibility or speed question needs it. |

## Current decision

1. Fast iteration: Sana-Sprint 0.6B student. It already demonstrates practical CPU throughput, but its previous prompt suite was wrong for the target artwork.
2. Marper adaptation: Sana-Sprint 0.6B teacher LoRA, with per-image captions and the new neon palette. The 33-image starter pool is not yet a validated neon reference set; audit/replace weak examples first. The current workflow is a plumbing smoke test only; useful training needs GPU time.
3. Quality reference: Sana-Sprint 1.6B teacher, preserving its unadapted outputs as a baseline.
4. Alternative architectures: FLUX.2 Klein and Anima Turbo get one-seed diagnostics, not another 20-seed tournament, until their earlier failures/cancellations are understood.

## Promotion rules

- No generated image enters the positive training set automatically.
- No LoRA is called successful until weights exist and a fixed prompt/seed comparison beats the untouched base on composition, anatomy, environment completeness, palette and prompt adherence.
- No 1–4-step student speed claim until the adapter has been loaded and tested on the actual student checkpoint.
- Preserve model IDs, frozen revisions, seeds, steps, resolution, prompt text and runtime for every candidate.

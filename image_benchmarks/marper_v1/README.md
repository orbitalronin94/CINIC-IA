# Sana-Sprint — Marper image-generation experiment

This is an isolated image-generation experiment. It does not modify the language-model training stack and does not include Android/APK work.

## First batch

- Model: `Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers`
- Pipeline: official Diffusers `SanaSprintPipeline`
- Runtime: GitHub Actions CPU runner, PyTorch CPU, BF16
- Resolution: 1024 × 1024
- Default: 1 inference step; workflow allows 1, 2 or 4
- Prompts: 10 curated assets from Marper's existing visual canon
- Outputs: PNGs, prompt/seed manifest, dependency snapshot and runtime/RAM diagnostics

The first batch intentionally covers two protagonists, corrupted/purified myth variants, props and environments. Marper is not depicted: the campaign's global contradiction rule says Marper never appears or speaks.

## Run

Open **Actions → MARPER — Sana-Sprint 0.6B — first ten images (CPU) → Run workflow**.

The workflow can take a long time on CPU. Published Sana-Sprint latency figures are GPU measurements and are not estimates for this runner. A 6-hour timeout is configured. If it times out, the artifact still contains completed PNGs and an incrementally updated manifest.

## Output

The generated files are uploaded as a GitHub Actions artifact under `output/sana-sprint-marper-v1/`. Model weights are downloaded at runtime and are not committed to the repository.

## Scope boundary

No APK, mobile UI, ONNX conversion, quantization, LoRA or training is included. This experiment validates only the pretrained generation pipeline.

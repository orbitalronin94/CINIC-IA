# MarperWorld — pre-train base-model sweep

This pipeline generates exploratory art candidates with the **unmodified** Sana-Sprint
1.6B teacher. It performs inference only: no LoRA, fine-tuning, optimizer, gradient
updates, or reference-image conditioning.

## Frozen runtime

- Runtime ID: `marperworld-sana-sprint-1.6b-cpu-v1`
- Python 3.11
- PyTorch 2.8.0 CPU / torchvision 0.23.0
- Diffusers, Transformers, Hugging Face Hub and supporting packages are pinned in
  `requirements-marperworld-runtime.txt`.
- `MARPERWORLD — prepare frozen Sana CPU runtime` resolves the model repository to
  an immutable Hugging Face commit, downloads its snapshot once, warms the Actions
  caches, and commits that revision to `runtime_manifest.json`.
- Generation jobs restore the same package and model caches and run offline. The
  caches can be evicted by GitHub; if that happens, the exact pinned snapshot is
  downloaded again, not a different model revision.

## First mass sweep

The first sweep generates **151 JPEGs**: one V3 prompt (variant 1) for every card
001–151. Four independent jobs process 47, 47, 47 and 10 cards. Each job loads Sana
once and reuses it for its entire shard.

Settings: CPU, BF16, 512×768, 20 inference steps, guidance 4.5, deterministic
per-card seed. Outputs are uploaded as four 90-day workflow artifacts:
`MARPERWORLD-PRETRAIN-SWEEP-BATCH-1` through `-4`.

This is deliberately a first pass, not all 3,020 prompt variants. The prompt matrix
contains 20 variants per card; after reviewing the first 151 candidates, additional
variant sweeps can be launched without rebuilding the runtime or downloading the
model again.

## Dataset policy

- All images are text-only base-model candidates. Even cards with original user
  references are not identity-conditioned in this experiment.
- Every output is marked `UNREVIEWED_PRETRAIN_BASELINE_CANDIDATE`.
- None is final art, a canonical design, or an approved positive training example.
- Rejects may later be used for preference/evaluation data, not silently added as
  ordinary diffusion positives.

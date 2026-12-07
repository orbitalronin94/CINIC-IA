# MARPERWORLD — Master dataset

This folder is the canonical index and assembly point for the complete image dataset.

## What is included here

- `artifacts_manifest.json`: all **431 active GitHub Actions artifacts** found in the repository, with IDs, source run, size, classification and exact archive API URL.
- `repository_images.json`: all **2058 image files already tracked in the repository**, with their exact repo paths, blob SHA and size. These remain in their original locations (`art/`, `cards/`, `training/`, etc.) and are indexed here rather than duplicated.
- `dataset_summary.json`: counts and byte totals by artifact class.
- `materialize_dataset.py`: reproducible importer. It downloads image-bearing/review artifacts, validates image files, hashes them, deduplicates by SHA-256 and records provenance in `manifest.jsonl`.
- `positive/`, `negative/`, `review/`, `duplicates/`: split directories for the curated corpus.

## Important storage constraint

The 431 active Actions artifacts total **20.69 GB**. This includes model/checkpoint payloads that are not training images. The repository currently tracks **2058 images** already. Committing several additional GB of generated images directly into ordinary Git history would make the repository unwieldy and may hit GitHub repository/LFS quotas.

Therefore this commit establishes the complete, reproducible dataset folder and catalogues every artifact. The materializer writes additional image candidates from Actions archives into `review/` when run with a GitHub token. The artifact manifest retains exact download provenance; those archives are not falsely represented as already extracted.

## Split policy

- `positive/`: only individually approved, full-resolution reviewed images.
- `negative/`: explicit rejects and poor outputs, kept for audit/preference work, never standard positive training.
- `review/`: unreviewed candidates imported from Actions artifacts.
- `duplicates/`: duplicate copies and their provenance records; canonical image kept once.
- Existing approved data is not automatically reclassified by this import.

## Run the importer

Requires Python 3.10+, Pillow, and `GITHUB_TOKEN` with Actions read access:

```bash
python -m pip install pillow
GITHUB_TOKEN=... python training/marperworld_v1/dataset/materialize_dataset.py
```

By default it downloads all non-model artifact classes (visual/mixed and metadata/review), extracts valid image files only, and writes them under `review/`. The artifact manifest records all 431 artifact sources, including model/checkpoint payloads that are deliberately excluded from the image corpus. Use `--include-model-artifacts` only if you deliberately want to download checkpoints as well; they are not part of the image dataset.

## Current inventory

- visual_or_mixed: 375 artifacts, 5.21 GB
- model_checkpoint: 21 artifacts, 15.19 GB
- metadata_review: 32 artifacts, 0.29 GB
- other: 3 artifacts, 0 GB
- Existing repository image files: 2058

**No image from an unreviewed artifact is promoted to positive training data automatically.**

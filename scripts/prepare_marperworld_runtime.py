#!/usr/bin/env python3
"""Resolve and warm the immutable Sana-Sprint CPU inference runtime."""
from __future__ import annotations

import importlib.metadata
import json
import os
from pathlib import Path

import torch
from huggingface_hub import model_info, snapshot_download

MODEL_ID = "Efficient-Large-Model/SANA_Sprint_1.6B_1024px_teacher_diffusers"
MANIFEST = Path("runtime_manifest.json")
CACHE_DIR = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface"))


def main() -> None:
    info = model_info(MODEL_ID)
    revision = info.sha
    if not revision:
        raise RuntimeError("Hugging Face did not return an immutable model commit SHA")

    snapshot = snapshot_download(
        repo_id=MODEL_ID,
        revision=revision,
        cache_dir=str(CACHE_DIR / "hub"),
    )
    required = ["model_index.json"]
    missing = [name for name in required if not (Path(snapshot) / name).is_file()]
    if missing:
        raise RuntimeError(f"Model snapshot is incomplete: {missing}")

    versions = {}
    for package in ("torch", "torchvision", "diffusers", "transformers",
                    "huggingface-hub", "accelerate", "safetensors"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update({
        "status": "PREPARED",
        "model_revision": revision,
        "snapshot_files": len([p for p in Path(snapshot).rglob("*") if p.is_file()]),
        "verified_model_index": True,
        "installed_versions": versions,
        "torch_bfloat16_available": hasattr(torch, "bfloat16"),
        "training": False,
        "adapter": None,
    })
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {MODEL_ID}@{revision}")
    print(f"Snapshot: {snapshot}")


if __name__ == "__main__":
    main()

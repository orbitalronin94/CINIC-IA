#!/usr/bin/env python3
"""Patch the pinned Diffusers Sana DreamBooth loader to consume local captions.

The upstream v0.35.2 trainer supports per-image captions through its Datasets
path, but its instance_data_dir branch treats every directory entry as an image
and discards captions. Marper's frozen local dataset stays offline/reproducible,
so this narrow, marker-checked patch reads metadata.jsonl from that directory.
"""
from __future__ import annotations

import argparse
from pathlib import Path

OLD_IMAGES = '            instance_images = [Image.open(path) for path in list(Path(instance_data_root).iterdir())]\n            self.custom_instance_prompts = None\n'
NEW_IMAGES = '''            image_paths = sorted(
                path for path in Path(instance_data_root).iterdir()
                if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
            )
            if not image_paths:
                raise ValueError(f"No supported image files found in {instance_data_root}")

            instance_images = [Image.open(path) for path in image_paths]
            metadata_path = Path(instance_data_root) / "metadata.jsonl"
            self.custom_instance_prompts = None
            if metadata_path.is_file():
                import json

                metadata_rows = [
                    json.loads(line)
                    for line in metadata_path.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                prompt_by_name = {}
                for row in metadata_rows:
                    name = row.get("file_name")
                    prompt = row.get("prompt")
                    if not name or not prompt or name in prompt_by_name:
                        raise ValueError(f"Invalid or duplicate caption row in {metadata_path}: {row}")
                    prompt_by_name[name] = prompt
                image_names = [path.name for path in image_paths]
                missing = [name for name in image_names if name not in prompt_by_name]
                extra = sorted(set(prompt_by_name) - set(image_names))
                if missing or extra:
                    raise ValueError(
                        f"Caption/image mismatch in {metadata_path}: missing={missing}, extra={extra}"
                    )
                self.custom_instance_prompts = [prompt_by_name[name] for name in image_names]
'''
OLD_REPEAT = '''        self.instance_images = []
        for img in instance_images:
            self.instance_images.extend(itertools.repeat(img, repeats))
'''
NEW_REPEAT = '''        self.instance_images = []
        for img in instance_images:
            self.instance_images.extend(itertools.repeat(img, repeats))
        if self.custom_instance_prompts is not None:
            self.custom_instance_prompts = [
                caption for caption in self.custom_instance_prompts for _ in range(repeats)
            ]
'''

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("trainer", type=Path)
    args = parser.parse_args()
    path = args.trainer
    source = path.read_text(encoding="utf-8")

    if "MARPER_LOCAL_CAPTIONS_PATCH_V1" in source:
        print("MARPER_LOCAL_CAPTIONS_PATCH_V1 already present")
        return
    if OLD_IMAGES not in source:
        raise SystemExit("Expected upstream image-loader anchor not found; refusing an unsafe patch.")
    if OLD_REPEAT not in source:
        raise SystemExit("Expected upstream repeat-loader anchor not found; refusing an unsafe patch.")

    source = source.replace(OLD_IMAGES, NEW_IMAGES, 1)
    source = source.replace(OLD_REPEAT, NEW_REPEAT, 1)
    source = source.replace(
        'logger = get_logger(__name__)\n',
        'logger = get_logger(__name__)\n\n# MARPER_LOCAL_CAPTIONS_PATCH_V1\n',
        1,
    )
    path.write_text(source, encoding="utf-8")
    print("Applied MARPER_LOCAL_CAPTIONS_PATCH_V1")

if __name__ == "__main__":
    main()

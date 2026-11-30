#!/usr/bin/env python3
"""Validate MARPER production data and exact original asset paths."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "game"


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"ERROR: invalid JSON {path.relative_to(ROOT)}: {exc}")


def main() -> int:
    manifest_path = GAME / "data" / "asset_manifest.json"
    story_path = GAME / "data" / "story" / "prologue.json"
    manifest = load_json(manifest_path)
    story = load_json(story_path)

    assets = manifest.get("assets")
    if not isinstance(assets, list) or not assets:
        raise SystemExit("ERROR: asset manifest must contain a non-empty assets array")

    ids = [asset.get("id") for asset in assets]
    if len(ids) != len(set(ids)) or any(not item for item in ids):
        raise SystemExit("ERROR: asset IDs must be present and unique")

    missing = []
    for asset in assets:
        source = asset.get("source", "")
        source_path = (ROOT / source).resolve()
        if not source.startswith("art/") or ROOT not in source_path.parents:
            raise SystemExit(f"ERROR: asset source must stay under art/: {source!r}")
        if not source_path.is_file():
            missing.append(source)

    if missing:
        print("Missing original assets:")
        for source in missing:
            print(f"  - {source}")
        raise SystemExit(f"ERROR: {len(missing)} asset source(s) not found")

    lines = story.get("lines")
    if story.get("scene_id") != "prologue.cell.wake":
        raise SystemExit("ERROR: unexpected prologue scene ID")
    if not isinstance(lines, list) or len(lines) < 3:
        raise SystemExit("ERROR: prologue must contain the initial narration and two dialogue lines")
    if lines[1].get("text") != "He soñado que soñaba.":
        raise SystemExit("ERROR: canonical Dreamer opening line changed")
    if lines[2].get("text") != "Entonces tú eres el que puede pelear. Yo solo puedo escribir.":
        raise SystemExit("ERROR: canonical Monk opening line changed")

    scene_path = GAME / "scenes" / "main.tscn"
    script_path = GAME / "scripts" / "main.gd"
    if not scene_path.is_file() or not script_path.is_file():
        raise SystemExit("ERROR: main scene or its script is missing")

    print(f"OK: {len(assets)} manifest assets exist at their exact original paths.")
    print(f"OK: prologue scene {story['scene_id']} contains {len(lines)} opening lines.")
    print("OK: main scene and GDScript entrypoint exist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

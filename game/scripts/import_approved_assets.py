#!/usr/bin/env python3
"""Copy only explicitly approved art from /art into the Godot project."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "game"
MANIFEST = GAME / "data" / "asset_manifest.json"
DESTINATIONS = {
    "background": GAME / "assets" / "imported" / "backgrounds",
    "character": GAME / "assets" / "imported" / "characters",
    "encounter_character": GAME / "assets" / "imported" / "encounters",
    "creature": GAME / "assets" / "imported" / "creatures",
}


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    copied: list[str] = []
    skipped = 0

    for asset in assets:
        if asset.get("status") != "approved":
            skipped += 1
            continue

        asset_type = asset.get("type")
        if asset_type not in DESTINATIONS:
            raise SystemExit(f"Unsupported asset type for {asset.get('id')}: {asset_type!r}")

        source = (ROOT / asset["source"]).resolve()
        if ROOT not in source.parents or not source.is_file():
            raise SystemExit(f"Unsafe or missing source for {asset.get('id')}: {asset['source']}")

        destination_dir = DESTINATIONS[asset_type]
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination = destination_dir / source.name
        shutil.copy2(source, destination)
        copied.append(destination.relative_to(GAME).as_posix())

    index_path = GAME / "assets" / "imported" / "import-index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(
        json.dumps({"schema_version": 1, "copied": sorted(copied)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Imported {len(copied)} approved asset(s); skipped {skipped} pending asset(s).")
    print(f"Import index: {index_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

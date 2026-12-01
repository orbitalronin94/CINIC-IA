#!/usr/bin/env python3
"""Convert Kenney's sample indoor TMX into a compact, engine-neutral JSON map."""
from __future__ import annotations

import base64
import json
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMX = ROOT / "game/assets/tilesets/kenney_roguelike_rpg_pack/source/Map/sample_indoor.tmx"
OUT = ROOT / "game/data/maps/monastery_kenney_indoor.json"
GID_MASK = 0x1FFFFFFF


def read_layer(layer: ET.Element, width: int, height: int) -> list[int]:
    data = layer.find("data")
    if data is None or data.attrib.get("encoding") != "base64":
        raise ValueError(f"Unsupported TMX data encoding in {layer.attrib.get('name')}")
    encoded = "".join((data.text or "").split())
    raw = base64.b64decode(encoded)
    if data.attrib.get("compression") == "zlib":
        raw = zlib.decompress(raw)
    elif data.attrib.get("compression"):
        raise ValueError(f"Unsupported compression: {data.attrib['compression']}")
    expected = width * height * 4
    if len(raw) != expected:
        raise ValueError(f"Layer {layer.attrib.get('name')} has {len(raw)} bytes; expected {expected}")
    return list(struct.unpack(f"<{width * height}I", raw))


def main() -> None:
    if not TMX.exists():
        raise SystemExit(f"Missing imported TMX: {TMX}")
    root = ET.parse(TMX).getroot()
    width, height = int(root.attrib["width"]), int(root.attrib["height"])
    tile_width, tile_height = int(root.attrib["tilewidth"]), int(root.attrib["tileheight"])
    tileset = root.find("tileset")
    if tileset is None:
        raise SystemExit("TMX has no embedded tileset")
    columns = (968 + 1) // 17
    layers = []
    occupied: list[tuple[int, int]] = []
    for layer in root.findall("layer"):
        values = read_layer(layer, width, height)
        gids = [value & GID_MASK for value in values]
        layers.append({"name": layer.attrib["name"], "gids": gids})
        occupied.extend((i % width, i // width) for i, gid in enumerate(gids) if gid)
    if not occupied:
        raise SystemExit("TMX has no occupied cells")

    min_x = max(0, min(x for x, _ in occupied) - 1)
    min_y = max(0, min(y for _, y in occupied) - 1)
    max_x = min(width - 1, max(x for x, _ in occupied) + 1)
    max_y = min(height - 1, max(y for _, y in occupied) + 1)
    crop_w, crop_h = max_x - min_x + 1, max_y - min_y + 1

    cropped_layers = []
    for layer in layers:
        cropped = []
        for y in range(min_y, max_y + 1):
            row = layer["gids"][y * width + min_x:y * width + max_x + 1]
            # TMX GIDs are 1-based; atlas IDs in Godot are zero-based. Preserve 0 as empty.
            cropped.extend((gid - 1) if gid else -1 for gid in row)
        cropped_layers.append({"name": layer["name"], "tiles": cropped})

    floor = next((x["tiles"] for x in cropped_layers if x["name"].lower() in ("floor", "ground/terrain")), None)
    objects = next((x["tiles"] for x in cropped_layers if x["name"].lower() == "objects"), None)
    spawn = None
    if floor is not None:
        candidates = []
        for i, tile_id in enumerate(floor):
            if tile_id >= 0 and (objects is None or objects[i] < 0):
                x, y = i % crop_w, i // crop_w
                candidates.append((abs(x - crop_w / 2) + abs(y - crop_h / 2), x, y))
        if candidates:
            _, sx, sy = min(candidates)
            spawn = [sx, sy]

    payload = {
        "schema_version": 1,
        "map_id": "monastery.kenney.indoor.prototype",
        "source": "Kenney Roguelike/RPG Pack — sample_indoor.tmx",
        "license": "CC0-1.0",
        "tile_size": [tile_width, tile_height],
        "atlas": {
            "texture": "res://assets/tilesets/kenney_roguelike_rpg_pack/source/Spritesheet/roguelikeSheet_transparent.png",
            "columns": columns,
            "rows": 31,
            "spacing": 1,
            "margin": 0
        },
        "source_crop": {"x": min_x, "y": min_y, "width": crop_w, "height": crop_h},
        "width": crop_w,
        "height": crop_h,
        "spawn": spawn,
        "layers": cropped_layers,
        "notes": "Imported sample map used as a temporary environmental layout. MARPER story locations and final collision design remain subject to review."
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Generated {OUT.relative_to(ROOT)}: {crop_w}x{crop_h}, crop=({min_x},{min_y}), spawn={spawn}")
    for layer in cropped_layers:
        print(f"  {layer['name']}: {sum(v >= 0 for v in layer['tiles'])} occupied cells")


if __name__ == "__main__":
    main()

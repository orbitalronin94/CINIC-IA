#!/usr/bin/env python3
"""Create alpha PNG copies of character JPEGs by removing edge-connected flat backgrounds.

Original JPEGs are never modified. The matte is inferred from border-connected
magenta/pink, near-white and near-black regions, so white hair/clothing inside
the silhouette is preserved unless it is physically connected to the canvas edge.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image
import cv2

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "art"
DEST = ROOT / "art" / "sprites" / "characters-transparent"
NAMES = [
    "AmaterasuPura", "FenrirCorrupto", "FenrirPuro",
    "HadesyPerséfoneCorruptos", "HadesyPerséfonePuros", "IsisPura",
    "IzanagieIzanamiCorruptos", "MaatPura", "Monje",
    "OrfeoCorrupto", "OrfeoPuro", "OsirisCorrupto", "OsirisPuro",
    "PrometeoCorrupto", "PrometeoPuro", "Soñador",
    "ThorCorrupto", "ThorPuro", "TsukuyomiCorrupto", "TsukuyomiPuro",
]

def eligible_background(rgb):
    r, g, b = [rgb[..., i].astype(np.int16) for i in range(3)]
    # Broad magenta/pink chroma-key range, tolerant of JPEG compression.
    magenta = (r > 85) & (b > 65) & (g < 165) & ((np.minimum(r, b) - g) > 30)
    # White margins around a few framed generations.
    white = (r > 226) & (g > 226) & (b > 226) & ((np.maximum.reduce([r,g,b]) - np.minimum.reduce([r,g,b])) < 38)
    # A few assets have black pillar-box bars at the canvas edge.
    black = (r < 16) & (g < 16) & (b < 16)
    return magenta | white | black, {"magenta": magenta, "white": white, "black": black}

def border_connected(mask):
    count, labels = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)
    if count <= 1:
        return np.zeros(mask.shape, dtype=bool)
    edge_labels = np.unique(np.concatenate([labels[0], labels[-1], labels[:,0], labels[:,-1]]))
    edge_labels = edge_labels[edge_labels != 0]
    return np.isin(labels, edge_labels)

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    report = []
    for stem in NAMES:
        src = SOURCE / f"{stem}.jpeg"
        if not src.exists():
            src = SOURCE / f"{stem}.jpg"
        if not src.exists():
            raise FileNotFoundError(src)
        im = Image.open(src).convert("RGB")
        rgb = np.asarray(im)
        eligible, classes = eligible_background(rgb)
        bg = border_connected(eligible)
        # Grow the matte by one pixel to suppress the JPEG magenta fringe.
        bg = cv2.dilate(bg.astype(np.uint8), np.ones((3,3), np.uint8), iterations=1).astype(bool)
        rgba = np.dstack([rgb, np.where(bg, 0, 255).astype(np.uint8)])
        out = DEST / f"{stem}.png"
        Image.fromarray(rgba, "RGBA").save(out, optimize=True)
        report.append({
            "source": str(src.relative_to(ROOT)),
            "output": str(out.relative_to(ROOT)),
            "width": im.width,
            "height": im.height,
            "removed_percent": round(float(bg.mean() * 100), 2),
            "magenta_pixels": int((classes["magenta"] & bg).sum()),
            "white_pixels": int((classes["white"] & bg).sum()),
            "black_pixels": int((classes["black"] & bg).sum()),
            "alpha_pixels": int(bg.sum()),
        })
        print(f"{stem}: {im.width}x{im.height}, removed={bg.mean()*100:.1f}%")
    (DEST / "conversion-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(report)} transparent PNG copies in {DEST}")

if __name__ == "__main__":
    main()

# Trigger conversion workflow after review of all 20 source sprites.

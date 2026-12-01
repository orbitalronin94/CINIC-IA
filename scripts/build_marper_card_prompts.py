#!/usr/bin/env python3
"""Build reproducible full-background Marper card prompts from the canonical catalog."""
from __future__ import annotations
import json, re, unicodedata
from pathlib import Path

CATALOGS = [Path("game/cards/MARPER-80-CARD-CATALOG-V0.1.md"), Path("game/cards/MARPER-151-EXPANSION-081-151-V0.1.md")]
OUT = Path("image_benchmarks/marper_cards")
BATCH_SIZE = 47
BASE = (
    "MARPERWORLD premium narrative card illustration, vertical portrait composition 2:3. "
    "Mature dark gothic seinen fantasy, restrained cyberpunk relic technology, cinematic "
    "environment storytelling, hand-drawn irregular ink contours, textured cel shading, "
    "tactile painterly finish. Strict palette: ink black #0a0a0f, bone #e8d5a3, parchment "
    "#c9b896, oxidised copper #c47b3a, blood red #8a2f2f, teal #00e5c7, restrained "
    "corrupted violet #3a1a5a, gold #d9a441 and candle orange #ff8c2e. "
    "Compose as a complete full-bleed illustration: foreground framing details, a readable "
    "focal subject, a distinct middle distance, and a deep atmospheric background. "
    "The environment must be richly designed and narratively specific, not a flat backdrop. "
    "Use motivated chiaroscuro, layered weather/particles where appropriate, believable "
    "architecture and material detail. Strong silhouette and clear visual hierarchy at "
    "small card size. No card frame, no text, no typography, no letters, no UI, no logo, "
    "no watermark, no magenta background. Avoid chibi, kawaii, mascot proportions, "
    "generic anime school aesthetics, glossy 3D, photorealism, generic fantasy stock art, "
    "random neon clutter and excessive purple fog. "
)
def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")
def main():
    text = CATALOG.read_text(encoding="utf-8")
    cards = []
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| #"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) != 6:
            continue
        number = re.match(r"\d+", cols[0])
        if not number:
            continue
        n = int(number.group())
        name = cols[1].replace("**","").strip()
        family, region, lore, background = cols[2:]
        special = ""
        if name.startswith("Izanagi e Izanami") or name.startswith("Izanagi e Izanami:"):
            special = " This is a non-playable narrative departure/event illustration, not an invocable character or combat card."
        if name == "El Sueño Mayor":
            special += " Suggest cosmic scale only through impossible architecture and light; never depict Marper as a humanoid, face, avatar or identifiable body."
        if "Ragnarök" in name or "Ragnarok" in name:
            special += " Depict the omen or landscape of the event, never personify Ragnarök as a boss monster."
        prompt = (
            BASE + f"CARD SUBJECT: {name}. FAMILY: {family}. REGION: {region}. "
            f"NARRATIVE IDENTITY: {lore} "
            f"MANDATORY ENVIRONMENT AND COMPOSITION: {background} "
            "Keep the subject and setting integrated into one coherent cinematic scene. "
            "The setting should occupy substantial image area and carry story clues. "
            "Do not add written words, runes that resemble readable text, labels or card UI."
            + special
        )
        cards.append({
            "id": f"{n:03d}_{slug(name)}", "name": name, "category": family,
            "region": region, "seed": 20271201 + n * 1009,
            "prompt": prompt, "catalog_number": n,
            "prompt_revision": "MARPER-CARD-FULL-BG-V1"
        })
    if len(cards) != 80:
        raise SystemExit(f"Expected 80 catalog rows, found {len(cards)}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"prompts_master.json").write_text(json.dumps(cards,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for start in range(0,len(cards),BATCH_SIZE):
        batch = cards[start:start+BATCH_SIZE]
        index = start//BATCH_SIZE + 1
        (OUT/f"prompts_batch_{index:02d}.json").write_text(json.dumps(batch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    manifest = {
        "catalog_sources": [str(x) for x in CATALOGS], "catalog_cards": len(cards),
        "batch_size": BATCH_SIZE, "batches": (len(cards)+BATCH_SIZE-1)//BATCH_SIZE,
        "batch_files": [f"prompts_batch_{i:02d}.json" for i in range(1,(len(cards)+BATCH_SIZE-1)//BATCH_SIZE+1)],
        "seed_policy": "fixed per card across all 20 blocks; guidance scale varies by block",
        "image_policy": "full-background vertical card art; no sprite chroma-key backgrounds",
        "status": "prompt_generation_only_not_image_approval"
    }
    (OUT/"prompt_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False))
if __name__ == "__main__":
    main()    if len(cards) != 80:
        raise SystemExit(f"Expected 80 catalog rows, found {len(cards)}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"prompts_master.json").write_text(json.dumps(cards,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for start in range(0,len(cards),BATCH_SIZE):
        batch = cards[start:start+BATCH_SIZE]
        index = start//BATCH_SIZE + 1
        (OUT/f"prompts_batch_{index:02d}.json").write_text(json.dumps(batch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    manifest = {
        "catalog_source": str(CATALOG), "catalog_cards": len(cards),
        "batch_size": BATCH_SIZE, "batches": (len(cards)+BATCH_SIZE-1)//BATCH_SIZE,
        "batch_files": [f"prompts_batch_{i:02d}.json" for i in range(1,(len(cards)+BATCH_SIZE-1)//BATCH_SIZE+1)],
        "seed_policy": "fixed per card across all 20 blocks; guidance scale varies by block",
        "image_policy": "full-background vertical card art; no sprite chroma-key backgrounds",
        "status": "prompt_generation_only_not_image_approval"
    }
    (OUT/"prompt_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False))
if __name__ == "__main__":
    main()

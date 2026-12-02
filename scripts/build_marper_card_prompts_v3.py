#!/usr/bin/env python3
"""Build identity-first MARPER-CARD-ART-V3 prompts and an 8-card reference pilot.

This script only builds prompt data. It never launches image generation. The pilot
is gated on a reference-conditioned generator that actually consumes each source
image; text-only Sana prompts must not be used for identity-bearing cards.
"""
from __future__ import annotations
import json
import re
import unicodedata
from pathlib import Path

CATALOGS = [
    Path("game/cards/MARPER-80-CARD-CATALOG-V0.1.md"),
    Path("game/cards/MARPER-151-EXPANSION-081-151-V0.1.md"),
]
OUT = Path("image_benchmarks/marper_cards_v3")
BATCH_SIZE = 47
REVISION = "MARPER-CARD-ART-V3"
PILOT_IDS = ["001", "003", "005", "007", "017", "018", "043", "045"]
PILOT_VARIANTS = [1, 5, 10, 15, 20]

# The style direction is distilled from the existing Marper catalogue's art rules:
# mature dark seinen, monastic/Victorian decay, tactile materials, irregular ink,
# textured cel shading and restrained painterly highlights. It is not a claim that
# the generator has seen the reference sprites.
STYLE_BIBLE = (
    "MARPERWORLD ART DIRECTION: mature dark seinen gothic illustration with "
    "monastic and decayed Victorian visual language; hand-drawn irregular ink "
    "contours with deliberate line-weight variation; textured cel shading under "
    "restrained painterly edge highlights; tactile, visibly worked surfaces rather "
    "than smooth digital gradients. Materials must read distinctly: weathered "
    "parchment, black and salt-stained stone, oxidised copper, dark iron, bone, "
    "cracked stained glass, old wood, wax, wet cloth and living ink. Restrained "
    "palette: ink black and charcoal, parchment bone, muted copper, candle amber, "
    "deep teal, weathered blood red and small controlled notes of corrupted violet. "
    "Chiaroscuro motivated by visible lamps, candles, fire, moonlight or storm light. "
    "Atmosphere melancholic, uncanny, ancient and narrative-rich, never glossy, "
    "cute, clean sci-fi or generic high-fantasy stock art."
)
FORMAT_RULES = (
    "Vertical 2:3 standalone full-bleed painted key art. The scene continues "
    "naturally to all four edges. No card frame, border, inset panel, title plate, "
    "typography, readable or pseudo-readable writing, UI, logo or watermark. "
    "No isolated magenta backdrop. Keep a strong, immediately readable focal "
    "silhouette while preserving environmental depth and uncluttered staging."
)
DEPTH_RULES = (
    "Build an intentional three-plane composition: a meaningful foreground with "
    "near-camera material detail, a middle-ground that stages the subject and its "
    "action, and a deep background with legible architecture, geography, weather "
    "and atmospheric perspective. The environment is an active part of the story, "
    "not a blurred wallpaper. The subject remains the visual priority and must not "
    "be hidden by props, fog, particles or architecture."
)
NEGATIVE = (
    "Avoid chibi, kawaii, mascot proportions, childlike redesigns, generic anime "
    "school styling, glossy 3D, photorealism, plastic surfaces, sci-fi power armour, "
    "random neon, pink/magenta skies, purple fog filling the frame, generic castle "
    "backdrops, floating decorative runes, illegible fake text, collage layouts, "
    "character redesign, species changes, extra limbs, duplicate subjects and "
    "unmotivated visual clutter."
)
CAMERAS = [
    "Wide environmental composition: subject occupies roughly one third of the frame; the named location and its depth carry the narrative.",
    "Medium three-quarter composition: face, anatomy, costume and signature props are clearly readable; the environment remains richly visible around the silhouette.",
    "Low viewpoint: subject gains scale against the specific architecture or landscape; retain clear anatomy and a readable horizon/deep background.",
    "Natural side or three-quarter profile framed by a foreground architectural or organic element; never obscure the defining silhouette.",
    "Layered diagonal composition leading the eye from a meaningful foreground clue through the subject into a distant narrative landmark.",
]
LIGHTS = [
    "Warm candle amber and oxidised copper highlights against deep teal and charcoal shadows.",
    "Cold moonlit teal with bone-coloured edge light and near-black architectural shadows.",
    "Storm-break daylight in muted parchment, weathered stone and copper, with controlled chiaroscuro.",
    "Restrained ember-red practical light reflected on wet dark surfaces, balanced by cool teal ambient shadow.",
]
FAMILY_RULES = {
    "personaje": "A specific human character, not a generic warrior: preserve age, face, body proportions, clothing, signature object and emotional bearing described by the catalogue and canonical reference.",
    "criatura": "A clearly nonhuman creature with species-correct anatomy and a distinctive readable silhouette. Never humanise it into a warrior or armoured humanoid.",
    "enemigo": "A specific antagonist whose threat and identity come from the described concept, materials and staging; do not default to a generic armoured knight.",
    "entidades_miticas": "A mythic entity or symbolic presence whose form expresses the exact mythic concept; do not turn every myth into a humanoid boss.",
    "entidad mítica": "A mythic entity or symbolic presence whose form expresses the exact mythic concept; do not turn every myth into a humanoid boss.",
    "lugar": "The location itself is the protagonist. No large foreground character; let architecture, geography, weather and spatial impossibility tell the story.",
    "reliquia": "The named relic is the clear focal object at believable scale, embedded in the place and ritual that give it meaning.",
    "anomalía": "The anomaly and its physical effect on the surrounding world dominate the composition; show cause, consequence and scale.",
    "sueño": "A coherent surreal environment with one precise visual metaphor and consistent spatial logic, not a random fantasy collage.",
    "acontecimiento": "Show the event unfolding across the environment. Do not personify an event as a collectible boss or single humanoid.",
}
# Only cards with a real user-authored image can enter the first identity pilot.
# Paths point to the immutable source pool, never to V1 rejected generations.
CANONICAL_REFERENCES = {
    "001": ("El Escriba Ciego", "training/marperworld_v1/incoming_sprites/01_personajes/el_escriba_ciego.jpeg"),
    "002": ("Monje del Glosario", "training/marperworld_v1/incoming_sprites/01_personajes/monje_del_glosario.jpeg"),
    "003": ("Caballera de la Herejía", "training/marperworld_v1/incoming_sprites/01_personajes/caballera_de_la_herejia.jpeg"),
    "004": ("Peregrino de las Cenizas", "training/marperworld_v1/incoming_sprites/01_personajes/peregrino_de_las_cenizas.jpeg"),
    "005": ("Médica del Silencio", "training/marperworld_v1/incoming_sprites/01_personajes/medica_del_silencio.jpeg"),
    "006": ("Viuda del Campanario", "training/marperworld_v1/incoming_sprites/01_personajes/viuda_del_campanario.jpeg"),
    "007": ("Astrónomo Hereje", "training/marperworld_v1/incoming_sprites/01_personajes/astronomo_hereje.jpeg"),
    "008": ("Heredera de la Máscara", "training/marperworld_v1/incoming_sprites/01_personajes/heredera_de_la_mascara.jpeg"),
    "017": ("Gárgola del Campanario", "training/marperworld_v1/incoming_sprites/02_criaturas/gargola_del_campanario.jpeg"),
    "018": ("Fenrir Corrupto", "training/marperworld_v1/incoming_sprites/02_criaturas/fenrir_corrupto.jpeg"),
    "019": ("Devorador de Escrituras", "training/marperworld_v1/incoming_sprites/02_criaturas/devorador_de_escrituras.jpeg"),
    "020": ("Ciervo de las Cenizas", "training/marperworld_v1/incoming_sprites/02_criaturas/ciervo_de_las_cenizas.jpeg"),
    "021": ("Mariposa de Vidrio", "training/marperworld_v1/incoming_sprites/02_criaturas/mariposa_de_vidrio.jpeg"),
    "022": ("Gemelo de Tinta", "training/marperworld_v1/incoming_sprites/02_criaturas/gemelo_de_tinta.jpeg"),
    "031": ("Santo Hueco", "training/marperworld_v1/incoming_sprites/03_enemigos/santo_hueco.jpeg"),
    "032": ("Novicia sin Rostro", "training/marperworld_v1/incoming_sprites/03_enemigos/novicia_sin_rostro.jpeg"),
    "033": ("Portador de la Campana", "training/marperworld_v1/incoming_sprites/03_enemigos/portador_de_la_campana.jpeg"),
    "034": ("Caballero de la Fe Rota", "training/marperworld_v1/incoming_sprites/03_enemigos/caballero_de_la_fe_rota.jpeg"),
    "035": ("Monja de las Agujas", "training/marperworld_v1/incoming_sprites/03_enemigos/monja_de_las_agujas.jpeg"),
    "036": ("Soldado de la Abadía", "training/marperworld_v1/incoming_sprites/03_enemigos/soldado_de_la_abadia.jpeg"),
    "043": ("Prometeo Corrupto", "training/marperworld_v1/incoming_sprites/04_miticos_especiales/prometeo_corrupto.jpeg"),
    "045": ("Maat, Balanza Viviente", "training/marperworld_v1/incoming_sprites/04_miticos_especiales/maat_balanzaviviente.jpeg"),
    "046": ("Orfeo, Último Músico", "training/marperworld_v1/incoming_sprites/04_miticos_especiales/orfeo_ultimo_musico.jpeg"),
}
# Eight pilot cards deliberately span human, creature, enemy and mythic identities.
# 001/003/005/007 + 017/018 + 043/045.
PILOT_IDS = ["001", "003", "005", "007", "017", "018", "043", "045"]

def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")

def parse_catalog(path: Path) -> list[dict]:
    cards = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| #"):
            continue
        cols = [part.strip() for part in line.strip("|").split("|")]
        if len(cols) != 6:
            continue
        match = re.match(r"\d+", cols[0])
        if not match:
            continue
        number = int(match.group())
        cards.append({
            "number": number, "name": cols[1].replace("**", "").strip(),
            "family": cols[2], "region": cols[3], "lore": cols[4],
            "environment": cols[5],
        })
    return cards

def make_prompt(card: dict, variant: int) -> dict:
    card_id = f"{card['number']:03d}"
    family = card["family"].strip().lower()
    family_rule = FAMILY_RULES.get(family, "Depict the named concept faithfully; do not force it into a humanoid character.")
    ref = CANONICAL_REFERENCES.get(card_id)
    identity_gate = (
        "IDENTITY LOCK: use the supplied canonical source image as an actual visual conditioning reference. "
        "Preserve its recognisable face/head, silhouette, body proportions, anatomy, costume, materials, "
        "signature props, palette and exact pure/corrupt state. The reference controls character design; "
        "the written lore and environment control staging and background. Change the scene, not the identity. "
        "If the generation system cannot ingest this source image, abort this card rather than falling back "
        "to text-only generation."
        if ref else
        "DESIGN STATUS: no canonical user-approved image is registered for this card. This prompt is a "
        "visual development brief only; do not generate or approve final character art until a design sheet "
        "is approved and registered."
    )
    camera = CAMERAS[(variant - 1) % len(CAMERAS)]
    light = LIGHTS[((variant - 1) // len(CAMERAS)) % len(LIGHTS)]
    return {
        "variant": variant,
        "camera": camera,
        "lighting": light,
        "prompt": " ".join([
            FORMAT_RULES, STYLE_BIBLE, DEPTH_RULES,
            f"CARD {card_id}: {card['name']}. FAMILY: {card['family']}. REGION: {card['region']}.",
            f"IDENTITY AND SUBJECT RULE: {family_rule}",
            identity_gate,
            f"NARRATIVE: {card['lore']}",
            f"MANDATORY UNIQUE ENVIRONMENT: {card['environment']}",
            f"COMPOSITION: {camera}",
            f"LIGHTING: {light}",
            "The named environment must be recognisable from its architecture, geography and story clues; "
            "do not replace it with a generic castle, fog bank or abstract backdrop. Keep the subject's "
            "defining features unobstructed. " + NEGATIVE,
        ]),
    }

def main() -> None:
    cards = parse_catalog(CATALOGS[0]) + parse_catalog(CATALOGS[1])
    cards.sort(key=lambda item: item["number"])
    if len(cards) != 151 or [item["number"] for item in cards] != list(range(1, 152)):
        raise SystemExit("Catalog must contain IDs 001–151 exactly once")
    OUT.mkdir(parents=True, exist_ok=True)
    built = []
    for card in cards:
        card_id = f"{card['number']:03d}"
        ref = CANONICAL_REFERENCES.get(card_id)
        variants = [make_prompt(card, i) for i in range(1, 21)]
        built.append({
            "id": f"{card_id}_{slug(card['name'])}",
            "card_id": card_id, "name": card["name"], "category": card["family"],
            "region": card["region"], "lore": card["lore"], "environment": card["environment"],
            "seed": 20271201 + card["number"] * 1009,
            "prompt_revision": REVISION,
            "reference_image": ref[1] if ref else None,
            "reference_status": "canonical_source_registered" if ref else "design_not_yet_established",
            "generation_status": "reference_conditioned_pilot_only" if card_id in PILOT_IDS else "prompt_draft_not_approved",
            "prompt_variants": variants,
        })
    (OUT / "prompts_master.json").write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    batches = []
    for start in range(0, len(built), BATCH_SIZE):
        batch_number = start // BATCH_SIZE + 1
        filename = f"prompts_batch_{batch_number:02d}.json"
        (OUT / filename).write_text(json.dumps(built[start:start+BATCH_SIZE], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        batches.append({"file": filename, "cards": len(built[start:start+BATCH_SIZE])})
    pilot = []
    for card in built:
        if card["card_id"] not in PILOT_IDS:
            continue
        pilot.append({
            **{key: card[key] for key in ("id", "card_id", "name", "category", "region", "environment", "seed", "reference_image", "reference_status")},
            "generation_status": "BLOCKED_UNTIL_REFERENCE_CONDITIONED_GENERATOR",
            "variants": [item for item in card["prompt_variants"] if item["variant"] in PILOT_VARIANTS],
        })
    (OUT / "pilot_8_reference_conditioned.json").write_text(json.dumps(pilot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "revision": REVISION, "cards": 151, "variants_per_card": 20,
        "pilot_cards": PILOT_IDS, "pilot_variants_per_card": PILOT_VARIANTS,
        "pilot_candidate_count": len(pilot) * len(PILOT_VARIANTS),
        "canonical_reference_cards": sorted(CANONICAL_REFERENCES),
        "unreferenced_cards_are_prompt_drafts_only": True,
        "generation_enabled": False,
        "generation_gate": "Require an image-conditioned pipeline that consumes reference_image; text-only fallback forbidden.",
        "batches": batches,
        "status": "PROMPTS_BUILT_PILOT_BLOCKED_PENDING_REFERENCE_CONDITIONING",
    }
    (OUT / "prompt_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False))

if __name__ == "__main__":
    main()

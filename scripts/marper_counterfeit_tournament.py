#!/usr/bin/env python3
from __future__ import annotations
import json, os, sys, time
from pathlib import Path
from typing import Dict, List
from PIL import Image, ImageDraw

BLOCK = int(os.environ.get("SEED_BLOCK", "1"))
BLOCK_NAME = f"MARPER-SEED-{BLOCK:02d}"
BASE_SEED = 20261130 + BLOCK * 10000
MODEL_ID = "gsdf/Counterfeit-V2.5_fp16 + latent-consistency/lcm-lora-sdv1-5"
STYLE_ID = "MARPER-SEINEN-CYBERPUNK-01"

STYLES = [
"crisp modern seinen anime cel shading, confident clean ink contours, restrained painterly highlights",
"dark seinen manga inkwork, subtle crosshatching, dramatic but readable shapes, controlled cel shading",
"late-1990s dark science-fantasy anime rendering, hand-inked contours, muted analog texture",
"premium indie JRPG concept art, clean graphic silhouettes, precise linework, soft painted shadows",
"gothic cyberpunk anime illustration, sharp silhouette design, textured ink edges, restrained glow",
"hand-painted anime key art, fine brush texture, strong readable shapes, limited highlights",
"graphic-novel anime hybrid, bold contour hierarchy, controlled hatching, cinematic contrast",
"retro OVA seinen aesthetic, subtle film grain, precise costume detail, limited neon bloom",
"ornate dark-fantasy manga illustration, delicate linework, layered fabric texture, clean silhouette",
"minimal high-contrast anime design, economical detail, excellent small-scale readability",
"etched ink and watercolor anime finish, parchment texture accents, controlled metallic shine",
"moody cyber-noir anime rendering, deep ink shadows, precise teal and copper rim lights",
"classic JRPG character concept sheet aesthetic, polished cel shading, expressive tired eyes",
"woodblock-inspired graphic contours fused with futuristic anime detailing, flat controlled color",
"soft painterly seinen anime finish, crisp facial features, restrained texture and glow",
"high-detail manga splash-art finish, dramatic ink shapes, disciplined palette, no visual clutter",
"stylized animation production art, clean color blocking, readable costume construction",
"dark mythic anime illustration, metallic copper accents, parchment fabric, restrained neon",
"crisp vector-like anime linework with subtle painted texture, strong graphic silhouette",
"cinematic hand-inked cyberpunk fantasy, layered shadows, disciplined highlights, readable forms",
]
PALETTE = "strict limited palette: ink black #0a0a0f, parchment #e8d5a3, copper #c47b3a, teal #00e5c7, corrupted purple #5a2e6b, pure gold #d9a441, blood red #8a2f2f"
COMMON = "CÓDICE DE MARPER, original dark seinen cyberpunk mythic RPG art, chibi-seinen design with head-to-body proportion 1:3, large tired expressive eyes, " + PALETTE + ". "
CHAR_BG = "single isolated full-body character, centered, entire figure visible with generous margins, occupies about 80 percent of square canvas, perfectly flat uniform pure chroma-key magenta background #FF00FF, no floor, no cast shadow, no scenery, no border, no lettering. "
OBJECT_BG = "single clean game inventory prop or clearly separated paired/triptych variants, centered, isolated on perfectly flat uniform pure chroma-key magenta #FF00FF background, no floor, no scenery, no border, no lettering except tiny engraved token numerals if possible. "
BG_RULE = "square environment background plate for a 2D turn-based RPG, no characters, no creatures, no UI, no text, no frame, carefully composed with a clear open central lower area for combatants, rich environmental depth and readable silhouettes. "

CHARACTERS = [
("01_dreamer","The Dreamer, 22-year-old dreamed human protagonist and bodyguard: messy dark brown-black medium hair, large worried brown eyes with teal glint, deep purple under-eye circles, small scar through left eyebrow, serious mouth. Black fitted technical high-neck shirt, black cargo trousers with four pockets and parchment knee patches, dark belt with five copper numbered tokens, long dirty parchment cloak to knees with exactly three torn hem breaks and fine copper circuit veins from left shoulder across chest, fallen hood behind, fingerless black gloves with copper knuckles, tall black boots with two copper buckles. Right hand holds a hybrid copper stylus-feather pen with glowing teal tip; rolled parchment at belt; three-token bracelet on left wrist. Full figure, neutral ready stance."),
("02_monk_glossator","The 68-year-old Monk Glossator, always seated cross-legged and never standing: black floor-length monastic habit with wide sleeves, parchment patches on right knee and left elbow, copper circuit-embroidered scapular across chest with GLOSA lettering if legible, hood fallen behind shoulders, simple rope belt, long necklace rosary with exactly twelve small copper numbered token discs. Bare feet, sandals placed beside him, ink-stained fingers and copper ring on right index finger. Short grey tonsure hair, three longer grey locks, short unkempt grey beard, tired large brown eyes with teal reflection and deep wrinkles. A translucent parchment hologram floats over his lap with illegible teal code lines and a small seal. Seated pose is mandatory."),
("03_prometheus_corrupt","Corrupted Prometheus, enormous muscular chained titan, waist wrapped only in dirty torn parchment cloth, no armor. Thick black chains with corrupted purple neon links bind raised wrists, torso and ankles and continue beyond frame. Open red wound on right flank reveals a tiny parchment strip with teal code being consumed. Broken flickering copper circuits across torso and arms. Wild tangled hair and beard threaded with copper wires, dilated glowing purple eyes, screaming face. A small shadow-eagle silhouette made of purple glitch pixels hovers behind him, secondary and incomplete."),
("04_prometheus_pure","Purified Prometheus, same recognizable enormous muscular titan body, now free and calm. No chains anywhere. Repaired clean waist cloth with fine gold edge, thin golden scars where chains were, intact copper circuits glowing pure gold, calm golden eyes, closed serene smile, neatly combed hair and beard with a few gold strands. Small warm clean golden flame floating above his open right palm, closed flank wound marked by a round gold seal. Upright peaceful stance."),
("05_orpheus_corrupt","Corrupted Orpheus, slender mythic musician in torn parchment cloak over black tunic and broken sandals. CRITICAL POSE: torso faces forward while head is sharply turned backward over the left shoulder, caught mid-twist, looking behind. Left hand holds a broken dark wood and copper lyre with three snapped strings and dying flickering teal light. Behind him only a partial translucent silhouette of Eurydice made of dissolving teal glitch pixels, one hand reaching out, not a complete second character. Horrified eyes, mouth open mid-song, guilt and fear."),
("06_orpheus_pure","Purified Orpheus, same slender musician identity, but torso AND head face straight forward, looking ahead, never looking back. Repaired complete golden lyre held high with all strings intact, subtle teal and gold glow. No ghost, no second figure, clean empty space behind him. Repaired clean parchment cloak with gold circuits, calm golden eyes and serene peaceful smile."),
("07_thor_corrupt","Corrupted Thor, huge muscular Norse thunder god, aggressive wide-legged stance, right arm raised high holding enormous rectangular dark-metal Mjolnir ready to smash, left fist forward. Thick Megingjord belt and iron Jarngreipr gloves with corrupted purple circuits, torn black cape, no full plate armor. Purple neon cracks like lightning across chest. Hammer is cracked dark metal with purple circuits and a clearly visible engraved dilated eye of Marper on its head. Two faint dying goat silhouettes made of purple glitch behind him. Wild cable-threaded beard, furious purple eyes, shouting."),
("08_thor_pure","Purified Thor, same huge muscular Norse god, standing upright and calm, rectangular Mjolnir lowered and resting near the ground, never raised. Hammer clean dark metal with soft gold circuits, absolutely no eye symbol, no purple cracks and no sparks. Megingjord belt and iron gloves carry gold circuits. Calm golden eyes and gentle serene smile. No goats or animal silhouettes anywhere."),
("09_fenrir_corrupt","Corrupted Fenrir, gigantic wolf-shaped shadow, clearly supernatural dream-shadow rather than realistic animal. Black shadow body with broken purple neon cracks and fragmented corrupted circuits, enormous dilated glowing copper eyes, open snarling mouth with glitch distortion and visible fangs. Broken chains hang from neck and paws. Strong readable wolf silhouette, four legs and tail visible."),
("10_fenrir_pure","Purified Fenrir, same gigantic black wolf but clean and loyal, seated calmly with front paws together, no snarl. Smooth black fur with delicate intact golden circuits, calm golden eyes, no chains, no purple glitch. Noble protective companion silhouette."),
("11_hades_persephone_corrupt","Corrupted Hades and Persephone as one paired character composition, both full figures visible. Hades is a dark king with black circuit crown, long black cloak, purple eyes, sad possessive expression and skull-topped scepter. Persephone wears a torn parchment dress and holds a pomegranate with exactly six glowing purple seeds, sad trapped expression. They stand close; Hades grips Persephone's hand while she subtly tries to pull free. The relationship must read as coercive captivity, not romance."),
("12_hades_persephone_pure","Purified Hades and Persephone as one paired character composition, both full figures visible side by side and clearly separate. Hades has a gold crown, clean cloak, calm face and lowered open hand, not holding her. Persephone wears a clean parchment-and-gold dress, holds a pomegranate with exactly six golden seeds, and freely chooses to stand beside him with an open relaxed hand. Both serene and liberated."),
("13_osiris_corrupt","Corrupted Osiris, Egyptian mummified god visibly divided into fourteen separated body segments, gaps between pieces filled with purple neon corruption, torn bandages with broken purple circuits, sickly green-gold skin visible through cracks. Standing unstable with arms hanging, partially bandaged tired face and closed mouth. Make segmented fourteen-part construction visually clear without gore."),
("14_osiris_pure","Purified Osiris, same Egyptian god fully reconstructed into one complete intact body, clean golden bandages, no gaps, golden seals at the joints. Majestic upright pose, arms crossed holding a gold crook and flail, calm golden eyes and serene face. No purple corruption."),
("15_isis_pure","Isis, pure Egyptian goddess, tall protective maternal but firm presence, large luminous feathered wings with copper and gold circuit details, white-and-gold dress, copper belt, gold solar-disc crown. Holds a golden ankh in right hand and a scepter in left. Warm protective golden eyes. Only purified form, no corrupted styling."),
("16_maat_pure","Maat, pure slender tall Egyptian goddess of truth, eyes covered by a clean white blindfold because she sees truth, serene just expression. White-and-gold tunic and a large white ostrich feather on her head. Holds a delicate golden balance scale; one pan contains a small heart, the other a white feather. Calm authoritative posture."),
("17_tsukuyomi_corrupt","Corrupted Tsukuyomi, pale cold Japanese moon god in torn dark kimono patterned with cracked purple neon lunar phases, visible stain from the corrupted banquet, purple eyes and expression of disgust and guilt. Holds a broken banquet plate with glitching food. Cracked purple lunar halo behind head."),
("18_tsukuyomi_pure","Purified Tsukuyomi, same pale Japanese moon god in clean dark kimono with elegant gold lunar phases, calm golden eyes and peaceful expression. Holds an intact clean banquet plate. Complete unbroken golden lunar halo behind head. No purple glitch or stains."),
("19_amaterasu_pure","Amaterasu, radiant tall Japanese sun goddess, elegant gold kimono with fine solar circuits and a small mirror set into the chest, warm powerful golden eyes and compassionate expression. Holds a brilliant golden solar disc in one hand and a polished mirror in the other. Pure luminous form, controlled light, not overexposed."),
("20_izanagi_izanami_corrupt","Izanagi and Izanami together as one tragic final-boss paired composition, standing back-to-back and not looking at each other. Izanagi is a Japanese god with long spear, dark kimono, sad eyes and guilt, looking forward. Izanami looks backward, wearing torn kimono, one half of her body healthy and the other half dissolving into purple glitch and spectral decay, eyes purple, expression of pain and love. Clear contrasting silhouettes, tragic rather than monstrous."),
("21_marper_fragment","A partial manifestation of Marper, never a complete humanoid or deity: only two enormous dilated eyes floating deep in darkness and one enormous trembling hand partly entering the frame, plus a few tiny star-like copper token discs. The eyes are unsettling but indifferent, not evil. Black shadow, subtle purple dream distortion, copper rosary hints. Treat as a partial atmospheric entity, not a full body."),
]
OBJECTS = [
("01_dreamer_stylus","The Dreamer's hybrid feather-and-digital stylus pen, single inventory prop, elegant copper body, tiny brilliant teal writing tip, a few fine circuit grooves, readable silhouette."),
("02_monk_hologram_scroll","The Monk's floating translucent parchment hologram, curled parchment edges, warm parchment body, delicate illegible teal code lines and glyphs, tiny seal reading REVELACIÓN #XXXXX if possible, no hands or character."),
("03_monk_token_rosary","A complete rosary necklace made from exactly twelve small round copper token discs with tiny engraved five-digit marks, connected by dark thread, arranged in a clear loop, each disc individually readable."),
("04_token_triptych","A clean horizontal triptych of three separate circular game tokens with equal spacing: normal copper token, pure gold token, corrupted purple token. Each token has a tiny engraved number, distinct metallic finish, no overlap."),
("05_pomegranate_pair","Two separate pomegranate inventory props side by side: left corrupted pomegranate with exactly six glowing purple seeds visible; right purified pomegranate with exactly six glowing golden seeds visible. Same fruit shape, clear variant contrast."),
("06_mjolnir_pair","Two separate rectangular-headed Mjolnir hammers side by side: left corrupted dark metal with purple cracks and an engraved eye of Marper; right purified clean dark metal with gold circuits and absolutely no eye. No hands."),
("07_lyre_pair","Two separate Orpheus lyres side by side: left broken dark wood and copper with three snapped strings and dying teal glow; right fully repaired gold lyre with all strings intact. No musician."),
("08_maat_balance","Maat's delicate golden balance scale, one pan holds a small red-gold heart and the other a white feather, elegant Egyptian-inspired details, centered inventory prop."),
("09_amaterasu_solar_disc","A brilliant but controlled golden solar disc, circular mirror-like center, fine radial solar circuits and copper rim, isolated inventory icon."),
("10_maat_feather","One large pristine white ostrich feather with subtle gold shaft details, delicate individual barbs, vertical inventory prop."),
("11_isis_ankh","One elegant golden Egyptian ankh symbol, copper-gold metal, fine circuit engravings, simple readable silhouette."),
("12_final_mirror","A tall oval final mirror with ornate copper frame, dark reflective glass showing a subtle fragmented reflection of an indistinct small human silhouette, tiny teal glitch lines, no actual person outside mirror."),
("13_teal_ink_bottle","A small glass vial filled with luminous teal ink, dark cork, copper wire collar, clean readable inventory icon."),
("14_belladonna_flower","A single belladonna flower, deep corrupted purple petals, subtle teal veins and one small copper detail, beautiful but ominous, no text."),
("15_ergot_and_blank_scroll","Two separate consumable inventory icons side by side: a small dark cornezuelo ergot fungus with purple-brown cap and teal speckles; a tiny blank rolled parchment scroll tied with copper thread. Clear separation."),
]
BACKGROUNDS = [
("01_hub_scriptorium","The Scriptorium hub: long desks with holographic screens, candles mixed with neon, hanging cables, towering shelves packed with ancient codices, stone floor traced with copper circuits. Keep the central lower floor open for the party."),
("02_hub_cloister","The Monastery cloister: stone arches with thin teal neon strips, a small holographic garden, fountain made of flowing code, old benches and quiet sacred atmosphere. Keep the center foreground open."),
("03_hub_scroll_cell","The Cell of Scrolls: small intimate room, one writing desk, walls of softly glowing code, stone bed, bundled cables and scattered parchment, quiet nocturnal mood. Keep the central foreground open."),
("04_hub_console","The Monastery Console chamber: enormous altar-computer, layered screens of abstract code, monastic chairs, copper and teal circuitry embedded into old stone architecture. Keep a broad clear floor in the lower center."),
("05_hub_silicon_abbey","The Silicon Abbey: futuristic cathedral with tall silicon pillars, stained-glass neon windows, copper and teal light, sacred technological grandeur, clear empty nave floor."),
("06_arena_greek","Greek myth combat arena: ancient broken marble columns fused with neon circuitry, cracked marble floor with subtle purple fissures, distant classical ruins, dramatic sky, broad empty lower-center combat floor."),
("07_arena_norse","Norse myth combat arena: snow-covered stone landscape, enormous Yggdrasil tree in the distance with glowing circuit branches, purple aurora across a cold sky, broad empty lower-center snowfield."),
("08_arena_egyptian","Egyptian myth combat arena: ancient temple court, distant pyramids threaded with fine circuits, monumental balance scale silhouette in the background, copper sun haze, broad empty lower-center stone floor."),
("09_arena_japanese","Japanese myth combat arena: ancient temple and torii gates fused with fine circuitry, separated sun and moon in the sky, restrained teal and gold light with distant purple corruption, broad empty lower-center courtyard."),
("10_special_final_mirror","The final mirror chamber: vast empty silent room, a single enormous oval mirror with ornate copper frame, dark reflective surface with a subtle fragmented dream reflection, almost no furniture, empty floor and oppressive stillness."),
("11_special_marper_dream","Marper's dream: nearly black infinite background, two enormous dilated eyes far in the distance, tiny stars that are copper token discs, faint purple dream haze and barely visible trembling hand silhouette, no complete body, no characters, no text."),
]

def make_sheet(paths: List[Path], target: Path, columns: int) -> None:
    w, h, label_h = 192, 192, 28
    rows = (len(paths) + columns - 1) // columns
    sheet = Image.new("RGB", (columns*w, rows*(h+label_h)), (28,27,35))
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        im = Image.open(path).convert("RGB")
        im.thumbnail((w-8,h-8), Image.Resampling.LANCZOS)
        x = (i % columns)*w + (w-im.width)//2
        y = (i // columns)*(h+label_h) + (h-im.height)//2
        sheet.paste(im,(x,y))
        draw.text(((i%columns)*w+5,(i//columns)*(h+label_h)+h+3),path.stem[:26],fill=(235,225,195))
    sheet.save(target, quality=90)

def main() -> None:
    out = Path("output") / BLOCK_NAME
    for cat in ("characters","objects","backgrounds","contact-sheets"):
        (out/cat).mkdir(parents=True,exist_ok=True)
    src = Path("fastsdcpu/src").resolve()
    if not src.exists():
        raise RuntimeError("FastSD CPU source checkout missing")
    sys.path.insert(0,str(src))
    from state import get_context, get_settings
    from models.interface_types import InterfaceType
    import numpy as np

    app_settings = get_settings(skip_file=True)
    settings = app_settings.settings
    diffusion = settings.lcm_diffusion_setting
    diffusion.use_openvino = False
    diffusion.use_tiny_auto_encoder = False
    diffusion.use_offline_model = False
    diffusion.use_lcm_lora = True
    diffusion.lcm_lora.base_model_id = os.environ["COUNTERFEIT_MODEL_PATH"]
    diffusion.lcm_diffusion_setting = getattr(diffusion, "lcm_diffusion_setting", None)
    diffusion.lcm_lora.lcm_lora_id = "latent-consistency/lcm-lora-sdv1-5"
    diffusion.use_gguf_model = False
    diffusion.inference_steps = 4
    diffusion.guidance_scale = 1.5
    diffusion.image_width = 512
    diffusion.image_height = 512
    diffusion.number_of_images = 1
    diffusion.use_seed = True
    diffusion.use_safety_checker = False
    diffusion.negative_prompt = (
        "photorealistic, 3d render, realistic human proportions, extra limbs, extra fingers, "
        "duplicate characters, multiple heads, cropped feet, cropped head, text, watermark, logo, "
        "signature, UI, border, frame, busy background, gradient background, shadow on backdrop, "
        "muddy colors, oversaturated rainbow palette, low contrast silhouette"
    )
    settings.generated_images.save_image = False
    context = get_context(InterfaceType.CLI)
    style = STYLES[BLOCK-1]
    manifest: Dict[str, object] = {
        "block":BLOCK_NAME,"style_seed_family":STYLE_ID,"model":MODEL_ID,
        "engine":"FastSD CPU / PyTorch CPU / SD1.5 LCM-LoRA 4-step","base_seed":BASE_SEED,
        "style_variant":style,"resolution_generated":"512x512",
        "resolution_delivered":"1024x1024","palette":PALETTE,"assets":[]
    }
    groups = [
        ("characters",CHARACTERS,COMMON+CHAR_BG),
        ("objects",OBJECTS,COMMON+OBJECT_BG),
        ("backgrounds",BACKGROUNDS,COMMON+BG_RULE),
    ]
    total=sum(len(items) for _,items,_ in groups)
    completed=0
    started=time.time()
    for category,items,prefix in groups:
        for slug,description in items:
            completed += 1
            prompt=prefix+description+" "+style+". Maintain the exact closed palette and cohesive Marper art direction."
            seed=BASE_SEED+completed*37
            diffusion.prompt=prompt
            diffusion.seed=seed
            np.random.seed(seed)
            print(f"[{BLOCK_NAME}] {completed}/{total} {category}/{slug} seed={seed}",flush=True)
            result=context.generate_text_to_image(settings=settings,device="cpu",save_config=False)
            if not result:
                raise RuntimeError(f"No image returned for {slug}")
            image=result[0].convert("RGB")
            if image.size != (512,512):
                image=image.resize((512,512),Image.Resampling.LANCZOS)
            delivered=image.resize((1024,1024),Image.Resampling.LANCZOS)
            target=out/category/f"{slug}.png"
            delivered.save(target,format="PNG",optimize=True)
            manifest["assets"].append({"category":category,"name":slug,"seed":seed,"prompt":prompt,"file":str(target)})
            print(f"saved={target} elapsed={time.time()-started:.1f}s",flush=True)
    for category,_,_ in groups:
        files=sorted((out/category).glob("*.png"))
        make_sheet(files,out/"contact-sheets"/f"{category}.jpg",3 if category=="characters" else 4)
    manifest["completed_assets"]=completed
    manifest["elapsed_seconds"]=round(time.time()-started,2)
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"README.md").write_text(
        f"# {BLOCK_NAME}\\n\\n- Model: {MODEL_ID}\\n- Engine: FastSD CPU / OpenVINO / TAESD\\n"
        f"- Style family: {STYLE_ID}\\n- Style variation: {style}\\n"
        f"- Assets: {completed} (21 characters, 15 object plates, 11 backgrounds)\\n"
        "- Generated at 512x512, delivered at 1024x1024\\n"
        "- Character/object plates request pure magenta #FF00FF; backgrounds are full scenes.\\n",
       encoding="utf-8")
    print(f"TOURNAMENT_BLOCK_DONE={BLOCK_NAME} ASSETS={completed} ELAPSED={manifest['elapsed_seconds']}s",flush=True)

if __name__=="__main__":
    main()

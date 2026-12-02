# MarperWorld — canonical visual reference registry

**Revision:** 2026-12-02  
**Status:** identity-first reset; reference inventory, not blanket training approval.

## Non-negotiable rule

A generated image is not a valid depiction merely because its prompt contains the character's name. For an existing character, the source design below is the authority. Preserve the recognizable design: silhouette, face/head, anatomy, clothing, materials, signature props, palette and corruption state. A candidate that changes those identity anchors is rejected, even if it is attractive.

Do not use the 151-image V1 shortlist as positive training data. It is archived as failed identity-fidelity output. Keep it only for negative/preference evaluation and historical comparison.

## User-created reference sprites

These are the 24 JPEGs explicitly uploaded by the user and already preserved in `training/marperworld_v1/incoming_sprites/`. They are the first source-of-truth reference pool. The original bytes must remain unchanged.

| Subject | Canonical reference |
|---|---|
| El Escriba Ciego | `01_personajes/el_escriba_ciego.jpeg` |
| Caballera de la Herejía | `01_personajes/caballera_de_la_herejia.jpeg` |
| Peregrino de las Cenizas | `01_personajes/peregrino_de_las_cenizas.jpeg` |
| Médica del Silencio | `01_personajes/medica_del_silencio.jpeg` |
| Monje del Glosario | `01_personajes/monje_del_glosario.jpeg` |
| Viuda del Campanario | `01_personajes/viuda_del_campanario.jpeg` |
| Astrónomo Hereje | `01_personajes/astronomo_hereje.jpeg` |
| Heredera de la Máscara | `01_personajes/heredera_de_la_mascara.jpeg` |
| Gárgola del Campanario | `02_criaturas/gargola_del_campanario.jpeg` |
| Fenrir Corrupto | `02_criaturas/fenrir_corrupto.jpeg` |
| Devorador de Escrituras | `02_criaturas/devorador_de_escrituras.jpeg` |
| Ciervo de las Cenizas | `02_criaturas/ciervo_de_las_cenizas.jpeg` |
| Mariposa de Vidrio | `02_criaturas/mariposa_de_vidrio.jpeg` |
| Gemelo de Tinta | `02_criaturas/gemelo_de_tinta.jpeg` |
| Santo Hueco | `03_enemigos/santo_hueco.jpeg` |
| Novicia sin Rostro | `03_enemigos/novicia_sin_rostro.jpeg` |
| Portador de la Campana | `03_enemigos/portador_de_la_campana.jpeg` |
| Caballero de la Fe Rota | `03_enemigos/caballero_de_la_fe_rota.jpeg` |
| Monja de las Agujas | `03_enemigos/monja_de_las_agujas.jpeg` |
| Soldado de la Abadía | `03_enemigos/soldado_de_la_abadia.jpeg` |
| Prometeo Corrupto | `04_miticos_especiales/prometeo_corrupto.jpeg` |
| Maat, Balanza Viviente | `04_miticos_especiales/maat_balanzaviviente.jpeg` |
| Orfeo, Último Músico | `04_miticos_especiales/orfeo_ultimo_musico.jpeg` |
| Marper — Fragmento del Sueño | `04_miticos_especiales/marper_fragmento_del_sueno.jpeg` (held; not card 000) |

## Additional original artwork

The repository root `art/` contains earlier named artwork (for example `EscribaCiego.jpeg`, `FenrirCorrupto.jpeg`, `PrometeoCorrupto.jpeg`, `PrometeoPuro.jpeg`, `MaatPura.jpeg`, `OrfeoPuro.jpeg`, `OrfeoCorrupto.jpeg`, `Monje.jpeg`, `NiñaDeLaVela.jpeg`, `GargolaDelCampanario.jpeg`). Treat these as separate canonical comparison references, not silently interchangeable variants. For Prometeo Corrupto specifically, preserve the chained titan identity; never replace him with a generic demon or anonymous cloaked figure.

## Reference coverage

- 24 user-created/uploaded reference JPEGs are catalogued above.
- The other cards in the 151 catalogue do not yet have a user-approved canonical character design in this registry. They are **design-not-yet-established**, not permission to invent a generic substitute.
- Before a new card is promoted to generation, add its approved source image or a user-approved design sheet and record the immutable path here.

## Generation gate

The current Sana Sprint V2 script is text-to-image only; it does not pass a reference image into the model. Therefore it cannot guarantee identity preservation for these characters. Do not treat text-only Sana outputs as identity-faithful replacements. Do not launch broad V2 batches for known characters until a reference-conditioned generation/editing path is implemented and validated on a small pilot.

## Candidate acceptance checklist

A reviewer must answer YES to all applicable points:
1. Does it unmistakably depict the same source character at first glance?
2. Are the original silhouette and signature head/face details preserved?
3. Are anatomy, clothing, weapons and props consistent with the source?
4. Is the pure/corrupt state correct?
5. Does the scene add context without redesigning or obscuring the character?
6. Is there no text, watermark, accidental card frame or duplicate composition?

Any NO means REJECT / REWORK. Aesthetic polish cannot compensate for identity drift.

## Dataset policy

- Original user reference JPEGs: immutable source references; label separately from generated derivatives.
- V1 151-card shortlist: archived reject/evaluation-only; never positive.
- New generated candidates: pending review by default; never auto-promote.
- Only a specifically approved derivative may enter the positive training set.
- Marper Fragmento del Sueño remains held and must not be forced into card 000. The secret Marper legend is abstract, non-obtainable and has no visible human avatar.

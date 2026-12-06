# MarperWorld — auditoría de artefactos Sana 1.6B (V2)

Fecha: 2026-12-06. Alcance: todos los lotes de imágenes Sana Sprint 1.6B con artefactos completos y verificables: canon/V1 (4), V2 (4), V3 (12), V4 (8). **28 imágenes revisadas**. Los reintentos de V3/V4 con el mismo conjunto de escenas no se cuentan dos veces.

## Resultado de la curación

| Clase | Imágenes | Política |
|---|---:|---|
| Referencias visuales aprobadas por el usuario (V1) | 2 | Preservar como referencias canónicas; no añadir automáticamente al manifest de entrenamiento |
| Rechazadas por el usuario (V1) | 2 | Excluir del positivo y mantener registro de rechazo |
| Shortlist V2–V4 | 15 | Candidatas; necesitan aprobación final |
| Holdout V2–V4 | 9 | Referencias de composición/arquitectura; fuera del entrenamiento principal |
| **Total** | **28** | **0 nuevas admisiones automáticas al entrenamiento** |

## V1 — canon original

- **Aprobadas por el usuario como referencias visuales:** The Abbey of Four Testimonies (scene_01_four_testimonies.png) y The Procession of the Corrupted Saints (scene_03_corrupted_saints.png).
- **Rechazadas por el usuario:** Hades, the King Who Burned His Own Kingdom (scene_02_hades_burned_kingdom.png) y The Hunter and the Wooden Child (scene_04_hunter_wooden_child.png).
- La aprobación visual no equivale a admisión automática a entrenamiento. Se preserva la decisión original y se evita reintroducir las dos rechazadas.

## V2 — Sana 1.6B

**Shortlist:** The Last Bell of the Drowned Cathedral.

**Holdout:** The Bishop Inside the Beast, The Child Who Carries the Chained Sun, The Bride of the Buried Engine.

Motivo general: el lote tiene arquitectura útil, pero tres imágenes se desvían hacia gris verdoso/oliva o sepia y no fijan bien la paleta estructural magenta/cian/violeta.

## V3 — Sana 1.6B

**Shortlist:** The Procession That Eats the City, The Monastery of Four Testimonies, The Hunter and the Buried Prayer, The Kingdom Beneath the Black Tide, The Saint Who Ate the Bells, The Last Tax of a Dead God, The Court of Two Kings.

**Holdout:** The Executioner of the Undying Saints, The Archive of Unfinished Deaths, The House of Borrowed Shadows, The Widow of the Copper Furnace, The Bridge of Unreturned Names.

Motivo general: V3 aporta mejores referencias de personaje y ceremonia que V2; algunas composiciones siguen desaturadas o demasiado verdes/grises, por eso quedan en holdout.

## V4 — Sana 1.6B

**Shortlist:** The Orphanage of Stolen Shadows, The Market of Dead Gods, The Saint Beneath the Skin, The Court of Empty Thrones, The Shipyard of Broken Angels, The Monument That Walks at Night, The Room Where the Sun Is Kept.

**Holdout:** The Child Who Hears the Silent Bell.

Motivo general: V4 es el lote más consistente en paleta y profundidad. La imagen del niño conserva valor narrativo, pero el teal oscuro y la falta de neón la hacen inadecuada para reforzar el estilo cromático principal.

## Evaluación separada del adapter Sana 0.6B LoRA V4

El artefacto de verificación base-vs-LoRA usa los mismos prompts, semillas, dimensiones y scheduler. En las dos escenas evaluadas, el adapter modifica la imagen, pero el resultado visual no demuestra mejora:

- The Orphanage of Stolen Shadows: diferencia RGB media 12.233; fracción de píxeles con cambio superior a 20 = 33.73%. La luminancia media baja de 34.76 a 27.57 y la fracción de neón de 25.82% a 20.51%.
- The Saint Beneath the Skin: diferencia RGB media 5.508; píxeles con cambio superior a 20 = 12.60%. La luminancia baja de 14.40 a 11.41; el porcentaje de neón sube de 2.56% a 3.67%.

La inspección de la hoja de comparación confirma cambios discretos y oscurecimiento; en la segunda escena el cambio es pequeño. No se debe declarar ganador a V4 ni incorporar imágenes de evaluación al dataset de estilo.

## Política de admisión

1. Mantener las dos imágenes V1 aprobadas en el banco de referencias visuales.
2. Mantener las dos V1 rechazadas en cuarentena; nunca usarlas como positivos.
3. Pedir aprobación final antes de mover cualquiera de las 15 candidatas V2–V4 al dataset positivo.
4. Mantener las 9 holdout como referencias de composición, no de estilo cromático.
5. No mezclar renders de comparación base/LoRA ni pesos LoRA con imágenes fuente del dataset.
6. Las generaciones del lote de 500 prompts se auditarán aparte cuando el workflow termine y publique sus artefactos.

## Fuentes

- V1: run 47327530365, artifact 15837986295.
- V2: run 47504937964, artifact 15928268433.
- V3: run 47555218659, artifact 15948031275.
- V4: run 47555201557, artifact 15947746054.
- Verificación V4 LoRA: run 47628781700, artifact 15979580129.
- Curación detallada con imágenes, hojas de contacto y CSV: paquete marperworld_sana_artifact_curation_v2.zip.

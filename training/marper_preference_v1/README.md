# MARPER Preference Dataset — V1

**Estado: curación inicial realizada; dataset aún no listo para entrenar preferencias.**

## Objetivo
Adaptar Sana-Sprint 1.6B a la dirección visual de Marper mediante referencias positivas seleccionadas, ejemplos negativos y, posteriormente, pares de preferencia comparables.

## Primera selección visual: 35 JPEG de raíz
He inspeccionado las 35 imágenes de `art/` y he hecho una primera selección:

- **23 positivos seleccionados**: referencias de estilo, canon, criaturas y escenarios con siluetas legibles y una estética más próxima al gótico seinen.
- **9 negativos seleccionados**: chibi/kawaii evidente, proporciones de mascota, infantilización visual o problemas graves de fondo/encuadre.
- **3 en revisión**: tienen elementos aprovechables, pero no son referencias principales por inconsistencia de estilo o recorte.

La selección exacta, con rutas y motivos, está en `legacy_jpeg_selection.jsonl`. No he movido ni duplicado las imágenes originales.

### Criterio positivo
- Estética oscura y adulta, sin proporciones super-deformed.
- Anatomía y silueta coherentes con el rol del personaje.
- Paleta, iluminación y materiales compatibles con Marper.
- Escenarios con profundidad, arquitectura y espacio jugable legible.
- Fidelidad al canon antes que decoración gratuita.

### Criterio negativo
- Chibi, mascotización, cabezas sobredimensionadas y caras excesivamente kawaii.
- Infantilización visual no solicitada por el canon.
- Fondos blancos o encuadres que rompen la especificación del sprite.
- No se rechaza una imagen por ser de un personaje infantil: se rechaza la estilización chibi, no la edad del personaje.

## Fuentes adicionales
- `art/sprites/tournament/MARPER-SEED-01..20/characters/`: 420 candidatos negativos prioritarios. Los prompts heredados pedían explícitamente `chibi-seinen` y proporción de cabeza 1:3. Siguen etiquetados como candidatos por origen del prompt; no se confunden con rechazos visuales confirmados.
- `art/sprites/tournament/MARPER-SANA-SPRINT-1.6B/`: imágenes del modelo nuevo. Los Soñadores de BLOCK-11, BLOCK-12 y BLOCK-14 están marcados como candidatos negativos según la revisión visual previa. Los monjes quedan en revisión.
- El inventario global de imágenes y procedencia está en `manifest.json`.

## Reglas de entrenamiento
- Solo `positive_selected` o imágenes aprobadas después podrán entrar en fine-tuning supervisado positivo.
- `negative_selected` no se mezclan como muestras normales de LoRA; se reservan para preferencias/evaluación.
- `negative_candidate` no equivale a rechazo confirmado.
- `review_candidate` y `unreviewed` quedan fuera de train.
- Un par de preferencia debe comparar el mismo prompt/brief y categoría siempre que sea posible, con una razón concreta.
- No inventar pares entre personajes distintos o entre un personaje y un escenario.

## Archivos
- `manifest.json`: inventario completo con labels y procedencia.
- `legacy_jpeg_selection.jsonl`: primera selección explícita de los 35 JPEG.
- `preference_pairs.schema.json`: contrato de cada par de preferencia.
- `audit_dataset.py` (en scripts): comprobación de rutas, labels, duplicados y pares.

**No se ha entrenado ni modificado ningún peso del modelo.**

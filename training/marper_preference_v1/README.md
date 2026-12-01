# MARPER Preference Dataset — V1

**Estado: estructura de curación creada; todavía NO está listo para entrenar.**

## Objetivo
Construir un dataset de preferencias para adaptar Sana-Sprint 1.6B a la dirección visual de Marper. Se conservan tanto los aciertos como los fallos para poder enseñar preferencias, sin contaminar el entrenamiento positivo.

## Reglas
- `positive`: imagen aprobada explícitamente por revisión humana.
- `negative`: imagen rechazada explícitamente por revisión humana (por ejemplo, chibi evidente, proporciones infantiles, caricatura no deseada o ruptura del canon).
- `review_candidate`: material que merece inspección, pero no se etiqueta automáticamente.
- `unreviewed`: todavía sin evaluar.
- Las imágenes negativas **no** se mezclan en el conjunto de fine-tuning positivo. Se usan en pares de preferencia (DPO u otro método compatible).
- No se infiere calidad por el nombre, carpeta, seed o modelo de origen.
- Mantener prompts, seed, modelo, bloque, guidance, resolución y metadatos cuando estén disponibles.

## Fuentes detectadas en el repositorio
- `art/*.jpeg`: 35 JPEG en la raíz de `art`. El usuario los identificó como su colección antigua seleccionada y fondos. El inventario detecta 35 JPEG: 9 de entorno y 26 de personaje/criatura. Como el subconjunto exacto de 23 imágenes elegidas no está identificado mediante metadatos, quedan como referencias/candidatos y no se marcan todavía como aprobados para entrenamiento.
- `art/sprites/tournament/MARPER-SEED-01..20/characters/`: candidatos negativos prioritarios. Los prompts heredados solicitan explícitamente estética `chibi-seinen` y proporción de cabeza 1:3. Se conserva la revisión visual antes de confirmar cada rechazo.
- `art/sprites/tournament/MARPER-SANA-SPRINT-1.6B/`: imágenes del modelo nuevo. Se mantienen como candidatas; los Soñadores de BLOCK-11, BLOCK-12 y BLOCK-14 se marcan como negativos candidatos por la revisión visual previa. Los monjes quedan para revisión, no como rechazo confirmado.
- El inventario completo está en `manifest.json`.

## Estructura de preferencias
Un par requiere:
- mismo prompt o intención semántica comparable;
- `preferred` (imagen elegida);
- `rejected` (imagen descartada);
- motivo humano concreto;
- categoría (personaje, escenario, objeto o estilo);
- provenance de ambas imágenes.

Plantilla en `preference_pairs.schema.json`.

## Próximo paso de curación
1. Confirmar cuáles de los 35 JPEG corresponden exactamente a los 23 elegidos; separar los fondos.
2. Revisar visualmente los candidatos negativos antiguos, empezando por personajes chibi.
3. Revisar los outputs de Sana y aprobar solo los que superen el canon.
4. Crear pares por prompt/categoría; evitar comparar un personaje con un escenario.
5. Generar splits por prompt/identidad para evitar fuga entre train y validation.

**No se ha entrenado ni modificado ningún peso del modelo.**

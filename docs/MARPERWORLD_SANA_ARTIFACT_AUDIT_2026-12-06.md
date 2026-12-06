# MarperWorld — auditoría visual de artefactos Sana 1.6B

Fecha: 2026-12-06  
Alcance: artefactos descargados de Sana Sprint 1.6B, lotes V2 (4 imágenes), V3 (12) y V4 (8). Total: **24 imágenes únicas revisadas visualmente**. Todas son renders 512×768, 2 pasos, BF16/CPU según sus manifiestos.

## Criterio

- **shortlist_candidate**: encaja con la dirección MarperWorld (gótico monumental, composición legible, materiales/atmósfera y presencia suficiente de magenta/cian/violeta). Es una propuesta para revisión final, no aprobación automática.
- **holdout_reference**: tiene valor narrativo, arquitectónico o de composición, pero su paleta, contraste o acabado no es suficientemente consistente para entrenar el estilo principal.
- No se marca ninguna como rechazo definitivo: una imagen fuera de estilo puede seguir sirviendo como referencia de composición.
- **Ninguna de estas 24 imágenes se añade todavía al manifest positivo de entrenamiento**. Se conservan separadas hasta aprobación final; no contaminar el estilo con imágenes lavadas, verdes/sepia o con neón insuficiente.

## Resumen

| Lote | Shortlist | Holdout | Total |
|---|---:|---:|---:|
| V2 | 1 | 3 | 4 |
| V3 | 7 | 5 | 12 |
| V4 | 7 | 1 | 8 |
| **Total** | **15** | **9** | **24** |

## V2 — Sana 1.6B

| Archivo | Decisión | Motivo |
|---|---|---|
| scene_01_bishop_inside_the_beast.png | holdout_reference | Gran escala y silueta de ciudad-monstruo, pero dominante gris verdoso y neón escaso. Útil como referencia de escala. |
| scene_02_child_carries_chained_sun.png | holdout_reference | Buena figura y esfera magenta central; el conjunto queda demasiado verde/oliva y la arquitectura pierde presencia. |
| scene_03_bride_of_buried_engine.png | holdout_reference | Arquitectura gótica y vestido con buena lectura, pero luz sepia/dorada y poco cian-magenta. |
| scene_04_last_bell_drowned_cathedral.png | shortlist_candidate | Mejor integración de violeta/magenta en cielo y reflejos, catedral inundada y profundidad narrativa. Mantener como candidata. |

## V3 — Sana 1.6B

| Archivo | Decisión | Motivo |
|---|---|---|
| scene_01_executioner_of_undead_saints.png | holdout_reference | Catedral potente, pero paleta fría desaturada y personaje demasiado pequeño para fijar el lenguaje de personajes. |
| scene_02_city_eats_its_procession.png | shortlist_candidate | Procesión urbana con magenta visible, capas de profundidad y lectura de multitud; buena referencia de ciudad ritual. |
| scene_03_archive_of_unfinished_deaths.png | holdout_reference | Excelente pasillo/archivo y perspectiva, pero marrón/oliva apagado; conservar como referencia de arquitectura, no de color. |
| scene_04_monastery_of_four_testimonies.png | shortlist_candidate | Buen equilibrio de arquitectura, escaleras, agua y luces magenta/cian; composición con identidad. |
| scene_05_hunter_and_the_buried_prayer.png | shortlist_candidate | Personaje de primer plano, armadura erosionada y vidriera neón; buena referencia de personaje integrado en entorno. |
| scene_06_kingdom_under_the_black_tide.png | shortlist_candidate | Agua cian y reflejos magenta/violeta fuertes, ciudad monumental y composición vertical coherente. |
| scene_07_the_saint_who_ate_the_bells.png | shortlist_candidate | Figura monumental con presencia y textura, acentos magenta; candidata útil para escala de personajes/estatuas. |
| scene_08_the_house_of_borrowed_shadows.png | holdout_reference | Concepto interesante de invernadero/cripta, pero iluminación verde pálida y tratamiento demasiado limpio. |
| scene_09_the_last_tax_of_dead_god.png | shortlist_candidate | Liturgia multitudinaria, arquitectura sacra y magenta intenso; muy buena referencia de ceremonia e institución. |
| scene_10_the_widow_of_the_copper_furnace.png | holdout_reference | Atmósfera industrial y fuego narrativo, pero predomina teal apagado y naranja; se aleja de la paleta estructural. |
| scene_11_the_court_of_two_kings.png | shortlist_candidate | Vidrieras saturadas, magenta/cian y dos figuras en composición ceremonial; candidata fuerte para escenas de corte. |
| scene_12_the_bridge_of_unreturned_names.png | holdout_reference | Buena escala y silueta, pero prácticamente monocroma gris; falta identidad cromática MarperWorld. |

## V4 — Sana 1.6B

| Archivo | Decisión | Motivo |
|---|---|---|
| scene_01_the_orphanage_of_stolen_shadows.png | shortlist_candidate | Ciudad suspendida, masa negra orgánica y núcleo magenta; buen lenguaje de arquitectura imposible y luz interior. |
| scene_02_the_market_of_dead_gods.png | shortlist_candidate | Mercado ritual con luces magenta/cian distribuidas en el espacio, detalles y actividad humana; una de las referencias más completas. |
| scene_03_the_saint_under_the_skin.png | shortlist_candidate | Figura colosal con interior magenta luminoso, escala urbana y silueta clara; muy buena referencia de personaje/entidad. |
| scene_04_the_court_of_empty_thrones.png | shortlist_candidate | Ceremonia en nave monumental y reflejos magenta; buen contraste y lectura ritual, aunque deliberadamente sobria. |
| scene_05_the_shipyard_of_broken_angels.png | shortlist_candidate | Astillero inundado, alas/maquinaria y reflejos cian-magenta; gran composición, vigilar que no derive hacia sci-fi limpio. |
| scene_06_the_child_who_hears_the_silent_bell.png | holdout_reference | Excelente núcleo emocional y escala, pero casi todo queda en teal oscuro y el neón es residual. No usar para reforzar la paleta. |
| scene_07_the_monument_that_walks_at_night.png | shortlist_candidate | Estatua urbana, violeta/magenta y luces cian en el entorno; buena lectura monumental y atmósfera. |
| scene_08_the_room_where_the_sun_is_kept.png | shortlist_candidate | Orbe magenta como foco litúrgico y niño en escala arquitectónica; útil para misterio y contraste de escala, aunque más sobria que el resto. |

## Reglas para la siguiente fase

1. Mantener las 15 shortlist como **candidatas pendientes**, fuera del dataset positivo hasta la aprobación final.
2. Mantener las 9 holdout fuera del entrenamiento principal; pueden alimentar un banco de referencias de composición/arquitectura.
3. No convertir automáticamente estas imágenes en sprites ni en cartas finales: son ilustraciones de escena, no assets de juego normalizados.
4. Al terminar el lote de 500 prompts, aplicar el mismo protocolo y comparar contra estas 24 para detectar duplicados visuales, regresiones de paleta y escenas realmente nuevas.
5. Evaluar el adapter 0.6B por separado: esta curación mide las imágenes generadas por Sana 1.6B, no demuestra que la LoRA mejore el modelo.

## Artefactos fuente

- Sana 1.6B V2 — run 47504937964, artifact 15928268433.
- Sana 1.6B V3 — run 47555218659, artifact 15948031275.
- Sana 1.6B V4 — run 47555201557, artifact 15947746054.
- Los pares base/LoRA de verificación y los pesos LoRA V4 se han inspeccionado como evidencia de entrenamiento/evaluación, pero no se mezclan con el dataset de imágenes positivas.

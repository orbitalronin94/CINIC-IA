# MARPER — Godot production project

Proyecto 2D para Godot 4.x. La raíz del proyecto es esta carpeta (game/).

## Estado

- Pantalla de título y arranque de partida.
- Prólogo cargado desde JSON.
- MarperSceneDirector: lectura y avance de escenas narrativas desde datos.
- MarperDialogueBox: panel reutilizable de diálogo.
- MarperStageView: fondo de escena con fallback visible si el arte aún no está importado.
- Importador explícito de arte aprobado; nunca modifica los originales de ../art/.
- Aún no se ha certificado la ejecución en el editor/runtime de Godot. No declarar esta base como build jugable hasta pasar la validación headless y la revisión visual.

## Importación de arte

Los originales viven en ../art/, fuera de la raíz del proyecto Godot. Un recurso solo se copia si su entrada en data/asset_manifest.json tiene status: "approved".

Ejecuta desde la raíz del repositorio:

    python game/scripts/import_approved_assets.py

Los recursos importados se guardan bajo assets/imported/ y se indexan en assets/imported/import-index.json. Los recursos pendientes no se copian. No se renombran ni modifican los JPEG originales.

Para el fondo del prólogo, la vista busca assets/imported/backgrounds/Celda.jpeg.

## Estructura principal

- scenes/: escenas Godot.
- scripts/: lógica y componentes.
- scripts/ui/: componentes reutilizables de escenario y diálogo.
- data/story/: escenas narrativas JSON.
- data/asset_manifest.json: catálogo y estado de aprobación de arte.
- assets/imported/: salida generada por el importador; no editar a mano.

## Validación de datos

    python game/scripts/validate_data.py


## Exploración cenital — primer prototipo

El primer mapa cenital ya renderiza el sample interior de Kenney en lugar de la geometría provisional:

- Mapa compacto de 24×18 celdas, derivado del TMX de muestra.
- Cuatro capas: Floor, Carpet, Objects y Details.
- Atlas de 16×16 con separación de 1 px y filtrado nearest-neighbour.
- Movimiento con WASD o flechas.
- Colisión provisional: solo se camina sobre Floor y las celdas de Objects bloquean.
- Cinco puntos de interés colocados en celdas transitables y conectadas: Celda, Scriptorium, Claustro, Consola y Abadía de Silicio.
- Interacción con E o Enter al acercarse a un punto; ESC vuelve al título.

Flujo actual: título → prólogo → pantalla de cierre del prólogo → explorar el Monasterio. Los puntos de interés muestran texto provisional; todavía no inician capítulos ni combates. El sample de Kenney es una base visual y técnica: el diseño definitivo del monasterio seguirá siendo propio de MARPER.


## Tileset ambiental open source

El primer tileset externo integrado es **Kenney Roguelike/RPG Pack**:

- 1.700+ recursos, celdas de 16×16.
- Licencia CC0 1.0; uso comercial y modificaciones permitidos.
- Original descargado y conservado en `assets/tilesets/kenney_roguelike_rpg_pack/source/`.
- ZIP original y registro CC0 en `assets/third_party/kenney/`.
- El mapa interior de muestra se convierte desde TMX a `data/maps/monastery_kenney_indoor.json`.
- El renderer de exploración dibuja el atlas con filtrado nearest-neighbour; el movimiento usa las capas Floor y Objects como colisión provisional.

El tileset se usa para entornos y mobiliario. Los protagonistas, invocables y criaturas narrativas de MARPER conservan su arte propio. El mapa de muestra es un punto de partida técnico, no el diseño definitivo del monasterio.

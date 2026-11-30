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

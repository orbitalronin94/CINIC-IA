# MARPER — Proyecto Godot

Esta carpeta contiene la **base inicial del juego de producción**, separada de la demo web experimental.

## Estado actual

- Proyecto Godot 4.x en 2D.
- Pantalla de título funcional.
- Primera escena narrativa cargada desde JSON.
- Avance de diálogo y retorno al título.
- Validación básica del archivo narrativo y pantalla de error.
- No se han integrado todavía los JPEG originales ni sprites del torneo.
- No hay todavía combate, guardado ni campaña completa.

## Abrir

1. Instalar una versión estable de Godot 4.x.
2. Importar el archivo `project.godot` de esta carpeta.
3. Ejecutar el proyecto desde el editor.

No se fija aquí una versión menor: se registrará cuando se realice la primera validación con el editor estable disponible.

## Estructura

- `scenes/`: escenas de Godot.
- `scripts/`: lógica de presentación.
- `data/story/`: secuencias narrativas externas.
- `assets/`: reservado para copias aprobadas de los originales.
- `tests/`: reservado para pruebas de datos y reglas.

Los originales permanecen en `../art/` y no se modifican. El JSON del prólogo señala la ruta de origen del fondo, pero la imagen aún no está copiada dentro del proyecto; por eso la escena muestra una superficie temporal con el estado pendiente explícito.

## Siguiente implementación

1. Pipeline de importación de assets aprobados y manifiesto de rutas.
2. StageView para fondos, capas y personajes.
3. Controlador de escenas y transiciones.
4. Guion de campaña convertido a datos.
5. Combate separado entre reglas y presentación.
6. Guardado local de un único slot, respetando la Biblia.

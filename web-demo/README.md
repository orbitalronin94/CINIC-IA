# MARPER — Prueba web de combate

Prototipo autónomo de un solo archivo: `index.html` contiene HTML, CSS y JavaScript. No requiere Godot, backend, servidor ni instalación.

## Ejecutar
Abre `index.html` en un navegador moderno con conexión a internet. Las imágenes se sirven desde la carpeta raíz `art/` del repositorio.

## Dirección artística
- Todos los personajes, enemigos y escenarios se cargan desde `art/`; no se utilizan imágenes de las carpetas del torneo.
- Los fondos de combate y localizaciones se muestran a pantalla completa y pueden cambiarse desde la banda superior: cuatro arenas mitológicas y cinco espacios de la Abadía.
- Los personajes JPEG se dibujan en canvas y se elimina el magenta en el navegador, sin modificar los originales.
- La composición sitúa enemigos y equipo sobre el escenario, con HUD y comandos en paneles separados.

## Encuentro
- Orfeo corrupto + Sombra que te hace mirar atrás + Sombra pequeña.
- Equipo: Soñador, Monje y Prometeo puro invocable.
- Orden: Soñador → Enemigos → Monje → Invocado.
- Acciones y condiciones estructurales tomadas de `MARPER-BIBLIA-COMPLETA.md`.
- Daño, curación, PV iniciales e incrementos numéricos de Sueño/Lucidez son provisionales; no modifican el canon ni sustituyen la Biblia.

## Límites
- No hay guardado persistente, selección de equipo ni animaciones por fotogramas.
- No implementa consumibles ni la economía postcombate completa.
- Es una demo web responsive, no una aplicación móvil instalable.
- Necesita internet para cargar los archivos de `art/`.

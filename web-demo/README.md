# MARPER — Prueba web de combate

Prototipo estático HTML/CSS/JavaScript. No requiere Godot, backend, servidor ni dependencias.

## Ejecutar localmente
Abre \`index.html\` en un navegador moderno con conexión a internet. Los sprites se cargan desde GitHub Raw.

## Publicación
El workflow \`.github/workflows/deploy-marper-web-demo.yml\` publica el contenido de esta carpeta en GitHub Pages al actualizar \`main\` o al lanzarlo manualmente. La primera publicación requiere que GitHub Pages permita despliegues mediante GitHub Actions en la configuración del repositorio.

## Alcance
- Encuentro de prueba: Orfeo corrupto + Sombra que te hace mirar atrás + Sombra pequeña.
- Orfeo usa Canto Roto para dormir a un aliado un turno; el prototipo permite seleccionar el objetivo enemigo pulsando su sprite.
- Equipo: Soñador, Monje y Prometeo puro invocable (liberado en el encuentro anterior).
- Orden: Soñador → Enemigos → Monje → Invocado.
- Acciones y condiciones estructurales tomadas de MARPER-BIBLIA-COMPLETA.md.
- Daño, curación, PV iniciales, incrementos numéricos de Sueño/Lucidez y algunos detalles de IA son valores provisionales de prototipo para probar el ritmo; no se incorporan al canon ni sustituyen la Biblia.
- Los sprites con fondo magenta se procesan en el navegador mediante chroma key; no se alteran los originales.

## Limitaciones conocidas de esta primera pasada
- No hay guardado persistente, selección de equipo ni animaciones por fotogramas.
- No implementa consumibles ni la economía postcombate completa.
- No es todavía una build móvil instalable; es una web responsive.

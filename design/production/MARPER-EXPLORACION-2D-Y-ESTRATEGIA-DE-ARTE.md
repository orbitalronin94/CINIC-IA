# MARPER — Exploración 2D y estrategia de producción de arte

**Estado:** propuesta de producción recomendada para la v1.0.  
**Autoridad:** subordinado a la Biblia MARPER. No modifica los sistemas narrativos ni las reglas de combate ya fijadas.  
**Motor:** Godot 4.x, proyecto 2D.

## 1. Dirección general

MARPER se plantea como un RPG 2D con exploración cenital y combates por turnos:

- **Exploración:** lectura visual y estructura de recorrido inspiradas en los RPG clásicos de vista cenital, como Pokémon de Game Boy Advance y ciertos Final Fantasy 2D.
- **Combate:** presentación separada, con composición más teatral y sprites/ilustraciones de mayor tamaño, tomando como referencia la claridad de los JRPG clásicos.
- **Escenas relevantes:** encuadres propios, retratos o ilustraciones especiales para liberaciones, muertes, contradicciones visuales y momentos de capítulo.
- **Monasterio:** hub reconocible al que se vuelve entre tramos de la aventura, usando los fondos ya existentes como base para habitaciones y conexiones.

No se propone mundo abierto. La exploración será por áreas compactas, conectadas y dirigidas, con límites claros y sin contenido infinito. La estructura concreta debe seguir la progresión de cuatro capítulos de la Biblia.

## 2. Tres escalas de arte

### Nivel A — Exploración

Arte pequeño, reutilizable y económico:
- Tiles de suelo, pared, agua, roca, nieve, arena, madera y vegetación.
- Objetos de escenario: puertas, velas, estanterías, vasijas, estatuas, faroles, columnas, raíces, torii.
- Sprites pequeños para Soñador, Monje y personajes secundarios que realmente caminen por el mapa.
- NPC y criaturas ambientales solo cuando el recorrido necesite su presencia.
- Variantes de paleta y decoración para reutilizar una misma estructura sin que parezca idéntica.

La exploración no necesita los sprites grandes de combate. Los personajes de combate pueden tener una representación reducida específica o un sprite de mapa sencillo, siempre que se mantenga su identidad visual.

### Nivel B — Combate

Arte más grande y legible:
- Sprites o ilustraciones de los dos protagonistas y el invocado.
- Retratos de enemigos menores.
- Versiones corruptas de los mitos y sus formas puras cuando corresponda.
- Fondos de combate específicos por capítulo y, cuando tenga sentido, por encuentro.
- Efectos visuales contenidos para acciones y estados ya definidos por la Biblia.

No se necesita una animación completa cuadro a cuadro para cada enemigo. Se puede empezar con ilustraciones estáticas y animaciones de entrada, golpe, impacto, desaparición y respiración mediante desplazamiento, escala, recorte o deformación sutil. No inventar estados o acciones nuevos solo para justificar animación.

### Nivel C — Escenas relevantes

Arte de producción especial reservado para:
- Prólogo y presentación de protagonistas.
- Primera aparición y liberación de cada mito principal.
- Glosas principales.
- Sacrificio del invocado.
- Caída/ausencia del Monje.
- Juicio de Maat.
- Espejo y despedida de Izanagi e Izanami.
- Final: gesto sencillo del Soñador cerrando los ojos y pregunta final, sin aparición de Marper ni escena posterior.

No todas estas escenas requieren una ilustración exclusiva: se puede lograr impacto con composición, encuadre, silencio, iluminación y reutilización de fondos.

## 3. Estructura de exploración

### Monasterio

Hub compacto, no una ciudad abierta:
- Celda de Pergaminos: punto de partida.
- Scriptorium: Monje, códice y retorno narrativo.
- Convento/claustro: espacio de tránsito y respiración.
- Consola y Abadía de Silicio: áreas vinculadas al misterio del mundo, sin explicar a Marper.

Las habitaciones deben conectarse con puertas, pasillos y transiciones breves. No crear un mapa enorme para rellenar tiempo.

### Cuatro capítulos

Cada capítulo tendrá una pequeña secuencia de espacios conectados, no un mapa infinito:
- Grecia: ruinas, patio de columnas, camino y ribera subterránea.
- Nórdica: paso de piedra, bosque de raíces, puente de hielo y recinto de combate.
- Egipto: corredor funerario, sala de vasijas, umbral de necrópolis y espacio del juicio.
- Japón: sendero de torii, santuario, corredor de madera y recinto del espejo.

Son propuestas de distribución y arte, no nuevas localizaciones canon automáticas. Reutilizar los cuatro fondos de arena actuales para combate y los nueve fondos existentes como base de la identidad visual. Los nuevos fondos del backlog complementan, no sustituyen, los existentes.

## 4. Enemigos: carencia real y objetivo de producción

El catálogo verificado a 30-11-2026 tiene 35 JPEG: 9 fondos, 23 personajes y solo 3 criaturas menores. La campaña tiene doce mitos principales, pero esos personajes no bastan para dar variedad a los encuentros normales.

La necesidad prioritaria es completar **dos familias visuales de enemigos menores por capítulo**. Objetivo inicial: ocho criaturas nuevas, dos por capítulo, además de las tres criaturas ya existentes. No significa que cada criatura deba tener mecánica propia ni que se necesiten ocho jefes.

### Selección prioritaria propuesta

| Capítulo | Enemigo menor A | Enemigo menor B | Motivo |
|---|---|---|---|
| Grecia | Autómata de bronce | Máscara del teatro vacío | Diferenciar piedra/metal y tragedia/representación; evitar duplicar al águila |
| Nórdica | Draugr sin rostro | Guerrero de escudo partido | Dos siluetas humanoides distintas, funeraria y guerrera |
| Egipto | Ushabti agrietado | Escarabajo de obsidiana | Diferenciar figura funeraria y criatura animal |
| Japón | Yūrei de papel | Tsukumogami de campana | Diferenciar aparición humanoide y objeto animado |

Son briefs visuales pendientes de aprobación, no canon ni asignaciones definitivas de los 24 combates. Las propuestas alternativas del backlog original (harpía, cuervo, serpiente, guardián de vasija, oni, tengu, etc.) quedan como reserva, no como producción simultánea.

### Reglas para evitar inflación de trabajo

- Diseñar ocho enemigos que puedan reutilizarse en distintos encuentros y composiciones.
- Crear variantes de color, daño o pose solo cuando el diseño lo permita sin confundir su identidad.
- No hacer un sprite nuevo por cada combate.
- No convertir enemigos menores en nuevos personajes míticos o invocables.
- Mantener la regla narrativa: son manifestaciones del sueño alterado, no necesariamente seres malvados ni servidores conscientes.
- No definir estadísticas, habilidades o reglas nuevas en los briefs de arte.

## 5. Qué se necesita producir

### Tanda de arte prioritaria

1. Ocho enemigos menores: dos por capítulo.
2. Cuatro fondos ambientales adicionales: orilla del río subterráneo, puente de hielo y hierro, umbral de necrópolis y camino de torii bajo la luna.
3. Tilesets de exploración para monasterio y cuatro capítulos, con reutilización de materiales comunes.
4. Sprites pequeños de mapa para Soñador y Monje.
5. Objetos de escenario reutilizables: puertas, velas, estanterías, vasijas, columnas, faroles, raíces y torii.
6. Retratos/ilustraciones especiales solo para escenas donde el impacto narrativo lo justifique.

Los tilesets y sprites de mapa pueden producirse en tandas separadas. No bloquear la implementación de combate esperando a que todo el arte de exploración esté terminado.

## 6. Arquitectura Godot recomendada

Separar escenas y datos por función:

- `world/`: mapas de exploración, colisiones, puertas y puntos de transición.
- `actors/`: sprites pequeños de mapa y NPC.
- `battle/`: escenario de combate, presentación de combatientes y UI.
- `cinematics/`: composición de escenas especiales y secuencias narrativas.
- `data/maps/`: conexiones entre mapas y referencias a escenas.
- `data/encounters/`: composición de enemigos por encuentro, separada de las reglas.
- `assets/tilesets/`, `assets/map_sprites/`, `assets/battle/`, `assets/cinematics/`.

El mapa de exploración no debe contener la lógica del combate. Al iniciar un encuentro, se pasa a la escena de batalla con un ID de encuentro; al terminar, se regresa al mapa y punto correspondiente.

## 7. Alcance y límites

- No mundo abierto.
- No generación procedural de mapas.
- No necesidad de sprites de combate grandes para cada NPC.
- No animación frame-by-frame obligatoria.
- No doblaje obligatorio.
- No añadir crafting, loot, gacha, misiones infinitas ni sistemas ajenos a la Biblia.
- No usar ilustraciones de combate como sustituto de tilesets: son recursos con funciones y escalas diferentes.
- La contradicción narrativa no debe alterar de forma impredecible colisiones, navegación, guardados ni reglas de combate.

## 8. Orden de implementación recomendado

1. Prototipo de un mapa pequeño del Monasterio con tiles temporales y movimiento de Soñador.
2. Transición desde el mapa a la escena narrativa del prólogo.
3. Transición desde exploración a un combate de prueba reutilizando la demo de combate como referencia, no como implementación final.
4. Cerrar la plantilla de datos de mapas y encuentros.
5. Completar las ocho criaturas prioritarias y aprobar sus transparencias.
6. Construir un mapa compacto de cada capítulo con arte temporal donde falten tiles.
7. Incorporar los cuatro fondos ambientales y las escenas especiales.
8. Montar la campaña completa antes del pulido global.

## 9. Criterio de aceptación

La dirección funciona cuando:
- El jugador puede recorrer el Monasterio y al menos un tramo de capítulo en vista cenital.
- Los personajes de mapa se leen bien a tamaño pequeño.
- Los encuentros arrancan y terminan sin perder el estado de la partida.
- Los enemigos menores se reconocen y reutilizan sin parecer jefes.
- Las ilustraciones grandes aparecen solo en combate o escenas con peso dramático.
- La campaña conserva sus doce mitos, cuatro capítulos, veinticuatro encuentros y reglas canónicas.

# MARPER — Motor, arquitectura e interfaces

## Decisión recomendada

**Motor: Godot 4.x estable, proyecto 2D, GDScript.**

Para MARPER no hace falta un motor 3D ni un framework de acción. El juego se apoya en ilustraciones 2D, fondos fijos, cambios de encuadre, texto y combate por turnos. Godot ofrece escenas y nodos 2D, animación, UI, audio, gestión de recursos y exportación multiplataforma sin royalties. GDScript permite iterar rápido y mantener el proyecto sencillo.

No fijar una versión concreta hasta crear el proyecto: elegir la última versión estable disponible en ese momento y dejarla anotada en el repositorio. Evitar versiones beta/RC para producción.

### Alternativas descartadas para este alcance

- **Unity:** capaz, pero añade complejidad, peso y decisiones de pipeline que no aportan una ventaja clara a este juego 2D.
- **Unreal:** desproporcionado para un RPG de fondos e ilustraciones 2D.
- **RPG Maker:** tentador para un RPG por turnos, pero su estructura predeterminada puede encorsetar la presentación cinematográfica y el combate específico de MARPER.
- **Demo web actual:** útil como experimento de interfaz, no como motor de producción ni como base que haya que conservar a toda costa.

**Plataforma inicial recomendada:** PC de escritorio. Mantener controles adaptables para mando y pantalla táctil, pero no prometer versión móvil/consola hasta probar exportación, interfaz y rendimiento en esos dispositivos.

## Dirección visual de interfaz

La interfaz debe parecer parte del mundo de MARPER, no un menú genérico de fantasía.

- Fondos e ilustraciones existentes como protagonistas; la interfaz no debe taparlos innecesariamente.
- Paleta sobria, oscura y legible, con acentos reservados para estados importantes.
- Tipografía de lectura cómoda; texto narrativo con aire y ritmo, combate más compacto.
- Animaciones discretas: fundidos, desplazamiento corto, zoom y cambio de foco.
- Sin exceso de partículas, adornos ni paneles permanentes.
- Diseñar primero para 16:9 y adaptar el layout a otras proporciones sin estirar ilustraciones.

## Interfaces necesarias

### 1. Pantalla de título

Elementos:
- Arte/fondo principal.
- MARPER y subtítulo si se define.
- Nueva partida.
- Continuar (solo si existe una partida guardada).
- Opciones.
- Créditos.

No necesita tienda, perfil online ni conexión.

### 2. Escena narrativa / cinematográfica

Es la interfaz más importante del juego.

Composición:
- Fondo a pantalla completa.
- Personajes colocados sobre el fondo, usando sprites aprobados.
- Caja de diálogo en la franja inferior.
- Nombre del emisor claramente separado del texto.
- Indicador discreto de continuar.
- Controles para avanzar y, si se implementa, pausar/autoavance.

Lenguaje de cámara:
- Plano general para presentar lugares y escala.
- Plano medio para conversaciones.
- Primer plano o zoom para una revelación.
- Cambio de foco entre personajes.
- Fundido para cambiar de escenario o separar momentos.

No hace falta cámara 3D: son encuadres 2D construidos con posición, escala y movimiento de capas/sprites.

### 3. Interfaz de combate

Propuesta de distribución:
- Zona superior/central: enemigos, con objetivos seleccionables.
- Zona inferior/central: Soñador, Monje e Invocado.
- Franja inferior: acciones disponibles, descripción breve y confirmación.
- Indicadores pequeños de vida/estado donde la Biblia y el diseño de combate los requieran.
- Registro de mensajes de combate que no tape a los personajes.

Flujo de uso:
1. El jugador elige personaje/acción según las reglas del combate.
2. Elige objetivo cuando esa acción lo necesite.
3. Confirma.
4. Se resuelve la acción con animación y texto.
5. Se pasa al siguiente turno.

La UI debe mostrar solo información útil para tomar decisiones. No inventar estadísticas, inventario o pantallas de gestión que no estén definidas por el canon.

### 4. Selección de invocación

Solo si el flujo canónico permite elegir entre invocables disponibles en ese momento:
- Mostrar únicamente invocables que el jugador pueda usar.
- Retrato/sprite, nombre y descripción breve.
- Diferenciar claramente disponibilidad y selección.
- Respetar que Izanagi e Izanami no son invocables.

No convertir esto en gacha, colección con rarezas ni tienda.

### 5. Pausa y opciones

- Reanudar.
- Guardar partida, si el punto de la historia permite guardar.
- Cargar partida.
- Opciones de audio.
- Velocidad de texto.
- Pantalla/ventana y resolución si la plataforma lo permite.
- Volver al título.

### 6. Guardado y carga

- Guardado local.
- Mostrar capítulo/escena y fecha/hora del guardado.
- Guardar el identificador estable de la escena, progreso narrativo y estado necesario para reanudar.
- Escritura segura: evitar destruir el guardado anterior si una escritura falla.
- No guardar referencias temporales a nodos de Godot.

### 7. Pantallas de combate terminado

- Victoria: resultado breve y transición a la escena siguiente.
- Derrota: opciones coherentes con el flujo de juego (reintentar o volver al último guardado).
- Evitar pantallas de estadísticas extensas si no aportan al diseño.

## Arquitectura técnica propuesta

Mantener módulos pequeños, con responsabilidades separadas:

- **SceneDirector:** carga y ejecuta escenas narrativas definidas por datos.
- **StageView:** muestra fondo, capas, sprites y posiciones.
- **CameraDirector:** aplica encuadres 2D, zoom, paneo y foco.
- **DialogueController:** emisor, texto, avance, pausa y velocidad.
- **TransitionController:** fundidos y transiciones.
- **BattleController:** estado del combate, turnos, acciones, objetivos y resultado.
- **BattleUI:** presenta opciones y estado; no decide reglas.
- **CombatRules:** reglas puras de combate separadas de la interfaz.
- **GameState:** capítulo, escena actual, progreso y datos persistentes.
- **SaveManager:** serialización, validación y recuperación de guardados.
- **AudioController:** música y efectos, si se incorporan.
- **AssetCatalog:** rutas centralizadas a recursos y validación de archivos.

Principio importante: la interfaz muestra el estado; no contiene las reglas del juego. Así podremos cambiar la presentación sin romper el combate.

## Escenas narrativas basadas en datos

Cada escena debería declararse con campos equivalentes a:

- ID único.
- Fondo.
- Plano/encuadre.
- Personajes visibles.
- Posición y escala de cada personaje.
- Secuencia de líneas de diálogo.
- Acción de cámara/transición.
- Evento que se ejecuta (por ejemplo, iniciar combate).
- ID de la escena siguiente.

Los datos deben poder revisarse sin buscar lógica dispersa en scripts. Se puede usar Resources personalizados de Godot o archivos JSON validados. Recomiendo Resources tipados para integración con el editor y validación temprana.

## Estructura inicial de carpetas

```text
game/
  project.godot
  scenes/
    title/
    narrative/
    battle/
    menus/
  scripts/
    directors/
    dialogue/
    battle/
    state/
    save/
    ui/
  data/
    story/
    encounters/
  assets/
    backgrounds/
    characters/
    creatures/
    ui/
    audio/
  tests/
  export/
```

Los originales se mantienen en `art/`; los recursos procesados para el juego se copian/exportan a `game/assets/`. No modificar originales desde herramientas de preparación.

## Orden de implementación recomendado

1. Crear proyecto Godot y fijar versión.
2. Cargar un fondo y varios sprites desde el catálogo real.
3. Hacer una escena narrativa completa con tres encuadres y diálogo.
4. Añadir transición de escena a combate.
5. Construir una batalla con reglas separadas de la UI.
6. Conectar victoria/derrota con la historia.
7. Añadir guardado/carga y menú.
8. Convertir el guion completo en datos y montar todos los capítulos.
9. Cuando la campaña esté completa, pulir globalmente UI, ritmo, animación, audio y dificultad.

## Decisiones aún pendientes

- [ ] Plataforma de v1.0: PC solamente o también móvil.
- [ ] Relación de aspecto objetivo y soporte ultrawide.
- [ ] Controles definitivos: teclado/ratón, mando y/o táctil.
- [ ] Fuente tipográfica y licencia.
- [ ] Si habrá música/sonido original o se lanzará inicialmente sin audio elaborado.
- [ ] Cómo y cuándo permite guardar la estructura narrativa/canon.
- [ ] Confirmar en la Biblia el flujo exacto de selección/cambio de invocables.

## Criterios de aceptación de la interfaz

- [ ] El texto se lee cómodamente en la resolución mínima acordada.
- [ ] Los fondos y personajes no quedan tapados por paneles innecesarios.
- [ ] Todas las acciones principales se pueden manejar con el método de control elegido.
- [ ] El jugador entiende de quién es el turno, qué acción está eligiendo y qué objetivo recibirá el efecto.
- [ ] El combate se puede completar sin errores de foco o selección.
- [ ] La escena narrativa puede reproducirse completa sin saltos ni bloqueos.
- [ ] La UI se adapta a distintas proporciones sin deformar el arte.


## Actualización de dirección: RPG 2D con exploración cenital

La dirección de producción pasa a combinar exploración cenital por mapas compactos con combate por turnos de presentación separada. Referencias de lenguaje visual: RPG clásicos de vista cenital (Pokémon de GBA y JRPG 2D) para recorrer el mundo; JRPG clásicos para la composición del combate. No es mundo abierto.

### Separación de representación

- **Exploración:** tilesets, colisiones, sprites pequeños de mapa y puntos de interacción.
- **Combate:** escenario separado con sprites/ilustraciones de mayor tamaño y UI propia.
- **Cinemáticas:** fondos, retratos y composiciones especiales para escenas dramáticas relevantes.

No se exige que el sprite de mapa sea el mismo recurso que el sprite de combate. Se prioriza reutilización de tiles y fondos; las ilustraciones de combate no se fuerzan a funcionar como arte de exploración.

### Flujo entre escenas

`WorldMap` mantiene posición y mapa actual. Un punto de interacción solicita al `SceneDirector` una escena narrativa o un encuentro. El combate recibe un ID de encuentro y devuelve el resultado al mapa. Los datos de navegación, narrativa y combate se mantienen separados.

El primer prototipo cenital del Monasterio usa geometría dibujada por código como placeholder. No constituye aprobación de arte ni define todavía el mapa definitivo.

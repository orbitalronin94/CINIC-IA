# MARPER — Checklist de producción hasta v1.0

> Hoja de ruta de producción. No es una ampliación del canon: la Biblia de MARPER sigue siendo la autoridad. Este documento convierte el material existente (lore, arte y textos) en un RPG narrativo lineal 2D terminado.
>
> **Objetivo v1.0:** juego completo, de principio a fin, con cuatro capítulos, encuentros por turnos, escenas narrativas entre combates, guardado, menú y una build distribuible. La duración objetivo inicial es una aventura breve; se ajustará al medir el ritmo del primer capítulo.

## Reglas de producción

- [ ] Mantener la Biblia como fuente de verdad. Si una tarea contradice la Biblia, se corrige la tarea; no se cambia el canon silenciosamente.
- [ ] No introducir mundo abierto, crafting, multijugador, gacha, misiones secundarias infinitas, doblaje, 3D ni sistemas nuevos.
- [ ] Reutilizar los fondos, personajes, criaturas y objetos que ya existen en `art/`.
- [ ] Las cifras de combate que aún no estén fijadas por la Biblia se marcarán como **provisionales** hasta probarlas.
- [ ] Priorizar escenas, encuadres, música/sonido si se incorpora, ritmo y legibilidad antes que añadir más ilustraciones por inercia.
- [ ] No considerar una tarea terminada por existir un archivo: debe estar integrada y probada en el juego.

## Fase 0 — Cerrar alcance y preparar producción

- [ ] Confirmar que esta hoja de ruta es el alcance de v1.0.
- [ ] Revisar la Biblia completa y extraer una lista de requisitos verificables.
- [ ] Crear un registro de decisiones pendientes, contradicciones y datos provisionales.
- [ ] Adoptar Godot 4.x estable como motor recomendado y GDScript como lenguaje inicial; documentar la versión exacta al crear el proyecto.
- [ ] Definir resolución base, relación de aspecto, escalado y diseño adaptable de interfaces.
- [ ] Definir plataformas de lanzamiento de v1.0; recomendación inicial: PC, sin cerrar otras plataformas hasta probarlas.
- [ ] Aprobar el diseño de interfaces y la arquitectura descritos en `design/technical/ARQUITECTURA-INTERFACES-Y-MOTOR.md`.
- [ ] Definir estructura de carpetas del proyecto de juego separada de los documentos de diseño.

**Salida de fase:** alcance congelado, decisiones técnicas mínimas y lista de requisitos.

## Fase 1 — Inventario y preparación del arte

**Trabajo ya preparado:** existe un primer [catálogo de arte](../design/ASSET-CATALOG.md) con los 35 JPEG encontrados en la raíz de `art/`, clasificados por uso y con tamaños de archivo. Este inventario no certifica todavía dimensiones ni aprobación visual; quedan pendientes la medición de resolución, revisión de recortes/transparencia y selección de assets de las tandas. También se ha registrado el espacio inicial de ` EnemigoSombraPequeña.jpeg`.

- [ ] Inventariar todos los archivos de `art/` con nombre, tipo, dimensiones, peso y función prevista.
- [ ] Clasificar cada imagen: personaje, criatura, fondo, objeto, interfaz o referencia.
- [ ] Asociar cada personaje a su estado puro/corrupto cuando corresponda.
- [ ] Asociar cada fondo a su capítulo o escena.
- [ ] Detectar nombres inconsistentes, espacios iniciales, tildes y duplicados.
- [ ] Revisar visualmente todos los JPEG originales; no dar por buena una conversión automática sin inspección.
- [ ] Preparar PNG con transparencia para sprites que la necesiten, conservando siempre los originales.
- [ ] Comprobar recortes, halos, bordes y pérdida de partes del personaje en cada PNG.
- [ ] Normalizar pivotes, tamaño de lienzo y escala de presentación sin deformar las ilustraciones.
- [ ] Crear un catálogo visual de assets aprobado.
- [ ] Marcar assets que falten para escenas concretas; solo entonces decidir si hace falta producir arte adicional.

**Salida de fase:** catálogo de arte revisado y assets listos para integración.

## Fase 2 — Guion lineal completo

**Base narrativa preparada:** [dossier de dirección narrativa](../design/narrative/MARPER-DOSSIER-DIRECCION-NARRATIVA.md), subordinado a la Biblia, con los arcos de los cuatro capítulos, personajes nuevos, pilares de puesta en escena y discrepancias pendientes.

- [ ] Crear el índice de escenas desde el prólogo hasta el epílogo.
- [ ] Ordenar los cuatro capítulos: Grecia, Nórdica, Egipcia y Japonesa.
- [ ] Definir la secuencia narrativa exacta de cada uno de los doce mitos/encuentros.
- [ ] Especificar qué ocurre antes y después de cada combate.
- [ ] Integrar las doce glosas principales en sus puntos narrativos.
- [ ] Revisar las glosas para que respeten el rango previsto de 150–200 palabras y la voz del proyecto.
- [ ] Integrar las líneas de combate del Soñador y del Monje sin convertirlas en doblaje.
- [ ] Escribir los diálogos de transición imprescindibles entre capítulos.
- [ ] Definir entradas, salidas, silencios, pausas y fundidos de cada escena.
- [ ] Especificar fondo, encuadre, personajes visibles, posición, texto, emisor y condición de avance por escena.
- [ ] Revisar que Izanagi e Izanami se despidan y no se conviertan en invocables.
- [ ] Revisar que los tres nuevos personajes (Gárgola del Campanario, Escriba Ciego y Niña de las Velas) conserven sus comportamientos propios y no se conviertan en sistemas generales.
- [ ] Hacer una lectura completa del guion de corrido para detectar saltos, contradicciones y escenas redundantes.

**Salida de fase:** guion cerrado y lista de escenas implementable.

## Fase 3 — Base técnica del juego

- [ ] Crear el proyecto Godot 2D limpio.
- [ ] Configurar resolución, escalado, ventanas, input y ajustes de accesibilidad básicos.
- [ ] Crear un cargador central de assets con rutas verificadas.
- [ ] Crear un controlador de escenas que permita cambiar fondo, cámara/encuadre y personajes.
- [ ] Crear el sistema de diálogo: nombre del emisor, caja de texto, avance, pausa y opciones si el guion las requiere.
- [ ] Crear transiciones: fundido, entrada/salida de personajes y cambio de escenario.
- [ ] Crear controlador de secuencia para encadenar escenas sin código específico por cada una.
- [ ] Crear gestor de estado de historia: capítulo, escena actual y encuentros completados.
- [ ] Crear guardado y carga; comprobar que una partida puede reanudarse tras cerrar el juego.
- [ ] Crear menú inicial, pausa, opciones básicas y pantalla de créditos.
- [ ] Añadir registro de errores y comprobaciones para assets ausentes.
- [ ] Preparar una build de prueba ejecutable desde el principio.

**Salida de fase:** el motor puede reproducir una secuencia narrativa completa y guardar el progreso.

## Fase 4 — Sistema de combate por turnos

- [ ] Implementar la formación canónica: Soñador, Monje y un Invocado.
- [ ] Implementar selección de acciones y objetivos.
- [ ] Implementar orden de turnos, resolución de acciones y fin de ronda.
- [ ] Implementar estados y reglas que ya estén definidos en la Biblia.
- [ ] Implementar Glosa, Corrupción, Sueño, Lucidez y Fichas exactamente según el canon.
- [ ] Implementar enemigos, grupos y jefes respetando los encuentros definidos.
- [ ] Implementar animaciones sencillas de ataque, impacto, estado y derrota usando el arte disponible.
- [ ] Implementar mensajes de combate legibles y coherentes con el tono narrativo.
- [ ] Añadir victoria, derrota y retorno a la escena narrativa correspondiente.
- [ ] Crear pruebas automatizadas o escenarios de test para las reglas importantes.
- [ ] Ajustar valores provisionales mediante pruebas; documentar cada ajuste sin presentarlo como canon hasta su aprobación.
- [ ] Comprobar que no hay bloqueos por objetivos inválidos, estados permanentes o turnos sin acción.

**Salida de fase:** combate completo, reproducible y coherente con la Biblia.

## Fase 5 — Construcción de la campaña completa

La prioridad será llegar a una versión jugable de principio a fin, no detener la producción para pulir un capítulo mientras los demás aún no existen. Se hará primero una prueba técnica pequeña de cada sistema; después se montará el contenido completo con una calidad visual provisional pero consistente.

- [ ] Montar el prólogo completo en la Abadía de Silicio.
- [ ] Montar los tres encuentros griegos, sus escenas previas/posteriores y glosas.
- [ ] Montar los tres encuentros nórdicos, sus escenas previas/posteriores y glosas.
- [ ] Montar los tres encuentros egipcios, sus escenas previas/posteriores y glosas.
- [ ] Montar los tres encuentros japoneses, sus escenas previas/posteriores y glosas.
- [ ] Integrar las escenas especiales y los personajes propios de cada encuentro.
- [ ] Montar el epílogo y el cierre completo.
- [ ] Conectar todas las escenas y combates en una única progresión sin saltos.
- [ ] Asegurar que el jugador puede llegar desde Nueva partida hasta el final.
- [ ] Añadir guardados en puntos coherentes con el flujo de la historia.
- [ ] Hacer una pasada de consistencia narrativa y funcional de toda la campaña.

**Salida de fase:** campaña completa de principio a fin, aunque todavía pendiente de pulido global.

## Fase 6 — Pulido global y equilibrio

- [ ] Revisar y mejorar las interfaces de título, narrativa, combate, pausa, opciones y guardado.
- [ ] Ajustar encuadres, zoom, paneos y cambios de cámara de todas las escenas.
- [ ] Ajustar composición y escala de personajes respecto a cada fondo.
- [ ] Pulir animaciones, transiciones y efectos visuales.
- [ ] Ajustar dificultad y valores provisionales a lo largo de los doce encuentros.
- [ ] Revisar continuidad de invocaciones y estados entre encuentros.
- [ ] Revisar el ritmo de texto, silencios y duración de las escenas.
- [ ] Añadir música y efectos de sonido si se dispone de recursos adecuados y con licencia clara.
- [ ] Revisar tipografía, legibilidad, controles y adaptación a distintas resoluciones.
- [ ] Eliminar textos de prueba, marcadores temporales y referencias de desarrollo visibles.
- [ ] Revisar que el tono visual y narrativo sea consistente en los cuatro capítulos.

**Salida de fase:** campaña completa y pulida, lista para QA.

## Fase 7 — Presentación y acabado

- [ ] Ajustar encuadres y cambios de cámara para que cada escena tenga intención visual.
- [ ] Ajustar composición y escala de personajes respecto a cada fondo.
- [ ] Añadir efectos de transición y efectos visuales solo donde ayuden a la lectura.
- [ ] Añadir música y efectos de sonido si se dispone de recursos adecuados y con licencia clara.
- [ ] Pulir tipografía, caja de diálogo, HUD de combate y menús.
- [ ] Añadir opciones de volumen, ventana/pantalla completa y velocidad de texto.
- [ ] Añadir créditos y atribuciones de recursos externos si los hubiera.
- [ ] Eliminar textos de prueba, marcadores temporales y referencias de desarrollo visibles.
- [ ] Revisar que el tono visual y narrativo sea consistente en los cuatro capítulos.

## Fase 8 — QA y candidato a lanzamiento

- [ ] Completar una partida desde nueva partida hasta el epílogo.
- [ ] Completar una segunda partida cargando desde distintos puntos de guardado.
- [ ] Probar victoria, derrota, reinicio y reanudación de cada encuentro.
- [ ] Probar todas las acciones y estados del combate.
- [ ] Probar cada transición y cada escena en el orden previsto.
- [ ] Comprobar que no faltan imágenes, fuentes, sonidos ni archivos en la build exportada.
- [ ] Comprobar rendimiento y tiempos de carga en el hardware objetivo.
- [ ] Revisar errores de texto, nombres, tildes y continuidad.
- [ ] Comprobar que los archivos de guardado sobreviven a una actualización normal.
- [ ] Preparar builds limpias para cada plataforma acordada.
- [ ] Crear una lista de errores conocidos; ninguno puede impedir terminar la campaña o corromper una partida.
- [ ] Congelar contenido y corregir solo errores de lanzamiento.

**Puerta de calidad:** campaña terminable, guardados fiables, sin bloqueos críticos y con todos los recursos incluidos.

## Fase 9 — v1.0

- [ ] Etiquetar versión `v1.0.0`.
- [ ] Publicar builds y notas de versión.
- [ ] Publicar instrucciones de controles y requisitos.
- [ ] Publicar créditos y licencias.
- [ ] Archivar el estado exacto del proyecto que produjo la build.
- [ ] Abrir una lista separada de mejoras posteriores; no retrasar v1.0 por extras fuera del alcance.

---

## Criterio de terminado de v1.0

La v1.0 está terminada cuando:

- [ ] Se puede iniciar una partida nueva y llegar al epílogo sin intervención del editor.
- [ ] Los cuatro capítulos y los doce encuentros previstos están presentes.
- [ ] Las escenas narrativas conectan todos los encuentros y el final cierra la historia.
- [ ] El combate por turnos aplica las reglas canónicas.
- [ ] Los personajes, fondos y criaturas necesarios están integrados y se muestran correctamente.
- [ ] El progreso se guarda y carga correctamente.
- [ ] Existe una build distribuible para las plataformas acordadas.
- [ ] No quedan errores críticos que impidan jugar o terminar la campaña.

## Estado inicial conocido

- **Lore y estructura:** Biblia y documentación narrativa existentes; falta convertirlas en guion de escenas completo.
- **Arte:** existe un conjunto importante de JPEG en `art/`, incluidos personajes, criaturas y fondos; falta inventario formal, revisión visual y preparación final para el motor.
- **Prototipo:** existe una demo web de combate experimental; no equivale al juego ni sustituye la implementación en Godot.
- **Motor de producción:** todavía no hay una base Godot de producción verificada.
- **v1.0:** no iniciada como build de lanzamiento.

## Siguiente tarea activa

**Fase 1: inventario verificable de `art/` y aprobación de arquitectura.** Generar el catálogo de assets, validar nombres/dimensiones y cerrar las interfaces y el motor antes de implementar el contenido completo.

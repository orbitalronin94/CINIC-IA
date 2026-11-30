# MARPER

> **El monje escribió: como esto es real, Marper también puede ser real.**  
> **La glosa no explica. La glosa registra.**

**MARPER** es un proyecto de videojuego de fantasía oscura que mezcla mitología, imaginería monástica gótica y corrupción digital. Su mundo existe dentro del sueño de Marper: una realidad que se sostiene mientras el Soñador protege al Monje y este registra, mito a mito, las contradicciones del sueño.

Este repositorio reúne el desarrollo visual, narrativo y las herramientas de producción del juego.

---

## El mundo

Marper duerme. El mundo que sueña no sabe que es un sueño.

En un monasterio de silicio, el **Soñador** protege al **Monje**, el último glosador, mientras este escribe las revelaciones que pueden corregir los mitos. Las historias de distintas tradiciones aparecen deformadas por la corrupción de Marper: dioses, héroes y criaturas deben enfrentarse a la versión que el sueño ha escrito para ellos.

La glosa no es una explicación omnisciente ni una excusa para reescribirlo todo. Es un registro de contradicciones. El jugador avanza sosteniendo esa tensión: proteger al que escribe y descubrir qué hay detrás de cada mito.

## Identidad visual

- Fantasía oscura gótica con lenguaje visual seinen.
- Arquitectura de catedrales, conventos, criptas, scriptoriums y templos.
- Tecnología integrada en lo religioso: circuitos, cobre, pantallas y códices.
- **Cian/teal** para escritura, tinta y señales de conocimiento.
- **Violeta/magenta** para corrupción y presencia del sueño.
- **Oro** para formas puras, restauración y revelación.
- Personajes preparados sobre fondo magenta para facilitar su recorte; escenarios concebidos sin personajes.

La dirección artística busca que mitología, arquitectura religiosa y corrupción digital parezcan partes de un mismo universo.

## Estructura del juego

La estructura narrativa establecida contempla cuatro capítulos:

1. **Griego**
2. **Nórdico**
3. **Egipcio**
4. **Japonés**

El recorrido reúne doce mitos o revelaciones:

| Capítulo | Mitos y revelaciones |
|---|---|
| Griego | Prometeo, Orfeo, Hades y Perséfone |
| Nórdico | Thor, Fenrir, Ragnarok |
| Egipcio | Osiris, Isis, Maat |
| Japonés | Tsukuyomi, Amaterasu, Izanagi e Izanami |

Izanagi e Izanami forman parte del encuentro final japonés; **no son invocables**. Al liberarlos, se despiden y se marchan.

## Personajes y criaturas

### Protagonistas

- **Soñador:** protege al Monje durante los enfrentamientos.
- **Monje:** último glosador; su escritura es el centro de la progresión narrativa.

### Criaturas y presencias del mundo

Entre los diseños y conceptos ya incorporados al proyecto están:

- Águila de Prometeo.
- Sombra que te hace mirar atrás.
- Enemigo Sombra Pequeña.
- **Gárgola del Campanario:** cámara de Marper; observa y transmite la mirada del soñador.
- **Escriba Ciego:** uno de los antiguos glosadores, atrapado repitiendo la negación de la realidad.
- **Niña de las Velas:** una aparición del Convento que apaga luces sin comprender lo que provoca.

Los tres últimos personajes tienen lore propio. Sus descripciones y reglas de encuentro deben mantenerse subordinadas a la Biblia del proyecto: no convertir una idea de personaje en un sistema global nuevo sin revisar el canon.

## Combate y sistemas narrativos

El diseño establecido es un combate por turnos. El equipo está formado por el Soñador, el Monje y un invocado; los encuentros enfrentan al grupo con varios enemigos o con un jefe acompañado de criaturas.

Los conceptos centrales del diseño son:

- **Glosa:** registrar y corregir la contradicción del mito.
- **Corrupción:** la deformación que Marper imprime sobre las historias.
- **Sueño y Lucidez:** dimensiones de la estabilidad y percepción del mundo.
- **Fichas:** tokens de cobre integrados en la iconografía y el universo.

Las condiciones particulares de cada criatura pertenecen a su encuentro. No se presentan aquí como sistemas universales adicionales.

## Escenarios y arte

La carpeta [art/](art/) contiene los sprites originales y los escenarios creados para el proyecto. Entre los fondos ya presentes están:

- Scriptorium.
- Convento.
- Celda.
- Consola.
- Abadía de Silicio.
- Arenas griega, nórdica, egipcia y japonesa.

También hay diseños de personajes en versiones puras y corruptas, además de criaturas y personajes originales del universo.

### Torneos de generación

[art/sprites/tournament/](art/sprites/tournament/) conserva las tandas de generación organizadas por semilla:

- `MARPER-SEED-01` a `MARPER-SEED-20`.
- Cada lote está separado para poder comparar resultados.
- Los lotes incluyen personajes, objetos, fondos, hojas de contacto y manifiestos cuando están disponibles.

Los resultados del torneo son material de selección y producción; no implican que cada imagen esté aprobada como arte final.

### Formatos y transparencia

Los JPEG originales se conservan como fuentes. JPEG no admite canal alfa. Las copias PNG transparentes se preparan por separado en `art/sprites/characters-transparent/`; deben revisarse visualmente antes de considerarlas sprites definitivos, especialmente en bordes, cabello y detalles próximos al fondo.

## Documentación del proyecto

| Documento | Contenido |
|---|---|
| [Catálogo de arte](design/ASSET-CATALOG.md) | Inventario verificado de los JPEG originales en `art/`, con incidencias de nombres y preparación pendiente. |\n| [Regla global de contradicción](design/narrative/MARPER-REGLA-DE-CONTRADICCION-GLOBAL.md) | Dirección transversal: contradicciones visuales, de diálogo, objetos, memoria y continuidad sin árbitro definitivo. |\n| [Dossier de dirección narrativa](design/narrative/MARPER-DOSSIER-DIRECCION-NARRATIVA.md) | Pilares del lore, arco de los cuatro capítulos, personajes nuevos y preparación del guion de escenas. |
| [Final canónico](design/narrative/MARPER-FINAL-CANONICO.md) | Cierre definitivo: el personaje cierra los ojos y deja la pregunta sin respuesta. |\n| [12 glosas principales](design/narrative/MARPER-12-GLOSAS-PRINCIPALES.md) | Textos narrativos principales, uno por revelación. |
| [Diálogos de combate](design/narrative/MARPER-DIALOGOS-COMBATE.md) | Banco de frases del Soñador y del Monje. |
| [Tablas procedurales](design/narrative/MARPER-TABLAS-PROCEDURALES.md) | Plantillas y tablas para variaciones narrativas controladas. |
| [Especificación visual del torneo](art/spec/MARPER-MD-TORNEO-EXTENSO-V3.md) | Dirección artística y prompts de referencia para la generación de assets. |
| [Índice de tandas](art/sprites/tournament/README.md) | Organización de las veinte tandas de sprites. |

**Autoridad de canon:** la Biblia completa de MARPER define personajes, acontecimientos y reglas. La [Regla global de contradicción](design/narrative/MARPER-REGLA-DE-CONTRADICCION-GLOBAL.md) gobierna cómo se presentan y se mantienen abiertas las contradicciones narrativas; no autoriza a romper las reglas mecánicas ni a resolver una versión como verdadera.

## Alcance

MARPER está concebido como una experiencia narrativa compacta de combate por turnos, no como un mundo abierto. El alcance definido no incluye crafting, multijugador, gacha, misiones secundarias infinitas, doblaje ni escenarios 3D.

La prioridad actual es completar y revisar los recursos visuales y narrativos, mantener el canon consistente y preparar una base ordenada para la implementación del juego.

## Estado del proyecto

**En desarrollo.** El repositorio ya contiene una base visual y narrativa considerable, pero los assets y documentos no deben confundirse con un juego terminado. Quedan tareas de selección y revisión de sprites, transparencia, integración de recursos, validación de encuentros y desarrollo de la implementación jugable.

El objetivo es construir el juego a partir de una identidad propia y de un alcance controlado, sin inflar el proyecto con sistemas que no pertenecen a su diseño.

---

*MARPER — La glosa no explica. La glosa registra.*

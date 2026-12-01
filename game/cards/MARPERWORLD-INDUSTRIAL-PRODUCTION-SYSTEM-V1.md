# MARPERWORLD — Sistema industrial de producción de cartas V1

**Objetivo:** producir una colección inicial de 151 cartas con calidad y coherencia controladas, no maximizar el número bruto de imágenes.

**Principio:** una imagen generada es un candidato. Una carta solo existe como producto terminado cuando supera todas las puertas de calidad y tiene trazabilidad completa.

## 1. Escala de producción

- Colección inicial: 151 cartas numeradas 001–151.
- Marper 000: carta secreta no obtenible, no jugable y fuera de la colección.
- Lotes de prompts: 47 + 47 + 47 + 10 cartas.
- Variantes por carta: 20 bloques comparables.
- Total objetivo: 3.020 imágenes candidatas.
- Cada carta conserva la misma semilla en los 20 bloques; el bloque cambia el guidance scale. Esto permite comparar el efecto del parámetro sin mezclarlo con otra semilla.
- Resolución de generación actual: 768 × 1152, orientación vertical 2:3.
- Motor: Sana Sprint 1.6B, inferencia CPU. La generación actual usa 2 pasos como prueba de producción; no se debe confundir rapidez de muestreo con calidad final.

## 2. Cadena de producción

| Fase | Entrada | Salida | Puerta de calidad |
|---|---|---|---|
| 00. Diseño | Biblia, mecánica y huecos del set | Ficha de carta | Identidad, región y función claras; canon separado de propuestas |
| 01. Prompt | Ficha aprobada | Prompt versionado | Sujeto legible, fondo específico, composición vertical y negativos |
| 02. Generación | Prompt + semilla + bloque | Imagen + manifest | Archivo íntegro, parámetros y tiempos registrados |
| 03. QA técnico | Candidatos | Informe de defectos | Resolución, decodificación, tamaño, duplicados y metadatos |
| 04. Selección visual | Hoja comparativa de 20 variantes | Ganadora provisional + suplentes | Revisión humana de lore, anatomía, silueta, fondo y legibilidad |
| 05. Postproducción | Ganadora provisional | Máster de arte | Recorte, limpieza, color, detalle y prueba a tamaño real |
| 06. QA de colección | Máster + cartas vecinas | Carta aprobada | No duplica siluetas, paletas, fondos o funciones sin intención |
| 07. Integración | Arte y diseño de juego | Carta jugable/documental | Ficha, rareza, texto, reglas y arte enlazados |
| 08. Release | Set aprobado | Versión de colección | Manifiesto, procedencia, licencia y hashes archivados |

## 3. Estados obligatorios por carta

Usar exactamente estos estados en el manifiesto maestro:

- `IDEA`: concepto aún no validado.
- `PROMPT_READY`: identidad, lore y prompt revisados.
- `GENERATED`: hay candidatos de uno o más bloques.
- `TECH_QA_PASS`: archivos legibles y técnicamente válidos.
- `VISUAL_REVIEW`: candidatos listos para inspección artística.
- `WINNER_PROVISIONAL`: mejor candidato elegido, aún sin postproducción.
- `ART_FINAL`: máster corregido y probado en tamaño de carta.
- `LORE_APPROVED`: no contradice canon; las propuestas siguen etiquetadas como propuestas.
- `GAMEPLAY_APPROVED`: texto y reglas revisados.
- `RELEASED`: todos los controles superados.
- `BLOCKED`: bloqueo con motivo explícito.
- `REGENERATE`: prompt o generación deben repetirse.

No saltar estados. No marcar `RELEASED` por el mero hecho de que exista un JPEG.

## 4. Selección artística

La automatización debe ordenar y filtrar, nunca declarar por sí sola que una imagen es buena.

### Rechazo técnico automático
- Imagen corrupta o ilegible.
- Dimensiones equivocadas o archivo truncado.
- Duplicado exacto de otra variante de la misma carta.
- Archivo ausente del manifiesto o metadatos incompatibles.

### Señales de revisión, no motivos automáticos de rechazo
- Contraste demasiado bajo o demasiado alto.
- Sujeto demasiado pequeño.
- Fondo genérico o visualmente vacío.
- Silueta confusa a tamaño reducido.
- Anatomía, manos, armas, alas o extremidades defectuosas.
- Texto falso, runas pseudo-legibles, marcos o marcas de agua.
- Repetición excesiva de composición entre cartas.

### Rúbrica humana (0–5 por dimensión)
1. Fidelidad a la identidad y al lore.
2. Composición y lectura inmediata.
3. Calidad del fondo y narración ambiental.
4. Silueta y legibilidad a tamaño de carta.
5. Anatomía, materiales y acabado.
6. Diferenciación respecto al resto de la colección.

La puntuación orienta la comparación; no sustituye el juicio. Una contradicción de canon, un defecto grave o una identidad ilegible bloquean la carta aunque la media sea alta. Registrar ganadora y hasta dos suplentes, con motivo de elección y defectos residuales.

## 5. Manifiesto de trazabilidad

Cada candidato debe conservar:

- ID de carta y nombre canónico/provisional.
- Revisión del prompt y hash del prompt.
- Semilla fija, número de bloque y guidance scale.
- Modelo y revisión exacta del modelo, versiones de Python/PyTorch/Diffusers.
- Resolución, pasos, dtype, dispositivo y threads.
- Ruta, SHA-256, dimensiones, bytes y tiempo de generación.
- Resultado de QA y banderas.
- Decisión visual, responsable/revisor, puntuaciones y motivo.
- Estado de licencia/procedencia del modelo y de cualquier recurso externo.

Nunca sobrescribir el original generado. La postproducción crea un nuevo máster y conserva el vínculo con su candidato fuente.

## 6. Control de coherencia de la colección

Antes de aprobar el arte final, comparar la carta con las demás de su familia y región. Vigilar:
- Siluetas y poses repetidas.
- Fondos intercambiables o genéricos.
- Exceso de personajes frente a criaturas, lugares, reliquias y acontecimientos.
- Deriva de paleta o proporciones.
- Personajes que contradigan la Biblia de Marper.
- Entidades de acontecimiento tratadas por error como enemigos invocables.

Ragnarök es un acontecimiento, no un jefe. Izanagi e Izanami no son invocables. La Gárgola del Campanario conserva su función de cámara. Marper no se convierte en un avatar humano visible; la carta 000 es abstracta, secreta y no jugable.

## 7. Métricas industriales

Publicar por lote y por carta:
- Candidatos esperados, generados, fallidos y faltantes.
- Tiempo medio/mediano por imagen y por bloque.
- Minutos de instalación y carga del modelo por runner.
- Coste de cómputo en runner-minutes.
- Tasa de rechazo técnico y duplicados.
- Cartas que pasan a revisión, ganadoras provisionales y aprobadas.
- Regeneraciones por causa.
- Porcentaje de cartas con fondo específico y prueba de legibilidad completada.

No usar pérdida, velocidad, contraste ni puntuación automática como sustituto de calidad artística. La cifra principal es **cartas RELEASED / cartas objetivo**, acompañada de defectos abiertos.

## 8. Regla de escalado

No lanzar nuevas tandas masivas si el lote anterior revela un defecto sistemático de prompt, composición o inferencia. Corregir una vez en la plantilla común, versionar el cambio y regenerar solo las cartas afectadas. Mantener el prompt anterior y sus candidatos para poder comparar.

**Criterio de éxito:** 151 cartas coherentes, diferenciadas, legibles y trazables. No 151 archivos generados a cualquier precio.

## 9. Hallazgos del primer control de calidad (01-12-2026)

Se inspeccionó la hoja de contacto del bloque 01 (47 imágenes) y se compararon los mismos 47 IDs entre los bloques 01 y 20.

- La correlación media de píxel entre ambos bloques fue aproximadamente **0,979**; el error absoluto medio fue aproximadamente **4,82/255**. No hubo duplicados byte a byte, pero la composición resultó casi idéntica.
- El rango de guidance 4,30–4,68 no está produciendo diversidad suficiente para justificar un torneo de 20 candidatos.
- En la muestra aparecen fallos de seguimiento del concepto: criaturas representadas como humanoides, personajes convertidos en armaduras genéricas, marcos decorativos, pseudo-texto y cielos excesivamente rosados/magenta.
- Por tanto, las imágenes V1 se conservan como línea base experimental, **no se consideran ganadoras ni arte aprobado**.

### Acción correctiva V2

Se ha preparado una matriz de 20 prompts compositivos realmente distintos por carta, manteniendo la semilla fija. Cambia la cámara, la escala del sujeto, la relación sujeto/entorno y la iluminación. Se han añadido anclas visuales explícitas para cinco conceptos piloto (Escriba Ciego, Niña de las Velas, Fenrir, Ciervo de las Cenizas y Maat).

El piloto V2 está separado de la producción V1: cinco cartas × cinco variantes representativas (bloques 1, 5, 10, 15 y 20). Sana Sprint se ejecuta sin su reescritura automática de prompts para comprobar mejor la obediencia al prompt original. No se escala V2 a las 151 cartas hasta revisar visualmente el piloto.

**Puerta de salida del piloto:** la variante debe representar el sujeto correcto, respetar la anatomía/familia, mostrar el entorno requerido, evitar marcos y pseudo-texto, y diferenciarse de forma clara de las otras variantes. Si falla, se corrige el prompt antes de producir el set completo.

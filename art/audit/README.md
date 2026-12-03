# MARPER — Asset curation audit (2026-12)

## Inventario verificado en main

- **23 referencias originales** seleccionadas por el autor en `art/` (la colección de referencia debe seguir siendo patrón visual prioritario).
- **151 cartas** con contact sheets: BATCH-01 (47) y BATCH-02-04 (104).
- **2.727 candidatos registrados** en `candidate_audit.json`: 810 del lote 01 y 1.917 de los lotes 02–04.
- **275 archivos duplicados exactos registrados**: 47 en BATCH-01 y 228 en BATCH-02-04.
- **20 MARPER-SEED**, cada uno con 50 assets: 21 personajes, 15 objetos y 11 fondos = 1.000 assets.
- **11 bloques Sana Sprint** con 47 PNG cada uno = 517 imágenes. Bloques presentes: 01, 02, 04, 05, 06, 11, 12, 14, 15, 17 y 18.
- Total de las tres colecciones anteriores: **4.244 imágenes/candidatos registrados**, sin contar las 23 referencias y otras imágenes de arte fuera de estas colecciones. Los candidatos de cartas son rutas externas al repo y sus contact sheets sí están en el repo.

## Estado de selección real

Los dos `candidate_audit.json` mantienen todos los candidatos como `pending_manual_review`. Los indicadores técnicos (resolución, luminancia, duplicados) no sustituyen la evaluación visual. No hay 151 ganadores aprobados registrados en estos manifiestos.

## Hallazgos de triage

### 1. MARPER-SEED-01…20
Los 20 README/manifiestos describen la misma familia `MARPER-SEINEN-CYBERPUNK-01`, con paleta común. Sin embargo, la descripción de personajes pide explícitamente `chibi-seinen`, proporción cabeza/cuerpo 1:3 y ojos grandes. Esto es un conflicto de diseño con la dirección adulta gótico-ciberpunk. **Clasificación provisional: no usar los personajes como referencias positivas del estilo adulto**; conservarlos para rescatar accesorios, paleta, detalles de vestuario o siluetas si la inspección lo justifica. Evaluar fondos y objetos por separado: no rechazarlos por el fallo de proporciones de personajes.

### 2. MARPER-SANA-SPRINT-1.6B
Hay 11 bloques completos de 47 PNG. La auditoría visual previa cubrió BLOCK-11, 12 y 14 (141 PNG): se rescataron escenarios de Scriptorium/Abadía de Silicio y arenas; los problemas recurrentes de personajes fueron proporción infantil/chibi, anatomía, accesorios y separación de fondo. En algunos resultados el magenta no era un `#FF00FF` limpio. Los bloques 01, 02, 04, 05, 06, 15, 17 y 18 quedan pendientes de inspección visual por imagen. No declarar ganadores por CFG.

### 3. Cartas V1
Los contact sheets existentes cubren las 151 cartas. El QA de BLOCK-01 vs BLOCK-20 midió correlación media 0,9789 y diferencia absoluta media 4,82/255; la variación de CFG fue demasiado estrecha para un torneo útil. Ejemplos observados: Escriba Ciego genérico/armado; Niña de las Velas sin interacción de vela legible; Ciervo de las Cenizas convertido en humanoide; Novicia sin Rostro dominada por pseudo-tipografía; Maat con marco decorativo intrusivo. No aprobar ninguna carta desde la comparación CFG 01/20.

## Rúbrica

- **KEEP**: silueta reconocible, identidad correcta, proporción adulta, pose/objeto legibles, fondo con contexto, luz y contraste, coherencia con las 23 referencias.
- **REWORK**: concepto fuerte con fallos corregibles de anatomía, encuadre, manos, luz o separación.
- **REJECT**: chibi/infantil, identidad equivocada, anatomía rota, objeto ilegible, fondo vacío, pseudo-texto dominante, marco incrustado o deriva estética.
- **BACKGROUND-KEEP** y **OBJECT-KEEP**: valorar por separado de personajes.
- Registrar siempre una razón; no borrar los descartes.

## Próxima secuencia de trabajo

1. Abrir el visor `index.html` para revisar los 151 contact sheets y las generaciones por lote.
2. Inspeccionar primero los 20 seeds por categorías: personajes, objetos, fondos. La primera pasada debe descartar incompatibilidades de diseño, no detalles menores.
3. Auditar Sana Sprint por bloque completo, empezando por los bloques aún no revisados (01, 02, 04, 05, 06, 15, 17, 18).
4. Tras la inspección visual, crear `classification.json` con estado, razón, asset y relación con referencia original. Nunca convertir los flags técnicos en etiquetas de entrenamiento automáticamente.

## Limitación de esta pasada

Esta pasada es un inventario técnico y una clasificación de riesgo basada en manifiestos, QA previo y metadatos. No se afirma que se hayan inspeccionado visualmente los 1.000 assets de SEED ni los 376 PNG de bloques pendientes. El visor permite continuar esa revisión con las imágenes fuente reales.

# MarperWorld — auditoría del archivo de artefactos y torneos de cartas

Fecha: 2026-12-06. Esta auditoría separa imágenes fuente de entrenamiento, artefactos de torneos de generación y composiciones/contact sheets.

## Inventario heredado (auditoría automática; revisión visual pendiente)

El inventario reproducible de 1.582 registros encontró:

| Grupo | Archivos | Estado inicial |
|---|---:|---|
| Sana Sprint 1.6B generado | 517 | Sin revisión visual individual |
| Torneos legacy — personajes | 420 | Candidatos negativos por prompt antiguo; no positivos |
| Torneos legacy — entornos | 220 | Sin revisar |
| Torneos legacy — objetos | 300 | Sin revisar |
| Arte raíz legacy | 35 | Manifest legacy; revisar si se pretende reusar |
| Sprites maduros entrantes | 24 | Candidatos positivos por inventario previo; verificar su manifest específico |
| Hojas de contacto derivadas | 60 | No entrenar |
| Referencias externas | 6 | No entrenar como imágenes propias |

El refresh alternativo del inventario registra 1.558 imágenes porque no incluye los 24 sprites entrantes; no son 24 imágenes perdidas, sino una diferencia de alcance entre snapshots. Ambos inventarios coinciden en los 517 Sana, 420 personajes legacy, 220 entornos, 300 objetos y 95 grupos de duplicados exactos.

## Torneos MarperWorld 151 — volumen comprobado

Los paquetes de revisión de candidatos contienen 151 cartas con 2.727 renders candidatos:

| Lote | Cartas | Renders | Duplicados exactos señalados | Renders restantes |
|---|---:|---:|---:|---:|
| Batch 01 | 47 | 810 | 47 | 763 |
| Batch 02–04 | 104 | 1.917 | 228 | 1.689 |
| **Total** | **151** | **2.727** | **275** | **2.452** |

No faltan imágenes en los paquetes. Los 2.727 candidatos siguen marcados como pending_manual_review: las métricas de brillo, contraste y duplicación no sustituyen una elección visual. El número de candidatos por carta oscila entre 15 y 20.

### Hallazgo visual preliminar en cartas clave

He comparado las hojas de contacto de las cartas 017, 018, 043 y 044. El problema no es sólo la paleta: varias series repiten prácticamente la misma composición en 15–20 bloques y no representan el sujeto de la carta.

- **017 — Gárgola del Campanario:** las 20 variantes muestran una figura humana encapuchada frente a una catedral; no aparece una gárgola reconocible. Rechazar como arte de personaje; conservar, como mucho, una referencia de arquitectura/silueta.
- **043 — Prometeo Corrupto:** las variantes muestran una calle y una figura humana diminuta; no aparecen el titán encadenado ni la iconografía requerida. Rechazar como arte de personaje.
- **044 — Prometeo Liberado:** las variantes muestran otra calle con una silueta solitaria; no representan a Prometeo. Rechazar como arte de personaje.
- **018 — Fenrir Corrupto:** hay una silueta lupina reconocible, pero es pequeña, poco legible y domina una luz pálida verdosa/gris; conservar en holdout para posible referencia de forma, no como positivo de estilo.

Estos cuatro casos no autorizan a extrapolar una tasa de fallo a las 151 cartas, pero sí demuestran que elegir automáticamente el candidato de mayor brillo/contraste sería inseguro.

## Lote visual de 151 cartas

La hoja general all_151_overview.jpg es útil para navegar el lote, pero muestra una colección dominada por fondos/escenarios verticales, siluetas pequeñas y paletas variables. No es evidencia de 151 personajes terminados ni un dataset de personajes aprobado. Separar:
- entornos y escenarios;
- personajes/entidades con silueta identificable;
- reliquias y objetos;
- cartas de sueño/anomalía/acontecimiento;
- diseños con texto o marco integrado (no usar como entrenamiento de estilo sin recortar y revisar).

## Decisiones de dataset

1. No incorporar automáticamente ninguno de los 2.727 candidatos de torneo al manifest positivo.
2. Mantener los 275 duplicados exactos fuera de cualquier selección; conservar un solo original por hash si se necesita referencia.
3. Rechazar como arte de personaje las series 017, 043 y 044; no confundir sus fondos con retratos correctos.
4. Mantener 018 en holdout, no en positivo.
5. Revisar primero las 517 imágenes Sana 1.6B no auditadas y las 220 escenas legacy; priorizar escenas con personaje claro, arquitectura con historia y magenta/cian/violeta estructurales.
6. Las 60 hojas de contacto, imágenes externas y comparativas base/LoRA no son imágenes fuente de entrenamiento.
7. No iniciar DPO con pares automáticos ni convertir puntuaciones técnicas en preferencias humanas.

## Artefactos consultados

- MARPERWORLD-FULL-IMAGE-AUDIT run 46655881731, artifact 15491288543.
- MARPERWORLD-FULL-IMAGE-AUDIT retry run 46642914078, artifact 15486337265.
- Revisión cartas 001–047: run 46660064888, artifact 15533189253.
- Revisión cartas 048–151: run 46661387184, artifact 15546778710.
- Piloto V2: run 46666075864, artifact 15509807376.

## Próxima pasada

La siguiente auditoría visual debe trabajar por lotes de cartas y categorías, eligiendo como máximo 1–3 variantes por carta para revisión ampliada; no volver a generar 20 variaciones casi idénticas sin corregir primero el prompt/conditioning del sujeto. Para el estilo de MarperWorld, una carta de personaje necesita sujeto dominante, silueta inequívoca, interacción narrativa y neón magenta/cian/violeta integrado en materiales y entorno.

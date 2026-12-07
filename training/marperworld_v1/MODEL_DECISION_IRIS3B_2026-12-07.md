# MarperWorld — Decisión de modelo de generación (2026-12-07)

## Decisión
Se abandona **Sana Sprint 1.6B** como línea de generación para el dataset principal de MarperWorld. La deformación anatómica observada en sus resultados no cumple el umbral mínimo de calidad visual, aunque algunos fondos y paletas puedan conservar valor como referencias ambientales.

La línea principal pasa a ser **Iris-3B Turbo INT8 (OpenVINO CPU)**.

## Pipeline Iris actual
- Repositorio: `orbitalronin94/CINIC-IA`
- Workflow: `.github/workflows/marperworld-expanded500-iris3b.yml`
- Generación prevista: 500 prompts combinatorios, 10 batches de 50.
- Resolución de salida prevista: 1024×1024, recorte/encuadre a 2:3 (683×1024).
- Inferencia prevista: 4 pasos, CPU/OpenVINO, modo low-memory.
- Run activo al registrar esta decisión: https://github.com/orbitalronin94/CINIC-IA/actions/runs/47778442118

## Criterios de aceptación
1. Anatomía reconocible: manos, rostro, extremidades y proporciones sin deformaciones graves.
2. Personajes adultos legibles, con silueta y expresión deliberadas.
3. Lenguaje anime seinen 2D: lineart/entintado, sombreado gráfico y acabado ilustrado; no CGI/fotorrealismo.
4. Integración física del neón en materiales y arquitectura, con reflejos y rebotes de luz coherentes.
5. Gótico monumental y simbología específica de MarperWorld, no solo pasillos genéricos o neón urbano.
6. Composición narrativa: acción, relación entre personajes y escenario; no únicamente retratos aislados.
7. Diversidad de facciones, escenarios, cámara, clima, utilería y paletas.

## Política de dataset
- Los resultados de Sana quedan **archivados como experimentos**, no se incorporan al conjunto positivo principal.
- No se borran los artefactos anteriores: se conservan para trazabilidad y posible extracción de fondos/referencias, nunca como positivos automáticos.
- Iris tampoco se aprueba automáticamente: cada batch pasa por revisión visual, deduplicación y auditoría de procedencia.
- No iniciar fine-tuning con imágenes deformadas o sin curación. El conjunto positivo se construye únicamente con imágenes que superen los criterios anteriores.

## Estado al 2026-12-07
- Run Iris 3B Turbo INT8 `47778442118`: 10 jobs aparecen en ejecución; todavía no se ha publicado ningún artefacto en la última comprobación.
- Run Sana Expanded500 `47778311448`: siete artefactos disponibles y tres jobs todavía en ejecución en la última comprobación. Se considera línea abandonada; no se usarán sus resultados para el dataset positivo.
- La integración de la nueva línea queda condicionada a revisar los primeros artefactos Iris y confirmar calidad anatómica y coherencia de estilo.

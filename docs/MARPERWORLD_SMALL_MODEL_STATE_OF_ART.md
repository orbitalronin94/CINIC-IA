# MarperWorld — estado del arte para mejorar los modelos pequeños

**Fecha:** 2026-12-06  
**Objetivo:** mejorar Sana Sprint 0.6B como generador MarperWorld sin depender de GPU dedicada. La base grande Sana Sprint 1.6B se mantiene como generador/teacher y fuente de candidatas; no se confunden ambos modelos.

## Resumen ejecutivo

La mayor oportunidad no es aumentar pasos a ciegas. Es combinar (1) mejor selección y descripción de datos, (2) adaptación LoRA más expresiva pero controlada, (3) aprendizaje por preferencias con salvaguardas, (4) evaluación emparejada y (5) una estrategia de resolución/compresión que no destruya el estilo.

**Prioridad inmediata:** mejorar la señal del dataset y demostrar el efecto del adaptador con una batería de evaluación más amplia antes de lanzar otro entrenamiento largo.

## Estado experimental verificado

- Dataset LoRA V4: 145 imágenes positivas; 115 train y 30 validation. Entrenamiento BF16, 256 px, rank 8, alpha 8, LR 5e-6, 900 pasos.
- Artefacto LoRA V4 creado y checkpoints 300/600/900 presentes.
- La verificación emparejada corregida (mismo prompt, seed, dimensiones y scheduler; adapter descargado antes de cada muestra base) terminó correctamente. Dos pares, 384×576 y 8 pasos:
  - **The Orphanage of Stolen Shadows:** diferencia RGB media 12.233; 33.73% de píxeles cambian más de 20 niveles. La fracción de píxeles clasificados como neón baja de 25.82% a 20.51%, y la luminancia media baja de 34.76 a 27.57. El adaptador cambia la imagen, pero en esta escena oscurece y reduce parte del neón.
  - **The Saint Beneath the Skin:** diferencia RGB media 5.508; 12.60% de píxeles cambian más de 20 niveles. La fracción de neón sube de 2.56% a 3.67%, mientras la luminancia baja de 14.40 a 11.41. Cambio moderado, no una transformación contundente.
- Conclusión: V4 demuestra que el adaptador se aplica y modifica las salidas; **todavía no demuestra una mejora general de calidad**. Dos escenas no bastan para aceptar el modelo.

## Frente 1 — datos, captions y selección activa

El propio trabajo de Sana destaca el etiquetado automático, la generación de múltiples captions y la selección mediante CLIPScore como parte de su receta para mejorar alineación y acelerar convergencia. Para MarperWorld, conviene convertir esto en una canalización de curación, no en un filtro automático que admita imágenes sin revisión.

1. Mantener separación estricta entre positivos, negativos, referencias de identidad y holdout. Los negativos sirven para comparar/entender errores, nunca como positivos.
2. Generar 2–3 captions candidatos por imagen: uno descriptivo literal, otro centrado en composición/iluminación y otro centrado en materiales/estilo. Puntuar alineación imagen-caption con CLIP u otro VLM; seleccionar o editar el mejor. La revisión humana decide.
3. Estructurar captions en contenido + composición + iluminación/paleta + materiales + atmósfera. Evitar que todas repitan un bloque de estilo idéntico y largo: el modelo debe asociar el estilo con rasgos visuales concretos, no memorizar una frase.
4. Auditar redundancia con hashes exactos y embeddings visuales. Si hay muchas variaciones casi idénticas de una misma escena, agruparlas para que no dominen el entrenamiento.
5. Separar validation por escena/tema, no solo por archivos aleatorios. Así se comprueba si el estilo generaliza a escenarios no vistos y no si memoriza una imagen hermana.
6. Usar las 500 candidatas 1.6B como pool de *active learning*: escoger para revisión primero imágenes que aporten una escena, silueta, arquitectura o interacción que falte. No incorporar automáticamente todo el lote.

**Prueba siguiente:** comparar el manifest/captions actual con una versión de captions enriquecidos en un mini-entrenamiento corto, manteniendo imágenes, seed, resolución y pasos constantes.

## Frente 2 — adaptación de parámetros: LoRA, DoRA y rango adaptativo

LoRA sigue siendo el baseline correcto para nuestros recursos: solo entrena matrices pequeñas y mantiene congelada la base. La guía de Diffusers confirma el flujo LoRA para modelos de difusión. Pero rank 8 uniforme puede limitar la capacidad de aprender un estilo con arquitectura, luz, anatomía, materiales y composición tan específicos.

Experimentos recomendados, siempre uno por uno:

- **Baseline reproducible:** LoRA rank 8 / alpha 8 / LR 5e-6 / 900 pasos (V4).
- **Más capacidad:** rank 16 / alpha 16, mismos datos y resolución. Si mejora sin oscurecer ni sobreajustar, probar rank 32.
- **LoRA+:** tasas de aprendizaje distintas para las matrices A y B. Hipótesis: mejora la adaptación sin aumentar el tamaño del adaptador; requiere soporte explícito en el trainer.
- **DoRA:** descompone magnitud y dirección del peso y puede mejorar la capacidad de adaptación a coste moderado. Es un experimento posterior; no asumir que el script Sana DreamBooth de Diffusers lo activa sin modificar/verificar el código.
- **AdaLoRA/rango adaptativo:** asigna más rango a capas más sensibles. Interesante si rank 16 mejora, pero rank uniforme desperdicia parámetros. Más complejo y no primera prioridad.

No cambiar a la vez rango, LR, resolución, captions y dataset: impediría saber qué ha producido la mejora.

## Frente 3 — preferencias humanas y optimización de calidad

Tenemos una ventaja: las decisiones del usuario sobre imágenes buenas/malas son preferencias específicas de MarperWorld, no gustos genéricos. Debemos conservar pares con el mismo prompt y registrar por qué gana una imagen: paleta, composición, anatomía, densidad narrativa, lectura de silueta, etc.

- **Diffusion-DPO** (CVPR 2024) demuestra que las preferencias pareadas pueden mejorar estética y alineación de prompt.
- **RankDPO** (ICCV 2025) aprovecha rankings de varias candidatas, no solo un par. Encaja con lotes de 4–8 imágenes por prompt, pero los jueces automáticos pueden introducir sesgo.
- **Diffusion-SDPO** (2025) identifica un fallo importante del DPO estándar: aumentar el margen puede degradar también la imagen ganadora. Su regla limita el gradiente de la perdedora para preservar la ganadora. Es más prudente que implementar DPO ingenuo.
- **Self-supervised DPO** (NeurIPS 2025) crea comparaciones a partir de transformaciones durante el entrenamiento. Puede reducir etiquetado, pero transformaciones de color/contraste no deben enseñar al modelo que una imagen oscurecida es siempre peor.

**Limitación práctica:** DPO completo exige pasadas de policy y referencia y es caro para CPU. No lo lanzaría todavía en los runners gratuitos. Primero construir un dataset pequeño de preferencias humanas (50–150 grupos bien justificados) y usarlo para ranking/evaluación; después medir si un entrenamiento DPO reducido cabe en presupuesto.

## Frente 4 — preservar la base y evitar el sobreajuste

El riesgo principal con 145 imágenes es aprender un conjunto de clichés (oscuridad, siluetas, púrpura) en vez de un estilo flexible. Recomendaciones:

- Mantener un conjunto de prompts de control fuera del dominio Marper: escenas luminosas, exteriores, arquitectura no gótica, personajes en fondos claros. La base no debería colapsar.
- Evaluar con prompts de Marper no vistos y prompts de control. Medir mejora de estilo junto a pérdida de versatilidad.
- Considerar regularización/prior preservation con ejemplos de la distribución original si el entrenamiento muestra deriva; no añadir imágenes aleatorias al dataset positivo.
- Registrar loss por checkpoint y comparar 300/600/900/1200; no asumir que el último checkpoint es el mejor.
- Añadir early stopping basado en evaluación visual emparejada, no solo en training loss.

## Frente 5 — resolución y curriculum

V4 aprende a 256 px. Esto es razonable para un runner CPU, pero limita el aprendizaje de filigrana, rostros, manos, runas, textura y detalle de armadura.

Propuesta escalonada, condicionada a medir tiempos:
1. Entrenamiento de estilo/composición a 256 px.
2. Refinamiento corto a 384 px con el mismo adaptador y buckets de aspecto si la infraestructura lo permite.
3. Solo si la ganancia es visible, una prueba a 512 px. No saltar directamente a 1024 px en CPU.

La resolución más alta no garantiza mejor calidad si obliga a reducir demasiado los pasos o el número de ejemplos. Comparar siempre el mismo holdout.

## Frente 6 — evaluación y diagnóstico

La métrica de neón actual es útil como diagnóstico, no como objetivo de entrenamiento: un modelo podría subirla llenando la imagen de píxeles saturados y empeorar la composición.

Batería mínima para cada versión:
- 12–20 prompts fijos, divididos en arquitectura, personajes, rituales, acción y escenas íntimas.
- 2 seeds por prompt; mismo seed y parámetros para base y adaptador.
- Evaluación humana ciega A/B con criterios separados: estilo, composición, fidelidad al prompt, anatomía, legibilidad y acabado.
- Métricas auxiliares: CLIPScore para alineación, aesthetic score como señal débil, LPIPS/DINO para diversidad/diferencias, y medidas de paleta/contraste solo como diagnóstico.
- Registrar versión, prompt, seed, steps, guidance, resolución, hash del adapter y hash de imagen.
- Reportar win-rate y desacuerdos; no aceptar un modelo por una sola imagen espectacular.

## Frente 7 — inferencia, precisión y cuantización

La cuantización es principalmente una mejora de despliegue, no una técnica que por sí sola enseñe el estilo. Mantener BF16 como referencia de calidad; después comparar FP16/BF16 y formatos de 8/4 bits compatibles con el pipeline. Medir RAM, tiempo, tamaño y degradación visual. No cuantizar antes de tener un adapter ganador y una batería de evaluación.

## Orden de trabajo recomendado

| Prioridad | Experimento | Motivo / criterio de avance |
|---|---|---|
| P0 | Evaluación V4 ampliada a 12–20 prompts | Saber si el adapter mejora o solo altera |
| P0 | Captions revisados + auditoría de duplicados | Mejorar señal antes de gastar más CPU |
| P1 | LoRA rank 16, mismo resto de configuración | Medir capacidad adicional con una sola variable |
| P1 | Curriculum 256 → 384 corto | Recuperar detalle sin rehacer todo el entrenamiento |
| P2 | Dataset de preferencias rankeadas | Preparar señal específica de MarperWorld |
| P2 | SDPO/RankDPO reducido | Solo tras validar coste y estabilidad |
| P3 | DoRA/LoRA+ o AdaLoRA | Comparación de adaptadores después de fijar baseline |
| P3 | Cuantización 8/4-bit | Optimización final de despliegue |

## Referencias principales

- [Sana — Efficient High-Resolution Image Synthesis with Linear Diffusion Transformer (ICLR 2025)](https://nvlabs.github.io/Sana/)
- [SANA-Sprint — One-Step Diffusion with Continuous-Time Consistency Distillation (2025)](https://hanlab.mit.edu/projects/sana-sprint)
- [Diffusers — LoRA training guide](https://huggingface.co/docs/diffusers/training/lora)
- [Diffusion Model Alignment Using Direct Preference Optimization (CVPR 2024)](https://openaccess.thecvf.com/content/CVPR2024/html/Wallace_Diffusion_Model_Alignment_Using_Direct_Preference_Optimization_CVPR_2024_paper.html)
- [Personalized Preference Fine-tuning of Diffusion Models (CVPR 2025)](https://openaccess.thecvf.com/content/CVPR2025/papers/Dang_Personalized_Preference_Fine-tuning_of_Diffusion_Models_CVPR_2025_paper.pdf)
- [Scalable Ranked Preference Optimization for Text-to-Image Generation (ICCV 2025)](https://openaccess.thecvf.com/content/ICCV2025/papers/Karthik_Scalable_Ranked_Preference_Optimization_for_Text-to-Image_Generation_ICCV_2025_paper.pdf)
- [Self-Supervised DPO for Text-to-Image Diffusion Models (NeurIPS 2025)](https://papers.neurips.cc/paper_files/paper/2025/hash/03600ae6c3392fd65ad7c3a90c6f7ce8-Abstract-Conference.html)
- [Diffusion-SDPO: Safeguarded Direct Preference Optimization (2025)](https://arxiv.org/abs/2511.03317)
- [ProLoRA — Zero-Shot Adaptation of PEFT in Diffusion Models (ICML 2025)](https://proceedings.mlr.press/v267/farhadzadeh25a.html)

---

**Nota de ingeniería detectada:** el workflow V4 declara una entrada `max_train_steps` con opciones 600/900/1200, pero el comando de entrenamiento fija actualmente `--max_train_steps=900`. Hay que conectar esa entrada antes de usarla como matriz experimental; de momento no debe asumirse que seleccionar 600 o 1200 cambia el entrenamiento.\n\n**Decisión técnica:** no aumentar pasos del LoRA V4 a ciegas. Primero evaluación amplia y captions; después rank 16 como ablación aislada. El 1.6B sigue siendo el generador de candidatas, y ninguna candidata se convierte en positivo sin auditoría visual.


## Actualización 2026-12-06 — captions v3 y trabajos paralelos

- Detectado un defecto en captions v2: para imágenes con nombre de archivo numérico (uploads revisados y renombrados en el manifiesto), el captioner solo tokenizaba el nombre del archivo y perdía el título semántico revisado. Además, cuando no encontraba tokens, repetía literalmente la etiqueta de tipo de asset.
- Corregido en `scripts/prepare_marperworld_sana_lora_dataset.py`: captions v3 incorporan el título humano revisado junto al nombre de archivo, amplían vocabulario de escenas/personajes/reliquias y evitan duplicar la frase de tipo de asset. La corrección afecta a futuras preparaciones; no modifica retrospectivamente los datasets ya preparados ni los dos entrenamientos que estaban en ejecución.
- Añadidas pruebas de regresión para títulos timestamped y nombres semánticos en `tests/test_marperworld_caption_semantics.py`, con workflow ligero `.github/workflows/marperworld-caption-tests.yml`.
- Los entrenamientos LoRA V4 y rank16 actualmente en curso prepararon su dataset antes de este cambio. Deben evaluarse como ablaciones con captions anteriores; si rank16 gana, el siguiente experimento aislado será captions v3 con configuración fija.
- Sana 1.6B 500 escenas y tarot Major Arcana continúan como generación independiente; sus resultados son candidatas sin admisión automática al dataset.

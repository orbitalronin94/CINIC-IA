# CINIC-IA — DIÓGENES

Fine-tuning experimental de **GPT2-base-bne** para un interlocutor filosófico en español: cínico, antiautoritario, escéptico, mordaz y riguroso con la lógica.

## Personalidad y system prompt

La identidad conversacional inicial está definida en [`prompts/system-prompt-v1.md`](prompts/system-prompt-v1.md). Es una especificación de comportamiento para entrenamiento e inferencia: pensamiento crítico, cinismo filosófico, escepticismo, antiautoritarismo y rigor lógico, sin convertir la mordacidad en dogmatismo.

GPT-2-base-bne es un modelo causal base, no un modelo de chat con plantilla de conversación propia. El prompt debe incorporarse explícitamente al formato de ejemplos SFT y al prefijo de inferencia; guardar este archivo por sí solo no modifica los pesos.

## Prioridad actual

1. Descargar y conservar los pesos y tokenizer de `PlanTL-GOB-ES/gpt2-base-bne`.
2. Adquirir documentos filosóficos y anarquistas en español con procedencia y estado de derechos documentados.
3. Mantener los textos originales separados de los futuros ejemplos SFT.
4. No iniciar entrenamiento hasta tener corpus inspeccionado, deduplicado y un holdout independiente.

## Modelo base

- Repositorio: [PlanTL-GOB-ES/gpt2-base-bne](https://huggingface.co/PlanTL-GOB-ES/gpt2-base-bne)
- Arquitectura: GPT-2 causal, 12 capas, hidden size 768, 12 cabezas.
- Parámetros: 117M.
- Vocabulario BPE: 50.262.
- Idioma: español.
- Licencia declarada: Apache-2.0.
- Nota: el propio model card lo marca como deprecated; se conserva porque es el modelo elegido para este experimento, no porque sea el estado del arte.

## Descargar activos

En GitHub: **Actions → Prepare model and corpus → Run workflow**.

El workflow ejecuta dos trabajos en paralelo:
- `corpus`: descarga los textos autorizados del manifiesto desde Wikisource y guarda un manifiesto de procedencia.
- `model`: descarga el snapshot completo de Hugging Face, incluidos pesos, configuración y tokenizer.

Los resultados se publican como artefactos de Actions. No se guardan pesos binarios ni grandes shards en Git. Los artefactos de Actions tienen retención limitada; el workflow permite reconstruirlos.

## Estructura

```
corpus/
  sources.json          # catálogo curado, licencias y URLs
  raw/wikisource/       # textos originales descargados
  manifests/            # procedencia, fecha y hashes
model/
  README.md             # ficha y política de almacenamiento
scripts/
  download_corpus.py
.github/workflows/
  prepare-assets.yml
```

## Política de corpus y derechos

- Los documentos originales, las traducciones y las ediciones se evalúan por separado.
- Un autor fallecido hace más de 80 años no implica automáticamente que cualquier traducción moderna esté en dominio público.
- Solo se descargan automáticamente entradas con `download: true` y `rights_status: approved_pd_es`.
- Las entradas con derechos no aclarados quedan catalogadas, pero no se incorporan al corpus.
- No se entrenará directamente con textos completos sin conservar fuente, edición, traductor y estado de derechos.
- No se confundirán libros fuente con diálogos sintéticos SFT.

## Fuentes iniciales

- Wikisource: [Dios y el Estado](https://es.wikisource.org/wiki/Dios_y_el_Estado), traducción de Ricardo Mella (1894).
- Wikisource: [La anarquía](https://es.wikisource.org/wiki/La_anarqu%C3%ADa), de Manuel González Prada.
- [Biblioteca Anarquista](https://es.anarchistlibraries.net/): catálogo para investigación y selección; no se descargan automáticamente obras con derechos o traducciones sin verificar.
- [SLR-Bench-Spanish](https://huggingface.co/datasets): candidato para evaluación lógica; no se mezcla con los libros fuente.

## Estado

**Fase: adquisición de modelo y documentos.** No hay entrenamiento lanzado ni corpus SFT declarado como terminado.

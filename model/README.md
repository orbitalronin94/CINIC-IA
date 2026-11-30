# Modelo base — GPT2-base-bne

Fuente canónica: https://huggingface.co/PlanTL-GOB-ES/gpt2-base-bne

Identificador Hugging Face: `PlanTL-GOB-ES/gpt2-base-bne`

Datos publicados por el model card:
- GPT-2 causal, 12 capas, dimensión oculta 768, 12 cabezas.
- 117 millones de parámetros.
- Tokenizador BPE byte-level, vocabulario de 50.262.
- Preentrenamiento en español con el corpus de la Biblioteca Nacional de España.
- Licencia declarada: Apache-2.0.

**Aviso:** el repositorio oficial indica que el modelo está obsoleto y ya no se recomienda para nuevos proyectos generales. Se descarga por decisión experimental explícita para CINIC-IA.

Los pesos se descargan íntegramente en el workflow y se publican como artefacto `gpt2-base-bne-snapshot`. No convertir, cuantizar ni modificar los pesos durante la adquisición. Conservar tokenizer, config, generation_config si existe, archivos de vocabulario y metadatos de snapshot.

No subir los binarios a Git.

# CINIC-IA — DIÓGENES

Fine-tuning experimental de **GPT2-base-bne** para un interlocutor filosófico en español: cínico, antiautoritario, escéptico, mordaz y riguroso con la lógica.

## Personalidad y system prompt

La identidad conversacional inicial está definida en [`prompts/system-prompt-v1.md`](prompts/system-prompt-v1.md). Es una especificación de comportamiento para entrenamiento e inferencia: pensamiento crítico, cinismo filosófico, escepticismo, antiautoritarismo y rigor lógico, sin convertir la mordacidad en dogmatismo.

GPT-2-base-bne es un modelo causal base, no un modelo de chat con plantilla de conversación propia. El prompt debe incorporarse explícitamente al formato de ejemplos SFT y al prefijo de inferencia; guardar este archivo por sí solo no modifica los pesos.

## Prioridad actual

1. Descargar y conservar los pesos y tokenizer de `PlanTL-GOB-ES/gpt2-base-bne`.
2. Descubrir hasta 5.000 obras en español, priorizando Internet Archive, con procedencia y estado de derechos documentados.
3. Mantener los textos originales separados de los futuros ejemplos SFT.
4. Auditar integridad, metadatos, longitud mínima y duplicados tras cada adquisición.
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

El workflow `Prepare model and expand corpus` se ejecuta manualmente, al cambiar los scripts/manifiestos de adquisición en `main` y cada lunes. La prioridad de adquisición es Internet Archive, con objetivo de 5.000 candidatos españoles por ejecución y un máximo de 500 TXT descargados por ejecución. También puede lanzarse desde **Actions → Prepare model and expand corpus → Run workflow**.

El workflow ejecuta dos trabajos en paralelo:
- `corpus`: busca primero hasta 5.000 candidatos españoles en Internet Archive mediante Advanced Search; reconsulta los metadatos de cada elemento y solo descarga TXT con evidencia explícita de reutilización (Public Domain Mark, CC0, CC BY). El límite es 500 adquisiciones por ejecución. Después descubre y adquiere fuentes de BNE, Project Gutenberg y Wikisource. BNE publica un conjunto específico de documentos en dominio público bajo condiciones CC-BY 4.0. El pipeline descarga hasta 500 OCR relevantes por ejecución desde esa colección, con SHA256, atribución, longitud mínima y control de formato; Gutenberg sirve para localizar libros en español, pero su condición de dominio público estadounidense no se traslada automáticamente a España. Además conserva una cola de investigación de Cervantes Virtual y BIVALDI. Después descarga las entradas autorizadas del manifiesto de Wikisource y hasta 500 textos OCR relevantes de la colección de dominio público de BNE. `scripts/audit_corpus.py` audita ambas fuentes, hashes, textos cortos y duplicados. El pase técnico no equivale a aprobación semántica o jurídica. Descubrir un registro no significa haber descargado ni aceptado el texto.
- `model`: solo se ejecuta al lanzarlo manualmente; valida que existan pesos reales de más de 100 MB antes de publicar un artefacto. El repositorio de Hugging Face no ha ofrecido pesos verificables en las comprobaciones realizadas, así que el workflow falla de forma explícita en lugar de guardar un falso snapshot.

Los textos y manifiestos se publican como artefactos de Actions. No se guardan pesos binarios ni grandes shards en Git. Los artefactos de Actions tienen retención limitada; el workflow permite reconstruirlos. La descarga del modelo permanece bloqueada hasta localizar y verificar el archivo de pesos auténtico.

## Estructura

```
corpus/
  sources.json          # catálogo curado, licencias y URLs
  raw/wikisource/       # textos originales descargados
  raw/bne/              # OCR descargados desde la colección BNE de dominio público
  raw/bne/             # OCR descargados desde el dataset BNE de dominio público
  manifests/            # procedencia, fecha y hashes
  discovery/            # candidatos BNE, Gutenberg, Wikisource y cola externa pendiente de revisión
  source-registry.json  # bibliotecas, licencias y política de reutilización
  audit/                # informe de integridad, hashes y duplicados
model/
  README.md             # ficha y política de almacenamiento
scripts/
  download_corpus.py
.github/workflows/
  prepare-assets.yml
```

## Política de corpus y derechos

- Los documentos originales, las traducciones y las ediciones se evalúan por separado.
- Los textos BNE proceden exclusivamente de su colección específica de obras en dominio público y deben conservar atribución CC-BY 4.0; el OCR se inspecciona antes de usarlo.
- Un autor fallecido hace más de 80 años no implica automáticamente que cualquier traducción moderna esté en dominio público.
- Solo se descargan automáticamente entradas con `download: true` y `rights_status: approved_pd_es`.
- Las entradas con derechos no aclarados quedan catalogadas, pero no se incorporan al corpus.
- No se entrenará directamente con textos completos sin conservar fuente, edición, traductor y estado de derechos.
- No se confundirán libros fuente con diálogos sintéticos SFT.

## Mapa de afinidades y adversarios filosóficos

Cada documento del manifiesto lleva una etiqueta `philosophical_relation`:

- **FE PERSONAL (`fe_personal`):** autores y corrientes de afinidad, inspiración o convicción filosófica de DIÓGENES.
- **ADVERSARIO INTELECTUAL (`adversario_intelectual`):** autores y corrientes que debe estudiar en su versión más sólida para debatirlos y someterlos a crítica.

La etiqueta no decide quién tiene razón. DIÓGENES debe reconocer argumentos válidos en sus adversarios, criticar errores de sus referentes y evitar caricaturizar cualquier corriente. El manifiesto incluye también una lista de autores pendientes de incorporar, ya clasificados según esta relación.

## Corpus fuente incorporado al manifiesto

El manifiesto curado de Wikisource contiene **29 documentos** (27 marcados para descarga automática y 2 pendientes de revisión de derechos):

- **Bakunin:** [Dios y el Estado](https://es.wikisource.org/wiki/Dios_y_el_Estado), traducción histórica de Ricardo Mella (1894).
- **Ricardo Mella:** [La ley del número](https://es.wikisource.org/wiki/La_ley_del_n%C3%BAmero), [Organización](https://es.wikisource.org/wiki/Organizaci%C3%B3n) y [Vota, pero escucha](https://es.wikisource.org/wiki/Vota,_pero_escucha).
- **Rafael Barrett:** [La antinomia y la probabilidad](https://es.wikisource.org/wiki/La_antinomia_y_la_probabilidad) y [La esclavitud y el estado](https://es.wikisource.org/wiki/La_esclavitud_y_el_estado).
- **Teresa Claramunt:** [La acracia... hará justicia a la mujer](https://es.wikisource.org/wiki/La_acracia..._har%C3%A1_justicia_a_la_mujer) y [En la cárcel](https://es.wikisource.org/wiki/En_la_c%C3%A1rcel).
- **Manuel González Prada:** [La anarquía](https://es.wikisource.org/wiki/La_anarqu%C3%ADa), [El deber anárquico](https://es.wikisource.org/wiki/El_deber_an%C3%A1rquico), [El estado](https://es.wikisource.org/wiki/El_estado_(Manuel_Gonz%C3%A1lez_Prada)), [El individuo](https://es.wikisource.org/wiki/El_individuo), [La autoridad](https://es.wikisource.org/wiki/La_autoridad), [La Comuna de París](https://es.wikisource.org/wiki/La_Comuna_de_Par%C3%ADs) y [Socialismo y anarquía](https://es.wikisource.org/wiki/Socialismo_y_anarqu%C3%ADa).
- **Rafael Barrett:** [El esfuerzo](https://es.wikisource.org/wiki/El_esfuerzo), [El manicomio](https://es.wikisource.org/wiki/El_manicomio), [El prójimo](https://es.wikisource.org/wiki/El_pr%C3%B3jimo), [El veterano](https://es.wikisource.org/wiki/El_veterano), [Epifonemas](https://es.wikisource.org/wiki/Epifonemas), [La beneficencia](https://es.wikisource.org/wiki/La_beneficencia), [La nueva religión](https://es.wikisource.org/wiki/La_nueva_religi%C3%B3n) y [Mi anarquismo](https://es.wikisource.org/wiki/Mi_anarquismo).
- **ADVERSARIOS INTELECTUALES:** [La República o El Estado](https://es.wikisource.org/wiki/Rep%C3%BAblica_(Plat%C3%B3n)) de Platón (traducción de Patricio de Azcárate, 1872); [El contrato social](https://es.wikisource.org/wiki/El_contrato_social_(1819)) de Rousseau (edición española de 1819); [El criterio](https://es.wikisource.org/wiki/El_criterio) de Jaime Balmes; [Discurso sobre la dictadura](https://es.wikisource.org/wiki/Discurso_sobre_la_dictadura) de Juan Donoso Cortés.
- **Pendientes de revisión:** [Carta de Malatesta a Luigi Fabbri](https://es.wikisource.org/wiki/Carta_de_Errico_Malatesta_a_Luigi_Fabbri) y [La conquista del pan](https://es.wikisource.org/wiki/La_conquista_del_pan), por derechos de traducción/edición.

Bibliotecas y catálogos incorporados al proceso de descubrimiento:
- [BNE Digital — conjunto de documentos en dominio público](https://datos.gob.es/es/catalogo/ea0019768-biblioteca-digital-documentos-en-dominio-publico1): metadatos y OCR descargable; el dataset declara dominio público y CC-BY 4.0.
- [Project Gutenberg](https://www.gutenberg.org/): descubrimiento automático de ebooks en español mediante Gutendex; cada obra queda pendiente de comprobar derechos en España y los derechos de traducción.
- [Biblioteca Saavedra Fajardo](https://saavedrafajardo.org/): fuente de investigación para pensamiento político hispánico; sin descarga automática hasta verificar licencia por documento.
- [Proyecto Filosofía en español](https://www.filosofia.org/): útil para localizar autores y bibliografía, pero sus condiciones reservan derechos sobre las ediciones digitales; se trata como referencia, no como corpus descargable.
- [Biblioteca Anarquista](https://es.anarchistlibraries.net/): catálogo amplio para localizar obras; cada edición se revisa individualmente.
- [Wikisource — Portal de Anarquismo](https://es.wikisource.org/wiki/Portal:Anarquismo): autores y textos digitalizados.
- [The Libertarian Labyrinth — textos en español](https://www.libertarian-labyrinth.org/spanish-texts/spanish-language-texts/): bibliografía y facsímiles para investigar; no se incorporan automáticamente.
- [SLR-Bench-Spanish](https://huggingface.co/datasets): candidato para evaluación lógica; no se mezcla con los libros fuente.

## Estado

**Fase: adquisición y auditoría de corpus.** El catálogo contiene 29 entradas; 27 están habilitadas por la política actual, pero eso no demuestra que se hayan descargado ni aceptado. Los descubridores de Wikisource, BNE y Gutenberg amplían las colas de candidatos. El registro de fuentes documenta qué catálogos permiten reutilización y cuáles solo sirven para investigación. Ningún candidato se incorpora automáticamente al entrenamiento. Objetivo de fase: 500 documentos descargados, íntegros, deduplicados y con derechos/procedencia revisados. No hay entrenamiento lanzado ni corpus SFT declarado como terminado.


## Objetivo ampliado: 5.000 obras

El objetivo operativo pasa a 5.000 obras candidatas en castellano, no a declarar 5.000 aceptadas sin auditoría. `scripts/discover_archive_org.py` conserva el catálogo de candidatos y descarga como máximo 500 TXT por ejecución cuando la ficha del elemento contiene una licencia reutilizable explícita. Cada adquisición conserva identificador, URL, autor, fecha, licencia/declaración de derechos, archivo de origen y SHA256. La auditoría técnica no equivale a aprobación legal: las traducciones, ediciones, derechos en España, OCR y relevancia filosófica se revisan antes de entrenar. Los registros sin evidencia explícita permanecen en discovery y no se descargan automáticamente.

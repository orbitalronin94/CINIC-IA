# MARPER-CARD-ART-V3 — identidad primero, escenario completo

**Estado:** prompts construibles; generación deliberadamente bloqueada hasta disponer de condicionamiento real por imagen.

## Qué cambia respecto a V2

V2 ya pedía fondos completos, pero su dirección de arte era demasiado genérica y el generador era texto-a-imagen. V3 hace explícitos los rasgos del lenguaje MarperWorld del catálogo: dark seinen gótico, decadencia monástica/victoriana, tinta irregular, cel shading texturizado, materiales táctiles, paleta contenida y claroscuro motivado por fuentes de luz visibles.

Cada prompt incorpora el escenario específico del catálogo, el lore, tres planos de profundidad y una composición cinematográfica. No basta con añadir “dark gothic background”: el fondo debe ser el lugar concreto de esa carta y contar parte de su historia.

## Entregables

- `prompts_master.json`: 151 cartas × 20 variantes = 3.020 prompts V3.
- `prompts_batch_01..04.json`: lotes deterministas para revisión.
- `pilot_8_reference_conditioned.json`: piloto de 8 cartas × 5 variantes = 40 candidatos previstos.
- `prompt_manifest.json`: revisión, referencias, conteos y estado de bloqueo.

Los prompts para cartas sin diseño canónico registrado son briefs de desarrollo, no permiso para generar o aprobar identidades inventadas.

## Piloto de ocho cartas

001 El Escriba Ciego; 003 Caballera de la Herejía; 005 Médica del Silencio; 007 Astrónomo Hereje; 017 Gárgola del Campanario; 018 Fenrir Corrupto; 043 Prometeo Corrupto; 045 Maat, Balanza Viviente.

Cada una usa la ruta de su JPEG original inmutable como referencia. Las cinco variantes (01, 05, 10, 15, 20) cambian cámara, puesta en escena e iluminación sin cambiar el diseño.

## Puerta de generación obligatoria

El flujo actual de Sana Sprint es texto-a-imagen. No se debe ejecutar este piloto con ese flujo. El generador V3 debe cargar y pasar la imagen fuente como condicionamiento visual efectivo (image-to-image, adapter o mecanismo equivalente), registrar la ruta/hash de referencia en cada resultado y fallar si la referencia no se consume. Un nombre de archivo o una descripción textual no cuentan como condicionamiento.

No se reactivan los workflows V2 pausados. Este workflow V3 solo construye y valida prompts; no genera imágenes.

## Aceptación

La revisión humana compara cada salida con su original: identidad inmediata, silueta, cara/cabeza, anatomía, ropa, materiales, objetos distintivos y estado de corrupción. El escenario puede cambiar y enriquecerse; la identidad no. Cualquier deriva importante es rechazo. Ninguna selección técnica automática convierte candidatos en positivos ni en cartas finales.

## Estilo y referencias

La dirección de arte está basada en las reglas explícitas de producción del catálogo MarperWorld y se debe calibrar visualmente contra las 23 referencias canónicas registradas en `training/marperworld_v1/CANONICAL-REFERENCE-REGISTRY.md`. El prompt por sí solo no enseña al modelo el estilo exacto de una imagen; el LoRA y el condicionamiento de referencia deben validarse por separado.


## Automatización

El workflow `MARPERWORLD — build V3 full-background prompt matrix` valida los 151 prompts y publica el artefacto de revisión sin generar imágenes.

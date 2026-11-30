# MARPER — Catálogo inicial de arte

**Fuente verificada:** árbol Git de `main`, carpeta `art/`.
**Corte:** 2026-11-30.
**Estado:** inventario de nombres y tamaños; las dimensiones, revisión visual, transparencia y aprobación de uso en motor siguen pendientes.
**Regla:** los JPEG originales no se modifican. Las rutas se copian literalmente, incluso cuando contienen errores.

## Resumen

- **35 JPEG** en la raíz de `art/`.
- **9 fondos/localizaciones**.
- **23 sprites de personajes** (incluidos protagonistas, versiones puras/corruptas y tres personajes nuevos).
- **3 criaturas/enemigos**.
- No hay objetos individuales en la raíz de `art/`; los diseños de objetos están en las tandas del torneo.
- Hay un archivo duplicado de Soñador en la raíz del repositorio (`/Soñador.jpeg`) además de `art/Soñador.jpeg`; usar la ruta de `art/` como fuente de juego y no duplicar importaciones.

## Fondos y localizaciones

| Archivo exacto | Uso narrativo |
|---|---|
| `art/Scriptorium.jpeg` | Hub: scriptorium del monasterio |
| `art/Convento.jpeg` | Hub: claustro/convento |
| `art/Celda.jpeg` | Prólogo y celda de pergaminos |
| `art/Consola.jpeg` | Consola del monasterio |
| `art/AbadíadeSilicio.jpeg` | Abadía/catedral de silicio |
| `art/ArenaGriega.jpeg` | Capítulo griego |
| `art/ArenaNórdica.jpeg` | Capítulo nórdico |
| `art/ArenaEgipcia.jpeg` | Capítulo egipcio |
| `art/ArenaJaponesa.jpeg` | Capítulo japonés |

## Protagonistas

| Archivo exacto | Uso |
|---|---|
| `art/Soñador.jpeg` | Protagonista jugable |
| `art/Monje.jpeg` | Monje glosador |

## Mitos y personajes

| Archivo exacto | Estado/nota |
|---|---|
| `art/PrometeoCorrupto.jpeg` | Jefe griego corrupto |
| `art/PrometeoPuro.jpeg` | Invocable puro |
| `art/OrfeoCorrupto.jpeg` | Mito griego corrupto |
| `art/OrfeoPuro.jpeg` | Invocable puro |
| `art/HadesyPerséfoneCorruptos.jpeg` | Pareja corrupta, un único slot |
| `art/HadesyPerséfonePuros.jpeg` | Pareja pura, un único slot |
| `art/ThorCorrupto.jpeg` | Mito nórdico corrupto |
| `art/ThorPuro.jpeg` | Invocable puro |
| `art/FenrirCorrupto.jpeg` | Mito nórdico corrupto |
| `art/FenrirPuro.jpeg` | Invocable opcional según Biblia |
| `art/OsirisCorrupto.jpeg` | Mito egipcio fragmentado |
| `art/OsirisPuro.jpeg` | Invocable puro |
| `art/IsisPura.jpeg` | Solo pura; no combatir como corrupta |
| `art/MaatPura.jpeg` | Solo pura; encuentro de juicio |
| `art/TsukuyomiCorrupto.jpeg` | Mito japonés corrupto |
| `art/TsukuyomiPuro.jpeg` | Invocable puro |
| `art/AmaterasuPura.jpeg` | Solo pura |
| `art/IzanagieIzanamiCorruptos.jpeg` | Jefe final japonés; no hay forma pura ni invocación |
| `art/GargolaDelCampanario.jpeg` | Personaje nuevo; presencia/cámara de Marper |
| `art/EscribaCiego.jpeg` | Personaje nuevo; antiguo glosador |
| `art/NiñaDeLaVela.jpeg` | Personaje nuevo; aparición del sueño |

## Criaturas y enemigos

| Archivo exacto | Uso |
|---|---|
| `art/AguilaDePrometeo.jpeg` | Criatura asociada al encuentro de Prometeo |
| `art/SombraQueTeHaceMirarAtrás.jpeg` | Enemigo asociado a Orfeo y al motivo de mirar atrás |
| `art/ EnemigoSombraPequeña.jpeg` | Enemigo sombra pequeña; **nombre con espacio inicial** |

## Incidencias y trabajo pendiente

1. **Espacio inicial:** el nombre real es `art/ EnemigoSombraPequeña.jpeg`. No referenciarlo como `art/EnemigoSombraPequeña.jpeg`. La demo web debe usar el nombre exacto o, preferiblemente, corregirlo mediante un renombrado controlado y actualizar todas las referencias.
2. **Duplicado:** existe `/Soñador.jpeg` en la raíz del repositorio además de `art/Soñador.jpeg`. La ruta canónica para el juego será `art/Soñador.jpeg`.
3. **Dimensiones:** no se han certificado todavía. No asumir 1024×1024 por la especificación de generación; medir los archivos antes de importar.
4. **Transparencia:** todos los JPEG carecen de alfa. Las conversiones deben producir copias PNG, nunca sobrescribir los originales. Revisar halos, cabello, bordes y pérdida de píxeles.
5. **Objetos:** la Biblia define 15 objetos; no están presentes como archivos individuales en la raíz de `art/`. Revisar las tandas del torneo y seleccionar antes de integrar.
6. **Fondos especiales:** Espejo Final y Sueño de Marper están definidos por la Biblia y existen en las carpetas de torneo, pero no como JPEG en la raíz. Seleccionar una versión aprobada o registrar la carencia.
7. **Tandas:** las 20 semillas de `art/sprites/tournament/` son material de selección, no assets finales aprobados automáticamente.

## Regla de importación a Godot

- Mantener `art/` como fuente original.
- Copiar los assets aprobados a `game/assets/` con nombres internos estables ASCII (por ejemplo `dreamer.webp`, `arena_greek.webp`), sin renombrar ni alterar la fuente.
- Registrar en un manifiesto la ruta original, ruta importada, hash, tipo, dimensiones, estado de transparencia y aprobación visual.
- No incluir imágenes del torneo directamente en la build hasta elegir la semilla/imagen ganadora.

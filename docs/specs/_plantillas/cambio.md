# NNN — <Título>

**Tipo:** cambio
**Estado:** borrador

<!-- Plantilla para cambiar algo que ya existe o arreglar un bug. La diferencia
     con una feature: se parte de lo que el sistema hace HOY, y la primera tarea
     es siempre un test que reproduce el problema (en rojo) antes de tocar nada.
     Los comentarios son instrucciones: `make spec-check` los ignora. -->

## Comportamiento actual

<!-- Qué hace hoy, con los pasos para verlo. En un bug: cómo reproducirlo, qué
     se esperaba y qué pasa en su lugar. Nombra los archivos implicados. -->

## Comportamiento deseado

<!-- Qué debe hacer después del cambio, en términos observables. -->

## Requisitos

<!-- Prioridad P1/P2/P3 y forma CUANDO… EL SISTEMA DEBE…, como en una feature.
     Una duda se marca [ACLARAR: la pregunta] (máximo 5). -->

- **R1 (P1) — <Nombre>:** CUANDO <situación>, EL SISTEMA DEBE <comportamiento observable>.

## Supuestos

<!-- Lo que se dio por hecho. "Ninguno" si no hay. -->

## Casos raros

<!-- Qué más puede romperse con el cambio: datos existentes, otras pantallas que
     usan lo mismo. "Ninguno" si de verdad no hay. -->

## Capas afectadas

<!-- Archivos y funciones que cambian. Si hay migración, si toca datos ya
     guardados (backfill) y cómo se deshace. -->

## Tareas

- [ ] 1. Test que reproduce el problema (en rojo) — Archivos: `tests/test_<x>.py` — Cubre: R1 — Hecho cuando: el test falla por la razón descrita en "Comportamiento actual"
- [ ] 2. Cambio en las capas afectadas — Archivos: ... — Cubre: R1 — Hecho cuando: el test de la tarea 1 pasa
- [ ] 3. Puerta de calidad — Hecho cuando: `make check` pasa en verde

## Lista de control (la marca el usuario)

<!-- La IA NUNCA marca estas casillas. /spec-build no empieza mientras quede
     alguna sin marcar. -->

- [ ] El comportamiento actual describe bien el problema.
- [ ] El comportamiento deseado es lo que quiero.
- [ ] El test de la tarea 1 reproduce el problema de verdad.
- [ ] Los casos raros cubren lo que podría romperse.

## Prueba manual

<!-- La rellena /spec-build al terminar: 3-4 pasos, con su URL, para comprobar a
     mano que el problema ya no ocurre. -->

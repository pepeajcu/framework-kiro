# NNN — <Título>

**Tipo:** feature
**Estado:** borrador

<!-- Plantilla de /spec-plan (features medianas: requisitos + capas + tareas en un
     solo documento y una sola aprobación). Los comentarios como este son
     instrucciones para quien rellena el plano: `make spec-check` los ignora. -->

## Problema

<!-- Qué resuelve y para quién, en 2-4 frases. Sin solución todavía. -->

## Requisitos

<!-- Uno por línea, con prioridad:
       P1 = imprescindible: con solo los P1 la feature ya sirve. Se construye y se
            prueba primero.
       P2 = importante.  P3 = deseable.
     Al menos un P1. Si no se puede escribir un test que lo compruebe, está mal
     redactado. Una duda se marca [ACLARAR: la pregunta] y se resuelve con el
     usuario antes de aprobar (máximo 5 preguntas). -->

- **R1 (P1) — <Nombre>:** CUANDO <situación>, EL SISTEMA DEBE <comportamiento observable>.

## Supuestos

<!-- Lo que se dio por hecho sin que el usuario lo dijera, para que lo corrija a
     tiempo. Escribe "Ninguno" si no hay. -->

## Casos raros

<!-- Lista vacía, doble envío, usuario sin permiso, texto demasiado largo,
     registro que otro borró... y qué debe pasar en cada uno. "Ninguno" si de
     verdad no hay. -->

## Capas y reutilización

- **Modelo / Migración:** tablas o columnas nuevas (`app/models/...`).
- **Repositorio:** consultas necesarias (`app/repositories/...`).
- **Schema / Servicio:** validaciones y reglas de negocio (`app/schemas/...`, `app/services/...`).
- **Router / Plantillas:** rutas SSR y fragmentos HTMX (`app/routers/...`, `app/templates/...`).
- **Reutilización:** qué piezas existentes se aprovechan (archivos y funciones concretas).

## Tareas

<!-- Orden del golden path, agrupadas por prioridad: todas las P1 primero.
     Primero el test: cada grupo empieza por una tarea que escribe los tests de
     sus requisitos, y fallan (en rojo); las capas siguientes los ponen en verde.
     Cada tarea dice qué archivos toca, qué requisito cubre (Cubre: R1, R2) y cómo
     se comprueba que está hecha. Un requisito sin tarea es un hueco; una tarea sin
     requisito es alcance inventado. La última tarea siempre es `make check`. -->

### P1

- [ ] 1. Tests de R1 (en rojo) — Archivos: `tests/test_<x>.py` — Cubre: R1 — Hecho cuando: los tests fallan por la razón esperada
- [ ] 2. Modelo + migración — Archivos: `app/models/<x>.py`, `app/models/__init__.py` — Cubre: R1 — Hecho cuando: `make migrations-check`
- [ ] 3. Repositorio, schema y servicio — Archivos: ... — Cubre: R1
- [ ] 4. Router y plantillas + `make css` — Archivos: ... — Cubre: R1 — Hecho cuando: los tests de la tarea 1 pasan

### Cierre

- [ ] 5. Puerta de calidad — Hecho cuando: `make check` pasa en verde

## Lista de control (la marca el usuario)

<!-- La IA NUNCA marca estas casillas: son la revisión del usuario.
     /spec-build no empieza mientras quede alguna sin marcar. -->

- [ ] Cada requisito se puede comprobar con un test.
- [ ] Los P1 son de verdad imprescindibles: con solo ellos, la feature ya sirve.
- [ ] Los supuestos son correctos.
- [ ] Los casos raros cubren lo que me preocupa.
- [ ] No se va a construir nada que yo no haya pedido.

## Prueba manual

<!-- La rellena /spec-build al terminar: 3-4 pasos, con su URL, para probarlo a
     mano en el navegador. -->

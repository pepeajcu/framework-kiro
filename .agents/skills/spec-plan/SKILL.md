---
name: spec-plan
description: "Compact one-stop spec for medium features or changes — writes plan.md (requirements + design + tasks) before /spec-build. Use only when the user asks for /spec-plan."
---

<!-- Generado por `make agents` desde .claude/commands/spec-plan.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-plan de Claude Code para
     Codex ($spec-plan), OpenCode y Cursor. -->

# Plan compacto de especificación: lo que pidió el usuario

Este es el camino intermedio entre usar la skill `kiro-feature` directamente
(cambios pequeños, cero ceremonia) y el flujo completo de tres paradas
(`/spec-new` → `/spec-design` → `/spec-tasks`, reservado para features grandes o
con alta incertidumbre). Genera **un único documento** (`plan.md`) y pide **una
sola aprobación** antes de `/spec-build`.

## Pasos

1. Lee `PROJECT.md` y el código existente que se vaya a tocar o reutilizar. Si
   falta una decisión de dominio crítica, **pregunta al usuario antes de
   escribir el plan**.

2. Decide la plantilla y crea la carpeta:
   - **Feature nueva:** `make spec-new name=<slug>` (plantilla
     `docs/specs/_plantillas/plan.md`).
   - **Cambio a algo que ya existe, o un bug:** `make spec-new name=<slug> tipo=cambio`
     (plantilla `cambio.md`). Empieza por "Comportamiento actual" (en un bug, cómo
     reproducirlo) y "Comportamiento deseado". La tarea 1 es **siempre** un test
     que reproduce el problema y falla, antes de tocar nada.

   Las dos dejan `docs/specs/NNN-<slug>/plan.md`. Rellénalo siguiendo sus
   comentarios.

3. Al escribirlo:
   - **Requisitos** en forma `CUANDO … EL SISTEMA DEBE …`, verificables, cada uno
     con prioridad **P1/P2/P3** (P1 = imprescindible; al menos uno).
   - **Supuestos** y **Casos raros**, aunque sea "Ninguno".
   - **Tareas** en el orden del golden path, agrupadas por prioridad (todas las P1
     primero). **Primero el test:** cada grupo empieza por una tarea que escribe
     los tests de sus requisitos y fallan (en rojo); las capas siguientes los
     ponen en verde. Cada tarea dice archivos, `Cubre: Rn` y `Hecho cuando:`. La
     última es `make check`.

4. **Aclara antes de pedir aprobación.** Donde falte información, escribe
   `[ACLARAR: la pregunta]`. Haz esas preguntas al usuario, **como mucho 5**,
   concretas y con opciones cuando se pueda. Escribe las respuestas y borra los
   marcadores.

5. Verifica que el plan cumple las reglas de `AGENTS.md` (SSR, SQL solo en
   repositorios, escrituras vía servicio, `OptionalUser`/`CurrentUser` en
   páginas, CSRF en formularios POST), y compruébalo en modo estricto:

   ```bash
   make spec-check spec=NNN
   ```

6. Muestra el resumen al usuario y pídele que **marque él** la "Lista de
   control": tú nunca marcas esas casillas. **Espera su aprobación en esta única
   parada.** Cuando apruebe, ejecuta con `/spec-build` (mejor en una sesión nueva
   si esta ya va larga: el plano basta como contexto).

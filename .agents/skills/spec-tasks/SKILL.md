---
name: spec-tasks
description: "Break an approved design into an ordered task list — writes tasks.md. Use only when the user asks for /spec-tasks."
---

<!-- Generado por `make agents` desde .claude/commands/spec-tasks.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-tasks de Claude Code para
     Codex ($spec-tasks), OpenCode y Cursor. -->

# Tareas de la especificación: lo que pidió el usuario

## Pasos

1. Lee `requirements.md` y `design.md` de la spec.

2. Escribe `tasks.md` desde `docs/specs/_plantillas/tasks.md`. Reglas al
   trocear:

   - **Por prioridad:** primero todas las tareas de los requisitos P1 (sección
     `## P1`), después P2 y P3. `/spec-build` se detiene al acabar las P1 para
     que el usuario las pruebe.
   - **Primero el test:** cada grupo empieza por una tarea que escribe los tests
     de sus requisitos, y fallan (en rojo). Las capas siguientes los ponen en
     verde.
   - Dentro de cada grupo, una tarea por **capa**, en el orden del golden path:
     modelo → migración → repositorio → schema → servicio → router → plantilla.
   - Cada tarea nombra los **archivos concretos** que toca.
   - Cada tarea cita **qué requisito cubre** (`Cubre: R1, R2`). Un requisito sin
     tarea es un hueco; una tarea sin requisito es alcance inventado — quítala.
   - Cada tarea dice **cómo se comprueba que está hecha** (`Hecho cuando:`), con
     un comando cuando sea posible.
   - La última tarea siempre es `make check`.
   - Deja la sección "Prueba manual" vacía: la rellena `/spec-build`.

3. Corre `make spec-check spec=NNN` (detecta requisitos sin tarea y tareas que
   citan requisitos que no existen) y arregla lo que diga.

4. Muestra la lista al usuario. Cuando la apruebe, ejecútala con `/spec-build`.

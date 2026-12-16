---
name: spec-build
description: "Execute an approved task list — resumes at the first unchecked task, builds P1 first, ends with the manual test and PROJECT.md updated. Use only when the user asks for /spec-build."
---

<!-- Generado por `make agents` desde .claude/commands/spec-build.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-build de Claude Code para
     Codex ($spec-build), OpenCode y Cursor. -->

# Ejecutar la especificación: lo que pidió el usuario

## Pasos

1. **Localiza la spec** en `docs/specs/` (`make specs` las lista):
   - Si fue creada con `/spec-plan`, lee `plan.md` (requisitos, capas y tareas).
   - Si fue creada con el flujo completo, lee `requirements.md`, `design.md` y
     `tasks.md`.
   Lee también la skill `kiro-feature`: es el patrón que hay que seguir en cada
   capa.

2. **Antes de empezar:**
   - Si la "Lista de control" tiene casillas sin marcar, **para y pídele al
     usuario que la revise.** Tú nunca marcas esas casillas.
   - Si quedan `[ACLARAR: …]` o preguntas abiertas, para y pregúntalas.
   - Pon `**Estado:** aprobada` en el archivo principal (`plan.md` o
     `requirements.md`) y corre `make spec-check spec=NNN`.
   - Si esta conversación ya va larga, sugiere seguir en una sesión nueva: el
     plano basta como contexto y se ahorran tokens.

3. **Retoma donde quedó.** Empieza por la **primera tarea sin marcar** (`- [ ]`).
   Las marcadas `- [x]` ya están hechas: no las repitas (si dudas de una,
   compruébala con su "Hecho cuando").

4. **Ejecuta las tareas en orden**, una a una:
   - Implementa la tarea.
   - Comprueba su criterio de "Hecho cuando". En las tareas de test, el test
     debe **fallar** por la razón esperada antes de escribir el código.
   - Marca `- [x]` antes de pasar a la siguiente: así otra sesión puede retomar.

5. **Entrega por partes.** Si hay requisitos P2 o P3: al terminar las tareas P1,
   corre `make check`, dale al usuario 3-4 pasos para probar lo P1 a mano y
   **espera su visto bueno** antes de seguir con el resto. Si solo hay P1, sigue
   sin parar.

6. Si una tarea resulta estar mal planteada —falta información, el diseño no
   encaja con el código real, aparece un caso no contemplado— **para y díselo al
   usuario.** No improvises un rediseño a medio camino: actualiza primero
   `plan.md` (camino mediano) o `design.md` (flujo completo).

7. No te saltes tareas ni las reordenes por conveniencia. El orden existe porque
   cada capa depende de la anterior.

8. **Al terminar todas las tareas:**
   1. **Vuelca lo aprendido a `PROJECT.md`:** entidades nuevas (con sus campos
      clave), reglas de negocio y decisiones que salieron durante la spec. Es lo
      que leerá la próxima sesión; la spec queda como historia. Si hubo una
      decisión técnica que merece recordarse, regístrala con la skill `kiro-adr`.
   2. **Escribe la "Prueba manual":** 3-4 pasos, con su URL, para que el usuario
      lo pruebe en el navegador (y, en un cambio, para comprobar que el problema
      ya no ocurre).
   3. Corre `make check` y arregla lo que falle.
   4. Pon `**Estado:** construida` y corre `make spec-check spec=NNN`.

9. **Resume:** qué se construyó, qué requisitos quedan cubiertos, qué quedó
   pendiente si algo se quedó fuera, y la prueba manual. Sugiere `/spec-verify`
   para una segunda opinión.

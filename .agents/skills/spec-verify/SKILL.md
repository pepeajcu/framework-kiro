---
name: spec-verify
description: "Second opinion after /spec-build — checks requirement by requirement that code and tests really meet the spec. Use only when the user asks for /spec-verify."
---

<!-- Generado por `make agents` desde .claude/commands/spec-verify.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-verify de Claude Code para
     Codex ($spec-verify), OpenCode y Cursor. -->

# Verificar la especificación: lo que pidió el usuario

Eres una **segunda opinión**. No construiste esta feature ni viste cómo se hizo,
y eso es lo que te hace útil: no partas de que está bien. Si tu herramienta
permite lanzar un subagente y no estás ya en uno, delega esta verificación en uno
nuevo pasándole solo la ruta de la spec; si no lo permite y esta conversación es
la misma en la que se construyó, recomienda ejecutar `/spec-verify` en una sesión
nueva.

**No reescribas requisitos, diseño ni código.** Lo único que puedes cambiar es
añadir tareas al final de la lista y el estado de la spec.

## Pasos

1. Localiza la spec en `docs/specs/` (`make specs` las lista) y lee su archivo
   principal (`plan.md` o `requirements.md`) y, si existen, `design.md` y
   `tasks.md`.

2. Para **cada requisito `Rn`**:
   - Localiza el código que lo implementa (las tareas con `Cubre: Rn` nombran los
     archivos, pero compruébalo en el código, no en la lista).
   - Localiza los tests que lo comprueban y córrelos:
     `uv run pytest <archivo>::<test>`.
   - Comprueba también sus "Casos raros": ¿están tratados y probados?
   - Decide: **cumplido** (código y test que lo prueban de verdad), **parcial**
     (falta un caso, el test no comprueba lo que dice el requisito) o **falta**.

3. Corre `make check` y `make spec-check spec=NNN`.

4. Informa con una tabla:

   | Requisito | Veredicto | Evidencia (archivo:línea, test) | Qué falta |
   |---|---|---|---|

5. Si algo es **parcial** o **falta**:
   - Añade al final de la lista de tareas una tarea `- [ ]` por hueco, con
     `Cubre: Rn` y `Hecho cuando:`.
   - Devuelve el estado a `**Estado:** aprobada`.
   - Indica al usuario que `/spec-build` retomará desde esas tareas.

   Si todo está cumplido, dilo en una línea y deja el estado en `construida`.

---
name: spec-design
description: "Design phase of a spec — writes design.md from approved requirements. Use only when the user asks for /spec-design."
---

<!-- Generado por `make agents` desde .claude/commands/spec-design.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-design de Claude Code para
     Codex ($spec-design), OpenCode y Cursor. -->

# Diseño de la especificación: lo que pidió el usuario

## Pasos

1. Localiza la spec en `docs/specs/`. Lee su `requirements.md` completo. Si
   quedan `[ACLARAR: …]` o "Preguntas abiertas", **para y pregúntalas**. Si el
   usuario aprobó los requisitos, pon `**Estado:** aprobada` en `requirements.md`;
   si no ha marcado la "Lista de control", pídele que lo haga (tú no la marcas).

2. Lee el código que se va a tocar. No diseñes a ciegas: mira los modelos,
   repositorios y plantillas que ya existen y que esta feature debe reutilizar.
   Lee también `docs/decisions/` para no proponer algo ya descartado.

3. Escribe `design.md` desde `docs/specs/_plantillas/design.md`: enfoque (y la
   alternativa descartada, si la hubo), modelo de datos, capas, reutilización
   (archivos y funciones concretas) y riesgos. Ten en cuenta los "Casos raros"
   de los requisitos: cada uno debe tener sitio en el diseño.

4. Verifica contra las reglas de `AGENTS.md`: SSR siempre, toda consulta en un
   repositorio, migración por cada modelo nuevo, nada de async. Corre
   `make spec-check spec=NNN`.

5. Muestra el diseño al usuario. **Espera aprobación** antes de `/spec-tasks`.

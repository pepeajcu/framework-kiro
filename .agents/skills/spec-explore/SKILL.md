---
name: spec-explore
description: "Think a feature through before planning it — compares options, writes nothing. Use only when the user asks for /spec-explore."
---

<!-- Generado por `make agents` desde .claude/commands/spec-explore.md: no lo edites aquí, edita el
     original y vuelve a correr `make agents`. Es el comando /spec-explore de Claude Code para
     Codex ($spec-explore), OpenCode y Cursor. -->

# Explorar antes de planificar: lo que pidió el usuario

Esto es pensar en voz alta con el usuario: todavía no hay plano ni código. Sirve
cuando no está claro qué se quiere, o cuando hay varias formas de hacerlo y vale
la pena compararlas antes de comprometerse con una.

**No escribas ni edites ningún archivo** en este comando: ni specs, ni código, ni
`PROJECT.md`. Solo lees y conversas.

## Pasos

1. Lee `PROJECT.md` (dominio y reglas de negocio), `docs/decisions/` (para no
   proponer lo que ya se descartó) y el código que la idea tocaría: modelos,
   repositorios y plantillas que ya existen.

2. Si la idea es vaga, haz como mucho 3 preguntas para entender el objetivo:
   quién lo usa, qué problema resuelve, qué pasa hoy sin ello.

3. Propón **2 o 3 opciones** reales, distintas entre sí. Para cada una:
   - en qué consiste, en dos frases;
   - qué capas toca (modelo, migración, servicio, router, plantillas);
   - qué código existente reutiliza (archivos concretos);
   - ventajas, costes y riesgos (migraciones, rendimiento, seguridad, UX).
   Si una opción choca con `AGENTS.md` o con un ADR, dilo.

4. Recomienda una y di por qué, y recomienda el camino para construirla:
   - **Directo** (sin comando, la skill `kiro-feature`): cambio pequeño y claro.
   - **`/spec-plan`**: feature mediana; un plano y una aprobación.
   - **Flujo completo** (`/spec-new` → `/spec-design` → `/spec-tasks`): grande o
     con mucha incertidumbre.
   - **`/spec-plan` con la plantilla de cambio**: modificar algo que ya existe o
     arreglar un bug.

5. Termina ahí. El usuario decide si sigue y con qué comando.

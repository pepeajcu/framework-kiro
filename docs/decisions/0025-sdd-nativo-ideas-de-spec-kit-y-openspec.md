# 0025 — SDD nativo: ideas de Spec Kit y OpenSpec, sin adoptarlos

**Estado:** Aceptada · 2026-12-16 · El análisis completo está en el repositorio del framework,
`docs/optimizacion/20261216-sdd-analisis-y-mejoras.md` (no se copia a los proyectos generados)

## Contexto

Kiro trae su propio flujo de especificación (`/spec-new`, `/spec-design`, `/spec-tasks`,
`/spec-plan`, `/spec-build`), parecido al de Kiro IDE. Tenía cuatro huecos: nada validaba las
specs, una spec construida quedaba congelada sin estado ni vuelta a `PROJECT.md`, no había
camino para cambiar algo existente o arreglar un bug, y los comandos solo existían para
Claude Code.

Se evaluaron las dos herramientas open source de referencia (diciembre de 2026):

- **GitHub Spec Kit** (MIT, Python/uv): `constitution → specify → clarify → plan → checklist
  → tasks → analyze → implement → converge`, con muchos artefactos por feature (`spec.md`,
  `plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`, `tasks.md`). La
  crítica recurrente es el volumen: miles de líneas de Markdown para cientos de código.
- **OpenSpec** (MIT, Node 22 o binario, telemetría activada por defecto): specs vivas por
  capacidad (`openspec/specs/`) que se actualizan con deltas `ADDED/MODIFIED/REMOVED` al
  archivar cada cambio, y `openspec validate --strict`.

## Decisión

**No se adopta ninguna; se toman sus mejores ideas sobre los comandos existentes.**

- OpenSpec exige Node o un binario externo (choca con ADR-0005) y sus specs vivas duplican
  lo que ya hace `PROJECT.md`. Spec Kit trae su propia estructura (`.specify/`), sus propios
  comandos y una ceremonia que el camino `/spec-plan` existe precisamente para evitar.
- La "constitución" de Spec Kit ya existe en Kiro y es mejor: `AGENTS.md` más `make archcheck`
  y `make check`, que la comprueban por máquina.

Lo que se incorpora:

| Idea | De | Cómo queda en Kiro |
|---|---|---|
| Validación de specs | OpenSpec `validate` | `make spec-check` (S1-S9) dentro de `make check` |
| Clarificación acotada | Spec Kit `clarify` | `[ACLARAR: …]` y como mucho 5 preguntas, en `/spec-new` y `/spec-plan` |
| Explorar antes de proponer | OpenSpec `explore` | `/spec-explore`, que no escribe nada |
| Plantillas aparte | Spec Kit `templates/` | `docs/specs/_plantillas/` y `make spec-new` |
| Test primero | Spec Kit `tasks` | cada grupo de tareas empieza por sus tests en rojo |
| Verificación tras construir | Spec Kit `converge`, OpenSpec `verify` | `/spec-verify`: solo añade tareas o devuelve el estado |
| Segunda opinión | BMAD, críticas a SDD | `/spec-verify` corre en un agente nuevo (`context: fork`) |
| Cambios y bugs | Spec Kit `bug`, deltas de OpenSpec | plantilla `cambio.md`: actual → deseado, tarea 1 = test que reproduce |
| Prueba manual | Spec Kit `quickstart.md` | sección que escribe `/spec-build` al terminar |
| Prioridades e incrementos | historias P1/P2/P3 de Spec Kit | `R1 (P1)`; `/spec-build` se detiene tras lo P1 |
| Supuestos y casos raros | Spec Kit `Assumptions`/`Edge Cases` | secciones obligatorias desde la aprobación |
| Checklist del revisor | Spec Kit `checklist` | "Lista de control" que solo marca el usuario |
| Retomar | OpenSpec `continue` | `/spec-build` empieza en la primera tarea sin marcar |
| Listado | `openspec list` | `make specs` |
| Ciclo de vida | modelo "Flow-Back" de Spec Kit | `borrador → aprobada → construida` y vuelta a `PROJECT.md` |
| Multiagente | `.agents/skills/` (Agent Skills) | `make agents` copia los comandos como skills |

**Specs como historia, `PROJECT.md` como verdad viva.** Al terminar, `/spec-build` vuelca a
`PROJECT.md` las entidades, reglas y decisiones nuevas; la spec no se mantiene después.

**Comandos para todos los agentes.** La fuente única es `.claude/commands/`. Codex no lee
comandos de proyecto (sus prompts son por usuario y están obsoletos); Codex, OpenCode y
Cursor sí leen skills de `.agents/skills/<nombre>/SKILL.md`. `make agents` genera ahí una
copia real (no symlink, por Windows) de cada comando, marcada como generada, y un test falla
si el espejo se desfasa.

## Consecuencias

- `make check` falla con una spec mal formada. Un **borrador** solo tiene que estar bien
  formado; la completitud cuenta desde `aprobada`, o con `make spec-check spec=NNN`, que es
  lo que corren los comandos antes de pedir aprobación.
- Las specs llevan cabecera `**Tipo:**`/`**Estado:**` y requisitos con prioridad: una spec
  escrita con el formato anterior no pasa `spec-check` hasta añadirlos.
- Editar un comando exige `make agents` después (lo recuerdan `AGENTS.md` y el test).
- `/spec-verify` usa `context: fork` de Claude Code; en otras herramientas el comando pide
  ejecutarse en una sesión nueva.
- Quedan para más adelante: chequeo explícito de reglas en el plano, rama de git por spec,
  revisión visual automática al construir, archivo con fecha de specs construidas y una spec
  de ejemplo del CRUD `notes`.

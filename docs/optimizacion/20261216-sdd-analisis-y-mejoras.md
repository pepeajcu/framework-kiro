# 2026-12-16 — SDD en Kiro: análisis y mejoras

**FRAMEWORK-ONLY** — esta carpeta no se copia a los proyectos generados.
Decisión resultante: [ADR-0025](../decisions/0025-sdd-nativo-ideas-de-spec-kit-y-openspec.md).

## 1. Qué es SDD, en pocas palabras

SDD (*Spec-Driven Development*) es **escribir primero qué se quiere y después pedirle a la
IA que lo construya**. Es el plano antes de levantar la casa: sin plano, la IA improvisa y
se equivoca más; con un plano revisado, el usuario corrige el rumbo cuando todavía es
barato.

## 2. Lo que Kiro tenía antes de este cambio

Tres caminos según el tamaño de la feature:

| Tamaño | Qué se hace | Qué pasa |
|---|---|---|
| Pequeño | Se pide tal cual | La IA sigue la skill `kiro-feature` (8 capas), sin plano |
| Mediano | `/spec-plan` → `/spec-build` | Un plano corto (`plan.md`), una aprobación |
| Grande | `/spec-new` → `/spec-design` → `/spec-tasks` → `/spec-build` | Tres documentos (requisitos, diseño, tareas), tres aprobaciones |

- **`/spec-new`**: lee `PROJECT.md`, numera la carpeta, escribe requisitos `CUANDO… EL
  SISTEMA DEBE…`, fuera de alcance y preguntas abiertas (que bloquean).
- **`/spec-design`**: lee el código real y los ADRs; enfoque, modelo de datos, capas,
  reutilización y riesgos.
- **`/spec-tasks`**: una tarea por capa en el orden del golden path, con archivos,
  `Cubre: Rn` y `Hecho cuando`; la última, `make check`.
- **`/spec-plan`**: los tres en un único documento.
- **`/spec-build`**: ejecuta en orden, marca `[x]`, para si el diseño no encaja, y cierra
  con `make check`.

**Lo que ya era fuerte:** las reglas de `AGENTS.md` las comprueba una máquina
(`make archcheck` + `make check`), y el golden path fija el orden de las tareas. Ninguna de
las herramientas open source tiene algo equivalente.

**Huecos encontrados:**

1. Varias guías (`docs/specs/README.md`, `docs/getting-started.md`, `kiro-init`,
   `project-README.md`) no mencionaban `/spec-plan`.
2. `/spec-build` hablaba solo de `design.md` aunque la spec fuese un `plan.md`.
3. Las specs quedaban congeladas: sin estado, y lo aprendido no volvía a `PROJECT.md`.
4. Nada revisaba que un plano estuviese bien hecho (requisitos sin tarea, tareas
   inventadas).
5. Todo estaba pensado para features nuevas, no para cambiar algo existente o arreglar un
   bug.
6. Los comandos solo existían para Claude Code.

## 3. Las herramientas open source (estado a diciembre de 2026)

### GitHub Spec Kit — v1.5, MIT, Python 3.11+ y `uv`, sin Node

Flujo: `constitution → specify → clarify → plan → checklist → tasks → analyze → implement
→ converge`.

- `constitution.md`: principios del proyecto; el plan tiene un "Constitution Check".
- `spec.md`: historias de usuario con prioridad P1/P2/P3 probables por separado, escenarios
  Given/When/Then, requisitos `FR-001`, marcadores `[NEEDS CLARIFICATION]`, criterios de
  éxito, supuestos y casos límite.
- `clarify`: hasta 5 preguntas dirigidas, escritas en la spec.
- `plan.md` + `research.md` + `data-model.md` + `contracts/` + `quickstart.md`.
- `checklist`: "tests unitarios del español" — comprueban la calidad del requisito; los
  marca el revisor, no el agente.
- `tasks.md`: `T012 [P] [US1] …` (`[P]` = paralelizable, `[USn]` = historia).
- `analyze` (antes de implementar) y `converge` (después): solo leen o solo añaden tareas.
- Extensiones (`bug`, `assess`), presets (`lean`), más de 40 integraciones de agentes.

**Críticas:** mucha ceremonia y Markdown (un caso medido: 2.577 líneas de Markdown para 689
de código; otro: 8 archivos y 1.300 líneas para una feature pequeña), revisar la spec cuesta
más que revisar el código, sesgo hacia proyectos nuevos, las specs no se mantienen vivas
por defecto.

### OpenSpec (Fission-AI) — v2.4, MIT, Node 22 o binario, telemetría por defecto

- Specs **vivas** por capacidad en `openspec/specs/<cap>/spec.md`: la descripción de cómo
  funciona el sistema hoy.
- Cada cambio vive en `openspec/changes/<id>/` (`proposal.md`, `design.md`, `tasks.md` y
  deltas `ADDED/MODIFIED/REMOVED Requirements`); al archivarlo, los deltas se fusionan en las
  specs vivas.
- Formato `### Requirement:` + `#### Scenario:` con WHEN/THEN.
- `openspec validate --strict`, `list`, `status`, `explore`, `continue`, `verify`.
- Desde la 2.0 todo son skills en `.agents/skills/`.

**Críticas:** depende de Node, telemetría activada, documentación desfasada respecto a la
2.0, y MODIFIED obliga a copiar el requisito entero.

### Otras

- **Kiro IDE (AWS)**: `requirements.md` (EARS) → `design.md` → `tasks.md` + steering files.
  El flujo completo de este framework es casi el mismo.
- **BMAD-Method**: agentes con roles (analista, PM, arquitecto, dev, QA); pesado.
- **Tessl**: la spec como fuente y el código regenerado desde ella.

**Fuentes:** github.com/github/spec-kit (README, `docs/`, `templates/`, `presets/lean`),
github.com/Fission-AI/OpenSpec (README, `docs/commands.md`, `docs/cli.md`,
`docs/writing-specs.md`, releases 2.0–2.4.1), Marmelab "SDD: The Waterfall Strikes Back",
Thoughtworks "Spec-driven development unpacking", Marc Brooker "Waterfall vs spec", Atomic
Object "SDD Is Not Waterfall", "Rotten specs" (dev.to). Carpetas de cada agente:
opencode.ai/docs/skills, docs.grok.com/build/agents-window/skills (Cursor),
learn.chatgpt.com/docs/build-skills (Codex), code.claude.com/docs/en/skills,
agentskills.io.

## 4. Decisión: nativo, tomando ideas

No se instala ninguna de las dos. OpenSpec exige Node (ADR-0005); Spec Kit trae su propia
estructura y la ceremonia que `/spec-plan` evita. Se copian ideas concretas, elegidas una a
una con el usuario:

| # | Idea | De | Dónde quedó |
|---|---|---|---|
| — | Validador | OpenSpec | `scripts/specs.py check` → `make spec-check` (en `make check`) |
| — | Estado y vuelta a `PROJECT.md` | Spec Kit "Flow-Back" | cabecera `**Estado:**`; paso final de `/spec-build` |
| — | Comandos para todos los agentes | Agent Skills | `scripts/agents_sync.py` → `make agents` → `.agents/skills/` |
| 1 | Preguntas de aclaración | Spec Kit | `[ACLARAR: …]`, máx. 5, en `/spec-new` y `/spec-plan` |
| 2 | Pensar en voz alta | OpenSpec | `/spec-explore` (no escribe nada) |
| 3 | Plantillas aparte | Spec Kit | `docs/specs/_plantillas/` + `make spec-new` |
| 4 | Test primero | Spec Kit | cada grupo de tareas empieza por sus tests en rojo |
| 5 | Verificación final | Spec Kit / OpenSpec | `/spec-verify` |
| 6 | Cambios y bugs | Spec Kit / OpenSpec | plantilla `cambio.md` |
| 7 | Prueba manual guiada | Spec Kit | sección "Prueba manual" |
| 8 | Listado de planos | OpenSpec | `make specs` |
| 9 | Supuestos y casos raros | Spec Kit | secciones obligatorias desde la aprobación |
| 10 | Prioridades P1/P2/P3 | Spec Kit | `R1 (P1)`; `/spec-build` para tras lo P1 |
| 11 | Lista que marca el usuario | Spec Kit | "Lista de control (la marca el usuario)" |
| 14 | Retomar donde quedó | OpenSpec | `/spec-build` empieza en la primera `- [ ]` |
| 16 | Segunda opinión | BMAD | `/spec-verify` con `context: fork` |

**No se copia:** la constitución (ya la hacen `AGENTS.md` + `archcheck`), los documentos
extra de Spec Kit (`research.md`, `contracts/`, `data-model.md`), las specs vivas por
capacidad de OpenSpec (las sustituye `PROJECT.md`), su flujo en YAML, sus "stores" y su
telemetría, y los roles de BMAD.

## 5. Reglas del validador (`make spec-check`)

| ID | Falla cuando |
|---|---|
| S1 | La carpeta no es `NNN-slug`, el número se repite o el título no coincide |
| S2 | Faltan archivos mínimos (`plan.md` o `requirements.md`; `design.md` exige `requirements.md`; `tasks.md` exige `design.md`) |
| S3 | `**Tipo:**` o `**Estado:**` falta o no es válido |
| S4 | Un requisito sin prioridad, sin la forma `CUANDO … DEBE …`, repetido, o ningún P1 |
| S5 | Un requisito sin tarea, o una tarea que cita un requisito que no existe |
| S6 | Faltan "Supuestos" o "Casos raros" |
| S7 | Spec aprobada con `[ACLARAR]`, preguntas abiertas o la lista de control sin marcar |
| S8 | Spec construida con tareas sin marcar o sin prueba manual |
| S9 | Cambio sin comportamiento actual/deseado, o cuya tarea 1 no es un test |

Un borrador solo tiene que estar bien formado; la completitud (S4 sin P1, S5 cobertura, S6,
S7 dudas, S9) cuenta desde `aprobada` o con `make spec-check spec=NNN`.

## 6. Futuro (anotado, no hecho)

- **Chequeo de reglas en el plano**: una sección que diga qué reglas de `AGENTS.md` toca la
  feature (CSRF, roles, migración) y justifique cualquier excepción.
- **Git ordenado**: rama por spec, commits que citan el número, PR con el resumen del plano.
- **Revisión visual automática**: si el plano toca plantillas, `/spec-build` cierra con
  `/kiro-design-review`.
- **Archivo con fecha**: mover las specs construidas a
  `docs/specs/archivo/AAAAMMDD-NNN-slug/`.
- **Spec de ejemplo**: un plano real del CRUD `notes`, que `make strip-example` borre con
  el resto del ejemplo.

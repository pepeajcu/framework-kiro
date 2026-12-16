# Especificaciones (SDD)

Una spec es el **plano** de una feature: qué se quiere, cómo se hará y en qué
pasos, escrito y aprobado **antes** de que la IA escriba código. Vive en una
carpeta `NNN-slug/` aquí dentro. Por qué funciona así: [ADR-0025](../decisions/0025-sdd-nativo-ideas-de-spec-kit-y-openspec.md).

**Es opcional.** Para un cambio normal, la skill `kiro-feature` basta: se pide tal
cual y no hay plano.

## Qué camino elegir

| Tamaño | Comandos | Plano | Aprobaciones |
|---|---|---|---|
| No sé bien qué quiero | `/spec-explore` | ninguno: compara opciones y recomienda camino | — |
| Pequeño | ninguno (skill `kiro-feature`) | — | 0 |
| Mediano | `/spec-plan` → `/spec-build` | `plan.md` | 1 |
| Cambio o bug | `/spec-plan` (plantilla de cambio) → `/spec-build` | `plan.md` | 1 |
| Grande o incierto | `/spec-new` → `/spec-design` → `/spec-tasks` → `/spec-build` | `requirements.md`, `design.md`, `tasks.md` | 3 |

Después de construir, `/spec-verify` da una **segunda opinión**: un agente que no
vio la construcción comprueba requisito por requisito que el código y los tests
de verdad lo cumplen.

Los comandos están en `.claude/commands/` (Claude Code) y, copiados por
`make agents`, en `.agents/skills/` (Codex con `$spec-plan`; OpenCode y Cursor).

## Cómo es un plano

Las plantillas están en [`_plantillas/`](_plantillas/): `plan.md`, `cambio.md`,
`requirements.md`, `design.md` y `tasks.md`. `make spec-new` crea la carpeta con
su número y copia la que toca:

```bash
make spec-new name=exportar-csv               # plan.md (camino mediano)
make spec-new name=arreglo-tildes tipo=cambio # plan.md desde cambio.md
make spec-new name=facturacion tipo=completo  # requirements.md (flujo completo)
```

Lo que lleva cada plano:

- **Cabecera:** `**Tipo:** feature | cambio` y `**Estado:** borrador | aprobada | construida`.
- **Requisitos con prioridad**, en forma verificable:
  `**R1 (P1) — Exportar:** CUANDO el usuario pulsa Exportar, EL SISTEMA DEBE descargar un CSV.`
  P1 es imprescindible (con solo los P1 la feature ya sirve), P2 importante, P3
  deseable.
- **Supuestos** (lo que la IA dio por hecho) y **Casos raros** (lista vacía, doble
  envío, sin permiso…).
- **Dudas marcadas** como `[ACLARAR: …]`: la IA hace como mucho 5 preguntas y las
  resuelve antes de pedir aprobación.
- **Tareas** en el orden del golden path, agrupadas por prioridad y con **el test
  primero** (en rojo, y las capas lo ponen en verde). Cada una con `Cubre: Rn` y
  `Hecho cuando:`.
- **Lista de control (la marca el usuario):** la IA nunca la marca; `/spec-build`
  no empieza mientras quede una casilla sin marcar.
- **Prueba manual:** 3-4 pasos para probarlo en el navegador. La escribe
  `/spec-build` al terminar.

Un **cambio** (o bug) añade "Comportamiento actual" y "Comportamiento deseado", y
su tarea 1 es siempre un test que reproduce el problema.

## Ciclo de vida

```
borrador ──(el usuario aprueba y marca la lista)──▶ aprobada ──(/spec-build + make check)──▶ construida
                                                       ▲                                         │
                                                       └──────(/spec-verify encuentra huecos)─────┘
```

- `/spec-build` **retoma** desde la primera tarea sin marcar: si una sesión se
  corta, otra sigue donde quedó.
- Construye **primero lo P1** y se detiene para que lo pruebes antes de seguir con
  P2 y P3.
- Al terminar, **vuelca lo aprendido a `PROJECT.md`** (entidades, reglas,
  decisiones). `PROJECT.md` es la única fuente viva del dominio; la spec queda como
  historia de cómo se llegó ahí.

## Comprobaciones

```bash
make specs                  # todas las specs con tipo, estado y tareas hechas
make spec-check             # lo que corre `make check` (S1-S9)
make spec-check spec=007    # una spec, en modo estricto (antes de aprobarla)
make spec-check rules=1     # la tabla de reglas
```

`make check` comprueba todas las specs, pero un **borrador** solo tiene que estar
bien formado. Las reglas de completitud (al menos un P1, cada requisito con su
tarea, supuestos y casos raros escritos, ninguna duda abierta) cuentan desde que
la spec está aprobada, o siempre con `spec=NNN`. Una spec aprobada exige además
la lista de control marcada; una construida, todas las tareas hechas y la prueba
manual escrita.

"""`scripts/specs.py`: every rule fires on a broken spec and stays quiet on a good one.

Like `tests/test_archcheck.py`: a check that passes on the real project proves
nothing by itself, so each rule gets a spec that must be reported and the good
spec must not. `new` and `list` are tested on the real templates.
"""

from __future__ import annotations

import shutil
import textwrap
from pathlib import Path

import pytest
from scripts.specs import ROOT, RULES, check_project, create, listing, main

GOOD_PLAN = """\
# 001 — Exportar notas

**Tipo:** feature
**Estado:** {state}

<!-- un comentario con [ACLARAR: esto no cuenta] y - [ ] 9. tampoco esto -->

## Problema

Hoy no se pueden sacar las notas.

## Requisitos

- **R1 (P1) — Exportar:** CUANDO el usuario pulsa Exportar, EL SISTEMA DEBE descargar un CSV.
- **R2 (P2) — Filtro:** CUANDO hay un filtro activo, EL SISTEMA DEBE exportar solo lo filtrado.

## Supuestos

Ninguno.

## Casos raros

- Sin notas: CSV con solo la cabecera.

## Tareas

### P1

- [{t1}] 1. Tests de R1 (en rojo) — Archivos: `tests/test_x.py` — Cubre: R1 — Hecho cuando: fallan
- [{t2}] 2. Router — Archivos: `app/routers/x.py` — Cubre: R1, R2 — Hecho cuando: pasan

### Cierre

- [{t3}] 3. Puerta de calidad — Hecho cuando: `make check` pasa en verde

## Lista de control (la marca el usuario)

- [{c}] Cada requisito se puede comprobar con un test.

## Prueba manual

{manual}
"""


def plan(
    state: str = "borrador",
    *,
    tasks_done: bool = False,
    checked: bool = False,
    manual: str = "",
) -> str:
    mark = "x" if tasks_done else " "
    return GOOD_PLAN.format(
        state=state, t1=mark, t2=mark, t3=mark, c="x" if checked else " ", manual=manual
    )


BUILT = {"state": "construida", "tasks_done": True, "checked": True, "manual": "1. Abre /notes."}


def build(tmp_path: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        target = tmp_path / "docs/specs" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(content), encoding="utf-8")
    return tmp_path


def rules_found(tmp_path: Path, files: dict[str, str], only: str | None = None) -> list[str]:
    report = check_project(build(tmp_path, files), only)
    return [f.rule for f in report.findings]


# --- Good specs pass ---------------------------------------------------------


@pytest.mark.parametrize(
    "kwargs",
    [{}, {"state": "aprobada", "checked": True}, BUILT],
    ids=["borrador", "aprobada", "construida"],
)
def test_a_good_plan_passes_in_every_state(tmp_path, kwargs):
    assert rules_found(tmp_path, {"001-exportar/plan.md": plan(**kwargs)}) == []


def test_a_good_plan_passes_the_strict_check(tmp_path):
    assert rules_found(tmp_path, {"001-exportar/plan.md": plan()}, only="1") == []


def test_a_good_full_spec_passes(tmp_path):
    requirements = """\
        # 002 — Facturas

        **Tipo:** feature
        **Estado:** aprobada

        ## Requisitos

        ### R1 (P1) — Emitir

        CUANDO un pedido se paga, EL SISTEMA DEBE emitir su factura.

        - Criterio verificable

        ## Supuestos

        Ninguno

        ## Casos raros

        Pedido reembolsado: no se emite.

        ## Preguntas abiertas

        Ninguna.

        ## Lista de control (la marca el usuario)

        - [x] Cada requisito se puede comprobar con un test.
        """
    tasks = """\
        # 002 — Tareas

        ## P1

        - [ ] 1. Tests de R1 (en rojo)
              Archivos: tests/test_invoices.py
              Cubre: R1
              Hecho cuando: fallan
        """
    files = {
        "002-facturas/requirements.md": requirements,
        "002-facturas/design.md": "# 002 — Diseño\n",
        "002-facturas/tasks.md": tasks,
    }

    assert rules_found(tmp_path, files) == []


def test_no_specs_at_all_is_fine(tmp_path):
    (tmp_path / "docs/specs").mkdir(parents=True)
    (tmp_path / "docs/specs/README.md").write_text("# Specs\n", encoding="utf-8")

    assert check_project(tmp_path).ok


def test_the_templates_folder_is_not_a_spec(tmp_path):
    files = {"_plantillas/plan.md": "# NNN — <Título>\n"}

    assert rules_found(tmp_path, files) == []


# --- S1 ----------------------------------------------------------------------


def test_s1_a_folder_without_number(tmp_path):
    assert rules_found(tmp_path, {"exportar/plan.md": plan()}) == ["S1"]


def test_s1_a_repeated_number(tmp_path):
    files = {"001-exportar/plan.md": plan(), "001-otra/plan.md": plan()}

    assert "S1" in rules_found(tmp_path, files)


def test_s1_a_title_with_another_number(tmp_path):
    files = {"002-exportar/plan.md": plan()}

    assert rules_found(tmp_path, files) == ["S1"]


# --- S2 ----------------------------------------------------------------------


def test_s2_no_main_file(tmp_path):
    assert rules_found(tmp_path, {"001-exportar/design.md": "# 001 — Diseño\n"}) == ["S2"]


def test_s2_tasks_without_design(tmp_path):
    files = {
        "001-exportar/requirements.md": plan().replace("## Tareas", "## Notas"),
        "001-exportar/tasks.md": "# 001 — Tareas\n",
    }

    assert "S2" in rules_found(tmp_path, files)


# --- S3 ----------------------------------------------------------------------


def test_s3_an_unknown_state(tmp_path):
    assert rules_found(tmp_path, {"001-exportar/plan.md": plan("terminada")}) == ["S3"]


def test_s3_a_missing_type(tmp_path):
    files = {"001-exportar/plan.md": plan().replace("**Tipo:** feature\n", "")}

    assert rules_found(tmp_path, files) == ["S3"]


# --- S4 ----------------------------------------------------------------------


def test_s4_a_requirement_without_priority(tmp_path):
    files = {"001-exportar/plan.md": plan().replace("R2 (P2)", "R2")}

    assert rules_found(tmp_path, files) == ["S4"]


def test_s4_a_requirement_not_in_ears_form(tmp_path):
    files = {"001-exportar/plan.md": plan().replace("EL SISTEMA DEBE descargar", "descarga")}

    assert rules_found(tmp_path, files) == ["S4"]


def test_s4_no_p1_only_counts_once_approved(tmp_path):
    text = plan("aprobada", checked=True).replace("R1 (P1)", "R1 (P2)")

    assert rules_found(tmp_path, {"001-exportar/plan.md": text}) == ["S4"]
    assert rules_found(tmp_path, {"001-exportar/plan.md": plan().replace("(P1)", "(P2)")}) == []


# --- S5 ----------------------------------------------------------------------


def test_s5_a_task_that_cites_a_missing_requirement(tmp_path):
    files = {"001-exportar/plan.md": plan().replace("Cubre: R1, R2", "Cubre: R1, R3")}

    assert "S5" in rules_found(tmp_path, files)


def test_s5_a_requirement_without_task_when_strict(tmp_path):
    text = plan().replace("Cubre: R1, R2", "Cubre: R1")

    assert rules_found(tmp_path, {"001-exportar/plan.md": text}) == []
    assert rules_found(tmp_path, {"001-exportar/plan.md": text}, only="001") == ["S5"]


# --- S6 ----------------------------------------------------------------------


def test_s6_empty_assumptions_when_strict(tmp_path):
    text = plan().replace("Ninguno.", "<!-- por rellenar -->")

    assert rules_found(tmp_path, {"001-exportar/plan.md": text}, only="1") == ["S6"]


# --- S7 ----------------------------------------------------------------------


def test_s7_an_open_clarification_in_an_approved_spec(tmp_path):
    text = plan("aprobada", checked=True).replace("Ninguno.", "[ACLARAR: ¿UTF-8 con BOM?]")

    assert rules_found(tmp_path, {"001-exportar/plan.md": text}) == ["S7"]


def test_s7_the_user_has_not_ticked_the_checklist(tmp_path):
    files = {"001-exportar/plan.md": plan("aprobada")}

    assert rules_found(tmp_path, files) == ["S7"]


def test_s7_the_checklist_is_not_required_before_approval(tmp_path):
    assert rules_found(tmp_path, {"001-exportar/plan.md": plan()}, only="1") == []


# --- S8 ----------------------------------------------------------------------


def test_s8_a_built_spec_with_a_pending_task(tmp_path):
    text = plan(**BUILT).replace("[x] 3.", "[ ] 3.")

    assert rules_found(tmp_path, {"001-exportar/plan.md": text}) == ["S8"]


def test_s8_a_built_spec_without_manual_test(tmp_path):
    text = plan(**{**BUILT, "manual": ""})

    assert rules_found(tmp_path, {"001-exportar/plan.md": text}) == ["S8"]


# --- S9 ----------------------------------------------------------------------


CHANGE = """\
# 001 — Arreglar exportación

**Tipo:** cambio
**Estado:** borrador

## Comportamiento actual

{current}

## Comportamiento deseado

El CSV lleva las tildes bien.

## Requisitos

- **R1 (P1) — Tildes:** CUANDO una nota tiene tildes, EL SISTEMA DEBE exportarlas en UTF-8.

## Supuestos

Ninguno.

## Casos raros

Ninguno.

## Tareas

- [ ] 1. {first} — Cubre: R1
- [ ] 2. Puerta de calidad — Hecho cuando: `make check`
"""


def test_s9_a_good_change_passes(tmp_path):
    text = CHANGE.format(current="Salen interrogantes.", first="Test que reproduce el fallo")

    assert rules_found(tmp_path, {"001-arreglo/plan.md": text}, only="1") == []


def test_s9_a_change_without_current_behaviour(tmp_path):
    text = CHANGE.format(current="", first="Test que reproduce el fallo")

    assert rules_found(tmp_path, {"001-arreglo/plan.md": text}, only="1") == ["S9"]


def test_s9_a_change_whose_first_task_is_not_a_test(tmp_path):
    text = CHANGE.format(current="Salen interrogantes.", first="Cambiar el encoding")

    assert rules_found(tmp_path, {"001-arreglo/plan.md": text}, only="1") == ["S9"]


# --- new / list / main ---------------------------------------------------------


@pytest.fixture
def project(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "docs/specs/_plantillas", tmp_path / "docs/specs/_plantillas")
    return tmp_path


def test_new_numbers_in_order_and_fills_the_title(project):
    first = create(project, "Exportar CSV")
    second = create(project, "facturas", "completo")
    third = create(project, "Arreglo tildes", "cambio")

    assert first.relative_to(project).as_posix() == "docs/specs/001-exportar-csv/plan.md"
    assert second.name == "requirements.md"
    assert second.parent.name == "002-facturas"
    assert third.parent.name == "003-arreglo-tildes"
    assert first.read_text(encoding="utf-8").startswith("# 001 — Exportar CSV\n")
    assert "**Tipo:** cambio" in third.read_text(encoding="utf-8")


def test_new_refuses_a_repeated_name(project):
    create(project, "exportar")

    with pytest.raises(ValueError, match="ya existe"):
        create(project, "Exportar")


def test_a_fresh_spec_from_each_template_is_a_valid_draft(project):
    for kind in ("plan", "completo", "cambio"):
        create(project, f"spec {kind}", kind)

    assert check_project(project).ok


def test_list_shows_state_and_progress(tmp_path):
    build(tmp_path, {"001-exportar/plan.md": plan(**BUILT), "002-otra/plan.md": plan()})

    table = listing(tmp_path)

    assert "001  Exportar notas  feature  construida  3/3" in table
    assert "borrador" in table
    assert "0/3" in table


def test_main_fails_with_the_rule_and_its_fix(tmp_path, capsys):
    build(tmp_path, {"001-exportar/plan.md": plan("terminada")})

    assert main(["--root", str(tmp_path), "check"]) == 1
    err = capsys.readouterr().err
    assert "S3" in err
    assert RULES["S3"].fix in err


def test_the_real_project_passes():
    assert check_project(ROOT).ok

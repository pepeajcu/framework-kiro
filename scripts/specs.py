"""Specs (`docs/specs/`): create them, list them and check them.

The `/spec-*` commands write the specs; this script is the part a machine can
judge. It does not read meaning, only structure: that every requirement has a
priority and the form CUANDO… DEBE…, that every requirement has a task, that a
spec marked as built has no task left, that the user's checklist was ticked.
It uses the standard library only, like `scripts/archcheck.py`.

    make spec-new name=export-csv [tipo=plan|completo|cambio]
    make specs                     # table: number, title, type, state, progress
    make spec-check                # what `make check` runs
    make spec-check spec=007       # one spec, strict, as if it were to be approved

Lenient by default for drafts: a spec in `borrador` only has to be well formed
(names, header, requirement format, references to requirements that exist). The
completeness rules (at least one P1, every requirement covered by a task,
Supuestos and Casos raros written) apply from `aprobada` on, or always with
`spec=NNN`, which is what the commands run before asking for approval.

HTML comments are ignored everywhere: the templates carry their instructions in
them.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import unicodedata
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = Path("docs/specs")
TEMPLATES = SPECS / "_plantillas"

STATES = ("borrador", "aprobada", "construida")
TYPES = ("feature", "cambio")
#: `make spec-new tipo=...` -> (template in _plantillas/, file it becomes in the spec).
KINDS = {
    "plan": ("plan.md", "plan.md"),
    "completo": ("requirements.md", "requirements.md"),
    "cambio": ("cambio.md", "plan.md"),
}


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    fix: str


RULES: dict[str, Rule] = {
    rule.id: rule
    for rule in (
        Rule(
            "S1",
            "nombre o número de la spec",
            "la carpeta es NNN-slug (tres dígitos, minúsculas y guiones), el número no se "
            "repite y el título empieza por '# NNN'; `make spec-new` lo hace por ti",
        ),
        Rule(
            "S2",
            "faltan archivos de la spec",
            "una spec tiene plan.md (camino mediano) o requirements.md (flujo completo), "
            "no los dos; design.md necesita requirements.md y tasks.md necesita design.md",
        ),
        Rule(
            "S3",
            "cabecera Tipo/Estado",
            "bajo el título: '**Tipo:** feature|cambio' y '**Estado:** borrador|aprobada|"
            "construida'",
        ),
        Rule(
            "S4",
            "requisito mal escrito",
            "cada requisito es '**R1 (P1) — Nombre:** CUANDO <situación>, EL SISTEMA DEBE "
            "<comportamiento>', con id único y al menos un P1",
        ),
        Rule(
            "S5",
            "requisito sin tarea, o tarea que cita un requisito que no existe",
            "cada Rn aparece en el 'Cubre:' de alguna tarea, y cada 'Cubre:' cita requisitos "
            "que existen",
        ),
        Rule(
            "S6",
            "faltan Supuestos o Casos raros",
            "escribe las secciones '## Supuestos' y '## Casos raros' (con 'Ninguno' si no hay)",
        ),
        Rule(
            "S7",
            "spec aprobada con dudas sin resolver",
            "resuelve los [ACLARAR: …] y las preguntas abiertas con el usuario, y que él marque "
            "la lista de control; o devuelve la spec a 'borrador'",
        ),
        Rule(
            "S8",
            "spec construida sin terminar",
            "marca las tareas hechas, termina las que faltan y escribe la '## Prueba manual'; "
            "o devuelve la spec a 'aprobada'",
        ),
        Rule(
            "S9",
            "spec de cambio incompleta",
            "un cambio describe '## Comportamiento actual' y '## Comportamiento deseado', y su "
            "tarea 1 es un test que reproduce el problema",
        ),
    )
}

FOLDER = re.compile(r"^(\d{3})-([a-z0-9]+(?:-[a-z0-9]+)*)$")
TITLE = re.compile(r"^#\s+(\d{3})\b\s*[\u2014\u2013-]?\s*(.*)$")
HEADER = re.compile(r"^\*\*(Tipo|Estado):\*\*\s*(\S*)", re.IGNORECASE)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
# A requirement is defined by a bullet ("- **R1 (P1) — X:** …") or a heading ("### R1 (P1) — X").
REQUIREMENT = re.compile(r"^(?:#{3,4}\s+|[-*]\s+\*\*)R(\d+)\b(.*)$")
PRIORITY = re.compile(r"\((P[123])\)")
TASK = re.compile(r"^(\s*)[-*]\s+\[( |x|X)\]\s+(\d+)\.\s*(.*)$")
COVERS = re.compile(r"Cubre:\s*([^—|\n]*)")
REQUIREMENT_ID = re.compile(r"\bR(\d+)\b")
CHECKBOX_OPEN = re.compile(r"^\s*[-*]\s+\[ \]", re.MULTILINE)
CLARIFY = "[ACLARAR"
NOTHING = {"", "-", "ninguna", "ninguno", "nada", "no hay", "n/a"}


# --- Results ---------------------------------------------------------------------


@dataclass(frozen=True)
class Finding:
    rule: str
    path: str
    line: int
    detail: str = ""

    def render(self) -> str:
        rule = RULES[self.rule]
        what = f"{rule.title}: {self.detail}" if self.detail else rule.title
        return f"{self.path}:{self.line}  {self.rule}  {what}\n    → {rule.fix}"


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    specs: int = 0

    @property
    def ok(self) -> bool:
        return not self.findings


# --- Reading a spec ----------------------------------------------------------------


@dataclass(frozen=True)
class Section:
    heading: str
    file: str
    line: int
    body: str

    @property
    def empty(self) -> bool:
        text = re.sub(r"[\s.*_`]+", " ", self.body).strip().lower()
        return text in NOTHING


@dataclass(frozen=True)
class Task:
    number: int
    done: bool
    text: str
    covers: tuple[int, ...]
    file: str
    line: int


@dataclass
class Doc:
    rel: str
    lines: list[str]

    @classmethod
    def read(cls, root: Path, path: Path) -> Doc:
        text = path.read_text(encoding="utf-8")
        blank = HTML_COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
        return cls(path.relative_to(root).as_posix(), blank.splitlines())

    def sections(self) -> Iterator[Section]:
        """Level-2 sections (`## …`); deeper headings belong to their parent."""
        starts = [i for i, line in enumerate(self.lines) if re.match(r"^##\s+\S", line)]
        for n, start in enumerate(starts):
            end = starts[n + 1] if n + 1 < len(starts) else len(self.lines)
            heading = self.lines[start].lstrip("#").strip()
            body = "\n".join(self.lines[start + 1 : end])
            yield Section(heading, self.rel, start + 1, body)


@dataclass
class Spec:
    folder: Path
    rel: str
    docs: dict[str, Doc]

    @property
    def main(self) -> Doc | None:
        return self.docs.get("plan.md") or self.docs.get("requirements.md")

    def header(self, key: str) -> tuple[str, int] | None:
        main = self.main
        if main is None:
            return None
        for i, line in enumerate(main.lines[:15]):
            match = HEADER.match(line.strip())
            if match and match.group(1).lower() == key.lower():
                return match.group(2).lower(), i + 1
        return None

    @property
    def state(self) -> str:
        found = self.header("Estado")
        return found[0] if found else ""

    @property
    def kind(self) -> str:
        found = self.header("Tipo")
        return found[0] if found else ""

    def section(self, name: str) -> Section | None:
        for doc in self.docs.values():
            for section in doc.sections():
                if section.heading.lower().startswith(name.lower()):
                    return section
        return None

    def title(self) -> str:
        main = self.main
        if main is None or not main.lines:
            return ""
        match = TITLE.match(main.lines[0].strip())
        return match.group(2).strip() if match else main.lines[0].lstrip("# ").strip()

    def requirements(self) -> list[tuple[int, str, str, int]]:
        """(number, definition line, full text, line) for each requirement."""
        section = self.section("Requisitos")
        if section is None:
            return []
        lines = section.body.splitlines()
        found: list[tuple[int, str, str, int]] = []
        for i, line in enumerate(lines):
            match = REQUIREMENT.match(line.strip())
            if not match:
                continue
            block = [line]
            for follow in lines[i + 1 :]:
                if REQUIREMENT.match(follow.strip()) or follow.startswith("#"):
                    break
                block.append(follow)
            found.append((int(match.group(1)), line, "\n".join(block), section.line + i + 1))
        return found

    def tasks(self) -> list[Task]:
        """Numbered checkboxes (`- [ ] 1. …`); the user's checklist is not numbered."""
        found: list[Task] = []
        for name in ("plan.md", "tasks.md"):
            doc = self.docs.get(name)
            if doc is None:
                continue
            for i, line in enumerate(doc.lines):
                match = TASK.match(line)
                if not match:
                    continue
                indent = len(match.group(1))
                block = [match.group(4)]
                for follow in doc.lines[i + 1 :]:
                    if TASK.match(follow) or follow.startswith("#"):
                        break
                    if follow.strip() and len(follow) - len(follow.lstrip()) <= indent:
                        break
                    block.append(follow)
                text = "\n".join(block)
                covers = tuple(
                    int(n) for c in COVERS.findall(text) for n in REQUIREMENT_ID.findall(c)
                )
                done = match.group(2).lower() == "x"
                found.append(Task(int(match.group(3)), done, text, covers, doc.rel, i + 1))
        return found


def _spec_folders(root: Path) -> list[Path]:
    base = root / SPECS
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))


def load(root: Path, folder: Path) -> Spec:
    docs = {
        name: Doc.read(root, folder / name)
        for name in ("plan.md", "requirements.md", "design.md", "tasks.md")
        if (folder / name).is_file()
    }
    return Spec(folder, folder.relative_to(root).as_posix(), docs)


# --- Rules -------------------------------------------------------------------------


def _check_spec(spec: Spec, report: Report, *, strict: bool) -> None:
    def flag(rule: str, path: str, line: int, detail: str = "") -> None:
        report.findings.append(Finding(rule, path, line, detail))

    # S2: which files the spec has.
    docs = spec.docs
    if "plan.md" in docs and "requirements.md" in docs:
        flag("S2", spec.rel, 1, "tiene plan.md y requirements.md a la vez")
    if "plan.md" not in docs and "requirements.md" not in docs:
        flag("S2", spec.rel, 1, "no hay plan.md ni requirements.md")
        return
    if "design.md" in docs and "requirements.md" not in docs:
        flag("S2", spec.rel, 1, "design.md sin requirements.md")
    if "tasks.md" in docs and "design.md" not in docs:
        flag("S2", spec.rel, 1, "tasks.md sin design.md")

    main = spec.main
    assert main is not None

    # S1: the title carries the folder's number.
    number = spec.folder.name[:3]
    first = main.lines[0].strip() if main.lines else ""
    title = TITLE.match(first)
    if title is None or title.group(1) != number:
        flag("S1", main.rel, 1, f"el título debe empezar por '# {number} —'")

    # S3: the header.
    kind, state = spec.header("Tipo"), spec.header("Estado")
    if kind is None or kind[0] not in TYPES:
        flag("S3", main.rel, kind[1] if kind else 1, f"Tipo '{kind[0] if kind else ''}'")
    if state is None or state[0] not in STATES:
        flag("S3", main.rel, state[1] if state else 1, f"Estado '{state[0] if state else ''}'")
    if spec.kind == "cambio" and "plan.md" not in docs:
        flag("S2", spec.rel, 1, "un cambio se escribe en plan.md (plantilla cambio.md)")

    complete = strict or spec.state in ("aprobada", "construida")

    # S4: requirements.
    requirements = spec.requirements()
    seen: set[int] = set()
    for number_, definition, text, line in requirements:
        if number_ in seen:
            flag("S4", main.rel, line, f"R{number_} repetido")
        seen.add(number_)
        if not PRIORITY.search(definition):
            flag("S4", main.rel, line, f"R{number_} sin prioridad (P1), (P2) o (P3)")
        if "CUANDO" not in text or "DEBE" not in text:
            flag("S4", main.rel, line, f"R{number_} no tiene la forma CUANDO… DEBE…")
    if complete:
        if not requirements:
            flag("S4", main.rel, 1, "no hay requisitos en '## Requisitos'")
        elif not any("(P1)" in definition for _, definition, _, _ in requirements):
            flag("S4", main.rel, requirements[0][3], "ningún requisito es P1")

    # S5: traceability.
    tasks = spec.tasks()
    for task in tasks:
        for ref in task.covers:
            if ref not in seen:
                flag("S5", task.file, task.line, f"la tarea {task.number} cita R{ref}")
    if complete and tasks:
        covered = {ref for task in tasks for ref in task.covers}
        for number_, _, _, line in requirements:
            if number_ not in covered:
                flag("S5", main.rel, line, f"ninguna tarea cubre R{number_}")

    # S6: assumptions and edge cases.
    if complete:
        for name in ("Supuestos", "Casos raros"):
            section = spec.section(name)
            if section is None:
                flag("S6", main.rel, 1, f"falta '## {name}'")
            elif not section.body.strip():
                flag("S6", section.file, section.line, f"'## {name}' está vacía")

    # S7: no open doubt before approval (strict) or after it; the checklist is the
    # user's, so it only has to be ticked once the spec is approved.
    if complete:
        for doc in docs.values():
            for i, content in enumerate(doc.lines):
                if CLARIFY in content:
                    flag("S7", doc.rel, i + 1, "queda un [ACLARAR: …]")
        questions = spec.section("Preguntas abiertas")
        if questions is not None and not questions.empty:
            flag("S7", questions.file, questions.line, "quedan preguntas abiertas")
    if spec.state in ("aprobada", "construida"):
        checklist = spec.section("Lista de control")
        if checklist is not None and CHECKBOX_OPEN.search(checklist.body):
            flag("S7", checklist.file, checklist.line, "el usuario no ha marcado la lista")

    # S8: a built spec is finished.
    if spec.state == "construida":
        if not tasks:
            flag("S8", main.rel, 1, "no hay tareas")
        for task in tasks:
            if not task.done:
                flag("S8", task.file, task.line, f"la tarea {task.number} sigue sin marcar")
        manual = spec.section("Prueba manual")
        if manual is None or manual.empty:
            where = (manual.file, manual.line) if manual else (main.rel, 1)
            flag("S8", *where, "la prueba manual está vacía")

    # S9: a change starts from today's behaviour and from a failing test.
    if spec.kind == "cambio" and complete:
        for name in ("Comportamiento actual", "Comportamiento deseado"):
            section = spec.section(name)
            if section is None or section.empty:
                where = (section.file, section.line) if section else (main.rel, 1)
                flag("S9", *where, f"'## {name}' falta o está vacía")
        first_task = min(tasks, key=lambda t: t.number, default=None)
        if first_task is None or "test" not in first_task.text.lower():
            line = first_task.line if first_task else 1
            flag("S9", main.rel, line, "la tarea 1 no es un test")


def check_project(root: Path = ROOT, only: str | None = None) -> Report:
    """Check every spec under `root/docs/specs`; with `only`, just that one, strictly."""
    report = Report()
    folders = _spec_folders(root)
    numbers: dict[str, str] = {}

    for folder in folders:
        rel = folder.relative_to(root).as_posix()
        match = FOLDER.match(folder.name)
        if match is None:
            report.findings.append(Finding("S1", rel, 1, f"'{folder.name}' no es NNN-slug"))
            continue
        if match.group(1) in numbers:
            other = numbers[match.group(1)]
            report.findings.append(Finding("S1", rel, 1, f"el número ya lo usa {other}"))
        numbers.setdefault(match.group(1), rel)

        if only is not None and match.group(1) != only.zfill(3) and folder.name != only:
            continue
        report.specs += 1
        _check_spec(load(root, folder), report, strict=only is not None)

    if only is not None and report.specs == 0:
        report.findings.append(Finding("S1", (SPECS / only).as_posix(), 1, "no existe"))

    report.findings.sort(key=lambda f: (f.path, f.line, f.rule))
    return report


# --- new / list --------------------------------------------------------------------


def slugify(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def next_number(root: Path) -> str:
    used = [int(m.group(1)) for p in _spec_folders(root) if (m := FOLDER.match(p.name))]
    return f"{max(used, default=0) + 1:03d}"


def create(root: Path, name: str, kind: str = "plan") -> Path:
    """Create `docs/specs/NNN-slug/` with the template for `kind`; return the new file."""
    if kind not in KINDS:
        raise ValueError(f"tipo '{kind}' desconocido: usa {', '.join(KINDS)}")
    slug = slugify(name)
    if not slug:
        raise ValueError("el nombre no puede quedar vacío: usa letras o números")
    for existing in _spec_folders(root):
        match = FOLDER.match(existing.name)
        if match and match.group(2) == slug:
            raise ValueError(f"ya existe una spec con ese nombre: {existing.name}")

    template, target_name = KINDS[kind]
    source = root / TEMPLATES / template
    if not source.is_file():
        raise ValueError(f"falta la plantilla {source.relative_to(root).as_posix()}")

    folder = root / SPECS / f"{next_number(root)}-{slug}"
    folder.mkdir(parents=True)
    target = folder / target_name
    shutil.copyfile(source, target)

    lines = target.read_text(encoding="utf-8").split("\n")
    title = name.strip().replace("-", " ")
    title = title[:1].upper() + title[1:]
    lines[0] = lines[0].replace("NNN", folder.name[:3], 1).replace("<Título>", title, 1)
    target.write_text("\n".join(lines), encoding="utf-8")
    return target


def listing(root: Path) -> str:
    rows: list[tuple[str, ...]] = []
    for folder in _spec_folders(root):
        spec = load(root, folder)
        tasks = spec.tasks()
        done = sum(task.done for task in tasks)
        progress = f"{done}/{len(tasks)}" if tasks else "-"
        title = spec.title() or folder.name
        rows.append((folder.name[:3], title, spec.kind or "?", spec.state or "?", progress))
    if not rows:
        return "No hay specs todavía. Empieza con `make spec-new name=<nombre>` o `/spec-plan`."
    head = ("#", "Título", "Tipo", "Estado", "Tareas")
    widths = [max(len(r[i]) for r in [head, *rows]) for i in range(len(head))]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    return "\n".join(fmt.format(*row).rstrip() for row in [head, *rows])


def rule_table() -> str:
    return "\n".join(f"  {r.id:<3} {r.title}" for r in RULES.values())


# --- Driver ------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Specs de docs/specs/: crear, listar, comprobar.")
    parser.add_argument("--root", type=Path, default=ROOT, help="raíz del proyecto")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="comprobar las specs (lo que corre make check)")
    check.add_argument("--spec", help="solo esta spec (número o carpeta), en modo estricto")
    check.add_argument("--rules", action="store_true", help="mostrar la tabla de reglas")

    new = sub.add_parser("new", help="crear una spec desde su plantilla")
    new.add_argument("--name", required=True, help="nombre corto, p. ej. export-csv")
    new.add_argument("--tipo", default="plan", choices=sorted(KINDS), help="plantilla")

    sub.add_parser("list", help="listar las specs con su estado")
    args = parser.parse_args(argv)
    root: Path = args.root

    if args.command == "list":
        print(listing(root))
        return 0

    if args.command == "new":
        try:
            target = create(root, args.name, args.tipo)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"creada {target.relative_to(root).as_posix()}")
        follow = "/spec-new" if args.tipo == "completo" else "/spec-plan"
        print(f"siguiente paso: rellénala con {follow} (o a mano) y `make spec-check spec=...`")
        return 0

    if args.rules:
        print(rule_table())
        return 0

    report = check_project(root, args.spec)
    if report.ok:
        print(f"spec-check: {report.specs} specs, {len(RULES)} reglas, sin problemas")
        return 0
    for finding in report.findings:
        print(finding.render(), file=sys.stderr)
    print(
        f"\nspec-check: {len(report.findings)} problemas en {report.specs} specs "
        "(`make spec-check rules=1` lista las reglas)",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())

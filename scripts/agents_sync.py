"""Mirror the project's slash commands as Agent Skills for the other AI tools.

The commands (`/spec-plan`, `/kiro-init`…) are written once, in
`.claude/commands/*.md`, which is where Claude Code reads them. Codex, OpenCode
and Cursor do not read that folder, but all three read Agent Skills
(https://agentskills.io) from `.agents/skills/<name>/SKILL.md`. This script
writes one skill per command there:

    make agents            # regenerate the mirror (idempotent)
    python -m scripts.agents_sync --check   # fail if the mirror is stale (the tests do)

The copies are real files, not symlinks: symlinks break on Windows checkouts.
They are committed, so a fresh clone works without running anything, and each
one says it is generated so nobody edits it by hand. A skill takes no
arguments, so `$ARGUMENTS` becomes a reference to what the user asked for.
Only generated folders are ever removed: a skill someone wrote by hand in
`.agents/skills/` is left alone.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMANDS = Path(".claude/commands")
SKILLS = Path(".agents/skills")
MARKER = "Generado por `make agents`"
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _description(frontmatter: str) -> str:
    for line in frontmatter.splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "description":
            return value.strip().strip("\"'")
    return ""


def render(name: str, source: str) -> str:
    """The SKILL.md for the command `name`, whose file content is `source`."""
    match = FRONTMATTER.match(source.replace("\r\n", "\n"))
    if match is None:
        raise ValueError(f"{name}.md no tiene frontmatter con description")
    description = _description(match.group(1))
    if not description:
        raise ValueError(f"{name}.md no tiene description en el frontmatter")
    body = source.replace("\r\n", "\n")[match.end() :].lstrip("\n")
    body = body.replace("$ARGUMENTS", "lo que pidió el usuario")
    # A skill may be picked by the model on its own; these are the user's commands.
    description = f"{description}. Use only when the user asks for /{name}."
    description = description.replace("..", ".")
    return (
        "---\n"
        f"name: {name}\n"
        f"description: {_yaml_string(description)}\n"
        "---\n\n"
        f"<!-- {MARKER} desde .claude/commands/{name}.md: no lo edites aquí, edita el\n"
        "     original y vuelve a correr `make agents`. Es el comando /"
        f"{name} de Claude Code para\n"
        "     Codex ($" + name + "), OpenCode y Cursor. -->\n\n" + body
    )


def _yaml_string(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def expected(root: Path) -> dict[str, str]:
    """name -> SKILL.md content, for every command."""
    skills: dict[str, str] = {}
    for path in sorted((root / COMMANDS).glob("*.md")):
        name = path.stem
        if not NAME.match(name):
            raise ValueError(f"{path.name}: el nombre de una skill va en minúsculas y guiones")
        skills[name] = render(name, path.read_text(encoding="utf-8"))
    return skills


def _generated(root: Path) -> set[str]:
    """Folders in .agents/skills/ that this script wrote."""
    base = root / SKILLS
    if not base.is_dir():
        return set()
    return {
        p.parent.name for p in base.glob("*/SKILL.md") if MARKER in p.read_text(encoding="utf-8")
    }


def stale(root: Path) -> list[str]:
    """What `sync` would change, as readable lines; empty when the mirror is current."""
    problems: list[str] = []
    wanted = expected(root)
    for name, content in wanted.items():
        target = root / SKILLS / name / "SKILL.md"
        if not target.is_file():
            problems.append(f"falta {target.relative_to(root).as_posix()}")
        elif target.read_text(encoding="utf-8") != content:
            problems.append(f"desfasado {target.relative_to(root).as_posix()}")
    for name in sorted(_generated(root) - set(wanted)):
        problems.append(f"sobra {(SKILLS / name).as_posix()} (su comando ya no existe)")
    return problems


def sync(root: Path) -> list[str]:
    """Write the mirror; return what changed."""
    changed = stale(root)
    wanted = expected(root)
    for name, content in wanted.items():
        target = root / SKILLS / name / "SKILL.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            target.write_bytes(content.encode("utf-8"))  # "\n" on every OS
    for name in _generated(root) - set(wanted):
        shutil.rmtree(root / SKILLS / name)
    return changed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Copia los comandos como Agent Skills.")
    parser.add_argument("--root", type=Path, default=ROOT, help="raíz del proyecto")
    parser.add_argument("--check", action="store_true", help="solo comprobar, sin escribir")
    args = parser.parse_args(argv)

    try:
        if args.check:
            problems = stale(args.root)
            for line in problems:
                print(f"  {line}", file=sys.stderr)
            if problems:
                print("agents: el espejo está desfasado; corre `make agents`", file=sys.stderr)
                return 1
            print("agents: el espejo de comandos está al día")
            return 0
        changed = sync(args.root)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    for line in changed:
        print(f"  {line}")
    print(f"agents: {len(expected(args.root))} comandos en {SKILLS.as_posix()}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

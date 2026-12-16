"""`scripts/agents_sync.py`: the commands reach Codex, OpenCode and Cursor as skills.

The mirror in `.agents/skills/` is committed, so it can drift from
`.claude/commands/` when someone edits a command and forgets `make agents`.
The first test is the one that catches that.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
from scripts.agents_sync import COMMANDS, MARKER, ROOT, SKILLS, main, stale, sync


def test_the_committed_mirror_is_up_to_date():
    assert stale(ROOT) == [], "corre `make agents` y añade .agents/skills/ al commit"


def test_every_command_has_a_valid_skill():
    for command in (ROOT / COMMANDS).glob("*.md"):
        skill = (ROOT / SKILLS / command.stem / "SKILL.md").read_text(encoding="utf-8")
        head = skill.split("---")[1]

        assert re.search(rf"^name: {command.stem}$", head, re.M), command.stem
        assert re.search(r'^description: ".{20,1024}"$', head, re.M), command.stem
        assert "$ARGUMENTS" not in skill
        assert MARKER in skill


@pytest.fixture
def project(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / COMMANDS, tmp_path / COMMANDS)
    return tmp_path


def test_sync_is_idempotent(project):
    assert sync(project)
    assert sync(project) == []
    assert stale(project) == []


def test_a_hand_edit_to_a_copy_is_detected(project):
    sync(project)
    copy = project / SKILLS / "spec-plan" / "SKILL.md"
    copy.write_text(copy.read_text(encoding="utf-8") + "\nañadido a mano\n", encoding="utf-8")

    assert stale(project) == [f"desfasado {SKILLS.as_posix()}/spec-plan/SKILL.md"]
    assert main(["--root", str(project), "--check"]) == 1


def test_a_removed_command_takes_its_copy_but_not_hand_written_skills(project):
    sync(project)
    own = project / SKILLS / "mi-skill" / "SKILL.md"
    own.parent.mkdir(parents=True)
    own.write_text("---\nname: mi-skill\ndescription: mía\n---\n", encoding="utf-8")
    (project / COMMANDS / "kiro-style.md").unlink()

    sync(project)

    assert not (project / SKILLS / "kiro-style").exists()
    assert own.exists()

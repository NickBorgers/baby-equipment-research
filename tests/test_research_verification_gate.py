"""The research verification gate: research changes need a fresh verifier pass.

Each test builds a throwaway clone of a tiny repo with an origin/main, so the
hook sees the same git layout a real checkout has. The hook is run as Claude
Code runs it: JSON on stdin, exit 2 to block.
"""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tools import verification

REPO = Path(__file__).resolve().parent.parent
HOOK = REPO / ".claude" / "hooks" / "research-verification-gate.py"


def sh(cwd: Path, *args: str) -> str:
    return subprocess.run(
        args, cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


@pytest.fixture
def clone(tmp_path: Path) -> Path:
    """A clone whose origin/main has one note, one ADR and one tool."""
    seed = tmp_path / "seed"
    seed.mkdir()
    sh(seed, "git", "init", "-q", "-b", "main")
    sh(seed, "git", "config", "user.email", "t@example.com")
    sh(seed, "git", "config", "user.name", "T")
    for rel, text in {
        "research/notes/2026-01-01-a.md": "# A\n\nThe stroller weighs 15 lb.\n",
        "decisions/0001-x.md": "# X\n\nSee [a](../research/notes/2026-01-01-a.md).\n",
        "tools/thing.py": "X = 1\n",
    }.items():
        path = seed / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    sh(seed, "git", "add", "-A")
    sh(seed, "git", "commit", "-qm", "seed")
    work = tmp_path / "work"
    sh(tmp_path, "git", "clone", "-q", str(seed), str(work))
    sh(work, "git", "config", "user.email", "t@example.com")
    sh(work, "git", "config", "user.name", "T")
    sh(work, "git", "checkout", "-qb", "feature")
    return work


def hook(payload: dict, env: dict | None = None) -> subprocess.CompletedProcess:
    run_env = {"PATH": os.environ["PATH"], "CLAUDE_PROJECT_DIR": str(REPO)}
    if env is not None:
        run_env = env
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=run_env,
        timeout=30,
    )


def bash(cwd: Path, command: str, **extra) -> subprocess.CompletedProcess:
    return hook({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd),
                 **extra})


def edit_note(clone: Path, text: str = "# A\n\nThe stroller weighs 16 lb.\n") -> None:
    (clone / "research/notes/2026-01-01-a.md").write_text(text)


def stamp(clone: Path, verdict: str = "pass", blocking: int = 0) -> Path:
    return verification.write_stamp(
        clone, verdict=verdict, blocking=blocking, advisory=0,
        spot_checked="not spot-checked: test", report="VERDICT: " + verdict.upper(),
    )


GATED = [
    "git commit -m 'Update note'",
    "git push -u origin feature",
    "gh pr create --title t --body b",
    "gh pr merge 12 --squash",
    "git add -A && git commit -m x",
    "cd /tmp && git -C {clone} commit -m x",
    "GIT_AUTHOR_NAME=x git -c user.name=y commit --amend",
]


# --- which diffs need verification ---------------------------------------


@pytest.mark.parametrize("command", GATED)
def test_unverified_research_change_blocks(clone, command):
    edit_note(clone)
    result = bash(clone, command.format(clone=clone))
    assert result.returncode == 2
    assert 'subagent_type "research-verifier"' in result.stderr
    assert "research/notes/2026-01-01-a.md" in result.stderr


@pytest.mark.parametrize("command", GATED)
def test_code_only_change_allowed(clone, command):
    (clone / "tools/thing.py").write_text("X = 2\n")
    (clone / "tests").mkdir()
    (clone / "tests/test_thing.py").write_text("def test(): pass\n")
    assert bash(clone, command.format(clone=clone)).returncode == 0


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git diff --cached",
        "git log --oneline",
        "make check",
        "grep -rn 'git commit' AGENTS.md",
        "gh pr view 12",
        "python3 tools/verification.py status",
    ],
)
def test_other_commands_allowed_even_when_unverified(clone, command):
    edit_note(clone)
    assert bash(clone, command).returncode == 0


def test_untracked_new_note_counts(clone):
    (clone / "research/notes/2026-01-02-b.md").write_text("# B\n")
    assert bash(clone, "git commit -m x").returncode == 2


def test_deleted_note_counts(clone):
    (clone / "research/notes/2026-01-01-a.md").unlink()
    assert bash(clone, "git commit -m x").returncode == 2


# --- stamp freshness --------------------------------------------------------


def test_passing_stamp_allows(clone):
    edit_note(clone)
    stamp(clone)
    assert bash(clone, "git commit -m x").returncode == 0


def test_stamp_survives_staging_and_committing(clone):
    edit_note(clone)
    path = stamp(clone)
    sh(clone, "git", "add", "-A")
    assert bash(clone, "git commit -m x").returncode == 0
    sh(clone, "git", "commit", "-qm", "x")
    assert verification.status(clone)["verified"]
    assert path.is_file()
    assert bash(clone, "git push").returncode == 0


def test_edit_after_stamp_makes_it_stale(clone):
    edit_note(clone)
    stamp(clone)
    edit_note(clone, "# A\n\nThe stroller weighs 17 lb.\n")
    assert bash(clone, "git commit -m x").returncode == 2


def test_failing_stamp_blocks_and_says_so(clone):
    edit_note(clone)
    stamp(clone, verdict="fail", blocking=2)
    result = bash(clone, "git commit -m x")
    assert result.returncode == 2
    assert "FAILED" in result.stderr


def test_pass_with_blocking_findings_refused(clone):
    edit_note(clone)
    with pytest.raises(ValueError):
        stamp(clone, verdict="pass", blocking=1)


def test_stamp_records_who_and_what(clone):
    edit_note(clone)
    record = json.loads(stamp(clone).read_text())
    assert record["verified_by"] == "research-verifier"
    assert record["files"][0]["path"] == "research/notes/2026-01-01-a.md"
    assert record["report"].startswith("VERDICT")


def test_hand_written_stamp_for_old_content_does_not_match(clone):
    edit_note(clone)
    forged = clone / ".claude/verifications/0000.json"
    forged.parent.mkdir(parents=True)
    forged.write_text(json.dumps({"verdict": "pass", "fingerprint": "0000"}))
    assert bash(clone, "git commit -m x").returncode == 2


def test_new_stamp_replaces_uncommitted_draft_on_same_branch(clone):
    edit_note(clone)
    first = stamp(clone, verdict="fail", blocking=1)
    edit_note(clone, "# A\n\nThe stroller weighs 17 lb.\n")
    second = stamp(clone)
    assert second.is_file() and not first.exists()


# --- who may write a stamp ---------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "python3 tools/verification.py stamp --verdict pass --blocking 0 --advisory 0 "
        "--spot-checked x --report-file r.md",
        "echo '{}' > .claude/verifications/abc.json",
        "cp /tmp/x.json .claude/verifications/abc.json",
        "python3 -c \"open('.claude/verifications/a.json','w')\"",
    ],
)
def test_only_the_verifier_writes_stamps(clone, command):
    assert bash(clone, command).returncode == 2
    assert bash(clone, command, agent_type="Explore").returncode == 2
    assert bash(clone, command, agent_type="research-verifier").returncode == 0


@pytest.mark.parametrize("tool", ["Write", "Edit"])
def test_write_tool_cannot_touch_stamps(clone, tool):
    payload = {"tool_name": tool, "cwd": str(clone),
               "tool_input": {"file_path": str(clone / ".claude/verifications/a.json")}}
    assert hook(payload).returncode == 2
    payload["tool_input"]["file_path"] = str(clone / "research/notes/x.md")
    assert hook(payload).returncode == 0


def test_prose_mentioning_the_stamp_tool_is_not_a_stamp_write(clone):
    # A PR body or commit message that describes the tool must not count as
    # writing a stamp. It does not touch research files, so it is allowed.
    command = (
        "gh pr create --title t --body '- The fingerprint: `tools/verification.py` "
        "hashes the changed files and writes a stamp.'"
    )
    assert bash(clone, command).returncode == 0


def test_committing_a_stamp_is_allowed(clone):
    assert bash(clone, "git add .claude/verifications/ && git status").returncode == 0


# --- fail open ---------------------------------------------------------------


@pytest.mark.parametrize(
    "stdin", ["", "not json", "[]", '{"tool_name": 5}', '{"tool_input": 1}']
)
def test_malformed_input_fails_open(stdin):
    result = subprocess.run([sys.executable, str(HOOK)], input=stdin,
                            capture_output=True, text=True)
    assert result.returncode == 0


def test_not_a_git_repo_fails_open(tmp_path):
    assert bash(tmp_path, "git commit -m x").returncode == 0


def test_other_repo_fails_open(tmp_path):
    sh(tmp_path, "git", "init", "-q")
    (tmp_path / "x.md").write_text("x")
    assert bash(tmp_path, "git commit -m x").returncode == 0


def test_no_base_branch_fails_open(clone):
    edit_note(clone)
    sh(clone, "git", "remote", "remove", "origin")
    sh(clone, "git", "branch", "-m", "main", "old-main")
    assert bash(clone, "git commit -m x").returncode == 0


def test_missing_verification_module_fails_open(clone, tmp_path):
    edit_note(clone)
    empty = tmp_path / "empty-project"
    empty.mkdir()
    env = {"PATH": os.environ["PATH"], "CLAUDE_PROJECT_DIR": str(empty)}
    payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m x"},
               "cwd": str(clone)}
    assert hook(payload, env=env).returncode == 0


# --- friends' clones: no tailnet, no Firecrawl, python3 only ----------------


def test_gate_works_without_tailnet_or_firecrawl(clone, tmp_path):
    """A friend's clone: no .mcp.json token, no proxy, no network, bare env.

    Proxy variables point at a closed port, so any network call would fail.
    The hook must still decide from git alone.
    """
    edit_note(clone)
    home = tmp_path / "home"
    home.mkdir()
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(home),
        "CLAUDE_PROJECT_DIR": str(REPO),
        "HTTP_PROXY": "http://127.0.0.1:9",
        "HTTPS_PROXY": "http://127.0.0.1:9",
        "ALL_PROXY": "http://127.0.0.1:9",
    }
    payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m x"},
               "cwd": str(clone)}
    assert hook(payload, env=env).returncode == 2
    stamp(clone)
    assert hook(payload, env=env).returncode == 0


@pytest.mark.parametrize("path", [HOOK, REPO / "tools" / "verification.py"])
def test_gate_needs_only_the_standard_library_and_no_network(path):
    tree = ast.parse(path.read_text())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    imported.discard("__future__")
    assert imported <= set(sys.stdlib_module_names)
    assert not imported & {"socket", "urllib", "http", "ssl", "requests", "httpx"}


def test_verifier_does_not_require_firecrawl_or_the_proxy():
    text = (REPO / ".claude/agents/research-verifier.md").read_text()
    assert "not spot-checked" in text
    assert "WebFetch" in text
    assert "Never use the Consumer Reports proxy" in text


def test_settings_register_the_gate_next_to_the_site_blocker():
    settings = json.loads((REPO / ".claude/settings.json").read_text())
    commands = [
        (group["matcher"], h["command"])
        for group in settings["hooks"]["PreToolUse"]
        for h in group["hooks"]
    ]
    assert any("block-forbidden-sites.py" in c for _, c in commands)
    gate = [m for m, c in commands if "research-verification-gate.py" in c]
    assert gate and "Bash" in gate[0] and "Write" in gate[0]

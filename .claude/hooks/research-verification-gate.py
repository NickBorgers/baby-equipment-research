#!/usr/bin/env python3
"""PreToolUse hook: no commit, push or PR of unverified research content.

`make check` proves the research is well formed, not that it is true. The
`research-verifier` agent checks claims against sources, confidence against
the rules, and consistency between files. This hook makes sure it ran.

It blocks a Bash call that runs `git commit`, `git push`, `gh pr create` or
`gh pr merge` when:

- research files differ from origin/main (see RESEARCH_PATHS in
  tools/verification.py), and
- no passing stamp in .claude/verifications/ matches their current content.

It also stops anyone but the research-verifier agent from writing a stamp.

The hook never calls a model or the network. It needs only python3 and git.
Exit 2 blocks the call and shows stderr to Claude. Any error inside the
hook exits 0, so a broken hook never wedges normal work.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

VERIFIER = "research-verifier"
STAMP_DIR = ".claude/verifications"

# Programs that may come before the real command word.
PREFIXES = {"sudo", "time", "command", "env", "nice", "nohup", "exec"}
# git options that take a value, so `git -C dir commit` finds "commit".
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GH_VALUE_OPTS = {"-R", "--repo"}
WRITERS = {"tee", "cp", "mv", "install", "ln", "touch", "dd", "rsync"}

BLOCK_MESSAGE = """\
Blocked: research files changed and no passing verification matches them.

`make check` proves the research is well formed. It does not prove a claim
matches its source. Before you commit, push or open a PR, run the
research-verifier agent:

  1. Run `make check` first and fix any failure.
  2. Call the Agent tool with subagent_type "research-verifier" and this prompt:
     "Verify the research changes on this branch."
  3. If it reports FAIL, fix the blocking findings and run it again. Each
     edit to a research file changes the fingerprint, so a new run is needed.
  4. On PASS it writes {stamp_dir}/<fingerprint>.json. Commit that file
     with the change.

Do not write the stamp yourself. Only the research-verifier agent may.
See AGENTS.md, "Verify research before it is committed".

{state}
Changed research files ({count}):
{files}"""

STAMP_WRITE_MESSAGE = (
    "Blocked: only the research-verifier agent writes verification stamps. "
    "Call the Agent tool with subagent_type \"research-verifier\". If the "
    "user wants to record a verdict by hand, they can run the command "
    "themselves with a leading `!`."
)


def load_verification(project: Path):
    """Import tools/verification.py from the project, or None."""
    path = project / "tools" / "verification.py"
    if not path.is_file():
        return None
    import importlib.util

    spec = importlib.util.spec_from_file_location("_research_verification", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def segments(command: str) -> list[list[str]]:
    """Split a shell command into simple commands, each a list of words."""
    out = []
    for part in re.split(r"&&|\|\||[|;&\n`]|\$\(|\(|\)", command):
        words = [w.strip("'\"") for w in part.split()]
        # Drop env assignments and prefixes before the command word.
        while words and (
            ("=" in words[0] and not words[0].startswith("-")) or words[0] in PREFIXES
        ):
            words.pop(0)
        if words:
            out.append(words)
    return out


def _subcommand(words: list[str], value_opts: set[str]) -> tuple[list[str], dict[str, str]]:
    """Words after the program's global options, plus those options."""
    opts: dict[str, str] = {}
    i = 1
    while i < len(words) and words[i].startswith("-"):
        if words[i] in value_opts and i + 1 < len(words):
            opts[words[i]] = words[i + 1]
            i += 2
        else:
            i += 1
    return words[i:], opts


def gated_action(command: str) -> tuple[str, str | None] | None:
    """('git commit', dir-or-None) if the command commits, pushes or opens
    or merges a PR; else None."""
    for words in segments(command):
        prog = words[0].split("/")[-1]
        if prog == "git":
            rest, opts = _subcommand(words, GIT_VALUE_OPTS)
            if rest and rest[0] in {"commit", "push"}:
                return f"git {rest[0]}", opts.get("-C")
        elif prog == "gh":
            rest, _ = _subcommand(words, GH_VALUE_OPTS)
            if len(rest) >= 2 and rest[0] == "pr" and rest[1] in {"create", "merge"}:
                return f"gh pr {rest[1]}", None
    return None


def writes_stamp(command: str) -> bool:
    """True if the command records or forges a verification stamp."""
    # The stamp subcommand comes right after the script name. Prose that
    # mentions the script and the word "stamp" later must not match.
    if re.search(r"verification\.py['\"]?\s+stamp\b", command):
        return True
    if STAMP_DIR not in command:
        return False
    if re.search(r">\s*['\"]?[^\s|;&]*" + re.escape(STAMP_DIR), command):
        return True
    for words in segments(command):
        prog = words[0].split("/")[-1]
        # Inline code spans the separators segments() splits on, so the
        # path may sit in a later segment; the whole command mentions it.
        if re.match(r"^(python[0-9.]*|node|ruby|perl|bash|sh|zsh)$", prog) and any(
            w in {"-c", "-e"} for w in words
        ):
            return True
        if not any(STAMP_DIR in w for w in words):
            continue
        if prog in WRITERS or (prog == "sed" and any(w.startswith("-i") for w in words)):
            return True
    return False


def decide(data: dict, project: Path) -> str | None:
    """The reason to block, or None to allow."""
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return None
    is_verifier = data.get("agent_type") == VERIFIER

    if tool in {"Write", "Edit", "MultiEdit", "NotebookEdit"}:
        target = str(tool_input.get("file_path") or tool_input.get("notebook_path") or "")
        if STAMP_DIR in target.replace(os.sep, "/"):
            return STAMP_WRITE_MESSAGE
        return None
    if tool != "Bash":
        return None

    command = str(tool_input.get("command", ""))
    if writes_stamp(command) and not is_verifier:
        return STAMP_WRITE_MESSAGE
    action = gated_action(command)
    if not action:
        return None

    _, git_dir = action
    cwd = Path(str(data.get("cwd") or project))
    start = (cwd / git_dir) if git_dir else cwd
    verification = load_verification(project)
    if verification is None:
        return None
    root = verification.toplevel(start)
    if not verification.is_research_repo(root):
        return None
    info = verification.status(root)
    if not info["files"] or info["verified"]:
        return None
    if info["stamp"]:
        state = "The last verification of this exact content FAILED. Fix its findings."
    else:
        state = f"No stamp for fingerprint {info['fingerprint'][:12]}."
    shown = info["files"][:25]
    more = len(info["files"]) - len(shown)
    files = "\n".join(f"  {p}" for p in shown) + (f"\n  ... and {more} more" if more else "")
    return BLOCK_MESSAGE.format(
        stamp_dir=STAMP_DIR, state=state, count=len(info["files"]), files=files
    )


def main() -> int:
    try:
        data = json.load(sys.stdin)
        if not isinstance(data, dict):
            return 0
        project = Path(
            os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]
        )
        reason = decide(data, project)
    except Exception:  # noqa: BLE001 - fail open on anything unexpected
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

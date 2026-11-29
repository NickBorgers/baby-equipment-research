"""Research verification stamps: which research content an AI reviewer passed.

`make check` proves the research is well formed. It cannot prove a claim
matches its source. The `research-verifier` agent
(`.claude/agents/research-verifier.md`) does that review. This module is the
deterministic half of the gate:

- `fingerprint` names the research content on this branch. It hashes every
  research file that differs from the base branch (the merge base with
  origin/main), as it is in the working tree now. Staging or committing a
  file does not change it. Editing one does.
- `stamp` records a verifier verdict for the current fingerprint, as a JSON
  file in `.claude/verifications/`. The stamps are committed, so a reviewer
  can see who verified what.
- The PreToolUse hook `.claude/hooks/research-verification-gate.py` blocks
  `git commit`, `git push`, `gh pr create` and `gh pr merge` while research
  files changed and no passing stamp matches the fingerprint.

Standard library only: the hook runs it with any `python3`, no network.

Usage:
    python3 tools/verification.py status
    python3 tools/verification.py diff [--base REF]
    python3 tools/verification.py stamp --verdict pass --blocking 0 \\
        --advisory 2 --spot-checked "3 of 5 URLs" --report-file REPORT.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

#: Research content: the files whose claims an AI reviewer must check.
#: Code (tools/, tests/), config and AGENTS.md are not research content.
RESEARCH_PATHS = (
    "research/",
    "decisions/",
    "candidates/items/",
    "household/",
    "categories/",
    "docs/",
)
STAMP_DIR = Path(".claude") / "verifications"
VERIFIER = "research-verifier"
BASE_REFS = ("origin/main", "main", "origin/HEAD")
VERDICTS = ("pass", "fail")


class GitError(RuntimeError):
    """Git failed, or this is not a repo the gate understands."""


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        timeout=20,
    )
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def toplevel(start: Path) -> Path:
    return Path(git(start, "rev-parse", "--show-toplevel").strip())


def is_research_repo(root: Path) -> bool:
    """True for a checkout of this repo (it has notes and decisions)."""
    return (root / "research" / "notes").is_dir() and (root / "decisions").is_dir()


def base_commit(root: Path, base: str | None = None) -> str:
    """The commit research changes are measured from.

    With no `base`, the merge base of HEAD with the first of origin/main,
    main or origin/HEAD that exists. Committing on the branch leaves it
    unchanged, so a stamp written before a commit still matches after it.
    """
    refs = (base,) if base else BASE_REFS
    for ref in refs:
        try:
            git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        except GitError:
            continue
        return git(root, "merge-base", "HEAD", ref).strip()
    raise GitError(f"no base branch found (tried {', '.join(refs)})")


def is_research_path(path: str) -> bool:
    return path.startswith(RESEARCH_PATHS)


def changed_files(root: Path, base: str) -> list[str]:
    """Research files that differ from `base`: committed, staged, unstaged
    or untracked."""
    tracked = git(root, "diff", "--name-only", "--no-renames", base, "--", *RESEARCH_PATHS)
    untracked = git(root, "ls-files", "--others", "--exclude-standard", "--", *RESEARCH_PATHS)
    paths = {p for p in (tracked + untracked).splitlines() if p.strip()}
    return sorted(p for p in paths if is_research_path(p))


def file_digest(root: Path, path: str) -> str:
    full = root / path
    if not full.is_file():
        return "deleted"
    return hashlib.sha256(full.read_bytes()).hexdigest()


def fingerprint(root: Path, files: list[str]) -> str:
    """One hash for the content of every changed research file."""
    h = hashlib.sha256()
    for path in files:
        h.update(f"{path}\0{file_digest(root, path)}\n".encode())
    return h.hexdigest()


def stamp_path(root: Path, fp: str) -> Path:
    return root / STAMP_DIR / f"{fp}.json"


def read_stamp(root: Path, fp: str) -> dict | None:
    path = stamp_path(root, fp)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def status(root: Path, base: str | None = None) -> dict:
    """What the gate needs to decide: changed files, fingerprint, stamp."""
    commit = base_commit(root, base)
    files = changed_files(root, commit)
    fp = fingerprint(root, files) if files else ""
    stamp = read_stamp(root, fp) if fp else None
    verified = bool(
        stamp and stamp.get("verdict") == "pass" and stamp.get("fingerprint") == fp
    )
    return {"base": commit, "files": files, "fingerprint": fp, "stamp": stamp, "verified": verified}


# --- related files, for the verifier's consistency check -------------------

LINK_RE = re.compile(r"[\w./-]+\.(?:md|ya?ml)\b")


def related_files(root: Path, files: list[str]) -> list[str]:
    """Research files linked from the changed files, or linking to them.

    A change to one file can make another wrong: a con that an ADR made
    stale, or a summary that now cites a note for a number it lacks.
    """
    changed = set(files)
    names = {Path(p).name for p in files}
    out: set[str] = set()
    for path in files:
        full = root / path
        if not full.is_file():
            continue
        text = full.read_text(encoding="utf-8", errors="replace")
        for ref in LINK_RE.findall(text):
            name = Path(ref).name
            for hit in _find_by_name(root, name):
                out.add(hit)
    for candidate in _all_research_files(root):
        if candidate in changed:
            continue
        text = (root / candidate).read_text(encoding="utf-8", errors="replace")
        if any(name in text for name in names):
            out.add(candidate)
    return sorted(out - changed)


def _all_research_files(root: Path) -> list[str]:
    found = []
    for prefix in RESEARCH_PATHS:
        base = root / prefix
        if base.is_dir():
            found += [
                str(p.relative_to(root))
                for p in base.rglob("*")
                if p.is_file() and p.suffix in {".md", ".yaml", ".yml"}
            ]
    return sorted(found)


def _find_by_name(root: Path, name: str) -> list[str]:
    return [p for p in _all_research_files(root) if Path(p).name == name]


# --- writing a stamp --------------------------------------------------------


def write_stamp(
    root: Path,
    *,
    verdict: str,
    blocking: int,
    advisory: int,
    spot_checked: str,
    report: str,
    model: str = "",
) -> Path:
    if verdict not in VERDICTS:
        raise ValueError(f"verdict must be one of {VERDICTS}")
    if verdict == "pass" and blocking:
        raise ValueError("a pass cannot have blocking findings; record a fail")
    if not report.strip():
        raise ValueError("the stamp needs the verifier's report")
    info = status(root)
    if not info["files"]:
        raise ValueError("no research files changed; nothing to stamp")
    try:
        branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
    except GitError:
        branch = ""
    record = {
        "fingerprint": info["fingerprint"],
        "verdict": verdict,
        "verified_by": VERIFIER,
        "model": model,
        "date": dt.datetime.now(dt.UTC).replace(microsecond=0).isoformat(),
        "branch": branch,
        "base": info["base"],
        "files": [{"path": p, "sha256": file_digest(root, p)} for p in info["files"]],
        "findings": {"blocking": blocking, "advisory": advisory},
        "spot_checked": spot_checked,
        "report": report,
    }
    path = stamp_path(root, info["fingerprint"])
    path.parent.mkdir(parents=True, exist_ok=True)
    _drop_superseded_drafts(root, branch, keep=path)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return path


def _drop_superseded_drafts(root: Path, branch: str, keep: Path) -> None:
    """Remove this branch's older stamps that were never committed.

    Committed stamps are history and stay.
    """
    if not branch:
        return
    try:
        untracked = git(
            root, "ls-files", "--others", "--exclude-standard", "--", str(STAMP_DIR)
        ).splitlines()
    except GitError:
        return
    for rel in untracked:
        path = root / rel
        if path == keep or path.suffix != ".json":
            continue
        try:
            if json.loads(path.read_text(encoding="utf-8")).get("branch") == branch:
                path.unlink()
        except (OSError, ValueError, AttributeError):
            continue


# --- command line -----------------------------------------------------------


def _cmd_status(root: Path, args: argparse.Namespace) -> int:
    info = status(root, args.base)
    if not info["files"]:
        print("No research files changed. No verification needed.")
        return 0
    print(f"Base: {info['base']}")
    print(f"Fingerprint: {info['fingerprint']}")
    print("Changed research files:")
    for path in info["files"]:
        print(f"  {path}")
    stamp = info["stamp"]
    if info["verified"]:
        print(f"Verified: pass on {stamp.get('date')} by {stamp.get('verified_by')}.")
        return 0
    if stamp:
        print("Last verification of this content: FAIL. Fix the findings, then re-verify.")
    else:
        print("Not verified. Run the research-verifier agent.")
    return 1


def _cmd_diff(root: Path, args: argparse.Namespace) -> int:
    info = status(root, args.base)
    if not info["files"]:
        print("No research files changed.")
        return 0
    print(f"# Base commit: {info['base']}")
    print(f"# Fingerprint: {info['fingerprint']}")
    print("# Changed research files:")
    for path in info["files"]:
        print(f"#   {path}")
    print("# Related files (link to or from the changed ones; read for consistency):")
    for path in related_files(root, info["files"]):
        print(f"#   {path}")
    print()
    # The diff against the working tree, so unstaged edits are included.
    sys.stdout.write(git(root, "diff", "--no-color", "--no-ext-diff", info["base"],
                         "--", *RESEARCH_PATHS))
    untracked = git(root, "ls-files", "--others", "--exclude-standard", "--",
                    *RESEARCH_PATHS).split()
    for path in untracked:
        print(f"\n# New untracked file: {path} (read it in full)")
    return 0


def _cmd_stamp(root: Path, args: argparse.Namespace) -> int:
    report = Path(args.report_file).read_text(encoding="utf-8")
    try:
        path = write_stamp(
            root,
            verdict=args.verdict,
            blocking=args.blocking,
            advisory=args.advisory,
            spot_checked=args.spot_checked,
            report=report,
            model=args.model,
        )
    except ValueError as err:
        print(f"Not stamped: {err}", file=sys.stderr)
        return 1
    print(f"Wrote {path.relative_to(root)} ({args.verdict}). Commit it with the change.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("status", "diff"):
        p = sub.add_parser(name)
        p.add_argument("--base", help="compare with this ref instead of origin/main")
    p = sub.add_parser("stamp", help="record a verdict (research-verifier only)")
    p.add_argument("--verdict", choices=VERDICTS, required=True)
    p.add_argument("--blocking", type=int, required=True)
    p.add_argument("--advisory", type=int, required=True)
    p.add_argument("--spot-checked", required=True,
                   help='e.g. "4 of 6 URLs" or "not spot-checked: no fetch tool"')
    p.add_argument("--report-file", required=True)
    p.add_argument("--model", default="")
    args = parser.parse_args(argv)
    try:
        root = toplevel(Path(os.getcwd()))
        handler = {"status": _cmd_status, "diff": _cmd_diff, "stamp": _cmd_stamp}[args.cmd]
        return handler(root, args)
    except GitError as err:
        print(f"git: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

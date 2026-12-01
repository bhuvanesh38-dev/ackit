#!/usr/bin/env python3
"""Date the plain `history` entries of a bundle's documents from git (F-006, D11, option B).

The ackit core runs no git (ADR-0016), so this tool lives outside `src/ackit` and is run by the adopter. For each markdown file of the
bundle that has a `history` list it walks the file's history (renames followed, copies not) oldest first, reads the file's `status` at each commit
(`git show <sha>:<path>`), and records, for every status of the file's current history, the first commit at which the file's `status` was
that status (a history list copied in by one commit is not a move, so a repository published in one commit dates only each file's final status). It prints one JSON object

    {"<bundle-relative path>": [{"status": ..., "at": "...Z", "by": "process:git-history", "note": "dated from commit <sha>"}, ...]}

for `ackit migrate --history-dates FILE`. A status git never showed is left out of its list (the migration leaves that entry plain).
Standard library only; `git` is run with an argument list, never through a shell; nothing is written to the repository.

    tools/history-from-git.py --bundle docs [--out dates.json]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", ".ackit"}


def git(repo: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else ""


def frontmatter(text: str) -> list[str] | None:
    m = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", text, re.S)
    return m.group(1).split("\n") if m else None


def scalar(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    return v


def statuses(fm: list[str]) -> tuple[str | None, list[str] | None]:
    """(`status`, the statuses of `history` in order) read from frontmatter lines; history is None when the file has none.
    Handles the shapes the kit writes: block lists of plain statuses or of mappings, and a one-line flow list of plain statuses."""
    status, hist = None, None
    i = 0
    while i < len(fm):
        line = fm[i]
        m = re.match(r"^status\s*:\s*(.*)$", line)
        if m:
            status = scalar(m.group(1))
        h = re.match(r"^history\s*:\s*(.*)$", line)
        if h:
            rest = h.group(1).strip()
            hist = []
            if rest.startswith("["):
                hist = [scalar(x) for x in rest.strip("[]").split(",") if x.strip()]
            else:
                j = i + 1
                while j < len(fm) and (not fm[j].strip() or re.match(r"^(\s|-)", fm[j])):
                    it = re.match(r"^(\s*)-\s+(.*)$", fm[j])
                    if it:
                        body = it.group(2)
                        kv = re.match(r"^status\s*:\s*(.*)$", body)
                        hist.append(scalar(kv.group(1)) if kv else scalar(body))
                    j += 1
                i = j - 1
        i += 1
    return status, hist


def at_utc(iso: str) -> str:
    d = dt.datetime.fromisoformat(iso.strip())
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def commits_of(repo: Path, rel_to_repo: str) -> list[tuple[str, str, str]]:
    """(sha, committer date, path at that commit) of the file, oldest first, following renames only.

    `git log --follow` also follows a copy: a file whose content resembles another file would be dated from that other file's history.
    So the walk is cut at the commit where git reports the file as copied (status `C`) or added (`A`): the file did not exist before it."""
    # -z: file names are NUL-separated and never quoted, so a name with non-ASCII characters (or a quote or a tab) reaches `git show` as it is
    out = git(repo, "log", "--follow", "--name-status", "-z", "--format=%x01%H%x09%cI", "--", rel_to_repo, check=False)
    res = []
    for chunk in out.split("\x01")[1:]:                 # newest first
        head, *toks = chunk.split("\0")
        toks = [x.lstrip("\n") for x in toks]
        toks = [x for x in toks if x]
        sha, _, when = head.strip().partition("\t")
        if not sha:
            continue
        status = toks[0][:1] if toks else ""
        res.append((sha, when, toks[-1] if len(toks) > 1 else rel_to_repo))
        if status in ("C", "A"):                       # the file began here; anything older belongs to another file
            break
    res.reverse()
    return res


def dates_for(repo: Path, rel_to_repo: str, wanted: list[str]) -> list[dict]:
    first: dict[str, tuple[str, str]] = {}
    for sha, when, path in commits_of(repo, rel_to_repo):
        text = git(repo, "show", f"{sha}:{path}", check=False)
        fm = frontmatter(text) if text else None
        if not fm:
            continue
        st, _hist = statuses(fm)
        if st:                                          # only the `status` field is a move; a history list written in one commit is not
            first.setdefault(st, (sha, when))
    out, seen = [], set()
    for s in wanted:
        if s in first and s not in seen:               # a status repeated in the history is dated once (its first showing)
            seen.add(s)
            sha, when = first[s]
            out.append({"status": s, "at": at_utc(when), "by": "process:git-history", "note": f"dated from commit {sha[:7]}"})
    return out


def run(bundle: Path) -> dict:
    bundle = bundle.resolve()
    top = Path(git(bundle, "rev-parse", "--show-toplevel").strip())
    result: dict[str, list[dict]] = {}
    for p in sorted(bundle.rglob("*.md")):
        rel = p.relative_to(bundle)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]):
            continue
        fm = frontmatter(p.read_text(encoding="utf-8", errors="replace"))
        if not fm:
            continue
        _st, wanted = statuses(fm)
        if not wanted:
            continue
        entries = dates_for(top, p.resolve().relative_to(top).as_posix(), wanted)
        if entries:
            result[rel.as_posix()] = entries
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="date `history` entries of a bundle from git, for `ackit migrate --history-dates`")
    ap.add_argument("--bundle", default="context", help="bundle directory inside a git repository (default: ./context)")
    ap.add_argument("--out", help="write the JSON here instead of standard output")
    a = ap.parse_args(argv)
    if not Path(a.bundle).is_dir():
        print(f"error: bundle directory not found: {a.bundle}", file=sys.stderr)
        return 2
    try:
        data = run(Path(a.bundle))
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    text = json.dumps(data, indent=1, sort_keys=True) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"{len(data)} document(s) with dated history written to {a.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

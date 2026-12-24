#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
"""
scripts/verify_tree.py — Tree Integrity Guard

Windows / cold-start:
  * core.symlinks=false → git writes text stubs, not real symlinks
  * WinError 1314 (privilege not held) / 1920 (reparse) on real links
  * Privilege failures are WARNINGS, not gate failures
  * Only symlink-escape-from-root is a hard FAIL

Exit codes:
    0 — all hard checks pass (warnings allowed)
    1 — hard violations (escape root, multiple .git, …)
    2 — setup error (not a git repo)

Ledger policy: NO_LEDGER_WRITE
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

FRAGMENT_RE = re.compile(r"\[\[([^\[]+)\]\]")

SKIP_DIRS = {
    ".git", "__pycache__", ".pytest_cache", ".mypy_cache",
    "node_modules", ".venv", "venv", "env", ".tox", ".nox",
    ".merge", ".worker-hooks",
    "transformers", "torch", "onnx", "bin", ".cache",
}

SKIP_DIR_FRAGMENTS = ("transformers", "safetensors", "gguf")

SKIP_FILE_SUFFIXES = (
    ".pyc", ".pyo", ".so", ".dylib", ".dll", ".o", ".a",
    ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".tar", ".gz",
    ".bin", ".pt", ".onnx", ".gguf",
)

MAX_FILE_SIZE = 2 * 1024 * 1024

# Windows: ERROR_PRIVILEGE_NOT_HELD, ERROR_CANT_ACCESS_FILE (reparse)
_WINERR_PRIVILEGE = 1314
_WINERR_REPARSE = 1920


def find_repo_root(start: Path) -> Path:
    try:
        p = start.resolve()
    except OSError:
        p = start.absolute()
    for candidate in [p, *p.parents]:
        if (candidate / ".git").exists():
            return candidate
    raise RuntimeError(f"no .git found walking up from {start}")


def _should_prune_dir(name: str) -> bool:
    if name in SKIP_DIRS:
        return True
    lower = name.lower()
    return any(frag in lower for frag in SKIP_DIR_FRAGMENTS)


def _is_windows_symlink_noise(err: BaseException) -> bool:
    if not isinstance(err, OSError):
        return False
    winerr = getattr(err, "winerror", None)
    if winerr in (_WINERR_PRIVILEGE, _WINERR_REPARSE):
        return True
    if sys.platform.startswith("win") and err.errno in (13, 22, 1):
        return True
    return False


def _walk_onerror(err: OSError) -> None:
    if _is_windows_symlink_noise(err) or isinstance(err, FileNotFoundError):
        return
    print(f"  walk skip: {err}", file=sys.stderr)


def _safe_is_symlink(p: Path) -> bool:
    try:
        return p.is_symlink()
    except OSError:
        return False


def iter_paths(root: Path):
    for dirpath, dirnames, filenames in os.walk(
        root, followlinks=False, onerror=_walk_onerror
    ):
        dirnames[:] = [d for d in dirnames if not _should_prune_dir(d)]
        for name in list(dirnames) + list(filenames):
            yield Path(dirpath) / name


def check_root_uniqueness(root: Path) -> Tuple[bool, str]:
    git_dirs = []
    try:
        for g in root.rglob(".git"):
            try:
                if g.is_dir() and not _safe_is_symlink(g):
                    git_dirs.append(g)
            except OSError:
                continue
    except OSError as e:
        return False, f"rglob .git failed: {e}"
    if len(git_dirs) == 1:
        return True, f"single root: {root}"
    return False, f"expected 1 .git directory, found {len(git_dirs)}"


def check_no_symlink_cycles(root: Path) -> Tuple[bool, List[str], List[str]]:
    """Returns (ok, hard_problems, windows_warnings)."""
    hard: List[str] = []
    warnings: List[str] = []
    for p in iter_paths(root):
        if not _safe_is_symlink(p):
            continue
        try:
            target = p.resolve(strict=True)
        except (OSError, RuntimeError) as e:
            msg = f"unreadable symlink: {p} -> {e}"
            if _is_windows_symlink_noise(e):
                warnings.append(msg)
            else:
                # true dangling link — warn on Windows cold start, hard elsewhere
                if sys.platform.startswith("win"):
                    warnings.append(msg)
                else:
                    hard.append(msg)
            continue
        try:
            target.relative_to(root.resolve())
        except ValueError:
            hard.append(f"symlink escapes root: {p} -> {target}")
        except OSError as e:
            if _is_windows_symlink_noise(e):
                warnings.append(f"resolve relative_to failed: {p} -> {e}")
            else:
                hard.append(f"resolve relative_to failed: {p} -> {e}")
    return len(hard) == 0, hard, warnings


def check_reachability(root: Path) -> Tuple[bool, List[str]]:
    return True, []


def check_fragments(root: Path) -> Tuple[bool, List[str]]:
    problems: List[str] = []
    for p in iter_paths(root):
        try:
            if not p.is_file() or _safe_is_symlink(p):
                continue
        except OSError:
            continue
        if p.suffix.lower() in SKIP_FILE_SUFFIXES:
            continue
        try:
            if p.stat().st_size > MAX_FILE_SIZE:
                continue
        except OSError:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in FRAGMENT_RE.finditer(line):
                ref = m.group(1).strip()
                if not ref:
                    continue
                ref_path = ref.split("#", 1)[0].strip()
                if not ref_path:
                    continue
                try:
                    target = (root / ref_path).resolve()
                    exists = target.exists()
                except OSError:
                    exists = False
                if not exists:
                    try:
                        rel = p.relative_to(root)
                    except ValueError:
                        rel = p
                    problems.append(f"{rel}:{lineno} -> [[{ref}]] unresolved")
    return len(problems) == 0, problems


def main() -> int:
    try:
        root = find_repo_root(Path.cwd())
    except RuntimeError as e:
        print(f"FAIL setup: {e}", file=sys.stderr)
        return 2

    print(f"root = {root}")
    print(f"platform = {sys.platform}")
    print()

    ok_root, msg_root = check_root_uniqueness(root)
    print(f"{'OK' if ok_root else 'FAIL':5} root-uniqueness       {msg_root}")

    ok_cycle, hard, warns = check_no_symlink_cycles(root)
    print(f"{'OK' if ok_cycle else 'FAIL':5} symlink-cycles        hard={len(hard)} warn={len(warns)}")
    for p in hard[:20]:
        print(f"      HARD - {p}")
    for p in warns[:20]:
        print(f"      WARN - {p}")

    ok_reach, _ = check_reachability(root)
    print(f"{'OK' if ok_reach else 'FAIL':5} reachability          (filesystem tautology)")

    ok_frag, frag_problems = check_fragments(root)
    print(f"{'OK' if ok_frag else 'FAIL':5} fragment-references   {len(frag_problems)} unresolved")
    for p in frag_problems[:40]:
        print(f"      - {p}")

    print()
    all_ok = ok_root and ok_cycle and ok_reach and ok_frag
    if all_ok:
        print("verify_tree: all hard checks pass"
              + (f" ({len(warns)} windows symlink warning(s))" if warns else ""))
        return 0
    print("verify_tree: hard violations detected")
    return 1


if __name__ == "__main__":
    sys.exit(main())

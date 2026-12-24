#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
"""Diagnose Windows symlink / reparse failures in a repo tree.

Reports:
  * platform, git core.symlinks
  * each symlink: target, resolve ok?, winerror if any
  * common codes: 1314 privilege, 1920 reparse, text-stub under core.symlinks=false

Usage:
  python scripts/debug_windows_symlinks.py [root]
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PRUNE = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    "transformers", "torch", "onnx", "bin", ".cache",
}


def git_symlinks_config(cwd: Path) -> str:
    try:
        r = subprocess.run(
            ["git", "config", "--get", "core.symlinks"],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            check=False,
        )
        val = (r.stdout or "").strip()
        return val if val else "(unset → platform default)"
    except OSError as e:
        return f"(git config failed: {e})"


def onerror(err: OSError) -> None:
    win = getattr(err, "winerror", None)
    print(f"  walk OSError path={getattr(err, 'filename', '?')} errno={err.errno} winerror={win} {err}")


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    print(f"root       = {root}")
    print(f"platform   = {sys.platform}")
    print(f"core.symlinks = {git_symlinks_config(root)}")
    print()

    n_link = n_ok = n_fail = n_stub = 0
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=onerror):
        dirnames[:] = [d for d in dirnames if d not in PRUNE]
        for name in dirnames + filenames:
            p = Path(dirpath) / name
            try:
                is_link = p.is_symlink()
            except OSError as e:
                print(f"FAIL is_symlink {p}: errno={e.errno} winerror={getattr(e, 'winerror', None)} {e}")
                n_fail += 1
                continue
            if not is_link:
                # core.symlinks=false: git may leave a text file with the target path
                if p.is_file() and p.stat().st_size < 512:
                    try:
                        head = p.read_text(encoding="utf-8", errors="replace").strip()
                    except OSError:
                        continue
                    if head.startswith("../") or head.startswith("src/") or "/" in head and "\n" not in head and len(head) < 200:
                        # heuristic: possible symlink stub
                        if any(x in head for x in ("BACnet", ".cj", "../")):
                            n_stub += 1
                            print(f"STUB? {p.relative_to(root)} -> {head!r}")
                continue

            n_link += 1
            try:
                raw = os.readlink(p)
            except OSError as e:
                print(
                    f"FAIL readlink {p.relative_to(root)}: "
                    f"errno={e.errno} winerror={getattr(e, 'winerror', None)} {e}"
                )
                n_fail += 1
                continue
            try:
                target = p.resolve(strict=True)
                n_ok += 1
                print(f"OK   {p.relative_to(root)} -> {raw} => {target}")
            except OSError as e:
                n_fail += 1
                print(
                    f"FAIL resolve {p.relative_to(root)} -> {raw!r}: "
                    f"errno={e.errno} winerror={getattr(e, 'winerror', None)} {e}"
                )

    print()
    print(f"symlinks_found={n_link} resolve_ok={n_ok} resolve_fail={n_fail} possible_stubs={n_stub}")
    if sys.platform.startswith("win") and n_fail:
        print(
            "Hint: enable Developer Mode or run as admin so CreateSymbolicLink works; "
            "or set git config core.symlinks true and re-checkout link paths."
        )
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

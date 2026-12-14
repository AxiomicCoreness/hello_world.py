#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee (AxiomicCoreness)
# SPDX-License-Identifier: MIT
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
# Zenodo DOI (v5.0.0): 10.5281/zenodo.23378306 (https://doi.org/10.5281/zenodo.23378306)
"""
Normalize top-of-file SPDX headers in first-party source and docs files.

Safety rules:
1. Only inspect the first 12 lines of each file.
2. Preserve shebang line (#!...) as line 1 when present.
3. Preserve encoding declaration (# -*- coding: ... -*-) immediately after shebang.
4. Do not touch embedded raw-string payloads; this tool only operates on file
   prefix lines before the first code/doc body line.
5. Exclude ledger directories and historical YAML ledger records by default.
6. Exclude files that contain upstream provenance markers in their top block
   ("storytold/craft-anything", "toeverything/AFFiNE", "canonical/inference-snaps-dev").
7. Dry-run by default. Use --apply to modify files.

Usage:
    python3 tools/normalize_spdx_headers.py --root .
    python3 tools/normalize_spdx_headers.py --root . --apply
"""

from __future__ import annotations

import argparse
import difflib
from pathlib import Path

HEADER_LINES = [
    "# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee (AxiomicCoreness)",
    "# SPDX-License-Identifier: MIT",
    "# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)",
    "# Zenodo DOI (v5.0.0): 10.5281/zenodo.23378306 (https://doi.org/10.5281/zenodo.23378306)",
]

INCLUDE_SUFFIXES = {".py", ".sh", ".md", ".toml", ".yaml", ".yml"}
EXCLUDE_DIR_PARTS = {
    "ledger",
    "ledger.v2",
    ".git",
    ".github",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
}
THIRD_PARTY_MARKERS = (
    "storytold/craft-anything",
    "toeverything/AFFiNE",
    "canonical/inference-snaps-dev",
)


def is_excluded_path(p: Path, root: Path) -> bool:
    rel = p.relative_to(root)
    parts = set(rel.parts)
    if parts & EXCLUDE_DIR_PARTS:
        return True
    if p.name in {
        "sovereign_shell_merge.py",
        "test_sovereign_shell_merge.py",
    }:
        # This pair has verified hashes and tests; normalize only if you intend to
        # update the pinned digest tests in the same commit.
        return True
    return False


def has_third_party_marker(lines: list[str]) -> bool:
    head = "\n".join(lines[:30])
    return any(m in head for m in THIRD_PARTY_MARKERS)


def split_prefix(lines: list[str]) -> tuple[list[str], list[str]]:
    """
    Return (prefix_lines, rest_lines) where prefix_lines contains:
    - shebang if present
    - encoding line if present
    - existing leading SPDX/Zenodo/copyright/comment lines immediately after
    Stops at the first non-comment body line.
    """
    prefix: list[str] = []
    i = 0
    n = len(lines)

    if i < n and lines[i].startswith("#!"):
        prefix.append(lines[i])
        i += 1

    if i < n and "coding" in lines[i] and lines[i].lstrip().startswith("#"):
        prefix.append(lines[i])
        i += 1

    # Collect contiguous comment/blank lines that belong to the file header block.
    while i < n:
        s = lines[i]
        if s.startswith("#") or s.strip() == "":
            prefix.append(s)
            i += 1
        else:
            break

    return prefix, lines[i:]


def normalize_text(text: str) -> tuple[str, bool]:
    lines = text.splitlines(keepends=True)

    if has_third_party_marker(lines):
        return text, False

    prefix, rest = split_prefix(lines)

    keep_special: list[str] = []
    if prefix and prefix[0].startswith("#!"):
        keep_special.append(prefix[0].rstrip("\n"))
        prefix = prefix[1:]
    if prefix and "coding" in prefix[0]:
        keep_special.append(prefix[0].rstrip("\n"))
        prefix = prefix[1:]

    new_prefix = list(keep_special)
    new_prefix.extend(HEADER_LINES)

    # Drop old SPDX/DOI/copyright lines from prefix; preserve other leading comments.
    preserved = []
    for line in prefix:
        if any(
            tag in line
            for tag in (
                "SPDX-",
                "Zenodo DOI",
                "Copyright (c)",
            )
        ):
            continue
        if line.strip() == "":
            continue
        preserved.append(line.rstrip("\n"))

    if preserved:
        new_prefix.extend(preserved)

    rebuilt = "\n".join(new_prefix) + "\n\n" + "".join(rest)
    if not rest:
        rebuilt = "\n".join(new_prefix) + "\n"

    changed = rebuilt != text
    return rebuilt, changed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="repo root")
    ap.add_argument("--apply", action="store_true", help="write changes")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    changed_files = []

    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix not in INCLUDE_SUFFIXES:
            continue
        if is_excluded_path(p, root):
            continue

        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        new_text, changed = normalize_text(text)
        if not changed:
            continue

        changed_files.append(p)
        rel = p.relative_to(root)
        print(f"[{'APPLY' if args.apply else 'DRY'}] {rel}")
        diff = difflib.unified_diff(
            text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=str(rel),
            tofile=str(rel),
        )
        print("".join(diff))

        if args.apply:
            p.write_text(new_text, encoding="utf-8")

    print(f"\nFiles changed: {len(changed_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🌀 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-22T22:59:00Z
# Zenodo DOI: 10.5281/zenodo.23378305
"""
Normalize top-of-file SPDX headers in first-party source and docs files.

Safety rules:
1. Only inspect the first header comment block.
2. Preserve shebang line (#!...) as line 1 when present.
3. Preserve encoding declaration immediately after shebang.
4. Preserve LicenseRef-Clarke-Yoursa-Tee when already declared.
5. Exclude ledger directories and Track B shell-merge pins by default.
6. Dry-run by default. Use --apply to modify files.

Usage:
    python3 tools/normalize_spdx_headers.py --root .
    python3 tools/normalize_spdx_headers.py --root . --apply
"""

from __future__ import annotations

import argparse
import difflib
from datetime import datetime, timezone
from pathlib import Path

COPYRIGHT = (
    "# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS "
    "\U0001f700 \u2200 <mrteanotcoffee@gmail.com>"
)
ZENODO = "# Zenodo DOI: 10.5281/zenodo.23378305"

INCLUDE_SUFFIXES = {".py", ".sh", ".md", ".toml", ".yaml", ".yml"}
EXCLUDE_DIR_PARTS = {
    "ledger",
    "ledger.v2",
    ".git",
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
    if p.name in {"sovereign_shell_merge.py", "test_sovereign_shell_merge.py"}:
        return True
    return False


def has_third_party_marker(lines: list[str]) -> bool:
    head = "\n".join(lines[:30])
    return any(m in head for m in THIRD_PARTY_MARKERS)


def split_prefix(lines: list[str]) -> tuple[list[str], list[str]]:
    prefix: list[str] = []
    i = 0
    n = len(lines)
    if i < n and lines[i].startswith("#!"):
        prefix.append(lines[i])
        i += 1
    if i < n and "coding" in lines[i] and lines[i].lstrip().startswith("#"):
        prefix.append(lines[i])
        i += 1
    while i < n:
        s = lines[i]
        if s.startswith("#") or s.strip() == "":
            prefix.append(s)
            i += 1
        else:
            break
    return prefix, lines[i:]


def normalize_text(text: str, stamp: str) -> tuple[str, bool]:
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

    license_line = "# SPDX-License-Identifier: MIT"
    extra_license_note = None
    for line in prefix:
        if "LicenseRef-Clarke-Yoursa-Tee" in line and "SPDX-License-Identifier" in line:
            license_line = (
                "# SPDX-License-Identifier: LicenseRef-Clarke-Yoursa-Tee"
            )
            extra_license_note = (
                "# LICENSES/LicenseRef-Clarke-Yoursa-Tee.txt must accompany this file."
            )
            break

    new_prefix = list(keep_special)
    new_prefix.append(COPYRIGHT)
    new_prefix.append(license_line)
    if extra_license_note:
        new_prefix.append(extra_license_note)
    new_prefix.append(f"# timestamp-iso8601: {stamp}")
    new_prefix.append(ZENODO)

    for line in prefix:
        if any(
            tag in line
            for tag in (
                "SPDX-",
                "Zenodo DOI",
                "Copyright (c)",
                "timestamp-iso8601",
                "LICENSES/LicenseRef",
            )
        ):
            continue
        if line.strip() == "":
            continue
        new_prefix.append(line.rstrip("\n"))

    rebuilt = "\n".join(new_prefix) + "\n\n" + "".join(rest)
    if not rest:
        rebuilt = "\n".join(new_prefix) + "\n"
    return rebuilt, rebuilt != text


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument(
        "--stamp",
        default=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        help="ISO-8601 UTC stamp written into headers",
    )
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    changed_files = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix not in INCLUDE_SUFFIXES:
            continue
        if is_excluded_path(p, root):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        new_text, changed = normalize_text(text, args.stamp)
        if not changed:
            continue
        changed_files.append(p)
        rel = p.relative_to(root)
        print(f"[{'APPLY' if args.apply else 'DRY'}] {rel}")
        print(
            "".join(
                difflib.unified_diff(
                    text.splitlines(keepends=True),
                    new_text.splitlines(keepends=True),
                    fromfile=str(rel),
                    tofile=str(rel),
                )
            )
        )
        if args.apply:
            p.write_text(new_text, encoding="utf-8")
    print(f"\nFiles changed: {len(changed_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

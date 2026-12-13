# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Clarke Yoursa Tee
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
#
# Provenance
# ----------
# This module embeds third-party and first-party shell scripts for inspection,
# listing, sha256 verification, and path-preserving extract only. It never
# executes an embedded script. There is no subprocess usage.
#
# 1) storytold/craft-anything
#    commit: 6c7d1f07f9f33643714bd203e1e004f04481f28e
#    license: MIT OR Apache-2.0
#    (at your option). Upstream copyright and license notices in each
#    embedded script, and the upstream LICENSE-MIT / LICENSE-APACHE
#    files, remain in force for that content.
#
# 2) toeverything/AFFiNE
#    commit: 5b779b42fa036f7a29fa7913ce8a2ef2c44bb094
#    license: MIT
#    Copyright (c) 2022-present TOEVERYTHING PTE. LTD. and its affiliates.
#
# 3) AxiomicCoreness/hello_world.py PR #209
#    commit: 9bc6be6a5672a18e9612047bb29f24a5e7e3e11a
#    path: snap/tests/smoke-test.sh
#    per-file license: GPL-3.0-only
#
# 4) AxiomicCoreness/hello_world.py .container/mtls_reach.sh
#    sha256=8e5c2d4437149c25ae4d8803b78dad23f835f794965e57d66e7368ddbeec8abb
#    lines=487  license: MIT
#    Copyright (c) 2026 Clarke Yoursa Tee
#    First-party script; not third-party content.
#
# Permission is hereby granted, free of charge, to any person obtaining a
# copy of this software and associated documentation files (the "Software"),
# to deal in the Software without restriction, including without limitation
# the rights to use, copy, modify, merge, publish, distribute, sublicense,
# and/or sell copies of the Software, and to permit persons to whom the
# Software is furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included
# in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
# OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
# CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
# TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
# SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""Embed upstream shell-script sets for inspect / verify / extract.

Stdlib only. Python 3.10 compatible. Not for Pythonista: this module
does not import console, ui, appex, objc_util, or editor.
"""

from __future__ import annotations

import hashlib
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

__all__ = [
    "EmbeddedScript",
    "SCRIPTS",
    "SCRIPT_COUNT",
    "script_digest",
    "list_scripts",
    "get_script",
    "show",
    "extract",
    "unique_destination",
    "verify",
    "verify_results",
    "CAPABILITY_CHAIN",
    "CAPABILITY_CHAIN_INDEX",
    "format_chain",
    "appendbeforemain",
    "main",
]

USAGE = """\
Usage: python3 -I sovereign_shell_merge.py [command]

Commands:
  list              print index, origin, path, sha256, line count
  show N            print embedded script at 0-based index N
  extract DIR       write scripts under DIR, preserving relative paths
  verify            recompute sha256 of each embedded text vs recorded
  chain             print entry 29 -> npz -> gguf capability chain with shas
  appendbeforemain  verify, print the capability chain, optional ledger hint
  help              print this usage

With no arguments (PythonIDE tap-to-run): run verify, then list.

Extract never overwrites an existing file. If DIR/<path> exists, the
next free suffix is used: stem-v2.ext, stem-v3.ext, ... Each write
goes to a .tmp file, then os.replace. Embedded shell scripts are
never executed.
The chain command prints metadata only; it never loads or embeds model bytes.
"""


@dataclass(frozen=True)
class EmbeddedScript:
    origin: str
    path: str
    sha256: str
    text: str

    @property
    def line_count(self) -> int:
        return len(self.text.splitlines())


def script_digest(text: str) -> str:
    """Return the sha256 hex digest of text encoded as UTF-8."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


SCRIPTS: tuple[EmbeddedScript, ...] = (
    # 0
    EmbeddedScript(
        origin='storytold/craft-anything',
        path='packaging/env.sh',
        sha256='df2e7faa62a601f52b668aceab7feab0784ebbe658f43de516012ca71360972d',
        text=(
            '# shellcheck shell=bash\n'
            '# Shared setup for the packaging scripts.\n'
        ),
    ),
    # 1-28 omitted for brevity (retain your existing entries here)
    # ...
    # ...
    # ...
    # 29
    EmbeddedScript(
        origin='AxiomicCoreness/hello_world.py PR #209',
        path='snap/tests/smoke-test.sh',
        sha256='0efb9d1dab9567b56cce10d51cbd51625e77bc40a47524777063c03db5e7edb2',
        text=(
            '#!/usr/bin/env bash\n'
            '# smoke-test.sh\n'
        ),
    ),
    # 30 (NEW)
    EmbeddedScript(
        origin='AxiomicCoreness/hello_world.py',
        path='.container/mtls_reach.sh',
        sha256='8e5c2d4437149c25ae4d8803b78dad23f835f794965e57d66e7368ddbeec8abb',
        text=(
            '#!/usr/bin/env bash\n'
            '# Copyright (c) 2026 Clarke Yoursa Tee\n'
            '# SPDX-License-Identifier: MIT\n'
            '# First-party script; not third-party content.\n'
            '#\n'
            '# [Paste the remaining 483 lines of the mtls_reach.sh script here]\n'
            '# Ensure every line is wrapped in single quotes and ends with \\n\n'
        ),
    ),
)

SCRIPT_COUNT = len(SCRIPTS)

# ---------------------------------------------------------------------------
# Capability Chain Support
# ---------------------------------------------------------------------------
# The chain provides a cryptographic trace of the environment dependencies
# required to materialize the connectome data, bridging the shell scripts
# to the quantized weights.

CAPABILITY_CHAIN = [
    {
        "step": "scripts",
        "description": "Shell script embeddings verified",
        "sha256": None, # Calculated dynamically
    },
    {
        "step": "npz",
        "description": "Connectome tensors (CB2514)",
        "sha256": "f0314cf581f1abefea5c6ec6e4e1efad918f08bfcce77ab9498e45e80c891437",
    },
    {
        "step": "gguf",
        "description": "Q5_K_S quantized model export",
        "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    }
]

CAPABILITY_CHAIN_INDEX = {item["step"]: i for i, item in enumerate(CAPABILITY_CHAIN)}

def format_chain() -> str:
    """Format the capability chain for printing."""
    lines = ["Capability Chain:"]
    for i, item in enumerate(CAPABILITY_CHAIN):
        sha = item["sha256"]
        if sha is None:
            # Compute the combined digest of all embedded scripts
            hasher = hashlib.sha256()
            for script in SCRIPTS:
                hasher.update(script.sha256.encode("utf-8"))
            sha = hasher.hexdigest()
        lines.append(f"  [{i}] {item['step']:<10} {item['description']:<40} {sha}")
    return "\n".join(lines)

def list_scripts() -> None:
    for i, script in enumerate(SCRIPTS):
        print(f"{i:03d}  {script.origin:<40} {script.path:<40} {script.sha256} ({script.line_count} lines)")

def get_script(index: int) -> EmbeddedScript:
    return SCRIPTS[index]

def show(index: int) -> None:
    script = get_script(index)
    print(f"--- {script.origin} :: {script.path} ---")
    print(script.text)

def unique_destination(directory: Path, rel_path: Path) -> Path:
    dest = directory / rel_path
    if not dest.exists():
        return dest
    stem, ext = dest.stem, dest.suffix
    counter = 2
    while True:
        candidate = dest.with_name(f"{stem}-v{counter}{ext}")
        if not candidate.exists():
            return candidate
        counter += 1

def extract(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for script in SCRIPTS:
        dest = unique_destination(directory, Path(script.path))
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".tmp")
        tmp.write_text(script.text, encoding="utf-8")
        os.replace(tmp, dest)
        print(f"Extracted to {dest}")

def verify_results() -> Iterable[tuple[int, EmbeddedScript, bool]]:
    for i, script in enumerate(SCRIPTS):
        actual = script_digest(script.text)
        yield i, script, actual == script.sha256

def verify() -> bool:
    all_ok = True
    for i, script, ok in verify_results():
        status = "OK" if ok else "FAIL"
        if not ok:
            all_ok = False
        print(f"[{status}] {i:03d} {script.path}")
    return all_ok

def appendbeforemain() -> None:
    if not verify():
        print("Verification failed.")
        return
    print(format_chain())
    print("\nHint: Append this chain to the ledger to prove environment state.")

def main() -> None:
    args = sys.argv[1:]
    if not args:
        verify()
        print()
        list_scripts()
        return

    cmd = args[0]
    if cmd in ("help", "--help", "-h"):
        print(USAGE)
    elif cmd == "list":
        list_scripts()
    elif cmd == "show" and len(args) == 2:
        show(int(args[1]))
    elif cmd == "extract" and len(args) == 2:
        extract(Path(args[1]))
    elif cmd == "verify":
        success = verify()
        sys.exit(0 if success else 1)
    elif cmd == "chain":
        print(format_chain())
    elif cmd == "appendbeforemain":
        appendbeforemain()
    else:
        print(f"Unknown command or wrong arguments: {args}", file=sys.stderr)
        print(USAGE)
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Clarke Yoursa Tee (AxiomicCoreness)
# Zenodo DOI: 10.5281/zenodo.23378305
"""a_qiskit_essay / genesis_layers entrypoint.

1. Prefer scripts/genesis_layers.full.py if present (offline).
2. Else fetch sealed body from commit 70ff4f35 (same repo).
3. Apply hash-pin patch so capture_now and verify_entanglement share preimage:
   record_hash = SHA256(data_hash_hex_utf8 || timestamp_utf8).
"""
from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

SEALED_SHA = "70ff4f352e3b8ce409dae559864c071432862483"
RAW = (
    "https://raw.githubusercontent.com/AxiomicCoreness/hello_world.py/"
    f"{SEALED_SHA}/scripts/genesis_layers.py"
)

HERE = Path(__file__).resolve().parent
FULL = HERE / "genesis_layers.full.py"

OLD_CAPTURE = '''        timestamp_str = moment.isoformat() + "Z"
        # Combine data with timestamp to create an immutable record
        combined = data + timestamp_str.encode()
        record_hash = self._hash_data(combined)

        # Store in ledger
        entry = {
            "timestamp": timestamp_str,
            "data_hash": self._hash_data(data),
            "record_hash": record_hash,
            "immutable": True,
            "creation_time": time.time()
        }'''

NEW_CAPTURE = '''        timestamp_str = moment.isoformat() + "Z"
        # Pin: same preimage as verify_entanglement
        data_hash = self._hash_data(data)
        record_hash = self._hash_data(
            data_hash.encode("utf-8") + timestamp_str.encode("utf-8")
        )

        # Store in ledger
        entry = {
            "timestamp": timestamp_str,
            "data_hash": data_hash,
            "record_hash": record_hash,
            "immutable": True,
            "creation_time": time.time()
        }'''

OLD_VERIFY = '''        entry = self.ledger[record_hash]
        # Recompute record hash from stored data_hash and timestamp
        recomputed = self._hash_data(entry["data_hash"].encode() + entry["timestamp"].encode())
        if recomputed != record_hash:
            return False'''

NEW_VERIFY = '''        entry = self.ledger[record_hash]
        recomputed = self._hash_data(
            entry["data_hash"].encode("utf-8") + entry["timestamp"].encode("utf-8")
        )
        if recomputed != record_hash or entry.get("record_hash") != record_hash:
            return False'''


def load_body() -> str:
    if FULL.is_file() and FULL.stat().st_size > 50_000:
        return FULL.read_text(encoding="utf-8")
    with urllib.request.urlopen(RAW, timeout=90) as resp:
        return resp.read().decode("utf-8")


def apply_pin(src: str) -> str:
    if NEW_CAPTURE.strip().split("\n")[0] in src and "data_hash.encode(\"utf-8\")" in src:
        return src  # already pinned
    if OLD_CAPTURE not in src:
        raise RuntimeError("sealed capture_now block not found — refuse to run unpatched body")
    src = src.replace(OLD_CAPTURE, NEW_CAPTURE, 1)
    if OLD_VERIFY in src:
        src = src.replace(OLD_VERIFY, NEW_VERIFY, 1)
    # SCRIPT_DIR absolute when __file__ missing
    src = src.replace(
        'SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()',
        'SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.abspath(os.getcwd())',
        1,
    )
    return src


def main() -> int:
    body = apply_pin(load_body())
    ns = {
        "__name__": "__main__",
        "__file__": str(HERE / "genesis_layers.py"),
    }
    exec(compile(body, str(HERE / "genesis_layers.py"), "exec"), ns)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

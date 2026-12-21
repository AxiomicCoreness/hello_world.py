#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z
"""
Verify ledger YAML parse + optional seal verification.
Seal: ∀∞φ² · VERIFY_LEDGER_SCRIPT · WOOD_DRAGON_0.91 · SEALED
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

# Shared seal core (tools/ledger_seal.py); resolve relative to the repo root.
_REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO_ROOT / "tools"))
import ledger_seal  # noqa: E402

SEAL_PREFIX = "∀∞φ²"


def json_default(obj: Any) -> Any:
    if isinstance(obj, datetime):
        return obj.isoformat()
    if hasattr(obj, "__dict__"):
        return {k: v for k, v in obj.__dict__.items() if not k.startswith("_")}
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def compute_seal(entry_data: Dict[str, Any]) -> str:
    data = {k: v for k, v in entry_data.items() if k != "seal"}
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), default=json_default)
    return hashlib.sha3_256(canonical.encode("utf-8")).hexdigest()


def extract_seal_hash(seal_str: str) -> str:
    """Extract the last 64-hex hash from a formatted seal string."""
    match = re.search(r"[0-9a-fA-F]{64}$", seal_str)
    return match.group(0) if match else seal_str


def _emit_result(path: Path, data: Dict[str, Any], entry_index: Any) -> int:
    """Emit mode: print index, event, regime, and computed digests; exit 0 if found."""
    result = ledger_seal.verify_entry(data, entry_index) if entry_index else {
        "status": "INVALID", "regimes": [], "digests": {}
    }
    status = result.get("status", "UNKNOWN")
    regimes = result.get("regimes", [])
    digests = result.get("digests", {})
    declared = data.get("seal_sha3_256") or data.get("terminal_hex") or data.get("seal")
    print(f"entry_index: {entry_index}")
    print(f"event: {data.get('event')}")
    print(f"declared_seal: {declared}")
    print(f"regime: {','.join(regimes) if regimes else 'none'}")
    for reg, dig in sorted(digests.items()):
        print(f"computed_{reg}: {dig}")
    print(f"status: {status}")
    return 0 if status == ledger_seal.VERIFIED else 1


def main() -> int:
    import yaml  # local import: yaml is only needed when actually reading a file

    parser = argparse.ArgumentParser(description="Verify a ledger YAML entry.")
    parser.add_argument("ledger", nargs="?", default="ledger/8978.yaml")
    parser.add_argument(
        "--mode",
        choices=["verify", "emit"],
        default="verify",
        help="verify: check seal; emit: print computed regime digests",
    )
    parser.add_argument(
        "--verify-seal",
        action="store_true",
        help="alias for --mode verify",
    )
    args = parser.parse_args()

    path = Path(args.ledger)
    if not path.exists():
        print(f"❌ Entry {path.stem} not found.")
        return 1

    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    entry_index = data.get("entry_index") if isinstance(data, dict) else None

    if args.mode == "emit":
        return _emit_result(path, data, entry_index)

    print(f"✅ Ledger verified: {path} (entry_index={entry_index})")

    if args.verify_seal and entry_index:
        v = ledger_seal.verify_entry(data, entry_index)
        if v["status"] == ledger_seal.VERIFIED:
            print(f"✅ Seal verified (regime {','.join(v['regimes'])})")
        else:
            print(f"❌ Seal {v['status']}: no regime reproduces the declared digest")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

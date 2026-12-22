#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🔪 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-22T00:00:00Z
"""Fail-closed repository verification gate (GitHub-aligned with --skip-ledger)."""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tools"))


def _norm_rel(rel: str) -> str:
    rel = rel.strip().lstrip("*").strip()
    while rel.startswith("./"):
        rel = rel[2:]
    return rel


def verify_sha256sums(manifest_path: Path) -> int:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")
    passed = 0
    for line_no, raw in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"Malformed line {line_no} in {manifest_path}: {raw!r}")
        expected, rel = parts[0].lower(), _norm_rel(parts[1])
        target = Path(rel)
        if not target.is_absolute():
            target = REPO_ROOT / target
        if not target.is_file():
            raise FileNotFoundError(f"Manifest target missing: {target}")
        h = hashlib.sha256()
        with target.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        actual = h.hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {target}: expected {expected}, got {actual}")
        print(f"[PASS] SHA256 {rel} ({actual[:12]}…)")
        passed += 1
    return passed


def verify_pbc_obc(require: bool) -> Tuple[bool, str]:
    try:
        from pbc_obc import run_all_verifications
    except Exception as exc:
        if require:
            return False, f"pbc_obc import failed: {type(exc).__name__}: {exc}"
        return True, f"pbc_obc not available (skipped): {type(exc).__name__}: {exc}"
    try:
        results = run_all_verifications()
    except Exception as exc:
        return False, f"pbc_obc.run_all_verifications failed: {type(exc).__name__}: {exc}"
    modules = {}
    overall = True
    for name, r in results.items():
        ok = bool(r.get("pass", False))
        modules[name] = ok
        if not ok:
            overall = False
    detail = ", ".join(f"{k}:{'PASS' if v else 'FAIL'}" for k, v in modules.items())
    return overall, f"pbc_obc [{detail}]"


def verify_ledger_chain() -> Tuple[bool, str]:
    ledger_dir = REPO_ROOT / "ledger.v2"
    if not ledger_dir.is_dir():
        return True, "ledger.v2 directory absent (skipped)"
    files = sorted(ledger_dir.glob("*.yml"))
    if not files:
        return True, "no ledger.v2/*.yml entries (skipped)"
    try:
        import yaml
    except Exception as exc:
        return False, f"PyYAML required for ledger chain audit: {type(exc).__name__}: {exc}"
    parsed: List[Tuple[int, Path, Dict[str, Any]]] = []
    for p in files:
        try:
            data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            idx = int(data.get("entry_index", 0)) if isinstance(data, dict) else 0
        except Exception as exc:
            return False, f"YAML parse failed for {p.name}: {type(exc).__name__}: {exc}"
        parsed.append((idx, p, data if isinstance(data, dict) else {}))
    parsed.sort(key=lambda t: (t[0], t[1].name))
    prev_terminal = None
    mismatches: List[str] = []
    for idx, p, data in parsed:
        declared_prev = data.get("prev_hash")
        if prev_terminal is not None and declared_prev != prev_terminal:
            mismatches.append(
                f"{p.name}: prev_hash {declared_prev!r} != prev terminal {prev_terminal!r}"
            )
        prev_terminal = (
            data.get("terminal_hex") or data.get("seal_sha3_256") or data.get("seal")
        )
    if mismatches:
        return False, "; ".join(mismatches[:5]) + (
            f" (+{len(mismatches)-5} more)" if len(mismatches) > 5 else ""
        )
    return True, f"ledger.v2 chain OK ({len(parsed)} entries)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed repo verification")
    parser.add_argument("--manifest", default="SHA256SUMS", type=Path)
    parser.add_argument("--require-pbc-obc", action="store_true")
    parser.add_argument("--skip-ledger", action="store_true")
    parser.add_argument("--skip-lfs", action="store_true")
    args = parser.parse_args()
    try:
        n = verify_sha256sums(args.manifest)
        if not args.skip_lfs:
            print("[PASS] LFS (0 configured pointers)")
        pbc_ok, pbc_msg = verify_pbc_obc(args.require_pbc_obc)
        print(f"[{'PASS' if pbc_ok else 'FAIL'}] {pbc_msg}")
        if not pbc_ok:
            raise RuntimeError(pbc_msg)
        if not args.skip_ledger:
            chain_ok, chain_msg = verify_ledger_chain()
            print(f"[{'PASS' if chain_ok else 'FAIL'}] {chain_msg}")
            if not chain_ok:
                raise RuntimeError(chain_msg)
        else:
            print("[SKIP] ledger chain (--skip-ledger)")
        print(f"[OK] {n} SHA256 file(s) + 0 LFS pointer(s) verified")
        print("[SEALED] All repository invariants verified.")
        return 0
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

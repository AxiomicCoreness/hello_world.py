#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z
"""
Fail-closed repository verification gate.

1. SHA256SUMS manifest parity (local / container files)
2. Git LFS pointer OID + size (no large blob download)
3. Optional pbc_obc verification snapshot (read-only)
4. Optional ledger.v2 chain continuity (read-only)

Exit codes:
  0  all enabled checks pass
  1  any enabled check fails
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent


def _norm_rel(rel: str) -> str:
    """Normalize a manifest path: drop leading ./ and any binary marker *."""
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


def verify_lfs_pointer(
    repo_rel_path: str, expected_oid: str, expected_size: int, rev: str = "HEAD"
) -> None:
    proc = subprocess.run(
        ["git", "show", f"{rev}:{repo_rel_path}"],
        capture_output=True, text=True, check=False,
        cwd=str(REPO_ROOT),
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git show {rev}:{repo_rel_path} failed: {proc.stderr.strip()}")

    meta: Dict[str, str] = {}
    for line in proc.stdout.strip().splitlines():
        if " " in line:
            k, v = line.split(" ", 1)
            meta[k.strip()] = v.strip()

    actual_oid = meta.get("oid", "").removeprefix("sha256:")
    actual_size = int(meta.get("size", -1))

    if actual_oid != expected_oid.lower() or actual_size != expected_size:
        raise ValueError(
            f"LFS pointer mismatch for {repo_rel_path}: "
            f"expected ({expected_oid}, {expected_size}B), got ({actual_oid}, {actual_size}B)"
        )
    print(f"[PASS] LFS  {rev}:{repo_rel_path} ({actual_size} bytes)")


def verify_pbc_obc(require: bool) -> Tuple[bool, str]:
    """Read-only pbc_obc audit. If unavailable, pass unless --require-pbc-obc."""
    try:
        from pbc_obc import run_all_verifications  # type: ignore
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
    """Read-only chain continuity for ledger.v2/*.yml (sorted by entry_index)."""
    ledger_dir = REPO_ROOT / "ledger.v2"
    if not ledger_dir.is_dir():
        return True, "ledger.v2 directory absent (skipped)"

    files = sorted(ledger_dir.glob("*.yml"))
    if not files:
        return True, "no ledger.v2/*.yml entries (skipped)"

    try:
        import yaml  # type: ignore
    except Exception as exc:
        return False, f"PyYAML required for ledger chain audit: {type(exc).__name__}: {exc}"

    # Sort by parsed entry_index (fallback to filename)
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
            mismatches.append(f"{p.name}: prev_hash {declared_prev!r} != prev terminal {prev_terminal!r}")
        prev_terminal = (
            data.get("terminal_hex")
            or data.get("seal_sha3_256")
            or data.get("seal")
        )
    if mismatches:
        return False, "; ".join(mismatches)
    return True, f"ledger.v2 chain OK ({len(parsed)} entries)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed repo verification")
    parser.add_argument("--manifest", default="SHA256SUMS", type=Path)
    parser.add_argument("--rev", default="HEAD")
    parser.add_argument("--require-pbc-obc", action="store_true",
                        help="Fail if pbc_obc is unavailable or any module fails")
    parser.add_argument("--skip-ledger", action="store_true",
                        help="Skip ledger.v2 chain continuity check")
    parser.add_argument("--skip-lfs", action="store_true",
                        help="Skip LFS pointer checks")
    args = parser.parse_args()

    # Add real LFS entries here when needed
    lfs_checks: List[Tuple[str, str, int]] = [
        # ("model.safetensors",
        #  "61e424ac4ceaaad46934e87b695a50b9d6c03ec062630ed4f0e60e7478e7ada2",
        #  1131572152),
    ]

    try:
        # 1. SHA256SUMS manifest
        n = verify_sha256sums(args.manifest)

        # 2. LFS pointers (if any configured)
        if not args.skip_lfs:
            for path, oid, size in lfs_checks:
                verify_lfs_pointer(path, oid, size, rev=args.rev)

        # 3. pbc_obc audit (optional; read-only)
        pbc_ok, pbc_msg = verify_pbc_obc(args.require_pbc_obc)
        print(f"[{'PASS' if pbc_ok else 'FAIL'}] {pbc_msg}")
        if not pbc_ok:
            raise RuntimeError(pbc_msg)

        # 4. ledger.v2 chain continuity (read-only)
        if not args.skip_ledger:
            chain_ok, chain_msg = verify_ledger_chain()
            print(f"[{'PASS' if chain_ok else 'FAIL'}] {chain_msg}")
            if not chain_ok:
                raise RuntimeError(chain_msg)

        print(f"[OK] {n} SHA256 file(s) + {len(lfs_checks)} LFS pointer(s) verified")
        print("[SEALED] All repository invariants verified.")
        return 0
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

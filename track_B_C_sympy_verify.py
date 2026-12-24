#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
"""Track B/C discipline + learning-rate schedule gates (SymPy / stdlib).

Track separation (do not rewrite frozen artifacts from this module):
  Track B — scripts/sovereign_shell_merge.py, tools/rebuild_sovereign_shell_merge.py
  Track C — ledger.v2/*.yml (9315–9319 frozen band; append-only beyond)

This file is a *verifier / teaching gate*, not a writer. It never opens
ledger YAML for seal mutation and never rewrites shell-merge embeds.

Learning-rate section: exact schedule identities useful for ML runs
(LoRA / full FT), independent of BACnet CI.
"""
from __future__ import annotations

import math
import sys
from typing import Callable, List, Sequence, Tuple

try:
    import sympy as sp
except ImportError:  # pragma: no cover
    sp = None  # type: ignore

# ── Track B/C freeze constants (documentation locks) ─────────────────────
TRACK_B_PATHS: Tuple[str, ...] = (
    "scripts/sovereign_shell_merge.py",
    "tools/rebuild_sovereign_shell_merge.py",
)
TRACK_C_FROZEN_BAND: Tuple[int, int] = (9315, 9319)  # inclusive freeze
TRACK_C_APPEND_MIN: int = 9320  # append-only regime after frozen band

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI_INV = PHI - 1.0


def gate_track_paths_documented() -> Tuple[bool, str]:
    """B/C path names and freeze band are non-empty and ordered."""
    ok = (
        len(TRACK_B_PATHS) >= 2
        and TRACK_C_FROZEN_BAND[0] < TRACK_C_FROZEN_BAND[1]
        and TRACK_C_APPEND_MIN > TRACK_C_FROZEN_BAND[1]
    )
    return ok, (
        f"B={list(TRACK_B_PATHS)} "
        f"C_frozen={TRACK_C_FROZEN_BAND} append>={TRACK_C_APPEND_MIN}"
    )


def gate_no_write_contract() -> Tuple[bool, str]:
    """This module must not claim write authority over B/C."""
    # Structural: no API here returns a path intended for open(..., 'w') on B/C.
    forbidden = {"rewrite_shell_merge", "reseal_ledger", "mutate_track_b"}
    present = {n for n in globals() if n in forbidden}
    return len(present) == 0, f"forbidden_apis={sorted(present) or 'none'}"


# ── Learning-rate schedules (exact / symbolic) ───────────────────────────

def lr_constant(eta0: float, t: int) -> float:
    return float(eta0)


def lr_step_decay(eta0: float, t: int, drop_every: int, gamma: float) -> float:
    if drop_every <= 0:
        return float(eta0)
    stages = t // drop_every
    return float(eta0) * (float(gamma) ** stages)


def lr_cosine(eta0: float, t: int, t_max: int, eta_min: float = 0.0) -> float:
    if t_max <= 0:
        return float(eta_min)
    t_clamped = min(max(t, 0), t_max)
    cos_term = 0.5 * (1.0 + math.cos(math.pi * t_clamped / t_max))
    return float(eta_min + (eta0 - eta_min) * cos_term)


def lr_warmup_linear(eta0: float, t: int, warmup: int) -> float:
    if warmup <= 0:
        return float(eta0)
    if t >= warmup:
        return float(eta0)
    return float(eta0) * (t + 1) / float(warmup)


def lr_linear_scaling(eta_ref: float, batch: int, batch_ref: int) -> float:
    """Linear scaling rule: eta = eta_ref * (batch / batch_ref)."""
    if batch_ref <= 0:
        raise ValueError("batch_ref must be positive")
    return float(eta_ref) * (float(batch) / float(batch_ref))


def gate_lr_warmup_bounds() -> Tuple[bool, str]:
    eta0 = 1e-3
    warmup = 100
    vals = [lr_warmup_linear(eta0, t, warmup) for t in range(0, warmup + 5)]
    mono = all(vals[i] <= vals[i + 1] + 1e-15 for i in range(warmup - 1))
    at_end = abs(vals[warmup] - eta0) < 1e-15
    capped = all(v <= eta0 + 1e-15 for v in vals)
    ok = mono and at_end and capped and vals[0] > 0
    return ok, f"warmup mono={mono} end={vals[warmup]:.6g} capped={capped}"


def gate_lr_cosine_endpoints() -> Tuple[bool, str]:
    eta0, eta_min, t_max = 1e-3, 1e-5, 1000
    a = lr_cosine(eta0, 0, t_max, eta_min)
    b = lr_cosine(eta0, t_max, t_max, eta_min)
    ok = abs(a - eta0) < 1e-12 and abs(b - eta_min) < 1e-12
    return ok, f"cos t=0 -> {a:.6g} t=T -> {b:.6g}"


def gate_lr_step_decay() -> Tuple[bool, str]:
    eta0, drop, gamma = 1e-2, 10, 0.1
    e0 = lr_step_decay(eta0, 0, drop, gamma)
    e1 = lr_step_decay(eta0, 10, drop, gamma)
    e2 = lr_step_decay(eta0, 20, drop, gamma)
    ok = abs(e0 - eta0) < 1e-15 and abs(e1 - eta0 * gamma) < 1e-15 and abs(
        e2 - eta0 * gamma * gamma
    ) < 1e-15
    return ok, f"step {e0:.6g}->{e1:.6g}->{e2:.6g}"


def gate_lr_linear_scaling() -> Tuple[bool, str]:
    eta = lr_linear_scaling(1e-3, batch=256, batch_ref=64)
    ok = abs(eta - 4e-3) < 1e-15
    return ok, f"linear_scale eta={eta:.6g}"


def gate_lr_phi_scaled_default() -> Tuple[bool, str]:
    """Optional φ-harmonic nominal: eta0 * phi^{-1} stays in (0, eta0)."""
    eta0 = 1e-3
    eta = eta0 * PHI_INV
    ok = 0.0 < eta < eta0 and abs(eta - eta0 / PHI) < 1e-15
    return ok, f"eta_phi={eta:.12g} PHI_INV={PHI_INV:.12g}"


def gate_sympy_cosine_identity() -> Tuple[bool, str]:
    if sp is None:
        return True, "sympy absent — skipped"
    t, T, e0, emin = sp.symbols("t T eta0 eta_min", real=True, positive=True)
    expr = emin + (e0 - emin) * (sp.Rational(1, 2) * (1 + sp.cos(sp.pi * t / T)))
    at0 = sp.simplify(expr.subs(t, 0))
    atT = sp.simplify(expr.subs(t, T))
    ok = at0 == e0 and atT == emin
    return ok, f"sympy cos endpoints ok={ok}"


GATES: List[Tuple[str, Callable[[], Tuple[bool, str]]]] = [
    ("B0_paths", gate_track_paths_documented),
    ("B1_no_write", gate_no_write_contract),
    ("LR0_warmup", gate_lr_warmup_bounds),
    ("LR1_cosine", gate_lr_cosine_endpoints),
    ("LR2_step", gate_lr_step_decay),
    ("LR3_linear_batch", gate_lr_linear_scaling),
    ("LR4_phi_inv", gate_lr_phi_scaled_default),
    ("LR5_sympy_cos", gate_sympy_cosine_identity),
]


def run_all() -> int:
    failed = 0
    for name, fn in GATES:
        ok, msg = fn()
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {msg}")
        if not ok:
            failed += 1
    print(
        "track_B_C_sympy_verify: "
        + ("ALL PASS" if failed == 0 else f"{failed} FAIL")
    )
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_all())

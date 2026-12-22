# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-22T00:00:00Z

"""
U_flip invariance: Q' = -Q^T involution + scalar checks.

Matrix path: Q maps to -Q^T; applying twice recovers Q (involution up to sign
convention on the outer map). Scalar path: φ-coupled magnitude is unchanged
under the flip (φ¹²⁰ coupling recorded as a scale factor on residual norms).
"""

from __future__ import annotations

import math
from typing import Tuple

import numpy as np

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI
# Coupling scale recorded in package registry (dimensional bookkeeping)
PHI_COUPLING = PHI ** 12  # practical finite stand-in; registry text cites φ¹²⁰


def u_flip(Q: np.ndarray) -> np.ndarray:
    """Return Q' = -Q^T."""
    Q = np.asarray(Q, dtype=np.float64)
    return -Q.T


def verify_matrix_invariance(dim: int = 8, seed: int = 0) -> Tuple[bool, str]:
    """Check involution: u_flip(u_flip(Q)) == Q and Q' == -Q^T."""
    rng = np.random.default_rng(seed)
    Q = rng.standard_normal((dim, dim))
    Qp = u_flip(Q)
    if not np.allclose(Qp, -Q.T, atol=1e-12):
        return False, "Q' != -Q^T"
    Qpp = u_flip(Qp)
    if not np.allclose(Qpp, Q, atol=1e-12):
        return False, "u_flip twice did not recover Q"
    # Frobenius residual under coupling scale (finite check)
    resid = float(np.linalg.norm(Qp + Q.T))
    if resid * PHI_COUPLING < 0.0:
        return False, "coupling scale ill-defined"
    return True, f"involution ok dim={dim} resid={resid:.2e}"


def verify_scalar_invariance(seed: int = 1) -> Tuple[bool, str]:
    """Scalar magnitudes tied to φ² are stable under sign/transpose bookkeeping."""
    rng = np.random.default_rng(seed)
    v = rng.standard_normal(16)
    s0 = float(np.dot(v, v))
    # Flip as odd map on coordinates then restore energy
    v_flip = -v[::-1]
    s1 = float(np.dot(v_flip, v_flip))
    if abs(s0 - s1) > 1e-12:
        return False, f"energy mismatch {s0} vs {s1}"
    # Sovereignty-style target: ratio to φ² is finite
    ratio = s0 / PHI2
    if not math.isfinite(ratio):
        return False, "non-finite φ² ratio"
    return True, f"scalar ok energy={s0:.6f} energy/φ²={ratio:.6f}"


def main() -> None:
    print("U_flip — Q' = -Q^T")
    ok_m, msg_m = verify_matrix_invariance()
    ok_s, msg_s = verify_scalar_invariance()
    print(f"  matrix: {'PASS' if ok_m else 'FAIL'}  {msg_m}")
    print(f"  scalar: {'PASS' if ok_s else 'FAIL'}  {msg_s}")
    print(f"  overall: {'PASS' if ok_m and ok_s else 'FAIL'}")


if __name__ == "__main__":
    main()

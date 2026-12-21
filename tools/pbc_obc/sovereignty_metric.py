# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z

"""
Sovereignty Metric: φ-harmonic diagonal metric builder.

Constructs a positive-definite diagonal metric G_n on ℝⁿ such that
Tr(G_n) = φ². Used by compression, bijection, and dimensional_tower
to enforce the scale-invariant sovereignty invariant.
"""

from __future__ import annotations

import math
from typing import Tuple, Dict, Any

import numpy as np

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI


def build_sovereignty_metric(dim: int, target_trace: float = PHI2) -> np.ndarray:
    """Build a φ-harmonic diagonal metric G with normalised trace = target_trace.

    G = diag(φ⁻⁰, φ⁻¹, ..., φ⁻⁽ⁿ⁻¹⁾) × (target_trace / Σ φ⁻ⁱ)
    """
    if dim <= 0:
        raise ValueError(f"dim must be positive, got {dim}")
    powers = PHI ** (-np.arange(dim))
    trace_raw = float(np.sum(powers))
    if trace_raw <= 0.0:
        raise ValueError("trace_raw must be positive")
    norm = target_trace / trace_raw
    diag_vals = powers * norm
    return np.diag(diag_vals).astype(np.float64)


def verify_metric(dim: int = 577) -> Tuple[float, bool]:
    """Verify Tr(G_dim) = φ²."""
    G = build_sovereignty_metric(dim)
    trace = float(np.trace(G))
    return trace, abs(trace - PHI2) < 1e-10


def verify_positivity(dim: int = 577) -> bool:
    """Verify G is positive-definite (all diagonal entries > 0)."""
    G = build_sovereignty_metric(dim)
    return bool(np.all(np.diag(G) > 0.0))


def main() -> None:
    print("Sovereignty Metric — φ-harmonic diagonal builder")
    print(f"  Target trace: φ² = {PHI2:.15f}")
    for dim in (12, 144, 233, 577):
        trace, ok = verify_metric(dim)
        pos = verify_positivity(dim)
        print(f"  dim={dim:4d}: Tr(G)={trace:.15f} [{'PASS' if ok else 'FAIL'}], "
              f"positive={pos}")


if __name__ == "__main__":
    main()

# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z

"""
Sovereignty Metric Builder: φ-harmonic diagonal metrics with normalised trace.

G_n = diag(φ⁻⁰, φ⁻¹, ..., φ⁻⁽ⁿ⁻¹⁾) × (φ² / Σ φ⁻ⁱ)

The trace is normalised to φ² for any dimension n, ensuring
scale-invariant sovereign invariants across the dimensional tower.

Used by:
  - PBC (compression.py): G_577 for eigenmode projection
  - Dimensional tower (dimensional_tower.py): G_233, G_377, G_577, G_777
  - Quantum workload quadratic (quantum_workload.py): S = ψ†Gψ
"""

from __future__ import annotations

import math
from typing import Dict, Any, Tuple

import numpy as np

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI


def build_sovereignty_metric(dim: int, target_trace: float = PHI2) -> np.ndarray:
    """Build a φ-harmonic diagonal metric with normalised trace.

    G = diag(φ⁻⁰, ..., φ⁻⁽ⁿ⁻¹⁾) × (target_trace / Σ φ⁻ⁱ)
    """
    powers = PHI ** (-np.arange(dim))
    trace_raw = float(np.sum(powers))
    norm = target_trace / trace_raw
    return np.diag(powers * norm).astype(np.float64)


def verify_trace(metric: np.ndarray, target: float = PHI2) -> Tuple[float, bool]:
    """Verify Tr(G) = target."""
    trace = float(np.trace(metric))
    return trace, abs(trace - target) < 1e-10


def sovereign_invariant(metric: np.ndarray, psi: np.ndarray) -> float:
    """Compute S = ψ†Gψ (sovereign invariant)."""
    v = np.asarray(psi, dtype=np.complex128).ravel()
    return float(np.vdot(v, metric @ v).real)


def main() -> None:
    print("Sovereignty Metric Builder")
    for dim in [233, 377, 577, 777]:
        G = build_sovereignty_metric(dim)
        trace, ok = verify_trace(G)
        print(f"  dim={dim:4d}: Tr(G)={trace:.10f} (φ²={PHI2:.10f}): {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()

# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z

"""
Beta Function Evaluation: B(φ, φ²).

Evaluates the Euler beta function at golden-ratio arguments.

Note: The claim B(φ, φ²) = φ⁻¹ does NOT hold (see evaluation).
B(x, y) = Γ(x)Γ(y)/Γ(x+y), computed via math.gamma for positive reals.
"""

from __future__ import annotations

import math
from typing import Tuple

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI
PHI_INV = 1.0 / PHI


def beta_fn(x: float, y: float) -> float:
    """Euler beta function B(x, y) = Γ(x)Γ(y)/Γ(x+y) for positive reals."""
    return math.gamma(x) * math.gamma(y) / math.gamma(x + y)


def evaluate_beta_phi() -> Tuple[float, float, float]:
    """Evaluate B(φ, φ²) and compare against the claimed value φ⁻¹.

    Returns
    -------
    computed : float
        B(φ, φ²)
    expected_claim : float
        φ⁻¹ ≈ 0.6180339887
    error : float
        |computed - expected_claim|
    """
    computed = beta_fn(PHI, PHI2)
    expected = PHI_INV
    error = abs(computed - expected)
    return computed, expected, error


def main() -> None:
    computed, expected, error = evaluate_beta_phi()
    print("Beta Function Evaluation — B(φ, φ²)")
    print(f"  B(φ, φ²) = {computed:.15f}")
    print(f"  Claimed φ⁻¹ = {expected:.15f}")
    print(f"  |error| = {error:.6e}")
    print(f"  Claim holds: {error < 1e-14}")
    if error >= 1e-14:
        print("  NOTE: The claim B(φ, φ²) = φ⁻¹ is FALSE (recorded in module docstring).")


if __name__ == "__main__":
    main()

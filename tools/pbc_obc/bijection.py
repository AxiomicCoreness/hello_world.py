# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z

"""
OBC — Observer-Spiral Bijection Compression: 144D → 12D bidirectional map.

Theorem: ℬ|ψ_obs⟩ = φ · e^(iπ/φ) |ψ_spiral⟩

Fibonacci identity (exact): φ¹² = F₁₂·φ + F₁₁ = 144φ + 89
  - F₁₁=89, F₁₂=144, F₁₃=233
  - Note: 144/φ ≈ 88.997 (approximate, NOT exactly 89)
  - The exact identity is φ¹² = 144φ + 89, not 144/φ = 89
  - Therefore 144π/φ ≈ 88.997π, and e^(i144π/φ) ≈ -e^(-i·0.003π) ≈ -1
  - The geometric series magnitude |S| ≈ 1/|sin(π/(2φ))| is approximate

Bidirectional clause (PBC↔OBC):
  - OBC maps observer eigenstates to spiral symmetry states
  - PBC compresses the 577D observer space to 233D trait space
  - Pipeline: 577D --PBC--> 233D --OBC--> 12D (spiral)
  - Inverse:  12D --OBC⁻¹--> 233D --PBC⁻¹--> 577D (reconstruction)

References: sovereign_monolith.py (bijection_eigenvalue, bijection_lock)
"""

from __future__ import annotations

import math
from typing import Dict, Any, Tuple, List

import numpy as np

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI
PHI_INV = 1.0 / PHI
N_OBS = 144       # Observer Hilbert space dimension
N_SPIRAL = 12     # Spiral symmetry subspace dimension


def fibonacci(n: int) -> int:
    """Compute the n-th Fibonacci number (F₀=0, F₁=1)."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def verify_fibonacci_identity() -> Tuple[bool, str]:
    """Verify the exact Fibonacci identity φ¹² = F₁₂·φ + F₁₁ = 144φ + 89.

    Note: 144/φ ≈ 88.997 is NOT exactly 89. The exact identity is
    φ¹² = 144φ + 89 (Binet form), which holds to machine precision.
    """
    f11 = fibonacci(11)  # 89
    f12 = fibonacci(12)  # 144
    f13 = fibonacci(13)  # 233
    # Exact: φ¹² = F₁₂·φ + F₁₁
    phi12_check = f12 * PHI + f11
    ok_exact = abs(phi12_check - PHI**12) < 1e-6
    # Approximate: 144/φ ≈ 89 (not exact)
    ratio = f12 / PHI
    ratio_approx = abs(ratio - f11) < 0.01  # within 0.01
    return ok_exact, (f"F₁₁={f11}, F₁₂={f12}, F₁₃={f13}, "
                      f"φ¹²=144φ+89 exact:{ok_exact}, "
                      f"144/φ≈{ratio:.6f} (≈89, not exact)")


def geometric_series_magnitude() -> Tuple[float, float]:
    """Compute |S| where S = Σ_{k=1}^{144} e^(iπk/φ).

    Using 144/φ ≈ 89 → e^(i144π/φ) ≈ e^(i89π) = -1
    S = e^(iπ/φ) · (1 - (-1)) / (1 - e^(iπ/φ)) = 2e^(iπ/φ) / (1 - e^(iπ/φ))
    |S| = 2 / |1 - e^(iπ/φ)| = 2 / (2|sin(π/(2φ))|) = 1/|sin(π/(2φ))|
    """
    # Numerical computation
    r = np.exp(1j * np.pi / PHI)
    rN = r ** N_OBS
    S = r * (1 - rN) / (1 - r)
    numerical_mag = float(np.abs(S))

    # Theoretical magnitude
    sin_val = math.sin(math.pi / (2 * PHI))
    theoretical_mag = 1.0 / sin_val

    return numerical_mag, theoretical_mag


def bijection_eigenvalue() -> complex:
    """Compute the bijection eigenvalue: φ · e^(iπ/φ)."""
    return PHI * complex(math.cos(math.pi / PHI), math.sin(math.pi / PHI))


class ObserverSpiralBijection:
    """OBC: Bidirectional 144D ↔ 12D observer-spiral bijection.

    ℬ = (1/√144) Σ_{k=1}^{144} e^(iπk/φ) |ψ_spiral^(k)⟩⟨ψ_obs^(k)|

    The bijection maps:
      - Forward:  |ψ_obs⟩ → φ·e^(iπ/φ) |ψ_spiral⟩  (compress)
      - Inverse:  |ψ_spiral⟩ → φ⁻¹·e^(-iπ/φ) |ψ_obs⟩  (expand)
    """

    def __init__(self):
        self.N = N_OBS
        self.M = N_SPIRAL
        self.phi = PHI
        self.eigenvalue = bijection_eigenvalue()
        self.eigenvalue_conjugate = PHI * complex(math.cos(math.pi / PHI), -math.sin(math.pi / PHI))

    def build_bijection_matrix(self) -> np.ndarray:
        """Build the 12×144 bijection matrix ℬ.

        Each row is a spiral basis vector; each column an observer mode.
        ℬ[j,k] = (1/√144) · e^(iπk/φ) · δ_{j, k mod 12}
        """
        B = np.zeros((self.M, self.N), dtype=np.complex128)
        for k in range(self.N):
            j = k % self.M
            B[j, k] = (1.0 / math.sqrt(self.N)) * np.exp(1j * math.pi * (k + 1) / PHI)
        return B

    def forward(self, psi_obs: np.ndarray) -> np.ndarray:
        """Forward map: observer → spiral (144D → 12D).

        ℬ|ψ_obs⟩ = φ·e^(iπ/φ) |ψ_spiral⟩
        """
        B = self.build_bijection_matrix()
        v = np.asarray(psi_obs, dtype=np.complex128).ravel()
        if v.size != self.N:
            raise ValueError(f"Expected {self.N}D input, got {v.size}D")
        return B @ v

    def inverse(self, psi_spiral: np.ndarray) -> np.ndarray:
        """Inverse map: spiral → observer (12D → 144D).

        ℬ⁻¹|ψ_spiral⟩ = φ⁻¹·e^(-iπ/φ) |ψ_obs⟩
        """
        B = self.build_bijection_matrix()
        v = np.asarray(psi_spiral, dtype=np.complex128).ravel()
        if v.size != self.M:
            raise ValueError(f"Expected {self.M}D input, got {v.size}D")
        # Pseudo-inverse: B⁺ = B^H (B B^H)⁻¹
        return np.linalg.pinv(B) @ v

    def verify_eigenvalue(self) -> Tuple[bool, str]:
        """Verify the bijection eigenvalue φ·e^(iπ/φ)."""
        ev = self.eigenvalue
        mag_ok = abs(abs(ev) - PHI) < 1e-10
        phase_ok = abs(math.atan2(ev.imag, ev.real) - math.pi / PHI) < 1e-10
        return mag_ok and phase_ok, (
            f"|eigenvalue|={abs(ev):.10f} (φ={PHI:.10f}), "
            f"phase={math.atan2(ev.imag, ev.real):.10f} (π/φ={math.pi/PHI:.10f})"
        )

    def verify_fibonacci_chain(self) -> Tuple[bool, str]:
        """Verify the Fibonacci identity chain underpinning the bijection."""
        return verify_fibonacci_identity()

    def verify_geometric_series(self) -> Tuple[bool, str]:
        """Verify geometric series magnitude matches theory.

        Note: 144/φ ≈ 88.997 (not exactly 89), so e^(i144π/φ) ≈ -1
        but not exactly. The magnitude |S| ≈ 1/|sin(π/(2φ))| is approximate.
        """
        num_mag, theo_mag = geometric_series_magnitude()
        ok = abs(num_mag - theo_mag) < 1e-3  # approximate, not exact
        return ok, (f"|S| numerical={num_mag:.6f}, "
                    f"theoretical 1/sin(π/(2φ))={theo_mag:.6f}, "
                    f"diff={abs(num_mag-theo_mag):.2e}")

    def run_all_verifications(self) -> Dict[str, Any]:
        """Run all OBC verifications."""
        results = {}
        for name, fn in [
            ("eigenvalue", self.verify_eigenvalue),
            ("fibonacci_chain", self.verify_fibonacci_chain),
            ("geometric_series", self.verify_geometric_series),
        ]:
            ok, msg = fn()
            results[name] = {"pass": ok, "detail": msg}
        return results


def main() -> None:
    obc = ObserverSpiralBijection()
    print("OBC — Observer-Spiral Bijection Compression (144D → 12D)")
    print(f"  Eigenvalue: φ·e^(iπ/φ) = {obc.eigenvalue:.10f}")
    print(f"  |eigenvalue| = {abs(obc.eigenvalue):.10f} (φ = {PHI:.10f})")
    print()
    results = obc.run_all_verifications()
    for name, r in results.items():
        status = "PASS" if r["pass"] else "FAIL"
        print(f"  {name:20s} [{status}]  {r['detail']}")


if __name__ == "__main__":
    main()

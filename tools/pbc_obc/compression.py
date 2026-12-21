# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z

"""
PBC — Post-Quantum Compression: D_577→233 dimensional reduction.

Builds a φ-harmonic metric G_577, extracts its top-233 eigenvectors,
and projects any 577D vector into the 233D sovereign trait space.

Bidirectional clause (PBC↔OBC):
  - PBC compresses observer-space data (577D → 233D)
  - OBC maps observer states to spiral states (144D → 12D)
  - Together they form the bidirectional compression pipeline:
      577D --PBC--> 233D --OBC--> 12D (spiral)
      12D  --OBC⁻¹--> 233D --PBC⁻¹--> 577D (reconstruction)

References: trait_compression.py (InfiniteCompressor), sovereign_monolith.py
"""

from __future__ import annotations

import math
from typing import Dict, Any, Optional, Tuple

import numpy as np

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI
PHI3 = PHI * PHI2
DIM_577 = 577
DIM_233 = 233


def build_sovereignty_metric(dim: int = DIM_577, target_trace: float = PHI2) -> np.ndarray:
    """Build a φ-harmonic diagonal metric G with normalised trace = φ².

    G = diag(φ⁻⁰, φ⁻¹, ..., φ⁻⁽ⁿ⁻¹⁾) × (φ² / Σ φ⁻ⁱ)
    """
    powers = PHI ** (-np.arange(dim))
    trace_raw = float(np.sum(powers))
    norm = target_trace / trace_raw
    diag_vals = powers * norm
    return np.diag(diag_vals).astype(np.float64)


def build_projection_matrix(dim_source: int = DIM_577, dim_target: int = DIM_233) -> np.ndarray:
    """Build projection matrix P ∈ ℝ^{target × source} from top eigenvectors of G.

    P = eigvecs_top_k.T  (shape: dim_target × dim_source)
    """
    G = build_sovereignty_metric(dim_source)
    eigvals, eigvecs = np.linalg.eigh(G)
    # Sort descending by eigenvalue
    idx = np.argsort(eigvals)[::-1]
    eigvecs_sorted = eigvecs[:, idx]
    P = eigvecs_sorted[:, :dim_target].T  # dim_target × dim_source
    return P


class PostQuantumCompressor:
    """PBC: 577D → 233D via φ-harmonic eigenmode projection.

    Attributes:
        projection_matrix: Precomputed P ∈ ℝ^{233 × 577}
        metric: G_577 sovereignty metric
    """

    def __init__(self, dim_source: int = DIM_577, dim_target: int = DIM_233):
        self.dim_source = dim_source
        self.dim_target = dim_target
        self.metric = build_sovereignty_metric(dim_source)
        self.projection_matrix = build_projection_matrix(dim_source, dim_target)

    def reduce(self, vector_577: np.ndarray) -> np.ndarray:
        """Project a 577D vector to 233D: v_233 = P @ v_577."""
        v = np.asarray(vector_577, dtype=np.float64).ravel()
        if v.size != self.dim_source:
            raise ValueError(f"Expected {self.dim_source}D input, got {v.size}D")
        return self.projection_matrix @ v

    def reconstruct(self, vector_233: np.ndarray) -> np.ndarray:
        """Reconstruct 577D from 233D: v_577 ≈ P^T @ v_233 (lossy)."""
        v = np.asarray(vector_233, dtype=np.float64).ravel()
        if v.size != self.dim_target:
            raise ValueError(f"Expected {self.dim_target}D input, got {v.size}D")
        return self.projection_matrix.T @ v

    def compression_ratio(self) -> float:
        """Ratio = dim_source / dim_target."""
        return self.dim_source / self.dim_target

    def fingerprint(self, vector_577: np.ndarray) -> Dict[str, Any]:
        """Compute 233D fingerprint with metadata."""
        v233 = self.reduce(vector_577)
        return {
            "dim_source": self.dim_source,
            "dim_target": self.dim_target,
            "ratio": self.compression_ratio(),
            "norm_233": float(np.linalg.norm(v233)),
            "first10": v233[:10].tolist(),
            "phi": PHI,
        }

    def verify_trace(self) -> Tuple[float, bool]:
        """Verify Tr(G_577) = φ²."""
        trace = float(np.trace(self.metric))
        return trace, abs(trace - PHI2) < 1e-10


def main() -> None:
    pbc = PostQuantumCompressor()
    trace, ok = pbc.verify_trace()
    print(f"PBC — Post-Quantum Compression (D_577→233)")
    print(f"  Tr(G_577) = {trace:.10f} (target φ² = {PHI2:.10f}): {'PASS' if ok else 'FAIL'}")
    print(f"  Compression ratio: {pbc.compression_ratio():.4f}")
    # Random test vector
    np.random.seed(42)
    v577 = np.random.randn(DIM_577)
    fp = pbc.fingerprint(v577)
    print(f"  Test vector: norm_233={fp['norm_233']:.6f}")
    print(f"  First 10: {[round(x, 6) for x in fp['first10']]}")


if __name__ == "__main__":
    main()

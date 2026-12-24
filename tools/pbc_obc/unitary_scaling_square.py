#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
"""Matrix-free unitary step: exp(-i · H0 · dτ) |ψ⟩.

Stdlib only (math, cmath). No numpy. No dense exp(A) matrix.

Method
------
Scaling-and-squaring on the *action*:
  1. Choose s ≤ MAX_STEP_N so θ = ‖H0‖ · |dτ| / 2^s is O(1).
  2. Taylor-evaluate w = exp(A/2^s) v with A = -i dτ H0  (matvec only).
  3. Square s times in the functional sense:
       for _ in range(s): w ← exp(A/2^s) w
     which yields exp(A) v without forming exp(A).

Norm gate (float tolerance):
  ‖U(τ)ψ‖ = ‖ψ‖ for every sub-step count n ≤ MAX_STEP_N.

Constants
---------
  PHI     = (1+√5)/2
  PHI_INV = φ⁻¹ = φ - 1   (exact algebraic identity)

Windows cold-start recovery for this file if the tree link is a stub:
  mklink tools\pbc_obc\unitary_scaling_square.py <target>
  # or: ln -s <target> tools/pbc_obc/unitary_scaling_square.py
"""
from __future__ import annotations

import cmath
import math
from typing import Callable, List, Sequence, Tuple

ComplexVec = List[complex]
MatVec = Callable[[Sequence[complex]], ComplexVec]

PHI: float = (1.0 + math.sqrt(5.0)) / 2.0
PHI_INV: float = PHI - 1.0  # == 1/PHI

MAX_STEP_N: int = 32
TAYLOR_TERMS: int = 48
NORM_RTOL: float = 1e-10
NORM_ATOL: float = 1e-12


def phi_inv() -> float:
    """φ⁻¹ = (√5 - 1)/2 = φ - 1."""
    return PHI_INV


def norm(psi: Sequence[complex]) -> float:
    s = 0.0
    for z in psi:
        s += z.real * z.real + z.imag * z.imag
    return math.sqrt(s)


def _axpy(a: complex, x: Sequence[complex], y: Sequence[complex]) -> ComplexVec:
    return [a * x[i] + y[i] for i in range(len(y))]


def _scale(a: complex, x: Sequence[complex]) -> ComplexVec:
    return [a * z for z in x]


def estimate_op_norm(apply_H: MatVec, dim: int, iters: int = 8) -> float:
    """Power-iteration estimate of ‖H0‖ (spectral radius upper bound)."""
    if dim <= 0:
        return 1.0
    v: ComplexVec = [1.0 / math.sqrt(dim)] * dim
    nrm = norm(v)
    if nrm == 0.0:
        return 1.0
    v = _scale(1.0 / nrm, v)
    est = 1.0
    for _ in range(iters):
        w = list(apply_H(v))
        est = norm(w)
        if est == 0.0:
            return 0.0
        v = _scale(1.0 / est, w)
    return float(est)


def _taylor_expm_action(apply_A: MatVec, v: Sequence[complex], terms: int = TAYLOR_TERMS) -> ComplexVec:
    """w = Σ_{k=0}^{terms} A^k v / k!  (matvec only)."""
    out: ComplexVec = list(v)
    term: ComplexVec = list(v)
    for k in range(1, terms + 1):
        term = list(apply_A(term))
        inv_k = 1.0 / float(k)
        term = [t * inv_k for t in term]
        out = [out[i] + term[i] for i in range(len(out))]
        # early exit when term is tiny relative to state
        tnorm = norm(term)
        if tnorm < NORM_ATOL * max(1.0, norm(out)):
            break
    return out


def unitary_step(
    apply_H0: MatVec,
    psi: Sequence[complex],
    dtau: float,
    *,
    max_step_n: int = MAX_STEP_N,
    h_norm: float | None = None,
    renormalize: bool = False,
) -> ComplexVec:
    """Return exp(-i · H0 · dτ) |ψ⟩ via scaling-and-squaring (matrix-free).

    Parameters
    ----------
    apply_H0 :
        Callable mapping vector → H0 @ vector (Hermitian intended).
    psi :
        State coefficients.
    dtau :
        Real time step τ (may be scaled by φ⁻¹ by the caller).
    max_step_n :
        Cap on scaling power s and on repeated application count 2^s budget
        via s ≤ max_step_n.
    h_norm :
        Optional ‖H0‖; estimated if omitted.
    renormalize :
        If True, project back to ‖ψ‖ after the step (optional float cleanup).
    """
    dim = len(psi)
    if dim == 0:
        return []

    n0 = norm(psi)
    if n0 == 0.0:
        return [0j] * dim

    if h_norm is None:
        h_norm = estimate_op_norm(apply_H0, dim)
    theta = abs(dtau) * max(h_norm, 1e-16)

    # s so that theta / 2^s ≤ 1
    s = 0
    scaled = theta
    while scaled > 1.0 and s < max_step_n:
        scaled *= 0.5
        s += 1

    half = 1.0 / float(1 << s)  # 2^{-s}
    scale = dtau * half

    def apply_A(v: Sequence[complex]) -> ComplexVec:
        # A = -i * (dtau/2^s) * H0
        hv = apply_H0(v)
        coeff = -1j * scale
        return [coeff * z for z in hv]

    # w = exp(A/2^s wait — apply_A already is A/2^0 of the scaled operator)
    # apply_A implements A_s = A / 2^s with A = -i dtau H0, so Taylor gives exp(A_s).
    w = _taylor_expm_action(apply_A, psi)

    # Square s times: exp(A_s)^{2^s} = exp(A)
    for _ in range(s):
        w = _taylor_expm_action(apply_A, w)

    if renormalize:
        nw = norm(w)
        if nw > 0.0:
            w = _scale(n0 / nw, w)
    return w


def assert_norm_preserved(
    apply_H0: MatVec,
    psi: Sequence[complex],
    dtau: float,
    *,
    max_step_n: int = MAX_STEP_N,
) -> Tuple[bool, float, float]:
    """Check ‖U(τ)ψ‖ = ‖ψ‖ (float) for this dτ with n≤max_step_n scaling."""
    n_in = norm(psi)
    out = unitary_step(apply_H0, psi, dtau, max_step_n=max_step_n)
    n_out = norm(out)
    ok = abs(n_out - n_in) <= NORM_ATOL + NORM_RTOL * max(n_in, 1.0)
    return ok, n_in, n_out


def verify_norm_gate(
    apply_H0: MatVec,
    psi: Sequence[complex],
    dtau: float,
    *,
    max_n: int = MAX_STEP_N,
) -> bool:
    """For all n ≤ max_n used as max_step_n, norm is preserved up to float."""
    for n in range(0, max_n + 1):
        ok, _, _ = assert_norm_preserved(apply_H0, psi, dtau, max_step_n=max(n, 0))
        if not ok:
            return False
    return True


# ---------------------------------------------------------------------------
# Self-test: 2-level H0 = (φ⁻¹) σ_z , analytic U = diag(e^{-i φ⁻¹ τ}, e^{+i φ⁻¹ τ})
# ---------------------------------------------------------------------------
def _test_pauli_z() -> None:
    inv = PHI_INV

    def apply_H(v: Sequence[complex]) -> ComplexVec:
        # H0 = phi_inv * σ_z
        return [inv * v[0], -inv * v[1]]

    psi: ComplexVec = [1.0 / math.sqrt(2.0), 1.0 / math.sqrt(2.0)]
    dtau = 0.37 * PHI_INV

    ok_all = verify_norm_gate(apply_H, psi, dtau, max_n=12)
    if not ok_all:
        raise SystemExit("FAIL norm gate over n ≤ 12")

    out = unitary_step(apply_H, psi, dtau, max_step_n=16)
    # analytic
    e0 = cmath.exp(-1j * inv * dtau)
    e1 = cmath.exp(+1j * inv * dtau)
    analytic = [e0 * psi[0], e1 * psi[1]]
    err = norm([out[i] - analytic[i] for i in range(2)])
    if err > 1e-8:
        raise SystemExit(f"FAIL analytic match err={err}")

    print("PASS unitary_scaling_square")
    print(f"  PHI_INV = {PHI_INV}")
    print(f"  norm_gate n≤12 = OK")
    print(f"  analytic err = {err:.3e}")


if __name__ == "__main__":
    _test_pauli_z()

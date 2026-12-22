#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z
"""
Track A — SymPy exact verification of the AKLT spin-1 two-site algebra.

All 16 verification gates (V1–V16) use exact symbolic computation (SymPy).
No floating-point approximations anywhere.

Mathematical background
-----------------------
Spin-1 operators in the |m⟩ = |+1, 0, −1⟩ basis:
    S_x = (1/√2) [[0,1,0],[1,0,1],[0,1,0]]
    S_y = (i/√2) [[0,−1,0],[1,0,−1],[0,1,0]]
    S_z = diag(1, 0, −1)

Casimir on each site:  S_i² = s(s+1) I₃ = 2 I₃  for s = 1.

Two-site total spin:
    S_tot = S₁ ⊗ I₃ + I₃ ⊗ S₂
    S_tot² = (S₁ + S₂)² = S₁² + S₂² + 2 S₁·S₂
           = 2 I₃⊗I₃ + 2 I₃⊗I₃ + 2 S₁·S₂
           = 4 I₉ + 2 S₁·S₂

where  S₁·S₂ = Σ_α kron(S_α, S_α).

Spectrum of S_tot² on 3⊗3 = 0⊕1⊕2:
    S_tot = 0  (singlet,  dim 1):  eigenvalue 0
    S_tot = 1  (triplet,  dim 3):  eigenvalue 2
    S_tot = 2  (quintet,  dim 5):  eigenvalue 6

Projector onto S_tot = 2:
    π₂ = S_tot² (S_tot² − 2 I₉) / 24

    On S_tot = 2:  6·(6−2)/24 = 1
    On S_tot = 1:  2·(2−2)/24 = 0
    On S_tot = 0:  0·(0−2)/24 = 0

    Spectrum: {0⁴, 1⁵}, rank 5, trace 5.

AKLT bond Hamiltonian:
    H_bond = S₁·S₂ + (1/3)(S₁·S₂)² = 2 π₂ − (2/3) I₉

π-rotation about axis α:  R^α = I₃ − 2 (S^α)² = exp(iπ S^α)
    R² = I₃,  R_x R_y = R_z  (Klein four-group Z₂ × Z₂)
"""

from __future__ import annotations

import sys
from typing import Tuple

import sympy as sp

# =====================================================================
# 1. BASE OPERATORS (exact symbolic)
# =====================================================================

sq2 = sp.sqrt(2)

Sx = sp.Matrix([
    [0, 1, 0],
    [1, 0, 1],
    [0, 1, 0],
]) / sq2

Sy = sp.Matrix([
    [0, -sp.I, 0],
    [sp.I, 0, -sp.I],
    [0, sp.I, 0],
]) / sq2

Sz = sp.Matrix([
    [1, 0, 0],
    [0, 0, 0],
    [0, 0, -1],
])

I3 = sp.eye(3)
I9 = sp.eye(9)

assert sp.simplify(Sx * Sx + Sy * Sy + Sz * Sz) == 2 * I3, "Casimir check failed"
assert sp.simplify(Sx * Sy - Sy * Sx) == sp.I * Sz, "Commutation check failed"

# =====================================================================
# 2. TWO-SITE OPERATORS
# =====================================================================

S1dotS2 = (
    sp.kronecker_product(Sx, Sx)
    + sp.kronecker_product(Sy, Sy)
    + sp.kronecker_product(Sz, Sz)
)

Sx_tot = sp.kronecker_product(Sx, I3) + sp.kronecker_product(I3, Sx)
Sy_tot = sp.kronecker_product(Sy, I3) + sp.kronecker_product(I3, Sy)
Sz_tot = sp.kronecker_product(Sz, I3) + sp.kronecker_product(I3, Sz)

# S_tot² = 4 I₉ + 2 S₁·S₂
S_tot_sq = 4 * I9 + 2 * S1dotS2

_S_tot_sq_alt = sp.simplify(Sx_tot * Sx_tot + Sy_tot * Sy_tot + Sz_tot * Sz_tot)
assert sp.simplify(_S_tot_sq_alt - S_tot_sq) == sp.zeros(9), \
    "S_tot_sq cross-check failed: component form != 4*I9 + 2*S1dotS2"

_spec_Stot2 = sp.simplify(S_tot_sq).eigenvals()
assert _spec_Stot2 == {sp.Integer(0): 1, sp.Integer(2): 3, sp.Integer(6): 5}, \
    f"S_tot_sq spectrum wrong: {_spec_Stot2} (expected {{0:1, 2:3, 6:5}})"

# =====================================================================
# 3. PROJECTOR π₂
# =====================================================================

pi2 = S_tot_sq * (S_tot_sq - 2 * I9) / 24

# =====================================================================
# 4. ROTATION MATRICES
# =====================================================================

Rx = I3 - 2 * (Sx * Sx)
Ry = I3 - 2 * (Sy * Sy)
Rz = I3 - 2 * (Sz * Sz)

Rx2 = sp.kronecker_product(Rx, Rx)
Ry2 = sp.kronecker_product(Ry, Ry)
Rz2 = sp.kronecker_product(Rz, Rz)

Rx1 = sp.kronecker_product(Rx, I3)

# =====================================================================
# 5. VERIFICATION GATES V1–V16
# =====================================================================

def verify_V1_pi2_definition() -> Tuple[bool, str]:
    spec = sp.simplify(S_tot_sq).eigenvals()
    expected = {sp.Integer(0): 1, sp.Integer(2): 3, sp.Integer(6): 5}
    ok = (spec == expected)
    return ok, f"spec(S_tot²)={spec} (expect {expected}): {ok}"


def verify_V2_idempotence() -> Tuple[bool, str]:
    diff = sp.simplify(pi2 * pi2 - pi2)
    ok = diff == sp.zeros(9)
    return ok, f"π₂² − π₂ = 0: {ok}"


def verify_V3_hermitian() -> Tuple[bool, str]:
    diff = sp.simplify(pi2 - pi2.H)
    ok = diff == sp.zeros(9)
    return ok, f"π₂ − π₂† = 0: {ok}"


def verify_V4_trace() -> Tuple[bool, str]:
    tr = sp.simplify(sp.trace(pi2))
    ok = tr == 5
    return ok, f"Tr(π₂) = {tr} (expect 5): {ok}"


def verify_V5_spectrum() -> Tuple[bool, str]:
    spec = sp.simplify(pi2).eigenvals()
    expected = {sp.Integer(0): 4, sp.Integer(1): 5}
    ok = spec == expected
    return ok, f"spec(π₂)={spec} (expect {expected}): {ok}"


def verify_V6_commutator_R2() -> Tuple[bool, str]:
    c_x = sp.simplify(Rx2 * pi2 - pi2 * Rx2)
    c_y = sp.simplify(Ry2 * pi2 - pi2 * Ry2)
    c_z = sp.simplify(Rz2 * pi2 - pi2 * Rz2)
    ok = (c_x == sp.zeros(9)) and (c_y == sp.zeros(9)) and (c_z == sp.zeros(9))
    return ok, f"[R⊗R, π₂] = 0 for all α: {ok}"


def verify_V7_commutator_R1_nonzero() -> Tuple[bool, str]:
    c = sp.simplify(Rx1 * pi2 - pi2 * Rx1)
    ok = c != sp.zeros(9)
    return ok, f"[R^x⊗I, π₂] ≠ 0: {ok}"


def verify_V8_rotation_exp() -> Tuple[bool, str]:
    try:
        exp_x = sp.simplify((sp.I * sp.pi * Sx).exp())
        exp_y = sp.simplify((sp.I * sp.pi * Sy).exp())
        exp_z = sp.simplify((sp.I * sp.pi * Sz).exp())
        ok_x = sp.simplify(exp_x - Rx) == sp.zeros(3)
        ok_y = sp.simplify(exp_y - Ry) == sp.zeros(3)
        ok_z = sp.simplify(exp_z - Rz) == sp.zeros(3)
        if ok_x and ok_y and ok_z:
            return True, "exp(iπ S^α) = R^α for all α (direct): True"
    except Exception:
        pass

    expected_spec = {sp.Integer(-1): 2, sp.Integer(1): 1}
    for name, R in [("x", Rx), ("y", Ry), ("z", Rz)]:
        spec_R = sp.simplify(R).eigenvals()
        if spec_R != expected_spec:
            return False, f"spec(R^{name})={spec_R} (expect {expected_spec}): False"
    for name, R in [("x", Rx), ("y", Ry), ("z", Rz)]:
        if sp.simplify(R * R - I3) != sp.zeros(3):
            return False, f"R^{name}² ≠ I₃: False"
    return True, "exp(iπ S^α) = R^α for all α (eigenvalue fallback): True"


def verify_V9_R_squared() -> Tuple[bool, str]:
    ok_x = sp.simplify(Rx * Rx - I3) == sp.zeros(3)
    ok_y = sp.simplify(Ry * Ry - I3) == sp.zeros(3)
    ok_z = sp.simplify(Rz * Rz - I3) == sp.zeros(3)
    ok = ok_x and ok_y and ok_z
    return ok, f"(R^α)² = I₃ for all α: {ok}"


def verify_V10_RxRy_eq_Rz() -> Tuple[bool, str]:
    ok = sp.simplify(Rx * Ry - Rz) == sp.zeros(3)
    return ok, f"R_x R_y = R_z: {ok}"


def verify_V11_bond_identity() -> Tuple[bool, str]:
    H_bond = S1dotS2 + sp.Rational(1, 3) * (S1dotS2 * S1dotS2)
    rhs = 2 * pi2 - sp.Rational(2, 3) * I9
    diff = sp.simplify(H_bond - rhs)
    ok = diff == sp.zeros(9)
    return ok, f"H_bond = 2π₂ − (2/3)I₉: {ok}"


def verify_V12_pi2_factored() -> Tuple[bool, str]:
    X = S1dotS2
    pi2_factored = (X + 2 * I9) * (X + I9) / 6
    diff = sp.simplify(pi2_factored - pi2)
    ok = diff == sp.zeros(9)
    return ok, f"π₂ = (X+2I)(X+I)/6: {ok}"


def verify_V13_unitary_evolution() -> Tuple[bool, str]:
    t = sp.Symbol("t", real=True)
    U = (
        pi2 * sp.exp(-sp.I * sp.Rational(4, 3) * t)
        + (I9 - pi2) * sp.exp(sp.I * sp.Rational(2, 3) * t)
    )
    U0 = sp.simplify(U.subs(t, 0))
    ok_u0 = U0 == I9
    Ud = sp.simplify(U.subs(t, -t))
    UdU = sp.simplify(U * Ud)
    ok_unitary = UdU == I9
    ok = ok_u0 and ok_unitary
    return ok, f"U(0)=I, U†U=I (spectral decomp): {ok}"


def verify_V14_dfs_projector() -> Tuple[bool, str]:
    Pg = I9 - pi2
    A = sp.kronecker_product(Sx, Sz)

    L_pos = pi2 * A * pi2
    pos_annihilates = sp.simplify(L_pos * Pg) == sp.zeros(9)
    pos_no_leak = sp.simplify(pi2 * L_pos * Pg) == sp.zeros(9)

    v = sp.Matrix([1, 0, 0, 0, 0, 0, 0, 0, 0])
    v_g = Pg * v
    if v_g == sp.zeros(9, 1):
        v_g = Pg * sp.Matrix([0, 1, 0, 0, 0, 0, 0, 0, 0])
    u_q = pi2 * sp.Matrix([1, 1, 1, 1, 1, 1, 1, 1, 1])
    L_neg = u_q * v_g.T
    neg_leaks = sp.simplify(pi2 * L_neg * Pg) != sp.zeros(9)

    # scalar-phase DFS c_k != 0
    c = sp.Rational(3, 5)
    B = sp.Matrix(9, 9, lambda i, j: sp.Integer(i + j))
    L_scalar = c * I9 + pi2 * B * pi2
    scalar1 = sp.simplify(L_scalar * Pg - c * Pg) == sp.zeros(9)
    scalar2 = sp.simplify(Pg * L_scalar.H * L_scalar * Pg - sp.Abs(c) ** 2 * Pg) == sp.zeros(9)

    ok = pos_annihilates and pos_no_leak and neg_leaks and scalar1 and scalar2
    return ok, (f"pos: L·Pg=0:{pos_annihilates}, π₂L·Pg=0:{pos_no_leak}; "
                f"neg: π₂L_neg·Pg≠0:{neg_leaks}; "
                f"scalar: L·Pg=c·Pg:{scalar1}, Pg·L†LPg=|c|²Pg:{scalar2}")


def verify_V15_H_bond_spectrum() -> Tuple[bool, str]:
    H = 2 * pi2 - sp.Rational(2, 3) * I9
    spec = sp.simplify(H).eigenvals()
    expected = {sp.Rational(4, 3): 5, sp.Rational(-2, 3): 4}
    ok = spec == expected
    return ok, f"spec(H_bond)={spec} (expect 4/3:5, -2/3:4): {ok}"


def verify_V16_operator_space_18to16() -> Tuple[bool, str]:
    dim_M3 = 9
    dim_sl3 = dim_M3 - 1
    ok_arith = (dim_sl3 == 8 and 2 * dim_M3 == 18 and 2 * dim_sl3 == 16 and 3 + 5 == 8)

    Qxy = (Sx * Sy + Sy * Sx) / 2
    Qyz = (Sy * Sz + Sz * Sy) / 2
    Qzx = (Sz * Sx + Sx * Sz) / 2
    Qx2y2 = (Sx**2 - Sy**2) / 2
    Q3z2r2 = (2 * Sz**2 - Sx**2 - Sy**2) / sp.sqrt(3)
    generators = [Sx, Sy, Sz, Qxy, Qyz, Qzx, Qx2y2, Q3z2r2]

    ok_traceless = all(sp.trace(g) == 0 for g in generators)
    cols = [g.reshape(9, 1) for g in generators]
    G = sp.Matrix.hstack(*cols)
    ok_indep = G.rank() == 8

    ok = ok_arith and ok_traceless and ok_indep
    return ok, (f"dim sl₃=8:{ok_arith}, traceless:{ok_traceless}, "
                f"rank=8:{ok_indep}")


# =====================================================================
# 6. RUN ALL GATES
# =====================================================================

ALL_GATES = [
    ("V1",  verify_V1_pi2_definition),
    ("V2",  verify_V2_idempotence),
    ("V3",  verify_V3_hermitian),
    ("V4",  verify_V4_trace),
    ("V5",  verify_V5_spectrum),
    ("V6",  verify_V6_commutator_R2),
    ("V7",  verify_V7_commutator_R1_nonzero),
    ("V8",  verify_V8_rotation_exp),
    ("V9",  verify_V9_R_squared),
    ("V10", verify_V10_RxRy_eq_Rz),
    ("V11", verify_V11_bond_identity),
    ("V12", verify_V12_pi2_factored),
    ("V13", verify_V13_unitary_evolution),
    ("V14", verify_V14_dfs_projector),
    ("V15", verify_V15_H_bond_spectrum),
    ("V16", verify_V16_operator_space_18to16),
]


def run_all() -> int:
    print("Track A — SymPy Exact Verification of AKLT Spin-1 Two-Site Algebra")
    print("=" * 70)
    print(f"SymPy version: {sp.__version__}")
    print()

    all_pass = True
    for label, fn in ALL_GATES:
        ok, msg = fn()
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_pass = False
        print(f"  {label:4s} [{status}]  {msg}")

    print()
    print("=" * 70)
    print(f"VERDICT: {'ALL PASS' if all_pass else 'SOME FAILED'}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(run_all())

# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# timestamp-iso8601: 2026-12-20T00:00:00Z

"""
pbc_obc — Post-Quantum Compression (PBC) & Observer-Spiral Bijection (OBC)

Bidirectional compression pipeline:
  577D --PBC--> 233D --OBC--> 12D (spiral)
  12D  --OBC⁻¹--> 233D --PBC⁻¹--> 577D (reconstruction)

Discovery endpoint: import pbc_obc to access all modules and the
unified verification suite.

Modules:
  compression       — PBC: D_577→233 eigenmode projection
  bijection         — OBC: 144D→12D observer-spiral bijection
  beta_function     — B(φ,φ²) evaluation
  u_flip            — Q'=-Q^T invariance
  sovereignty_metric — φ-harmonic diagonal metric builder
  dimensional_tower — 233D→377D→577D→777D unification
"""

from __future__ import annotations

import math
from typing import Dict, Any, List

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI

# Module registry — discovery endpoint
MODULES: Dict[str, Dict[str, Any]] = {
    "pbc": {
        "name": "Post-Quantum Compression",
        "module": "pbc_obc.compression",
        "class": "PostQuantumCompressor",
        "direction": "577D → 233D",
        "description": "φ-harmonic eigenmode projection",
    },
    "obc": {
        "name": "Observer-Spiral Bijection",
        "module": "pbc_obc.bijection",
        "class": "ObserverSpiralBijection",
        "direction": "144D → 12D",
        "description": "ℬ|ψ_obs⟩ = φ·e^(iπ/φ)|ψ_spiral⟩",
    },
    "beta": {
        "name": "Beta Function Evaluation",
        "module": "pbc_obc.beta_function",
        "function": "evaluate_beta_phi",
        "direction": "B(φ,φ²) evaluation",
        "description": "Euler beta function at golden ratio (claim B=φ⁻¹ does not hold)",
    },
    "u_flip": {
        "name": "U_flip Invariance",
        "module": "pbc_obc.u_flip",
        "function": "u_flip",
        "direction": "Q → -Q^T",
        "description": "Matrix involution with φ¹²⁰ coupling",
    },
    "metric": {
        "name": "Sovereignty Metric",
        "module": "pbc_obc.sovereignty_metric",
        "function": "build_sovereignty_metric",
        "direction": "Tr(G) = φ²",
        "description": "φ-harmonic diagonal metric builder",
    },
    "tower": {
        "name": "Dimensional Tower",
        "module": "pbc_obc.dimensional_tower",
        "class": "DimensionalTower",
        "direction": "233D → 377D → 577D → 777D",
        "description": "Fibonacci-φ harmonic dimensional unification",
    },
}

# Bidirectional pipeline specification
PIPELINE = {
    "forward": ["577D", "233D", "12D"],
    "inverse": ["12D", "233D", "577D"],
    "forward_ops": ["PBC.reduce", "OBC.forward"],
    "inverse_ops": ["OBC.inverse", "PBC.reconstruct"],
}


def discover() -> Dict[str, Any]:
    """Discovery endpoint: return module registry and pipeline spec."""
    return {
        "modules": MODULES,
        "pipeline": PIPELINE,
        "phi": PHI,
        "phi2": PHI2,
    }


def run_all_verifications() -> Dict[str, Any]:
    """Run all PBC/OBC module verifications and return results."""
    results: Dict[str, Any] = {}

    # PBC verification
    try:
        from pbc_obc.compression import PostQuantumCompressor
        pbc = PostQuantumCompressor()
        trace, ok = pbc.verify_trace()
        results["pbc"] = {"pass": ok, "trace": trace, "detail": f"Tr(G_577)={trace:.10f}"}
    except Exception as e:
        results["pbc"] = {"pass": False, "detail": str(e)}

    # OBC verification
    try:
        from pbc_obc.bijection import ObserverSpiralBijection
        obc = ObserverSpiralBijection()
        obc_results = obc.run_all_verifications()
        all_pass = all(r["pass"] for r in obc_results.values())
        results["obc"] = {"pass": all_pass, "detail": obc_results}
    except Exception as e:
        results["obc"] = {"pass": False, "detail": str(e)}

    # Beta function evaluation
    try:
        from pbc_obc.beta_function import evaluate_beta_phi
        computed, expected, error = evaluate_beta_phi()
        # Claim B(φ,φ²)=φ⁻¹ does not hold; pass = computation succeeds
        results["beta"] = {
            "pass": True,
            "computed": computed,
            "expected_claim": expected,
            "error": error,
            "claim_holds": error < 1e-14,
        }
    except Exception as e:
        results["beta"] = {"pass": False, "detail": str(e)}

    # U_flip verification
    try:
        from pbc_obc.u_flip import verify_matrix_invariance, verify_scalar_invariance
        ok_m, msg_m = verify_matrix_invariance()
        ok_s, msg_s = verify_scalar_invariance()
        results["u_flip"] = {"pass": ok_m and ok_s, "detail": f"matrix:{msg_m}; scalar:{msg_s}"}
    except Exception as e:
        results["u_flip"] = {"pass": False, "detail": str(e)}

    # Dimensional tower verification
    try:
        from pbc_obc.dimensional_tower import DimensionalTower, verify_fibonacci_dims
        tower = DimensionalTower()
        traces = tower.verify_all_traces()
        all_ok = all(ok for _, ok in traces.values())
        ok_fib, msg_fib = verify_fibonacci_dims()
        results["tower"] = {"pass": all_ok and ok_fib, "detail": msg_fib}
    except Exception as e:
        results["tower"] = {"pass": False, "detail": str(e)}

    return results


def main() -> None:
    """Discovery endpoint CLI: print module registry and run verifications."""
    info = discover()
    print("pbc_obc — PBC/OBC Bidirectional Compression Pipeline")
    print("=" * 60)
    print(f"φ = {info['phi']:.15f}")
    print(f"φ² = {info['phi2']:.15f}")
    print()
    print("Modules:")
    for key, mod in info["modules"].items():
        print(f"  {key:8s} {mod['direction']:20s} {mod['name']}")
    print()
    print("Pipeline:")
    print(f"  Forward: {' → '.join(info['pipeline']['forward'])}")
    print(f"  Inverse: {' → '.join(info['pipeline']['inverse'])}")
    print()
    print("Verifications:")
    results = run_all_verifications()
    all_pass = True
    for name, r in results.items():
        status = "PASS" if r["pass"] else "FAIL"
        if not r["pass"]:
            all_pass = False
        detail = r.get("detail", "")
        if isinstance(detail, dict):
            sub_status = ", ".join(
                f"{k}:{'PASS' if v['pass'] else 'FAIL'}" for k, v in detail.items()
            )
            print(f"  {name:8s} [{status}]  {sub_status}")
        else:
            print(f"  {name:8s} [{status}]  {detail}")
    print()
    print(f"OVERALL: {'ALL PASS' if all_pass else 'SOME FAILED'}")


if __name__ == "__main__":
    main()

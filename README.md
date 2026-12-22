# AxiomicCoreness/hello_world.py — sovereign_engine_V5

![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23378305.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

Developed by Clarke Yoursa Tee, AxiomicCoreness is a public MIT-licensed sovereign computational engine for φ-harmonic ledger verification. It features a Dual ASGI control plane (FastAPI + Pydantic), a Java 17 simulation sidecar, and runtime verification gates that enforce the dark-state invariant λ₂ = 1.TRACK_RULES = [
    ("Track C — Ledger (append-only, frozen)",
     lambda p: p.startswith(("ledger/", "ledger.v2/")) or p in {"ledger_index.jsonl", "ledger.chain.jsonl"}),
    ("Track A-1 — Exact algebra (SymPy / Lean)",
     lambda p: p.startswith(("docs/math_origin", "docs/aklt_pi2", "docs/aklt_research_notes",
                             "docs/aklt_qiskit_assembly", "docs/universal_constant_network",
                             "docs/combined_workflow", "docs/track_a_mathematical_locks",
                             "beacons/", "docs/temporal/"))
               or p in {"track_a_sympy_verify.py", "track_a_v12_v15_dfs_revival.sha3.json",
                        "lakefile.lean", "aklt_invariants.py"}),
    ("Track A-2 — Symbolic / forge records",
     lambda p: p.startswith(("docs/i_ching_number_map", "docs/selene_atlas_transformation",
                             "docs/galactic_cluster_symbolic"))
               or p == "fact_check_i_ching_number_map.py"),
    ("Track B — Runtime / scripts / tests",
     lambda p: p.startswith(("scripts/", "tools/", "tests/", "multibody_simulator/"))
               or p in {"l1_coherence_four_track.py", "sovereign_engine.py", "port380_mcp.py",
                        "verify_repo.py", "sovereign_spool.py", "uprho_envelope.py"}),
    ("CI / workflows", lambda p: p.startswith(".github/")),
    ("Java sidecar / build",
     lambda p: p.startswith(("src/main/java/", "src/test/java/"))
               or p in {"pom.xml", "scripts/build.sh", "scripts/run-simulation.sh"}),
    ("Docs / provenance / packaging",
     lambda p: p.startswith(("docs/", ".reuse/", "LICENSES/"))
               or p in {"LICENSE", "CITATION.cff", ".zenodo.json", "SHA256SUMS",
                        "requirements.txt", ".gitattributes", ".gitignore", "README.md"}),
]

**Keywords:** sovereign-engine, fastapi, pydantic, asgi, fastmcp, ledger-verification, zenodo-archive, reproducible-research, python, mit-license

## Layout

The repository is built around `sovereign/engine.py` — the full sovereign engine (options 0-60, seal handler, φ-predictor daemon, witness storage, HTTP server). Every other module wires against it.

```text
AxiomicCoreness/
├── sovereign/
│   ├── engine.py                 scripts/ml_sovereign_core.py
│   ├── kernel.py                 adjudication kernel (wired_kernel) K1–K7
│   ├── octonion_table.py         Fano-plane octonion multiplication
│   ├── phi_mod_mean.py           φ recomputed from x² − x − 1 = 0
│   ├── aklt_e2e.py               AKLT invariant gates G1–G10
│   └── __init__.py
│
├── quantum/
│   ├── cdp_convergence/          CDP convergence package (WebSocket gate, OAuth2)
│   ├── cordis_bridge/            Cordis bridge package
│   └── ...
│
├── pbc_obc/                      PBC/OBC bidirectional compression pipeline
│   ├── __init__.py               discovery endpoint, MODULES, PIPELINE, main()
│   ├── compression.py            PBC 577D → 233D (numpy)
│   ├── bijection.py              OBC 144D → 12D (numpy)
│   ├── beta_function.py          B(φ, φ²) evaluation
│   ├── u_flip.py                 Q' = -Q^T involution + scalar invariance
│   ├── sovereignty_metric.py     Tr(G) = φ² metric builder
│   ├── dimensional_tower.py      233D → 377D → 577D → 777D
│   └── chi_tunneling.py          gate 7100 χ-tunneling (mpmath) — additive 8th
│
├── app/                          FastAPI service (app.main:app, port 8000)
├── port380_mcp.py                /health(z), /status, /gate, X-Garden-Secret,
│                                 /pulse, /mcp/tool, /status/internal
├── .container/                   stdlib container app + supervisor (port 380)
│   └── mtls_reach.sh             487 lines, MIT
│
├── src/main/java/com/fruitfly/brain/
│   ├── SovereignMain.java
│   ├── SovereignConstants.java
│   ├── WarriorQuadratic.java     x² − x − 1 = 0
│   ├── LIFRK4.java
│   ├── Connectome.java
│   └── ...
├── src/test/java/com/fruitfly/brain/
│   ├── WarriorQuadraticTest.java
│   ├── KaTeXMacroSetTest.java
│   └── ...
│
├── scripts/
│   ├── build.sh                  Maven jar build
│   ├── run-simulation.sh         run Sovereign Brain jar
│   ├── lint.sh                   one-surface lint gate
│   ├── link_core.sh              symlink .container/ at sovereign engine
│   ├── sovereign_shell_merge.py  (pythonIDE/ in tests; scripts/ also accepted)
│   └── ...
│
├── tests/
│   ├── test_ledger_unison.py
│   ├── test_sovereign_shell_merge.py
│   ├── test_l1_coherence_four_track.py
│   ├── test_track_a_sympy_verify.py
│   └── ...
│
├── workflows/                    CI + deploy, AKLT e2e
├── .github/workflows/
│   ├── ledger-unison.yml
│   ├── python-package.yml
│   ├── prebuild-gates.yml
│   ├── verify.yml
│   └── ...
│
├── docs/
│   ├── math_origin.md            Track A Addendum C (C.1–C.10)
│   ├── temporal/
│   │   ├── locked_value_summary.md
│   │   ├── dfs_condition.md
│   │   ├── aklt_bond_hamiltonian.md
│   │   ├── transfer_matrix.md
│   │   ├── phi_frequency_ladder.md
│   │   ├── pi_rotation_group.md
│   │   ├── christoffel_curvature.md
│   │   └── ts_dynamic.md
│   ├── universal_constant_network.mmd
│   ├── i_ching_number_map.md
│   ├── aklt_qiskit_assembly.md
│   ├── track_a_mathematical_locks.md
│   ├── galactic_cluster_symbolic.mmd
│   └── ...
│
├── ledger/                       v1 entries (YAML, numbered stems)
├── ledger.v2/                    v2 entries (9315–9323, seals 745a3c47…, 0f06279b…, d04ccbfc…)
├── tools/
│   ├── ledger_seal.py            regime_a, regime_b, regime_s, verify_entry
│   ├── ledger_index.py           --root . --check
│   ├── ledger_chore_finalize.py  --root .
│   ├── cangjie-filter            clean/smudge (syntax-check; cjc)
│   └── ...
│
├── track_a_sympy_verify.py       V1–V16 exact SymPy verification
├── fact_check_i_ching_number_map.py
├── l1_coherence_four_track.py    H₁₄₄ = H₉ ⊗ H₁₆, C_ℓ₁ = T1+T2+T3+T4
├── uprho_envelope.py             hash-chained AES-256-GCM provenance envelope
├── verify_repo.py                fail-closed repo verification
├── .github/scripts/verify_ledger.py
├── .reuse/dep5
├── LICENSES/LicenseRef-Clarke-Yoursa-Tee.txt
├── pom.xml                       Maven build for Java sidecar
├── requirements.txt              full dependency list (pyyaml, pytest, sympy,
│                                 numpy, mpmath, cryptography)
├── .gitattributes                ledger overrides last (byte-exact, -text -diff)
├── .gitignore                    temp patterns; tracked ledger YAML not ignored
├── SHA256SUMS
├── .zenodo.json
└── LICENSE

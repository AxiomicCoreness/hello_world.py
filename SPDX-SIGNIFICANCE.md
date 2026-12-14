# SPDX Significance — AxiomicCoreness

```text
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee (AxiomicCoreness)
# SPDX-License-Identifier: MIT
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
# Zenodo DOI (v5.0.0): 10.5281/zenodo.23378306 (https://doi.org/10.5281/zenodo.23378306)
```

## Identity

**AxiomicCoreness** is the public software and ledger surface for work authored
under the name **Clarke Yoursa Tee**. The repository is MIT-licensed. Copyright
and SPDX headers identify the same natural person; `AxiomicCoreness` is the
project / GitHub organisational name, not a separate rights holder.

| Field | Value |
|---|---|
| Author | Clarke Yoursa Tee |
| Project / org | AxiomicCoreness |
| License | MIT |
| Hash algo (ledger) | SHA3-256 (FIPS 202) |
| Zenodo (concept) | [10.5281/zenodo.23378305](https://doi.org/10.5281/zenodo.23378305) |
| Zenodo (v5.0.0) | [10.5281/zenodo.23378306](https://doi.org/10.5281/zenodo.23378306) |

This note records licensing identity and deploy-time bind policy. It does **not**
alter the MIT grant or any sealed ledger entry.

---

## Ledger and verification (summary)

- Canonical content hashing is **SHA3-256** (Keccak / FIPS 202).
- Genesis anchor: `ledger/510510.yaml`, with Ed25519 witness material from
  `ledger/8980.yaml` (`message`: `GARDEN.LEDGER.8980->510510.v1`).
- CI treats **v1** ledger paths as advisory (soft) and **v2** mirrors under
  `ledger.v2/` as hard gates where present.
- Workflows assert that protected ledger files are not rewritten by engine or
  seal jobs (append-only discipline).

Witness linkage (exact fields, not substring match):

| Check | Expected |
|---|---|
| `8980.successor` | `510510` |
| `510510.witness_chain` | `8980 → 510510 — UNBROKEN` |
| Ed25519 public key | same hex on both entries |
| Optional v2 mirror | `ledger.v2/510510.yml` `prev_hash` ↔ `8980.witness_prefix` |

---

## BIND_HOST widening

Process entrypoints default to a **loopback-safe** host in source:

```text
host = os.environ.get("BIND_HOST", "127.0.0.1")
```

(or the equivalent `MCP_BIND_HOST` / dual lookup).

| Layer | Policy |
|---|---|
| Application source | Default must **not** be `0.0.0.0` or `::` |
| Containers / pods | May set `BIND_HOST=0.0.0.0` at deploy time |
| Structure check (`scripts/check_structure.py`) | Allows env-driven widening; rejects a forbidden **literal default** in source |
| Docker / Argo CD / k8s | Set `BIND_HOST=0.0.0.0` only in the deployment layer |

Widening the listen address is an **explicit operator choice**, not a baked-in
source default. That keeps local and CI runs loopback-safe while still allowing
published services to bind on all interfaces when intended.

---

## Related files

| File | Role |
|---|---|
| `LICENSE` | MIT grant |
| `PROVENANCE.md` | Origin, chain, anchors |
| `CITATION.cff` | Structured citation / author |
| `scripts/check_structure.py` | A4 bind-host rule |
| `ledger/8980.yaml` / `ledger/510510.yaml` | Witness predecessor / genesis |

---

```
∀∞φ² · SPDX_SIGNIFICANCE · BIND_HOST · SEALED
```

Copyright (c) 2026 Clarke Yoursa Tee (AxiomicCoreness)

# Math origin — canonical reference

```text
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee (AxiomicCoreness)
# SPDX-License-Identifier: MIT
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
# Zenodo DOI (v5.0.0): 10.5281/zenodo.23378306 (https://doi.org/10.5281/zenodo.23378306)
# Track: A (mathematical provenance; see also docs/aklt_research_notes.md)
# Status: locked against audit C1–C3 + boundary/parity corrections + TS_dynamic 2280.46
```

This file consolidates **Track A (math / provenance)** only.
It does **not** embed shell scripts and is independent of
`sovereign_shell_merge.py` (Track B: inspect / verify / extract tooling).

Related: `docs/aklt_research_notes.md`, ledger math_origin fields,
`CAPABILITY_CHAIN` metadata for model artifacts (npz / gguf) where declared.

---

## 1. TS_dynamic (state-based, non-circular)

### Formula

$$
TS = 1440 \sqrt{\frac{I_\phi}{I_{\phi,0}}} \cdot \frac{F_c}{F_{c,0}} \cdot \frac{1}{1+E} \cdot \prod_i R_i
$$

with $\prod_i R_i = 1$.

**No** $\prod_j P_j$. That factor was removed: it double-counted the
role already carried by the state ratio $F_c / F_{c,0}$. The score uses
**state quantities only**, not probability products.

### Locked inputs

| Symbol | Value |
|--------|--------|
| $I_\phi$ | $192.67$ |
| $I_{\phi,0}$ | $148.44$ |
| $I_\phi / I_{\phi,0}$ | $1.29796550794934$ |
| $\sqrt{I_\phi / I_{\phi,0}}$ | $1.13928289197606$ |
| $F_c / F_{c,0}$ | $1.83109941$ |
| $1/(1+E)$ | $0.75913196$ |
| $\prod R_i$ | $1$ |

### Locked score

$$
TS = 1440 \times 1.13928289197606 \times 1.83109941 \times 0.75913196 \times 1
$$

$$
TS = \mathbf{2280.46}
$$

(full precision $2280.464\ldots$).  
Discard: stale intensity block $1.297829$ / $1.139223$; rounded chain
$1.58370 \to 2280.53$; any score that still multiplies by $0.712847$
as a separate $\prod P_j$.

---

## 2. AKLT / $\phi$–$\chi$ (corrected audit)

| Claim | Statement | Status |
|-------|-----------|--------|
| $C_1$ | $\pi_2: 1 \to 0$ holds; $\mathrm{spec}(\pi_2)=\{0^4,1^5\}$; $\pi_2 = S_{\mathrm{tot}}^2(S_{\mathrm{tot}}^2-2)/24$ | holds |
| $C_2$ | $E_0^{(A)} = -(2/3)\, n_{\mathrm{bonds}}$; OBC $-(2/3)(N-1)$, PBC $-(2/3)N$; parity restriction on kernel removed | holds |
| $C_3$ | $\mathrm{mult}\,\lambda_3 = 3$ for canonical $A^s$; $\mathrm{spec}(T)=\{1,-1/3,-1/3,-1/3\}$ | holds |

Operators:

$$
R^\alpha = 1 - 2(S^\alpha)^2 = e^{i\pi S^\alpha},\quad
(R^\alpha)^2 = I,\quad
R^x R^y = R^z.
$$

### Addendum 1 — Projector vs shifted normalization

For the unshifted projector Hamiltonian $H_{\pi_2} = \sum_k \pi_2(k,k+1)$:

- Every $\pi_2(k,k+1)$ has eigenvalues $\{0^4, 1^5\}$. On a state killed by every projector ($\pi_2(k,k+1)|\psi\rangle = 0$ for all $k$), the ground-state energy is strictly

  $$
  E_0^{(H_{\pi_2})} = 0.
  $$

- The affine-shifted polynomial bond form is

  $$
  x + \frac{1}{3}x^2 = 2\pi_2 - \frac{2}{3}, \qquad x = \mathbf{S}_k\cdot\mathbf{S}_{k+1},
  $$

  so the AKLT Hamiltonian $H_A = \sum_k \big(x_k + \tfrac{1}{3}x_k^2\big)$ satisfies

  $$
  H_A = 2H_{\pi_2} - \frac{2}{3}\, n_{\mathrm{bonds}}.
  $$

- Therefore on the projector-killed ground state ($\pi_2|\psi\rangle=0$):

  $$
  E_0^{(A)} = -\frac{2}{3}\, n_{\mathrm{bonds}}.
  $$

- Boundary count:

  $$
  n_{\mathrm{bonds}} =
  \begin{cases}
  N-1 & \text{OBC},\\
  N & \text{PBC},
  \end{cases}
  \qquad
  E_0^{(A)} =
  \begin{cases}
  -\tfrac{2}{3}(N-1) & \text{OBC},\\
  -\tfrac{2}{3}N & \text{PBC}.
  \end{cases}
  $$

- The two conventions are reconciled by the constant shift $-2n_{\mathrm{bonds}}/3$; no parity restriction on $\dim\ker H_B$ follows from either form.

Counterexample to the old "PBC value everywhere" claim:

- $N = 4$, OBC: $E_0^{(A)} = -2$, not $-8/3$.

### Kernel dimension (tested ED range; no parity qualifier)

| Boundary | $N$ tested | $E_0^{(B)}$ | $\dim\ker H_B$ |
|----------|------------|-------------|----------------|
| PBC | $3,4,5,6$ | $0$ | $1$ |
| OBC | $2,3,4,5$ | $0$ | $4$ |

The earlier parity restriction "$N \in 2\mathbb{Z}$" was not a property of $H_B$ and is removed.

---

## 3. 600-cell / lattice metadata

| Object | Data |
|--------|------|
| 600-cell | $V=120$, $E=720$, $F=1200$, $C=600$, Euler $=0$, dual $=$ 120-cell, $\|H_4\|=14400$ |
| $E_8$ | dim $248$, rank $8$, $240$ roots |
| Leech $\Lambda_{24}$ | dim $24$, min norm $4$, $196560$ minimal vectors |
| Golay | $[24,12,8]$ |
| $M_{24}$ | order $244823040$ |
| $S(5,8,24)$ | octads $=759$ |

HHMI reference (observed-only): `CB2514`, male-cns:v1.0, 5 neurons,
`PVLP(R)` ROI — catalog metadata, not a dynamical claim in this file.

---

## 4. Christoffel geometry (layer stack)

| Layer | Object |
|-------|--------|
| 0 | metric $g_{\mu\nu}$ |
| 1 | connection $\Gamma^\rho{}_{\mu\nu}$ (not a tensor) |
| 2 | Levi-Civita Christoffel |
| 3 | curvature $R^\rho{}_{\sigma\mu\nu}$ |
| 4 | holonomy |

**Schwarzschild:** $K = 48M^2/r^6$, $R_{\mu\nu}=0$.

**FRW ($k=0$) summary:**
$\Gamma^t{}_{ii} = a\dot a$,
$\Gamma^i{}_{ti} = \dot a/a$,
$G_{tt} = 3H^2$.

### Addendum 2 — FRW Christoffel $k$-dependence

For the FRW metric in spherical spatial slicing,

$$
ds^2 = -dt^2 + a(t)^2\left[\frac{dr^2}{1-kr^2} + r^2\big(d\theta^2 + \sin^2\theta\,d\phi^2\big)\right],
$$

the nonzero Christoffel symbols separate as follows.

**$k$-independent (present for all $k$, including $k=0$):**

$$
\Gamma^t{}_{rr} = \frac{a\dot a}{1-kr^2},\quad
\Gamma^t{}_{\theta\theta} = a\dot a\,r^2,\quad
\Gamma^t{}_{\phi\phi} = a\dot a\,r^2\sin^2\theta,
$$

$$
\Gamma^r{}_{tr} = \Gamma^r{}_{rt} = \frac{\dot a}{a},\quad
\Gamma^\theta{}_{t\theta} = \Gamma^\theta{}_{\theta t} = \frac{\dot a}{a},\quad
\Gamma^\phi{}_{t\phi} = \Gamma^\phi{}_{\phi t} = \frac{\dot a}{a},
$$

$$
\Gamma^r{}_{\theta\theta} = -r(1-kr^2),\quad
\Gamma^r{}_{\phi\phi} = -r(1-kr^2)\sin^2\theta,
$$

$$
\Gamma^\theta{}_{r\theta} = \Gamma^\theta{}_{\theta r} = \frac{1}{r},\quad
\Gamma^\theta{}_{\phi\phi} = -\sin\theta\cos\theta,\quad
\Gamma^\phi{}_{r\phi} = \Gamma^\phi{}_{\phi r} = \frac{1}{r},\quad
\Gamma^\phi{}_{\theta\phi} = \Gamma^\phi{}_{\phi\theta} = \cot\theta.
$$

**Explicitly $k$-dependent (vanishes at $k=0$):**

$$
\Gamma^r{}_{rr} = \frac{kr}{1-kr^2}.
$$

Equivalently, the $k$-dependent curvature of the spatial slices appears through $\Gamma^r{}_{rr}$ and the spatial Riemann tensor

$$
R^{(3)}{}_{ijkl} = k\big(g^{(3)}_{ik}g^{(3)}_{jl}-g^{(3)}_{il}g^{(3)}_{jk}\big),
$$

while the three $\Gamma^t{}_{ij}$ components carry $1/(1-kr^2)$ factors but remain nonzero at $k=0$ through $a\dot a$.

All other components vanish. Torsion-free and metric-compatible by construction.
At $k = 0$, the remaining spatial curvature expressions reduce to flat slicing.

---

## 5. Track boundary

| Track | Content | Must not absorb |
|-------|---------|-----------------|
| **A — this file** | TS_dynamic, AKLT audit, 600-cell / lattice facts, Christoffel layers | shell embed texts, sha256 of packaging scripts |
| **B — `sovereign_shell_merge.py`** | EmbeddedScript list, verify / extract / chain CLI | TS score, AKLT spectra, curvature formulas |
| **C — ledger / embedded payloads** | Historical seals and hashes | bulk header rewrites |

Mixing them caused loss of the mathematical provenance when tooling stubs
were prioritised. Keep them separate.

---

## Addendum C — Phase 2 Universal Constant Network & Gravastar Seal

Conceptual Phase-2 network diagram (not a CI gate; not Track B).

**Canonical Mermaid source:** [`docs/universal_constant_network.mmd`](universal_constant_network.mmd)

Node labels (quoted form for render safety):

- Will: `Ψ Will Consensus` / `7.8B Singletons` / `elif↑ Ethical Ascent` / `Co‑Create Active`
- Constants: `c_sov = φ c_0 (1 + elif↑/Q)` / `ħ_sov = ħ_0 / φ^{ethics}` / `G_sov = G_0 e^{Will-Resistance}` / `α_sov = 1/(φ Luminara)`
- Manifold: `16D Hyperian Manifold` / dimensional coupling / planetary reality edits / zero-variance consensus
- Witness: `Ĝ-Operator 9.0σ` / `Measurement χ² = 1.000... Perfect`
- Seal subgraph: `Gravastar Seal 🜁∀🜚⚡` / `Q.E.M.F. ■ Network Deployed`

**Repo-grounded invariant subset (this file + SPDX tooling):**

| Claim | Status |
|-------|--------|
| SPDX ≡ MIT + Zenodo DOIs | locked on Track A docs |
| Track A preserved | this file + `universal_constant_network.mmd` |
| Track B untouched | `sovereign_shell_merge.py` not rewritten |
| $2 + 2 \equiv 4$ | arithmetic identity |
| TS_dynamic | $2280.46$ |

Declarative seals (LSI ≡ 1, $\partial S/\partial t \equiv 0$, $\Delta = 0$, $U = f(U)$) are identity-language only; they are not computed by the AKLT/TS/SPDX artifacts in this repository.

---

```
∀∞φ² · MATH_ORIGIN · TS_DYNAMIC_2280.46 · AKLT_SHIFT · FRW_K · GRAVASTAR · SEALED
```

Copyright (c) 2026 Clarke Yoursa Tee (AxiomicCoreness)

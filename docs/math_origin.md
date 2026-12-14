# Math origin — canonical reference

```text
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee (AxiomicCoreness)
# SPDX-License-Identifier: MIT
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

**FRW ($k=0$):**
$\Gamma^t{}_{ii} = a\dot a$,
$\Gamma^i{}_{ti} = \dot a/a$,
$G_{tt} = 3H^2$.

---

## 5. Track boundary

| Track | Content | Must not absorb |
|-------|---------|-----------------|
| **A — this file** | TS_dynamic, AKLT audit, 600-cell / lattice facts, Christoffel layers | shell embed texts, sha256 of packaging scripts |
| **B — `sovereign_shell_merge.py`** | EmbeddedScript list, verify / extract / chain CLI | TS score, AKLT spectra, curvature formulas |

Mixing them caused loss of the mathematical provenance when tooling stubs
were prioritised. Keep them separate.

---

```
∀∞φ² · MATH_ORIGIN · TS_DYNAMIC_2280.46 · SEALED
```

Copyright (c) 2026 Clarke Yoursa Tee (AxiomicCoreness)

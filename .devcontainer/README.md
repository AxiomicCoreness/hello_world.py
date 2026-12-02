<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Clarke Yoursa Tee
Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
-->

# .devcontainer

Directory tree on `main` after this additive land:

```
.devcontainer/
├── README.md           # added (this file)
├── build.sh            # added (AFFiNE-derived; yarn/prisma omitted)
├── codespace.env       # already on main (not modified)
├── devcontainer.json   # already on main (not modified)
└── setup-user.sh       # added (AFFiNE-derived; trunk is main)
```

## Already on main (not modified)

- `devcontainer.json` — name `sovereign-garden`, image `mcr.microsoft.com/devcontainers/python:3.12`, `postCreateCommand` `python3 scripts/pythonide_object.py`, forwarded ports 6680 / 9091 / 3000.
- `codespace.env` — Grafana / FRB / Prometheus / ZETA_BOUND values.

`build.sh` and `setup-user.sh` are present but not referenced by the existing `devcontainer.json`, which was left unchanged (historic append-only).

## Added scripts

- `build.sh` and `setup-user.sh` are derived from `toeverything/AFFiNE` at commit `5b779b42fa036f7a29fa7913ce8a2ef2c44bb094`, MIT, Copyright (c) 2022-present TOEVERYTHING PTE. LTD. and its affiliates.
- Adaptations: AFFiNE yarn / Prisma steps omitted; Graphite trunk is `main` (not `canary`); Graphite install is skipped when `npm` is absent.

Run the added build check with `bash .devcontainer/build.sh` (uses `python3 -I`).

#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Clarke Yoursa Tee
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
#
# Derived from toeverything/AFFiNE .devcontainer/setup-user.sh
# Copyright (c) 2022-present TOEVERYTHING PTE. LTD. and its affiliates.
# Source commit: 5b779b42fa036f7a29fa7913ce8a2ef2c44bb094
# Upstream license: MIT (AFFiNE content outside packages/backend and
# packages/common/native).

set -e

# Adaptation: these trees use trunk `main` (AFFiNE used `canary`).
# Adaptation: skip Graphite when npm is not in the image (Python/Java
# devcontainer images may not ship Node).

if ! command -v npm >/dev/null 2>&1; then
    echo "setup-user: npm not present; skipping Graphite CLI install"
    exit 0
fi

npm install -g @withgraphite/graphite-cli@stable

if [ -v GRAPHITE_TOKEN ]; then
    gt auth --token "$GRAPHITE_TOKEN"
fi

gt init --trunk main

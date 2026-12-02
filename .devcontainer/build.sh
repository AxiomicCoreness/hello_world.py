#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Clarke Yoursa Tee
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
#
# Derived from toeverything/AFFiNE .devcontainer/build.sh
# Copyright (c) 2022-present TOEVERYTHING PTE. LTD. and its affiliates.
# Source commit: 5b779b42fa036f7a29fa7913ce8a2ef2c44bb094
# Upstream license: MIT (AFFiNE content outside packages/backend and
# packages/common/native).

# This is a script used by the devcontainer to build the project
#
# Adaptation: this tree is Python, not AFFiNE. The upstream `yarn install`,
# `yarn affine @affine/server-native build`, and
# `yarn affine @affine/server prisma migrate reset -f` steps are omitted.

set -euo pipefail

python3 -I -c "import sys; assert sys.version_info >= (3, 10), sys.version"
echo "build: Python $(python3 -I -c 'import sys; print(sys.version.split()[0])') OK"

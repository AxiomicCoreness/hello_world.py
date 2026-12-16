#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: LicenseRef-Clarke-Yoursa-Tee
#
# Pre-build gate for Cangjie (pair of the Maven cold-start gate).
# Fails before cjpm if cjc/cjpm are missing.

set -euo pipefail

CJC_MIN="${CJC_MIN:-0.53.0}"
fail=0
report() { printf '%-12s %s\n' "$1" "$2"; }

if ! command -v cjc >/dev/null 2>&1; then
  report "cjc" "MISSING"
  fail=1
else
  have=$(cjc --version 2>/dev/null | sed -n 's/.*Cangjie Compiler: *\([0-9][0-9.]*\).*/\1/p' | head -1)
  report "cjc" "ok (${have:-present}; min ${CJC_MIN})"
fi

if ! command -v cjpm >/dev/null 2>&1; then
  report "cjpm" "MISSING"
  fail=1
else
  report "cjpm" "ok"
fi

if [[ -f cjpm.toml ]]; then
  report "cjpm.toml" "ok"
else
  report "cjpm.toml" "MISSING"
  fail=1
fi

exit "$fail"

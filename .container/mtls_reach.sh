#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Clarke Yoursa Tee
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
#
# mTLS reach check, 3x3 Hamiltonian eigenvalue smoke, and LIF RK4 append check.
# Style follows snap/tests/smoke-test.sh (PASS/FAIL/SKIP lines, set -euo pipefail).
#
# Status sidecars follow the QwenLM/qwen-code PR #18215 background-shell
# schema (packages/core/src/services/backgroundShellRegistry.ts
# writeStatusFile): JSON with status running|completed|failed|cancelled,
# id, command, cwd, startTime, updatedAt, pid, optional endTime/exitCode.
# Path: ${MTLS_STATUS_DIR:-/tmp/sovereign-status}/mtls_reach.<pid>.status
# Reader: mtls_reach.sh --status lists sidecars and marks a 'running'
# claim whose pid is dead as 'stale' (display only; file is not rewritten).
# The TypeScript livesession sources were not vendored: PR #18215 was
# mergeable=false / dirty at review time.
#
# S_spec ⊑ S_spec' with ΔS_delete = ∅ (append-only). The LIF hard reset is
# V_RESET = V_REST, applied to the completed RK4 step V~_{n+1} only.

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

FAILS=0
STATUS_DIR="${MTLS_STATUS_DIR:-/tmp/sovereign-status}"
STATUS_FILE=""
STATUS_STARTED=""
STATUS_SETTLED=0

log_info() {
  printf '%b\n' "${GREEN}[INFO]${NC} $1"
}

log_section() {
  printf '%b\n' "${BLUE}=== $1 ===${NC}"
}

pass() {
  printf '%b\n' "${GREEN}PASS${NC}: $1"
}

skip() {
  printf '%b\n' "${YELLOW}SKIP${NC}: $1"
}

fail() {
  printf '%b\n' "${RED}FAIL${NC}: $1" >&2
  FAILS=$((FAILS + 1))
}

iso_utc_now() {
  date -u +"%Y-%m-%dT%H:%M:%SZ"
}

# Atomic 0600 write; do not follow a pre-placed symlink (PR #18215 posture).
write_status_json() {
  local dest="$1"
  local body="$2"
  local dir tmp
  dir="$(dirname "${dest}")"
  mkdir -p "${dir}"
  tmp="$(mktemp "${dir}/.mtls_reach.XXXXXX")"
  umask 077
  printf '%s\n' "${body}" > "${tmp}"
  chmod 600 "${tmp}"
  if [[ -L "${dest}" ]]; then
    rm -f "${tmp}"
    return 1
  fi
  mv -f "${tmp}" "${dest}"
}

status_payload() {
  local status="$1"
  local end_time="${2:-}"
  local exit_code="${3:-}"
  local updated
  updated="$(iso_utc_now)"
  # Keep this object aligned with writeStatusFile in PR #18215.
  # Never include env, cert paths, or key material.
  python3 -I -c '
import json, os, sys
status, started, updated, dest, pid, end_time, exit_code = sys.argv[1:8]
payload = {
    "id": "mtls_reach.%s" % pid,
    "status": status,
    "command": "mtls_reach.sh",
    "cwd": os.getcwd(),
    "startTime": started,
    "updatedAt": updated,
    "pid": int(pid),
}
if end_time:
    payload["endTime"] = end_time
if exit_code != "":
    payload["exitCode"] = int(exit_code)
print(json.dumps(payload, indent=2, sort_keys=True))
' "${status}" "${STATUS_STARTED}" "${updated}" "${STATUS_FILE}" "$$" "${end_time}" "${exit_code}"
}

write_running_sidecar() {
  STATUS_STARTED="$(iso_utc_now)"
  STATUS_FILE="${STATUS_DIR}/mtls_reach.$$.status"
  local body
  body="$(status_payload running)"
  write_status_json "${STATUS_FILE}" "${body}" || true
}

# Invoked only from the EXIT/INT/TERM traps installed in main().
# shellcheck disable=SC2317
settle_sidecar() {
  local ec=$?
  if [[ "${STATUS_SETTLED}" -ne 0 || -z "${STATUS_FILE}" ]]; then
    return 0
  fi
  STATUS_SETTLED=1
  local status="failed"
  if [[ "${ec}" -eq 0 ]]; then
    status="completed"
  elif [[ "${ec}" -eq 130 || "${ec}" -eq 143 ]]; then
    # SIGINT=130, SIGTERM=143 — cancelled, matching settleAsCancelled.
    status="cancelled"
  fi
  local ended body
  ended="$(iso_utc_now)"
  body="$(status_payload "${status}" "${ended}" "${ec}")" || true
  if [[ -n "${body}" ]]; then
    write_status_json "${STATUS_FILE}" "${body}" || true
  fi
}

pid_is_live() {
  local pid="$1"
  if [[ ! "${pid}" =~ ^[0-9]+$ ]]; then
    return 1
  fi
  # kill -0 returns success if we can signal the pid. EPERM also means
  # the process exists; only a missing pid is dead.
  if kill -0 "${pid}" 2>/dev/null; then
    return 0
  fi
  if [[ -d "/proc/${pid}" ]]; then
    return 0
  fi
  return 1
}

# Reader mode: list sidecars; mark running+dead pid as stale (do not rewrite).
status_reader() {
  local dir="${STATUS_DIR}"
  if [[ ! -d "${dir}" ]]; then
    printf '%s\n' "no status directory: ${dir}"
    return 0
  fi
  local found=0
  local f
  # shellcheck disable=SC2012
  for f in "${dir}"/mtls_reach.*.status; do
    [[ -e "${f}" ]] || continue
    found=1
    if [[ -L "${f}" ]]; then
      printf '%s\t%s\n' "${f}" "skipped:symlink"
      continue
    fi
    python3 -I -c '
import json, os, sys
path = sys.argv[1]
live = sys.argv[2] == "1"
try:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("not an object")
except Exception as exc:
    print("%s\tliveness=unreadable\terror=%s" % (path, type(exc).__name__))
    sys.exit(0)
status = data.get("status") or data.get("state") or "unknown"
liveness = status
if status == "running":
    liveness = "running" if live else "stale"
# Display-only liveness; file bytes are left unchanged.
print("%s\tstatus=%s\tliveness=%s\tpid=%s\tstartTime=%s\tendTime=%s\texitCode=%s" % (
    path, status, liveness, data.get("pid", ""),
    data.get("startTime", ""), data.get("endTime", ""),
    "" if data.get("exitCode") is None else data.get("exitCode"),
))
' "${f}" "$(if pid_is_live "$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1])).get("pid",""))' "${f}" 2>/dev/null || true)"; then echo 1; else echo 0; fi)"
  done
  if [[ "${found}" -eq 0 ]]; then
    printf '%s\n' "no mtls_reach status sidecars in ${dir}"
  fi
}

# -----------------------------------------------------------------------------
# 1) mTLS reachability. Never print key material (certs, keys, or file bytes).
# -----------------------------------------------------------------------------
check_mtls_reach() {
  log_section "mTLS reach"
  if [[ -z "${MTLS_ENDPOINT:-}" ]]; then
    skip "MTLS_ENDPOINT unset; mTLS reach not probed"
    return 0
  fi

  local missing=()
  [[ -z "${MTLS_CERT:-}" ]] && missing+=("MTLS_CERT")
  [[ -z "${MTLS_KEY:-}" ]] && missing+=("MTLS_KEY")
  [[ -z "${MTLS_CA:-}" ]] && missing+=("MTLS_CA")
  if (( ${#missing[@]} > 0 )); then
    fail "MTLS_ENDPOINT is set but missing env: ${missing[*]}"
    return 0
  fi

  local -a curl_args=(
    --silent --show-error --fail --output /dev/null
    --max-time 15
    --cert "${MTLS_CERT}"
    --key "${MTLS_KEY}"
    --cacert "${MTLS_CA}"
    --write-out "%{http_code}"
    "${MTLS_ENDPOINT}"
  )

  local http_code
  if http_code="$(curl "${curl_args[@]}")"; then
    pass "mTLS endpoint reachable (HTTP ${http_code})"
  else
    local rc=$?
    fail "mTLS endpoint not reachable (curl exit ${rc})"
  fi
}

# -----------------------------------------------------------------------------
# 2) 3x3 Hamiltonian H = [[1,a,0],[a,2,a],[0,a,1]]
#    Closed-form eigenvalues: {1, (3 ± sqrt(1+8a^2))/2}
#    Jacobi eigensolve, stdlib only, compared within 1e-9.
#    a from env A (default 0.1).
# -----------------------------------------------------------------------------
check_hamiltonian() {
  log_section "Hamiltonian 3x3"
  local a_val="${A:-0.1}"
  export A="${a_val}"
  python3 -I - <<'PY'
import math
import os
import sys

TOL = 1e-9


def fail(msg):
    print("HAMILTONIAN_FAIL:" + msg)
    sys.exit(1)


raw = os.environ.get("A", "0.1")
try:
    a = float(raw)
except ValueError:
    fail("A is not a float: %r" % (raw,))
if not math.isfinite(a):
    fail("A is not finite")

H = (
    (1.0, a, 0.0),
    (a, 2.0, a),
    (0.0, a, 1.0),
)

for i in range(3):
    for j in range(3):
        if abs(H[i][j] - H[j][i]) > 0.0:
            fail("H is not symmetric at (%d,%d)" % (i, j))

closed = [
    1.0,
    (3.0 + math.sqrt(1.0 + 8.0 * a * a)) / 2.0,
    (3.0 - math.sqrt(1.0 + 8.0 * a * a)) / 2.0,
]


def jacobi_eigenvalues(mat, tol=1e-15, max_sweeps=64):
    n = 3
    A = [list(row) for row in mat]
    for _ in range(max_sweeps):
        p, q, apq = 0, 1, abs(A[0][1])
        for i in range(n):
            for j in range(i + 1, n):
                if abs(A[i][j]) > apq:
                    p, q, apq = i, j, abs(A[i][j])
        off = 0.0
        for i in range(n):
            for j in range(i + 1, n):
                off += A[i][j] * A[i][j]
        if apq <= tol or math.sqrt(2.0 * off) <= tol:
            break
        app = A[p][p]
        aqq = A[q][q]
        tau = (aqq - app) / (2.0 * A[p][q])
        t = math.copysign(1.0, tau) / (abs(tau) + math.sqrt(1.0 + tau * tau))
        c = 1.0 / math.sqrt(1.0 + t * t)
        s = t * c
        for k in range(n):
            if k == p or k == q:
                continue
            aik, aiq = A[k][p], A[k][q]
            A[k][p] = A[p][k] = c * aik - s * aiq
            A[k][q] = A[q][k] = s * aik + c * aiq
        A[p][p] = app - t * A[p][q]
        A[q][q] = aqq + t * A[p][q]
        A[p][q] = A[q][p] = 0.0
    return [A[i][i] for i in range(n)]


def det3(M):
    return (
        M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
        - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
        + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
    )


def h_minus_lambda(lam):
    return (
        (H[0][0] - lam, H[0][1], H[0][2]),
        (H[1][0], H[1][1] - lam, H[1][2]),
        (H[2][0], H[2][1], H[2][2] - lam),
    )


jac = sorted(jacobi_eigenvalues(H))
clo = sorted(closed)
for got, want in zip(jac, clo):
    if abs(got - want) > TOL:
        fail("Jacobi eigenvalue %s != closed form %s (A=%s)" % (got, want, a))

for lam in closed:
    d = abs(det3(h_minus_lambda(lam)))
    if d > TOL:
        fail("char-poly residual |det(H-λI)|=%s at λ=%s (A=%s)" % (d, lam, a))

print("HAMILTONIAN_OK A=%s eig=%s" % (a, ",".join("%.12g" % x for x in clo)))
sys.exit(0)
PY
  local rc=$?
  if [[ ${rc} -eq 0 ]]; then
    pass "Hamiltonian eigenvalues match closed form within 1e-9 (A=${a_val})"
  else
    fail "Hamiltonian eigenvalue check failed (A=${a_val})"
  fi
}

# -----------------------------------------------------------------------------
# 3) LIF RK4 append check.
#    τ_m dV/dt = -(V - V_REST) + R_m I_syn
#    Four standard RK4 stages; threshold applied to V~_{n+1};
#    spike => hard reset V_RESET = V_REST.
#    S_spec ⊑ S_spec' with ΔS_delete = ∅ (append-only).
# -----------------------------------------------------------------------------
check_lif_rk4() {
  log_section "LIF RK4 append"
  python3 -I - <<'PY'
import math
import sys

ERR_TOL = 1e-6

# Spec hard reset: V_RESET = V_REST (append-only; ΔS_delete = ∅).
TAU_M = 0.020
V_REST = -65.0
V_RESET = V_REST
V_TH = -45.0
R_M = 10.0


def fail(msg):
    print("LIF_FAIL:" + msg)
    sys.exit(1)


def rhs(v, i_syn):
    return (-(v - V_REST) + R_M * i_syn) / TAU_M


def rk4_step(v, t, dt, current):
    i1 = current(t)
    k1 = rhs(v, i1)
    i2 = current(t + 0.5 * dt)
    k2 = rhs(v + 0.5 * dt * k1, i2)
    i3 = current(t + 0.5 * dt)
    k3 = rhs(v + 0.5 * dt * k2, i3)
    i4 = current(t + dt)
    k4 = rhs(v + dt * k3, i4)
    v_tilde = v + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    if v_tilde >= V_TH:
        return V_RESET, True, v_tilde
    return v_tilde, False, v_tilde


def exact_v(t, v0, i_const):
    v_inf = V_REST + R_M * i_const
    return v_inf + (v0 - v_inf) * math.exp(-t / TAU_M)


i_sub = 1.0
v_inf_sub = V_REST + R_M * i_sub
if v_inf_sub >= V_TH:
    fail("subthreshold current is not below threshold")

dt = 1e-4
t_end = 0.10
steps = int(round(t_end / dt))
v = V_REST
t = 0.0
max_err = 0.0
cur_sub = lambda _t: i_sub
for _ in range(steps):
    v, spiked, _ = rk4_step(v, t, dt, cur_sub)
    t += dt
    if spiked:
        fail("subthreshold trajectory spiked")
    err = abs(v - exact_v(t, V_REST, i_sub))
    if err > max_err:
        max_err = err
if max_err >= ERR_TOL:
    fail("subthreshold RK4 error %s >= %s" % (max_err, ERR_TOL))

i_sup = 3.0
v_inf_sup = V_REST + R_M * i_sup
if v_inf_sup <= V_TH:
    fail("suprathreshold current is not above threshold")

v = V_REST
t = 0.0
spiked = False
v_tilde = v
cur_sup = lambda _t: i_sup
for _ in range(int(round(0.05 / dt))):
    v, spiked, v_tilde = rk4_step(v, t, dt, cur_sup)
    t += dt
    if spiked:
        break
if not spiked:
    fail("suprathreshold current did not spike (V=%s V~=%s)" % (v, v_tilde))
if abs(v - V_RESET) > 0.0 or abs(v - V_REST) > 0.0:
    fail("spike did not hard-reset to V_REST (V=%s)" % (v,))

print("LIF_OK sub_err=%.3e spiked_and_reset=1" % max_err)
sys.exit(0)
PY
  local rc=$?
  if [[ ${rc} -eq 0 ]]; then
    pass "LIF RK4 matches exact subthreshold solution and spikes with hard reset"
  else
    fail "LIF RK4 append check failed"
  fi
}

main() {
  if [[ "${1:-}" == "--status" ]]; then
    status_reader
    exit 0
  fi

  trap settle_sidecar EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  write_running_sidecar

  log_info "mtls_reach.sh starting"
  check_mtls_reach
  check_hamiltonian
  check_lif_rk4
  if [[ "${FAILS}" -ne 0 ]]; then
    printf '%b\n' "${RED}FAIL${NC}: ${FAILS} check(s) failed" >&2
    exit 1
  fi
  printf '%b\n' "${GREEN}PASS${NC}: all checks passed"
  exit 0
}

main "$@"

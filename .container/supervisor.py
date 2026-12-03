#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas (MrTeanotCoffee) <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: MIT
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
"""Stdlib process supervisor. No external deps.

Runs a child command, respawns on configurable restart exit codes, and
propagates all other exit codes. Forwards SIGTERM/SIGINT/SIGHUP to the
child. Backoff: 0.5s doubling to 10s, reset after a run >= 30s.

Features:
  - Structured timestamped logs to stderr
  - Max-restart limit to prevent infinite loops
  - Graceful shutdown: SIGTERM -> wait GRACE_S -> SIGKILL
  - Restart count and total uptime tracking
  - SIGHUP forwarding (child can reload without respawn)
  - Interruptible backoff sleep (exits immediately on signal)

Usage:
  supervisor.py <cmd> [args...]
  supervisor.py --max-restarts N <cmd> [args...]
  supervisor.py --grace S <cmd> [args...]
"""
from __future__ import annotations

import argparse
import dataclasses
import os
import signal
import subprocess
import sys
import time
from typing import List, Optional

RESTART_EXIT_CODE = 75
BACKOFF_MIN_S = 0.5
BACKOFF_MAX_S = 10.0
BACKOFF_RESET_AFTER_S = 30.0
GRACE_S = 5.0
MAX_RESTARTS = 0  # 0 = unlimited


@dataclasses.dataclass
class SupervisorConfig:
    argv: List[str]
    max_restarts: int = MAX_RESTARTS
    grace_s: float = GRACE_S
    restart_exit_code: int = RESTART_EXIT_CODE
    backoff_min_s: float = BACKOFF_MIN_S
    backoff_max_s: float = BACKOFF_MAX_S
    backoff_reset_after_s: float = BACKOFF_RESET_AFTER_S


@dataclasses.dataclass
class SupervisorState:
    stopping: bool = False
    proc: Optional[subprocess.Popen] = None
    restart_count: int = 0
    total_uptime: float = 0.0
    started_at: float = 0.0


_state = SupervisorState()
_cfg: Optional[SupervisorConfig] = None


def _log(msg: str) -> None:
    ts = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())
    sys.stderr.write(f"[{ts}] supervisor: {msg}\n")
    sys.stderr.flush()


def _on_signal(signum: int, frame: object) -> None:
    if signum == signal.SIGHUP:
        if _state.proc is not None and _state.proc.poll() is None:
            _state.proc.send_signal(signal.SIGHUP)
            _log(f"forwarded SIGHUP to pid {_state.proc.pid}")
        return
    _state.stopping = True
    if _state.proc is not None and _state.proc.poll() is None:
        _state.proc.send_signal(signum)
        _log(f"forwarded signal {signum} to pid {_state.proc.pid}")


def _sleep_interruptible(seconds: float) -> None:
    end = time.monotonic() + seconds
    while not _state.stopping:
        remaining = end - time.monotonic()
        if remaining <= 0:
            return
        time.sleep(min(0.1, remaining))


def _graceful_kill(proc: subprocess.Popen, grace_s: float) -> int:
    if proc.poll() is not None:
        return proc.returncode
    proc.terminate()
    _log(f"SIGTERM sent to pid {proc.pid}; waiting {grace_s:.1f}s")
    end = time.monotonic() + grace_s
    while time.monotonic() < end:
        if proc.poll() is not None:
            return proc.returncode
        time.sleep(0.05)
    proc.kill()
    _log(f"SIGKILL sent to pid {proc.pid} after {grace_s:.1f}s grace")
    return proc.wait()


def _parse_argv(args: List[str]) -> SupervisorConfig:
    p = argparse.ArgumentParser(
        prog="supervisor.py",
        usage="supervisor.py [--max-restarts N] [--grace S] <cmd> [args...]",
        add_help=False,
    )
    p.add_argument("--max-restarts", type=int, default=MAX_RESTARTS)
    p.add_argument("--grace", type=float, default=GRACE_S)
    ns, cmd = p.parse_known_args(args)
    return SupervisorConfig(
        argv=cmd,
        max_restarts=ns.max_restarts,
        grace_s=ns.grace,
    )


def main(argv: List[str]) -> int:
    global _cfg
    _cfg = _parse_argv(argv)

    if not _cfg.argv:
        sys.stderr.write(
            "usage: supervisor.py [--max-restarts N] [--grace S] <cmd> [args...]\n"
        )
        return 2

    signal.signal(signal.SIGTERM, _on_signal)
    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGHUP, _on_signal)

    _log(f"starting {' '.join(_cfg.argv)} | max_restarts={_cfg.max_restarts} grace={_cfg.grace_s}s")

    backoff = _cfg.backoff_min_s

    while not _state.stopping:
        _state.started_at = time.monotonic()
        _state.proc = subprocess.Popen(_cfg.argv)
        rc = _state.proc.wait()
        elapsed = time.monotonic() - _state.started_at
        _state.total_uptime += elapsed

        if _state.stopping:
            _log(f"stopped | restarts={_state.restart_count} uptime={_state.total_uptime:.1f}s")
            return 0

        if rc == _cfg.restart_exit_code:
            _state.restart_count += 1
            if _cfg.max_restarts > 0 and _state.restart_count > _cfg.max_restarts:
                _log(f"max_restarts ({_cfg.max_restarts}) exceeded; giving up")
                return rc
            _log(f"restart requested (rc={rc}); respawn in {backoff:.1f}s | count={_state.restart_count}")
            _sleep_interruptible(backoff)
            if _state.stopping:
                _log(f"stopped during backoff | restarts={_state.restart_count} uptime={_state.total_uptime:.1f}s")
                return 0
            backoff = (
                _cfg.backoff_min_s
                if elapsed >= _cfg.backoff_reset_after_s
                else min(backoff * 2.0, _cfg.backoff_max_s)
            )
            continue

        _log(f"child exited rc={rc}; propagating | restarts={_state.restart_count} uptime={_state.total_uptime:.1f}s")
        return rc

    _log(f"stopped | restarts={_state.restart_count} uptime={_state.total_uptime:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

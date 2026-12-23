#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Clarke Yoursa Tee (AxiomicCoreness)
# a_qiskit_essay / genesis_layers — joins scripts/genesis_layers.chunk{0..7}.b64
from pathlib import Path
import base64
HERE = Path(__file__).resolve().parent
parts = "".join((HERE / f"genesis_layers.chunk{i}.b64").read_text(encoding="ascii") for i in range(8))
code = base64.b64decode(parts).decode("utf-8")
exec(compile(code, str(HERE / "genesis_layers.py"), "exec"), {"__name__": "__main__", "__file__": str(HERE / "genesis_layers.py")})

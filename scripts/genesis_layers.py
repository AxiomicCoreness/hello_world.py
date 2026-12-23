#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Provenance loader for a_qiskit_essay / genesis_layers (chunked restore)
from pathlib import Path
import base64, sys
HERE = Path(__file__).resolve().parent
parts = "".join((HERE / f"genesis_layers.chunk{i}.b64").read_text(encoding="ascii") for i in range(8))
code = base64.b64decode(parts).decode("utf-8")
ns = {"__name__": "__main__", "__file__": str(HERE / "genesis_layers.py")}
exec(compile(code, str(HERE / "genesis_layers.py"), "exec"), ns)

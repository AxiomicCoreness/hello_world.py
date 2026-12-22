# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# timestamp-iso8601: 2026-12-20T00:00:00Z
# Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
"""Tests for sovereign_shell_merge.py. Run: python3 -I test_sovereign_shell_merge.py"""

from __future__ import annotations

import ast
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


def _resolve_module_path() -> Path:
    here = Path(__file__).resolve()
    cwd = Path.cwd().resolve()
    candidates = [
        here.with_name("sovereign_shell_merge.py"),
        here.parent.parent / "pythonIDE" / "sovereign_shell_merge.py",
        cwd / "pythonIDE" / "sovereign_shell_merge.py",
        cwd / "scripts" / "sovereign_shell_merge.py",
        cwd / "sovereign_shell_merge.py",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    tried = " ".join(str(c) for c in candidates)
    raise ImportError(f"cannot load sovereign_shell_merge.py; tried: {tried}")


MODULE_PATH = _resolve_module_path()
_spec = importlib.util.spec_from_file_location("sovereign_shell_merge", MODULE_PATH)
if _spec is None or _spec.loader is None:
    raise ImportError(f"cannot load {MODULE_PATH}")
ssm = importlib.util.module_from_spec(_spec)
sys.modules["sovereign_shell_merge"] = ssm
_spec.loader.exec_module(ssm)

CRAFT_ORIGIN = "storytold/craft-anything"
AFFINE_ORIGIN = "toeverything/AFFiNE"
PR209_ORIGIN = "AxiomicCoreness/hello_world.py PR #209"
MTLS_ORIGIN = "AxiomicCoreness/hello_world.py"
MTLS_SHA256 = "8e5c2d4437149c25ae4d8803b78dad23f835f794965e57d66e7368ddbeec8abb"
FORBIDDEN_IMPORTS = frozenset(
    {"console", "ui", "appex", "objc_util", "editor", "subprocess"}
)


class VerifyTests(unittest.TestCase):
    def test_verify_passes(self) -> None:
        self.assertTrue(ssm.verify())
        rows = ssm.verify_results()
        self.assertEqual(len(rows), ssm.SCRIPT_COUNT)
        for index, path, recorded, computed, ok in rows:
            self.assertTrue(ok, f"mismatch at {index} {path}")
            self.assertEqual(recorded, computed)
            self.assertEqual(recorded, ssm.script_digest(ssm.SCRIPTS[index].text))

    def test_script_digest_known(self) -> None:
        self.assertEqual(
            ssm.script_digest("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )


class OrderingTests(unittest.TestCase):
    def test_count(self) -> None:
        self.assertEqual(ssm.SCRIPT_COUNT, 31)
        self.assertEqual(len(ssm.SCRIPTS), 31)

    def test_craft_anything_then_affine_sorted(self) -> None:
        origins = [script.origin for script in ssm.SCRIPTS]
        self.assertEqual(
            origins,
            [CRAFT_ORIGIN] * 21 + [AFFINE_ORIGIN] * 8 + [PR209_ORIGIN] + [MTLS_ORIGIN],
        )
        craft = [script for script in ssm.SCRIPTS if script.origin == CRAFT_ORIGIN]
        affine = [script for script in ssm.SCRIPTS if script.origin == AFFINE_ORIGIN]
        self.assertEqual(len(craft), 21)
        self.assertEqual(len(affine), 8)
        self.assertEqual([s.path for s in craft], sorted(s.path for s in craft))
        self.assertEqual([s.path for s in affine], sorted(s.path for s in affine))
        self.assertEqual(ssm.SCRIPTS[0].path, "packaging/env.sh")
        self.assertEqual(ssm.SCRIPTS[20].path, "packaging/web/package.sh")
        self.assertEqual(ssm.SCRIPTS[21].path, ".devcontainer/build.sh")
        self.assertEqual(ssm.SCRIPTS[28].path, "scripts/set-version.sh")
        self.assertEqual(ssm.SCRIPTS[29].path, "snap/tests/smoke-test.sh")
        self.assertEqual(ssm.SCRIPTS[29].origin, PR209_ORIGIN)
        self.assertEqual(
            ssm.SCRIPTS[29].sha256,
            "0efb9d1dab9567b56cce10d51cbd51625e77bc40a47524777063c03db5e7edb2",
        )
        self.assertEqual(ssm.SCRIPTS[29].line_count, 684)

    def test_list_scripts_rows(self) -> None:
        rows = ssm.list_scripts()
        self.assertEqual(len(rows), 31)
        first = rows[0].split()
        self.assertEqual(first[0], "0")
        self.assertEqual(first[1], CRAFT_ORIGIN)
        self.assertEqual(first[2], "packaging/env.sh")
        self.assertEqual(first[3], ssm.SCRIPTS[0].sha256)
        self.assertEqual(int(first[4]), ssm.SCRIPTS[0].line_count)
        last = rows[29]
        self.assertTrue(
            last.startswith(
                "29  AxiomicCoreness/hello_world.py PR #209  "
                "snap/tests/smoke-test.sh  "
            ),
            last,
        )
        self.assertIn(ssm.SCRIPTS[29].sha256, last)
        self.assertTrue(last.endswith("  684"), last)


class ExtractTests(unittest.TestCase):
    def test_extract_no_overwrite_uses_version_suffix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = ssm.extract(root)
            self.assertEqual(len(first), 31)
            env = root / "packaging" / "env.sh"
            build = root / ".devcontainer" / "build.sh"
            self.assertTrue(env.is_file())
            self.assertTrue(build.is_file())
            self.assertEqual(env.read_text(encoding="utf-8"), ssm.SCRIPTS[0].text)
            self.assertEqual(build.read_text(encoding="utf-8"), ssm.SCRIPTS[21].text)
            smoke = root / "snap" / "tests" / "smoke-test.sh"
            self.assertTrue(smoke.is_file())
            self.assertEqual(smoke.read_text(encoding="utf-8"), ssm.SCRIPTS[29].text)
            reach = root / ".container" / "mtls_reach.sh"
            self.assertTrue(reach.is_file())
            self.assertEqual(reach.read_text(encoding="utf-8"), ssm.SCRIPTS[30].text)
            original_env = env.read_bytes()
            env_mtime = env.stat().st_mtime_ns

            second = ssm.extract(root)
            self.assertEqual(len(second), 31)
            env_v2 = root / "packaging" / "env-v2.sh"
            build_v2 = root / ".devcontainer" / "build-v2.sh"
            self.assertTrue(env_v2.is_file())
            self.assertTrue(build_v2.is_file())
            self.assertFalse((root / "packaging" / "env-v3.sh").exists())
            self.assertEqual(env.read_bytes(), original_env)
            self.assertEqual(env.stat().st_mtime_ns, env_mtime)
            self.assertEqual(env_v2.read_bytes(), original_env)
            written_paths = {written for _src, written in second}
            self.assertIn(str(env_v2), written_paths)
            self.assertNotIn(str(env), written_paths)

            third = ssm.extract(root)
            env_v3 = root / "packaging" / "env-v3.sh"
            self.assertTrue(env_v3.is_file())
            self.assertEqual(env_v3.read_bytes(), original_env)
            written_third = {written for _src, written in third}
            self.assertIn(str(env_v3), written_third)
            self.assertNotIn(str(env), written_third)
            self.assertNotIn(str(env_v2), written_third)


class Entry30Tests(unittest.TestCase):
    def test_len_is_31(self) -> None:
        self.assertEqual(len(ssm.SCRIPTS), 31)
        self.assertEqual(ssm.SCRIPT_COUNT, 31)
        self.assertEqual(len(ssm.list_scripts()), 31)

    def test_entry_30_sha_verify(self) -> None:
        entry = ssm.get_script(30)
        self.assertIs(entry, ssm.SCRIPTS[30])
        self.assertEqual(entry.origin, MTLS_ORIGIN)
        self.assertEqual(entry.path, ".container/mtls_reach.sh")
        self.assertEqual(entry.sha256, MTLS_SHA256)
        self.assertEqual(ssm.script_digest(entry.text), MTLS_SHA256)
        self.assertEqual(entry.sha256, ssm.script_digest(entry.text))
        self.assertEqual(entry.line_count, 487)
        self.assertTrue(entry.text.startswith("#!/bin/bash\n"))
        self.assertEqual(ssm.SCRIPTS[29].path, "snap/tests/smoke-test.sh")
        self.assertEqual(
            ssm.SCRIPTS[29].sha256,
            "0efb9d1dab9567b56cce10d51cbd51625e77bc40a47524777063c03db5e7edb2",
        )


class ImportGuardTests(unittest.TestCase):
    def test_no_forbidden_imports(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8")
        tree = ast.parse(source)
        names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    names.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module.split(".")[0])
        forbidden = names & FORBIDDEN_IMPORTS
        self.assertFalse(forbidden, f"forbidden imports: {sorted(forbidden)}")


class ChainTests(unittest.TestCase):
    def test_capability_chain_record_on_entry_29(self) -> None:
        rec = ssm.CAPABILITY_CHAIN
        entry = ssm.SCRIPTS[29]
        self.assertEqual(ssm.CAPABILITY_CHAIN_INDEX, 29)
        self.assertEqual(rec["index"], 29)
        self.assertEqual(rec["path"], "snap/tests/smoke-test.sh")
        self.assertEqual(rec["origin"], PR209_ORIGIN)
        self.assertEqual(rec["path"], entry.path)
        self.assertEqual(rec["origin"], entry.origin)
        self.assertEqual(rec["entry_sha256"], entry.sha256)
        self.assertEqual(
            rec["entry_sha256"],
            "0efb9d1dab9567b56cce10d51cbd51625e77bc40a47524777063c03db5e7edb2",
        )
        self.assertEqual(
            rec["label"],
            "emergent: </think>-closed reasoning then plain reply "
            "(close rate 1.000 in Deepnote Q8think log, step 500, 96.8 min)",
        )
        npz = rec["npz"]
        self.assertEqual(npz["name"], "DI-132L-ink2unc-trained.npz")
        self.assertEqual(npz["location"], "Deepnote /work/out/")
        self.assertEqual(npz["role"], "base npz")
        gguf = rec["gguf"]
        self.assertEqual(gguf["name"], "Deepinfer-qwen3-132L-Q8_0.gguf")
        self.assertEqual(gguf["size_bytes"], 4277213504)
        self.assertEqual(
            gguf["sha256"],
            "ac5d0791c70c95d77271db147bddf4cf2c7d66972f2c8bdc03e36230259d978b",
        )
        self.assertNotIn("bytes", gguf)
        text = ssm.format_chain()
        self.assertIn("29  AxiomicCoreness/hello_world.py PR #209  snap/tests/smoke-test.sh", text)
        self.assertIn("0efb9d1dab9567b56cce10d51cbd51625e77bc40a47524777063c03db5e7edb2", text)
        self.assertIn("-> npz   DI-132L-ink2unc-trained.npz  Deepnote /work/out/", text)
        self.assertIn(
            "-> gguf  Deepinfer-qwen3-132L-Q8_0.gguf  "
            "sha256=ac5d0791c70c95d77271db147bddf4cf2c7d66972f2c8bdc03e36230259d978b  "
            "bytes=4277213504",
            text,
        )
        self.assertIn(rec["label"], text)

    def test_chain_cli(self) -> None:
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ssm.main(["chain"])
        self.assertEqual(rc, 0)
        self.assertEqual(buf.getvalue(), ssm.format_chain())


class AppendBeforeMainTests(unittest.TestCase):
    def test_defined_immediately_before_main(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8")
        fn = source.index("def appendbeforemain()")
        main = source.index("def main(argv: Iterable[str] | None = None) -> int:")
        self.assertLess(fn, main)
        between = source[fn:main]
        self.assertNotIn("\ndef ", between[4:])

    def test_appendbeforemain_verify_and_chain(self) -> None:
        import io
        import os
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as tmp:
            prev = os.getcwd()
            buf = io.StringIO()
            try:
                os.chdir(tmp)
                with redirect_stdout(buf):
                    ok = ssm.appendbeforemain()
            finally:
                os.chdir(prev)
        self.assertTrue(ok)
        out = buf.getvalue()
        self.assertIn("VERIFY PASS", out)
        self.assertIn("PASS  29  snap/tests/smoke-test.sh", out)
        self.assertIn(ssm.format_chain().strip(), out)
        self.assertIn("Deepinfer-qwen3-132L-Q8_0.gguf", out)
        self.assertNotIn("hint: python -I tools/ledger_index.py --root . --check", out)

    def test_appendbeforemain_ledger_hint_no_subprocess(self) -> None:
        import io
        import os
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as tmp:
            tools = Path(tmp) / "tools"
            tools.mkdir()
            (tools / "ledger_index.py").write_text("# placeholder; not executed\n", encoding="utf-8")
            prev = os.getcwd()
            buf = io.StringIO()
            try:
                os.chdir(tmp)
                with redirect_stdout(buf):
                    ok = ssm.appendbeforemain()
            finally:
                os.chdir(prev)
            self.assertTrue(ok)
            out = buf.getvalue()
            self.assertIn("hint: python -I tools/ledger_index.py --root . --check", out)
            self.assertIn("chain-of-links:", out)
            self.assertIn("does not spawn a subprocess", out)

    def test_appendbeforemain_cli(self) -> None:
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ssm.main(["appendbeforemain"])
        self.assertEqual(rc, 0)
        self.assertIn("VERIFY PASS", buf.getvalue())
        self.assertIn("snap/tests/smoke-test.sh", buf.getvalue())


class PbcObcIntegrationTests(unittest.TestCase):
    """Primary test cases for the pbc_obc package (7-file contract + chi_tunneling).

    Additive to the sovereign_shell_merge tests. Skipped (not failed) when pbc_obc
    or numpy cannot be imported, so the offline test step (pyyaml + pytest only)
    stays green.
    """

    @classmethod
    def setUpClass(cls) -> None:
        try:
            import pbc_obc  # noqa: F401
        except Exception as exc:
            raise unittest.SkipTest(f"pbc_obc unavailable: {type(exc).__name__}: {exc}")
        try:
            import numpy  # noqa: F401
        except Exception as exc:
            raise unittest.SkipTest(f"numpy unavailable: {type(exc).__name__}: {exc}")

    def test_discovery_registry_and_pipeline(self) -> None:
        from pbc_obc import discover
        info = discover()
        self.assertEqual(
            set(info["modules"].keys()),
            {"pbc", "obc", "beta", "u_flip", "metric", "tower"},
        )
        self.assertEqual(info["pipeline"]["forward"], ["577D", "233D", "12D"])
        self.assertEqual(info["pipeline"]["inverse"], ["12D", "233D", "577D"])
        import math
        phi = (1 + math.sqrt(5)) / 2
        self.assertAlmostEqual(info["phi"], phi, places=12)
        self.assertAlmostEqual(info["phi2"], phi * phi, places=12)

    def test_seven_file_contract_present(self) -> None:
        pbc_dir = Path(__file__).resolve().parents[1] / "pbc_obc"
        if not pbc_dir.is_dir():
            for cand in (Path.cwd() / "pbc_obc", MODULE_PATH.parent / "pbc_obc"):
                if cand.is_dir():
                    pbc_dir = cand
                    break
        self.assertTrue(pbc_dir.is_dir(), f"pbc_obc dir not found: {pbc_dir}")
        core = {
            "__init__.py", "compression.py", "bijection.py",
            "beta_function.py", "u_flip.py", "sovereignty_metric.py",
            "dimensional_tower.py",
        }
        present = {p.name for p in pbc_dir.glob("*.py")}
        self.assertTrue(core.issubset(present), f"missing core files: {core - present}")
        self.assertIn("chi_tunneling.py", present)

    def test_run_all_verifications_pass(self) -> None:
        from pbc_obc import run_all_verifications
        r = run_all_verifications()
        self.assertTrue(r["pbc"]["pass"], r["pbc"])
        self.assertTrue(r["obc"]["pass"], r["obc"])
        self.assertTrue(r["beta"]["pass"], r["beta"])
        self.assertTrue(r["u_flip"]["pass"], r["u_flip"])
        self.assertTrue(r["tower"]["pass"], r["tower"])

    def test_pbc_trace_is_phi_squared(self) -> None:
        import math
        from pbc_obc import run_all_verifications
        r = run_all_verifications()
        phi2 = ((1 + math.sqrt(5)) / 2) ** 2
        self.assertAlmostEqual(float(r["pbc"]["trace"]), phi2, places=10)

    def test_tower_fibonacci_dims(self) -> None:
        from pbc_obc.dimensional_tower import verify_fibonacci_dims
        ok, msg = verify_fibonacci_dims()
        self.assertTrue(ok, msg)
        self.assertIn("233", msg)
        self.assertIn("377", msg)

    def test_chi_tunneling_gate_7100(self) -> None:
        try:
            from pbc_obc.chi_tunneling import ChiTunnelingGate
        except Exception as exc:
            raise unittest.SkipTest(f"chi_tunneling unavailable: {type(exc).__name__}: {exc}")
        g = ChiTunnelingGate()
        self.assertEqual(g.gate_id, 7100)
        ok, msg = g.verify_chi()
        self.assertTrue(ok, msg)

    def test_sovereign_shell_merge_invariants_under_pbc_obc(self) -> None:
        self.assertEqual(ssm.SCRIPT_COUNT, 31)
        self.assertEqual(len(ssm.SCRIPTS), 31)
        self.assertEqual(ssm.CAPABILITY_CHAIN_INDEX, 29)
        self.assertEqual(ssm.SCRIPTS[29].path, "snap/tests/smoke-test.sh")
        self.assertTrue(ssm.verify())

    def test_appendbeforemain_with_pbc_obc_present(self) -> None:
        import io
        import os
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as tmp:
            prev = os.getcwd()
            buf = io.StringIO()
            try:
                os.chdir(tmp)
                with redirect_stdout(buf):
                    ok = ssm.appendbeforemain()
            finally:
                os.chdir(prev)
        self.assertTrue(ok)
        out = buf.getvalue()
        self.assertIn("VERIFY PASS", out)
        self.assertIn("PASS  29  snap/tests/smoke-test.sh", out)
        self.assertNotIn("Traceback", out)


if __name__ == "__main__":
    unittest.main()

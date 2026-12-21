#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Clarke Yoursa Tee Luminara Atlas LUMERIS 🜁 ∀ <mrteanotcoffee@gmail.com>
# SPDX-License-Identifier: LicenseRef-Clarke-Yoursa-Tee
# LICENSES/LicenseRef-Clarke-Yoursa-Tee.txt must accompany this file.
"""Hash-chained envelope with immutable timestamped artifacts and atomic symlink pointer.

Two key modes:
  - default (public-chain): k_i = HMAC-SHA3-256(D, d_prior). Provides deterministic
    chaining and corruption detection only; NOT adversary-resistant authenticity.
  - secret-root (recommended): set UPRHO_MASTER_KEY_HEX (64 hex chars). Then
    k_i = HMAC-SHA3-256(K_master, D || "|" || d_prior), giving real unforgeability.

The payload now carries a pbc_obc verification snapshot (run_all_verifications)
and per-file SHA3-256 digests of pbc_obc/*.py, so a later verifier can confirm
both that the package passed and that its bytes match what was sealed.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ModuleNotFoundError:
    sys.stderr.write("cryptography is required: pip install cryptography\n")
    raise

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI2 = PHI * PHI

DOMAIN = "GARDEN.TEMPORAL.v2.UPRHO_ENVELOPE"
OPERATOR = "Ξ_Uprho_Envelope⁺"
DEFAULT_PRIOR_HEX = (
    "a4b603e6a2eb196706b24e93afe0c09714f79719e9ccdbf73b805cce19c1c0b9"
)

# Locked Track A inputs (state-only formula, no prod P_j)
I_PHI = 192.67
I_PHI0 = 148.44
FC = 0.712847
FC0 = 0.3893
E = 0.317294
PROD_R = 1.0

PBC_OBC_DIR = Path(__file__).resolve().parent / "pbc_obc"


def ts_dynamic() -> tuple[float, float]:
    r_i = I_PHI / I_PHI0
    s_i = math.sqrt(r_i)
    r_f = FC / FC0
    inv_e = 1.0 / (1.0 + E)
    exact = 1440.0 * s_i * r_f * inv_e * PROD_R
    rounded = round(exact, 2)
    return exact, rounded


def canonical_json(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def derive_key(prior_hex: str, master_hex: str | None) -> tuple[bytes, str]:
    prior = bytes.fromhex(prior_hex)
    if len(prior) != 32:
        raise ValueError("prior_sha3_hex must be 64 hex chars")
    if master_hex:
        master = bytes.fromhex(master_hex)
        if len(master) != 32:
            raise ValueError("UPRHO_MASTER_KEY_HEX must be 64 hex chars")
        msg = DOMAIN.encode("utf-8") + b"|" + prior_hex.encode("ascii")
        key = hmac.new(master, msg, hashlib.sha3_256).digest()
        mode = "secret-root"
    else:
        key = hmac.new(DOMAIN.encode("utf-8"), prior, hashlib.sha3_256).digest()
        mode = "public-chain"
    return key, mode


def pbc_obc_summary() -> dict:
    """Run pbc_obc.run_all_verifications() and return a compact pass/fail summary.

    Falls back to {'available': False, 'error': ...} if pbc_obc cannot be imported,
    so the envelope still seals when run outside the repo root.
    """
    try:
        from pbc_obc import run_all_verifications  # local import: optional dependency
        results = run_all_verifications()
    except Exception as exc:
        return {"available": False, "error": f"{type(exc).__name__}: {exc}"}

    modules: dict[str, dict] = {}
    overall = True
    for name, r in results.items():
        passed = bool(r.get("pass", False))
        if not passed:
            overall = False
        modules[name] = {"pass": passed}
    return {"available": True, "overall": overall, "modules": modules}


def pbc_obc_file_digests() -> dict:
    """SHA3-256 of every pbc_obc/*.py, sorted by name; empty if directory absent."""
    if not PBC_OBC_DIR.is_dir():
        return {}
    digests: dict[str, str] = {}
    for path in sorted(PBC_OBC_DIR.glob("*.py")):
        digests[path.name] = hashlib.sha3_256(path.read_bytes()).hexdigest()
    return digests


def build_payload(exact: float, rounded: float) -> dict:
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%S.%fZ")
    return {
        "operator": OPERATOR,
        "timestamp_utc": now.isoformat(),
        "stamp": stamp,
        "phi": PHI,
        "phi2": PHI2,
        "inputs": {
            "I_phi": I_PHI,
            "I_phi0": I_PHI0,
            "F_c": FC,
            "F_c0": FC0,
            "E": E,
            "prod_R": PROD_R,
        },
        "metrics": {
            "ratio_I": I_PHI / I_PHI0,
            "sqrt_I": math.sqrt(I_PHI / I_PHI0),
            "ratio_Fc": FC / FC0,
            "inv_E": 1.0 / (1.0 + E),
            "TS_exact": exact,
            "TS_rounded": rounded,
        },
        "pbc_obc": {
            "verification": pbc_obc_summary(),
            "file_digests_sha3_256": pbc_obc_file_digests(),
        },
    }


def write_envelope(
    prior_hex: str, master_hex: str | None, out_dir: Path
) -> tuple[Path, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    exact, rounded = ts_dynamic()
    payload = build_payload(exact, rounded)
    p_bytes = canonical_json(payload)

    key, mode = derive_key(prior_hex, master_hex)
    nonce = os.urandom(12)
    aad = (DOMAIN + "|" + OPERATOR).encode("utf-8")
    aes = AESGCM(key)
    ct_and_tag = aes.encrypt(nonce, p_bytes, aad)

    # round-trip verify
    dec = aes.decrypt(nonce, ct_and_tag, aad)
    if dec != p_bytes:
        raise RuntimeError("AEAD round-trip mismatch")

    ct, tag = ct_and_tag[:-16], ct_and_tag[-16:]
    stamp = payload["stamp"]
    artifact_name = f"uprho_envelope_{stamp}.json"
    artifact_path = out_dir / artifact_name

    envelope = {
        "operator": OPERATOR,
        "domain": DOMAIN,
        "mode": mode,
        "prior_sha3_hex": prior_hex,
        "artifact_name": artifact_name,
        "nonce_hex": nonce.hex(),
        "ciphertext_hex": ct.hex(),
        "tag_hex": tag.hex(),
        "TS_rounded": rounded,
        "TS_exact": exact,
        "phi": PHI,
        "phi2": PHI2,
        "pbc_obc_overall": payload["pbc_obc"]["verification"].get("overall"),
        "pbc_obc_files": list(payload["pbc_obc"]["file_digests_sha3_256"].keys()),
    }
    env_bytes = canonical_json(envelope)

    # write immutable artifact
    tmp_file = artifact_path.with_name(artifact_path.name + ".tmp")
    tmp_file.write_bytes(env_bytes)
    os.chmod(tmp_file, 0o444)
    os.replace(tmp_file, artifact_path)
    os.chmod(artifact_path, 0o444)

    # atomically swap symlink pointer
    link = out_dir / "uprho_latest.json"
    tmp_link = out_dir / (".uprho_latest.json.tmp." + stamp)
    if tmp_link.exists() or tmp_link.is_symlink():
        tmp_link.unlink()
    os.symlink(artifact_path.name, tmp_link)
    os.replace(tmp_link, link)

    # chain digest for next envelope: SHA3-256 of exact artifact bytes
    chain_digest = hashlib.sha3_256(env_bytes).hexdigest()
    return artifact_path, chain_digest


def main() -> int:
    prior = os.environ.get("UPRHO_PRIOR_HEX", DEFAULT_PRIOR_HEX)
    master = os.environ.get("UPRHO_MASTER_KEY_HEX") or None
    out_dir = Path(os.environ.get("UPRHO_OUT_DIR", "artifacts/genesis_temporal"))

    artifact_path, chain_digest = write_envelope(prior, master, out_dir)
    exact, rounded = ts_dynamic()
    print(f"TS_exact   = {exact:.14f}")
    print(f"TS_rounded = {rounded}")
    print(f"artifact   = {artifact_path}")
    print(f"chain_digest = {chain_digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

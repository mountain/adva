"""Check an exact Cargo.lock profile succession without rewriting old evidence."""

from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import time

import blake3

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RECEIPT = HERE / "receipt.json"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def data_machine_profile(version: int, machine: bytes, cargo_lock: bytes) -> str:
    hasher = blake3.blake3(f"adva.data-machine.transition.v{version}\0".encode())
    hasher.update(machine)
    hasher.update(cargo_lock)
    return hasher.hexdigest()


def _git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout.strip()


@lru_cache(maxsize=1)
def check_current_succession() -> dict[str, object]:
    started = time.monotonic()
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    boundary = receipt["boundary"]
    predecessor = boundary["predecessor_commit"]
    integrated = boundary["integrated_commit"]
    _git("merge-base", "--is-ancestor", predecessor, integrated)
    _git("merge-base", "--is-ancestor", integrated, "HEAD")
    profile_paths = [
        "Cargo.lock",
        "crates/adva-witness/src/data_machine_v1.rs",
        "crates/adva-witness/src/data_machine_v2.rs",
    ]
    changed = _git(
        "diff", "--name-only", "--no-ext-diff", predecessor, integrated, "--", *profile_paths
    ).splitlines()
    assert changed == boundary["profile_input_changes"]
    assert not _git(
        "diff", "--name-only", "--no-ext-diff", integrated, "HEAD", "--", *profile_paths
    )

    cargo_lock = (ROOT / "Cargo.lock").read_bytes()
    assert sha256(cargo_lock) == boundary["current_cargo_lock_sha256"]
    current_profiles = {}
    for version in (1, 2):
        machine = (
            ROOT / f"crates/adva-witness/src/data_machine_v{version}.rs"
        ).read_bytes()
        expected = boundary["protected_machine_sha256"][f"v{version}"]
        assert sha256(machine) == expected
        current_profiles[f"v{version}"] = data_machine_profile(
            version, machine, cargo_lock
        )
        assert current_profiles[f"v{version}"] != boundary["historical_profiles"][
            f"v{version}"
        ]
    return {
        "status": "ExactProfileInputSuccessionChecked",
        "profile_input_changes": changed,
        "current_profiles": current_profiles,
        "wall_seconds": time.monotonic() - started,
        "search_candidates": 0,
        "correction_replays": 0,
    }


def verify_historical_profile(
    version: int,
    historical_machine: bytes,
    historical_cargo_lock: bytes,
    recorded_profile: str,
) -> str:
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    boundary = receipt["boundary"]
    key = f"v{version}"
    assert sha256(historical_machine) == boundary["protected_machine_sha256"][key]
    assert (
        sha256(historical_cargo_lock)
        == boundary["historical_cargo_lock_sha256"]
    )
    reconstructed = data_machine_profile(
        version, historical_machine, historical_cargo_lock
    )
    assert reconstructed == recorded_profile == boundary["historical_profiles"][key]
    current = check_current_succession()["current_profiles"][key]
    assert current != recorded_profile
    return current


if __name__ == "__main__":
    print(json.dumps(check_current_succession(), sort_keys=True))

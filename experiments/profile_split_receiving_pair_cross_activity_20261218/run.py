"""Reuse the profile-split receiving-pair boundary on bounded-mix evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import tarfile
import time


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "experiments/bounded_mix/evidence/v1-attempt-01"
sys.path.insert(0, str(ROOT))
from experiments.evidence_profile_succession_20261214.check import (  # noqa: E402
    verify_historical_profile,
)


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_digest(value: object) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return sha256(raw)


def read_selected(archive: Path, retention: dict, names: set[str]) -> dict[str, bytes]:
    selected: dict[str, bytes] = {}
    with tarfile.open(archive, "r:gz") as bundle:
        members = {member.name: member for member in bundle.getmembers()}
        assert names <= members.keys()
        for name in names:
            member = members[name]
            assert member.isfile() and Path(name).name == name
            source = bundle.extractfile(member)
            assert source is not None
            raw = source.read()
            entry = retention["files"][name]
            assert len(raw) == entry["bytes"]
            assert sha256(raw) == entry["sha256"]
            selected[name] = raw
    return selected


def save(path: Path, raw: bytes) -> None:
    with path.open("xb") as target:
        target.write(raw)


def main() -> dict[str, object]:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()

    started = time.monotonic()
    output = Path(arguments.output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    binary = Path(arguments.binary).resolve()
    retention_path = EVIDENCE / "retention.json"
    retention_raw = retention_path.read_bytes()
    retention = json.loads(retention_raw)
    archive = EVIDENCE / retention["archive"]
    assert sha256_file(archive) == retention["archive_sha256"]

    initial = {
        "cost.json",
        "source-manifest.json",
        "prefix.program.adva",
        "prefix.input.json",
        "prefix.run.adva",
    }
    first = read_selected(archive, retention, initial)
    cost = json.loads(first["cost.json"])
    manifest = json.loads(first["source-manifest.json"])
    machine_snapshot = manifest["crates/adva-witness/src/data_machine_v1.rs"]["snapshot"]
    cargo_snapshot = manifest["Cargo.lock"]["snapshot"]
    selected = {
        **first,
        **read_selected(archive, retention, {machine_snapshot, cargo_snapshot}),
    }

    historical_profile = cost["profile"]
    current_profile = verify_historical_profile(
        1,
        selected[machine_snapshot],
        selected[cargo_snapshot],
        historical_profile,
    )
    assert historical_profile != current_profile

    program = json.loads(selected["prefix.program.adva"])
    data = json.loads(selected["prefix.input.json"])
    checkpoint = json.loads(selected["prefix.run.adva"])
    assert checkpoint["program"] == program
    assert checkpoint["input"] == data
    assert checkpoint["fuel"] == 200000
    assert checkpoint["profile"] == historical_profile
    assert checkpoint["status"] == "Suspended"
    assert checkpoint["state"]["spent"] == 17
    call = next(entry for entry in cost["native_calls"] if entry["name"] == "prefix")
    assert call["sha256"] == sha256(selected["prefix.run.adva"])
    assert call["status"] == "Suspended" and call["steps"] == 17

    program_path = output / "bounded-mix-prefix.program.adva"
    input_path = output / "bounded-mix-prefix.input.json"
    checkpoint_path = output / "bounded-mix-prefix.checkpoint.adva"
    save(program_path, selected["prefix.program.adva"])
    save(input_path, selected["prefix.input.json"])
    save(checkpoint_path, selected["prefix.run.adva"])
    live_output = output / "bounded-mix-prefix.live-check.adva"
    command = [
        str(binary),
        "data-run-v1",
        str(program_path),
        "--input",
        str(input_path),
        "--fuel",
        "200000",
        "--quantum",
        "0",
        "--output",
        str(live_output),
        "--check",
        str(checkpoint_path),
    ]
    construction_seconds = time.monotonic() - started
    native_started = time.monotonic()
    result = subprocess.run(command, capture_output=True, timeout=30)
    native_seconds = time.monotonic() - native_started
    save(output / "live.stdout.txt", result.stdout)
    save(output / "live.stderr.txt", result.stderr)
    stderr = result.stderr.decode("utf-8")
    assert result.returncode == 2
    assert stderr.splitlines()[0] == "adva: checkpoint context mismatch"
    assert not live_output.exists()

    pair = {
        "schema": "adva.profile-split-receiving-pair.v0",
        "status": "HistoricalWitnessRetained/LiveContextRefused/CrossActivityReuse",
        "name": "bounded-mix-v1-prefix",
        "common_context": {
            "program_sha256": canonical_digest(program),
            "input_sha256": canonical_digest(data),
            "fuel": checkpoint["fuel"],
            "checkpoint_sha256": sha256(selected["prefix.run.adva"]),
        },
        "historical_witness": {
            "activity": "bounded_mix/v1-attempt-01",
            "profile": historical_profile,
            "state_sha256": canonical_digest(checkpoint["state"]),
            "spent": checkpoint["state"]["spent"],
            "frozen_binary_sha256": cost["binary_sha256"],
            "archive_sha256": retention["archive_sha256"],
            "retention_sha256": sha256(retention_raw),
            "source_manifest_sha256": sha256(selected["source-manifest.json"]),
        },
        "live_refusal": {
            "profile": current_profile,
            "binary_sha256": sha256_file(binary),
            "exit_code": result.returncode,
            "reason": "checkpoint context mismatch",
            "output_created": False,
        },
        "claim_boundary": {
            "cross_profile_semantic_equivalence": False,
            "historical_checkpoint_accepted_by_live_authority": False,
            "new_execution_claimed": False,
            "arithmetic_universality_supported": False,
            "hypothesized_arithmetic_truth_supported": False,
            "m6_filler_constructed": False,
        },
        "residual": "No native receiver for historical-profile checkpoints is constructed.",
    }
    serialization_started = time.monotonic()
    pair_raw = json.dumps(pair, indent=2, sort_keys=True).encode() + b"\n"
    save(output / "bounded-mix.profile-split-receiving-pair.json", pair_raw)
    serialization_seconds = time.monotonic() - serialization_started
    process_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    child_rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    result_record = {
        "schema": "adva.research.profile-split-cross-activity-reuse-result.v0",
        "status": "PassedCrossActivityReuse",
        "pair": pair,
        "cost": {
            "construction_and_validation_seconds_before_native": construction_seconds,
            "native_refusal_seconds": native_seconds,
            "serialization_seconds": serialization_seconds,
            "total_seconds_before_result_serialization": time.monotonic() - started,
            "native_calls": 1,
            "search_candidates": 0,
            "implementation_correction_replays": 0,
            "pair_bytes": len(pair_raw),
            "peak_rss_kib_process_linux": process_rss,
            "peak_rss_kib_children_linux": child_rss,
        },
        "comparison": {
            "without_word": "The archive checkpoint and live stderr remain separate artifacts with no serialized typed join.",
            "with_word": "One digest-bound record retains their shared non-profile context and distinct judgments.",
            "formal_expressive_power_claimed": False,
            "solver_cost_reduction_claimed": False,
            "added_formation_and_validation_cost_measured": True,
        },
    }
    result_raw = json.dumps(result_record, indent=2, sort_keys=True).encode() + b"\n"
    save(output / "result.json", result_raw)
    return result_record


if __name__ == "__main__":
    outcome = main()
    print(
        json.dumps(
            {
                "status": outcome["status"],
                "name": outcome["pair"]["name"],
                "native_calls": outcome["cost"]["native_calls"],
                "search_candidates": outcome["cost"]["search_candidates"],
            },
            sort_keys=True,
        )
    )

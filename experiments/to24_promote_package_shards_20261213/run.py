#!/usr/bin/env python3
"""Verify one promoted workspace candidate with package and target shards."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import resource
import shutil
import subprocess
import time
from pathlib import Path

SOURCE = "experiments/to24_promote_lint_inheritance_20261210"
PATCH = f"{SOURCE}/promote-with-lints.patch"
LOCK = f"{SOURCE}/Cargo.lock.promoted"
PRIOR = "experiments/to24_promote_test_shards_20261212"
EXPECTED_PATCH = "fa264f08dfe030967b9f6ee8eb12a35d33f15602d698e5026df957395efefa7f"
EXPECTED_LOCK = "c2294c9af1f94f0fd35eb04c1f64edc842499946d77a1bd5b58f7004369fb815"
EXPECTED_PRIOR_OUTCOME = "121f7df8942b870af864f7c349a0f1f76ae5a72593e9646651673ef80b1bcc00"
EXPECTED_PRIOR_ATTESTATION = "5b274d7df482958c887884df5658a0b03f0fca24977e1cb63dcef6ee1d0fc397"
EXPECTED_PATHS = [
    "Cargo.lock",
    "Cargo.toml",
    "experiments/to24_external_consumer_bridge_20261206/Cargo.toml",
    "experiments/to24_external_consumer_bridge_20261206/src/lib.rs",
    "experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml",
    "experiments/to24_issuer_deferred_inert_intake_20261202/src/lib.rs",
]
EXPECTED_PACKAGES = [
    "adva-external-genesis-bridge-candidate",
    "adva-ir",
    "adva-issuer-deferred-genesis-intake-candidate",
    "adva-labs-search",
    "adva-lisp",
    "adva-python",
    "adva-witness",
]
CORE_PACKAGES = [
    "adva-ir",
    "adva-lisp",
    "adva-labs-search",
    "adva-issuer-deferred-genesis-intake-candidate",
]
BRIDGE_PACKAGES = ["adva-external-genesis-bridge-candidate"]
PYTHON_PACKAGES = ["adva-python"]
NON_WITNESS = sorted(CORE_PACKAGES + BRIDGE_PACKAGES + PYTHON_PACKAGES)
WITNESS_TESTS = [
    "closure_transport", "data_machine", "data_machine_cli", "data_machine_v1",
    "data_machine_v2", "data_machine_v2_cli", "first_reveal", "hypothesis_formation",
    "inquiry_interface", "library_checkpoint", "library_cli", "magic_square",
    "mechanism_frontier", "native_run_cli", "persistence", "problem_value",
    "relation_cells", "reusable_witness", "symbol_surface_load", "trace_arithmetic",
    "trace_projection", "verification_boundary",
]
SHARD_TWO = WITNESS_TESTS[:11]
SHARD_THREE = WITNESS_TESTS[11:]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def execute(command: list[str], repo: Path) -> dict:
    started = time.perf_counter_ns()
    process = subprocess.run(command, cwd=repo, capture_output=True, check=False)
    return {
        "command": " ".join(command),
        "exit_code": process.returncode,
        "wall_ns": time.perf_counter_ns() - started,
        "stdout": process.stdout,
        "stderr": process.stderr,
    }


def receipt(run: dict) -> dict:
    combined = (run["stdout"] + b"\n" + run["stderr"]).decode("utf-8", "replace")
    results = [
        {"passed": int(a), "failed": int(b), "ignored": int(c)}
        for a, b, c in re.findall(
            r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored;",
            combined,
        )
    ]
    return {
        "exact_command": run["command"],
        "exit_code": run["exit_code"],
        "wall_ns": run["wall_ns"],
        "stdout_bytes": len(run["stdout"]),
        "stdout_sha256": digest(run["stdout"]),
        "stderr_bytes": len(run["stderr"]),
        "stderr_sha256": digest(run["stderr"]),
        "result_lines": results,
        "passed_total": sum(x["passed"] for x in results),
        "failed_total": sum(x["failed"] for x in results),
        "ignored_total": sum(x["ignored"] for x in results),
    }


def package_args(packages: list[str]) -> list[str]:
    return [item for package in packages for item in ("-p", package)]


def cargo_test(repo: Path, args: list[str]) -> dict:
    return execute(["timeout", "30s", "cargo", "test", "--locked", *args], repo)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    predecessor = {
        "patch_sha256": digest((repo / PATCH).read_bytes()),
        "lock_sha256": digest((repo / LOCK).read_bytes()),
        "prior_outcome_sha256": digest((repo / PRIOR / "outcome.json").read_bytes()),
        "prior_attestation_sha256": digest((repo / PRIOR / "attestation.json").read_bytes()),
    }
    predecessor_ok = predecessor == {
        "patch_sha256": EXPECTED_PATCH,
        "lock_sha256": EXPECTED_LOCK,
        "prior_outcome_sha256": EXPECTED_PRIOR_OUTCOME,
        "prior_attestation_sha256": EXPECTED_PRIOR_ATTESTATION,
    }

    formation_started = time.perf_counter_ns()
    apply_check = execute(["git", "apply", "--check", PATCH], repo)
    apply_run = execute(["git", "apply", PATCH], repo) if predecessor_ok and apply_check["exit_code"] == 0 else None
    if apply_run is not None and apply_run["exit_code"] == 0:
        shutil.copyfile(repo / LOCK, repo / "Cargo.lock")
    fetch_run = execute(["timeout", "30s", "cargo", "fetch", "--locked"], repo) if apply_run is not None and apply_run["exit_code"] == 0 else None
    format_run = execute(["timeout", "30s", "cargo", "fmt", "--all"], repo) if fetch_run is not None and fetch_run["exit_code"] == 0 else None
    metadata_run = execute(["timeout", "30s", "cargo", "metadata", "--locked", "--no-deps", "--format-version", "1"], repo) if format_run is not None and format_run["exit_code"] == 0 else None
    formation_ns = time.perf_counter_ns() - formation_started

    diff_names = execute(["git", "diff", "--name-only"], repo)
    changed_paths = sorted(x for x in diff_names["stdout"].decode().splitlines() if x)
    path_boundary_ok = changed_paths == EXPECTED_PATHS
    metadata = json.loads(metadata_run["stdout"]) if metadata_run is not None and metadata_run["exit_code"] == 0 else None
    package_names = sorted(x["name"] for x in metadata["packages"]) if metadata else []
    witness = next((x for x in metadata["packages"] if x["name"] == "adva-witness"), None) if metadata else None
    actual_tests = sorted(
        target["name"] for target in (witness or {}).get("targets", []) if "test" in target["kind"]
    )
    package_partition = CORE_PACKAGES + BRIDGE_PACKAGES + PYTHON_PACKAGES
    target_inventory_ok = bool(
        package_names == EXPECTED_PACKAGES
        and sorted(package_partition) == NON_WITNESS
        and len(package_partition) == len(set(package_partition))
        and actual_tests == WITNESS_TESTS
        and not (set(SHARD_TWO) & set(SHARD_THREE))
        and sorted(SHARD_TWO + SHARD_THREE) == WITNESS_TESTS
    )
    construction_ok = bool(
        predecessor_ok and apply_check["exit_code"] == 0 and apply_run is not None
        and apply_run["exit_code"] == 0 and fetch_run is not None
        and fetch_run["exit_code"] == 0 and format_run is not None
        and format_run["exit_code"] == 0 and metadata_run is not None
        and metadata_run["exit_code"] == 0 and path_boundary_ok and target_inventory_ok
    )

    routes: list[tuple[str, dict]] = []
    if construction_ok:
        routes.append(("route-1-core-packages", cargo_test(repo, package_args(CORE_PACKAGES))))
        routes.append(("route-1-bridge-package", cargo_test(repo, package_args(BRIDGE_PACKAGES))))
        routes.append(("route-1-python-package", cargo_test(repo, package_args(PYTHON_PACKAGES))))
        routes.append(("route-1-witness-units", cargo_test(repo, ["-p", "adva-witness", "--lib", "--bins"])))
        routes.append(("route-2-witness-tests", cargo_test(repo, ["-p", "adva-witness", *[item for test in SHARD_TWO for item in ("--test", test)]])))
        routes.append(("route-3-witness-tests", cargo_test(repo, ["-p", "adva-witness", *[item for test in SHARD_THREE for item in ("--test", test)]])))
        routes.append(("route-3-witness-docs", cargo_test(repo, ["-p", "adva-witness", "--doc"])))

    receipts = {name: receipt(run) for name, run in routes}
    passed_total = sum(x["passed_total"] for x in receipts.values())
    failed_total = sum(x["failed_total"] for x in receipts.values())
    all_commands_green = len(receipts) == 7 and all(x["exit_code"] == 0 for x in receipts.values())
    if not construction_ok:
        status = "UnknownPackageShardedIntegration/ConstructionOrCoverageInventoryFailed"
    elif not all_commands_green:
        status = "UnknownPackageShardedIntegration/TestShardFailedOrTimedOut"
    elif passed_total != 303 or failed_total != 0:
        status = "UnknownPackageShardedIntegration/TestCountMismatch"
    else:
        status = "PromotePackageShardedIntegrationPassed/Exact303Union"

    for label, run in [("apply-check", apply_check), ("apply", apply_run), ("fetch", fetch_run), ("format", format_run), ("metadata", metadata_run), *routes]:
        if run is not None:
            (output / f"{label}-stdout.txt").write_bytes(run["stdout"])
            (output / f"{label}-stderr.txt").write_bytes(run["stderr"])

    retained_files = []
    if status == "PromotePackageShardedIntegrationPassed/Exact303Union":
        for relative in EXPECTED_PATHS:
            source = repo / relative
            target = output / "retained" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            retained_files.append({"path": relative, "bytes": source.stat().st_size, "sha256": digest(source.read_bytes())})
        integration_diff = execute(["git", "diff", "--binary", "--", *EXPECTED_PATHS], repo)
        (output / "integration.patch").write_bytes(integration_diff["stdout"])

    outcome = {
        "schema": "adva.research.promote-package-shards.outcome.v0",
        "status": status,
        "source_commit": "PINNED_BY_WORKFLOW",
        "candidate": "exact predecessor promote-with-lints plus deterministic rustfmt",
        "predecessor": predecessor,
        "predecessor_ok": predecessor_ok,
        "prior_attempts_accounted": [48986926857, 48987347383, 48987917734],
        "changed_paths": changed_paths,
        "path_boundary_ok": path_boundary_ok,
        "coverage_inventory": {
            "workspace_packages": package_names,
            "expected_workspace_packages": EXPECTED_PACKAGES,
            "non_witness_partition": {
                "core": CORE_PACKAGES,
                "bridge": BRIDGE_PACKAGES,
                "python": PYTHON_PACKAGES,
                "intersection_empty": len(package_partition) == len(set(package_partition)),
                "union_complete": sorted(package_partition) == NON_WITNESS,
            },
            "witness_integration_targets": actual_tests,
            "expected_witness_integration_targets": WITNESS_TESTS,
            "shard_2_targets": SHARD_TWO,
            "shard_3_targets": SHARD_THREE,
            "intersection": sorted(set(SHARD_TWO) & set(SHARD_THREE)),
            "union_complete": sorted(SHARD_TWO + SHARD_THREE) == WITNESS_TESTS,
            "target_inventory_ok": target_inventory_ok,
        },
        "routes": {
            "route_1_package_partition_and_witness_units": {k: receipts[k] for k in ("route-1-core-packages", "route-1-bridge-package", "route-1-python-package", "route-1-witness-units") if k in receipts},
            "route_2_first_witness_integration_half": {"route-2-witness-tests": receipts["route-2-witness-tests"]} if "route-2-witness-tests" in receipts else {},
            "route_3_second_witness_integration_half_and_docs": {k: receipts[k] for k in ("route-3-witness-tests", "route-3-witness-docs") if k in receipts},
        },
        "test_totals": {"passed": passed_total, "failed": failed_total},
        "retained_files": retained_files,
        "cost": {
            "substantive_routes": 3,
            "test_commands": len(receipts),
            "integration_candidates": 1,
            "candidate_nodes": 1,
            "formation_ns": formation_ns,
            "dependency_fetch_ns": None if fetch_run is None else fetch_run["wall_ns"],
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "correction_replays": 0,
        },
        "residual": [
            "native adva-witness consumer call", "registry insertion and issuer authority",
            "Research 0090 global coverage", "Research 0092 promotion",
            "arithmetic universality", "hypothesized arithmetic truth", "M6 filler",
        ],
    }
    serialization_started = time.perf_counter_ns()
    outcome["cost"]["serialization_ns"] = 0
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialization_started
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    (output / "outcome.json").write_bytes(encoded)
    print(json.dumps({"status": status, "passed": passed_total, "failed": failed_total, "bytes": len(encoded), "sha256": digest(encoded), "cost": outcome["cost"]}, sort_keys=True))


if __name__ == "__main__":
    main()

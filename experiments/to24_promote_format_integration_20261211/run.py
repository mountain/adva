#!/usr/bin/env python3
"""Form and verify the selected promote integration under three bounded routes."""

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
EXPECTED_PATCH = "fa264f08dfe030967b9f6ee8eb12a35d33f15602d698e5026df957395efefa7f"
EXPECTED_LOCK = "c2294c9af1f94f0fd35eb04c1f64edc842499946d77a1bd5b58f7004369fb815"
EXPECTED_PATHS = [
    "Cargo.lock",
    "Cargo.toml",
    "experiments/to24_external_consumer_bridge_20261206/Cargo.toml",
    "experiments/to24_external_consumer_bridge_20261206/src/lib.rs",
    "experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml",
    "experiments/to24_issuer_deferred_inert_intake_20261202/src/lib.rs",
]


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


def receipt(run: dict, extra: dict | None = None) -> dict:
    value = {
        "exact_command": run["command"],
        "exit_code": run["exit_code"],
        "wall_ns": run["wall_ns"],
        "stdout_bytes": len(run["stdout"]),
        "stdout_sha256": digest(run["stdout"]),
        "stderr_bytes": len(run["stderr"]),
        "stderr_sha256": digest(run["stderr"]),
    }
    if extra:
        value.update(extra)
    return value


def parse_tests(run: dict) -> dict:
    combined = (run["stdout"] + b"\n" + run["stderr"]).decode("utf-8", "replace")
    lines = [
        {"passed": int(a), "failed": int(b), "ignored": int(c)}
        for a, b, c in re.findall(
            r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored;",
            combined,
        )
    ]
    return {
        "result_lines": lines,
        "passed_total": sum(line["passed"] for line in lines),
        "failed_total": sum(line["failed"] for line in lines),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    patch_path = repo / PATCH
    lock_path = repo / LOCK
    if digest(patch_path.read_bytes()) != EXPECTED_PATCH:
        raise ValueError("predecessor patch digest mismatch")
    if digest(lock_path.read_bytes()) != EXPECTED_LOCK:
        raise ValueError("predecessor lock digest mismatch")

    formation_started = time.perf_counter_ns()
    apply_check = execute(["git", "apply", "--check", PATCH], repo)
    apply_run = execute(["git", "apply", PATCH], repo) if apply_check["exit_code"] == 0 else None
    if apply_run is not None and apply_run["exit_code"] == 0:
        shutil.copyfile(lock_path, repo / "Cargo.lock")
    format_run = None
    if apply_run is not None and apply_run["exit_code"] == 0:
        format_run = execute(["timeout", "30s", "cargo", "fmt", "--all"], repo)
    formation_ns = time.perf_counter_ns() - formation_started

    diff_names = execute(["git", "diff", "--name-only"], repo)
    changed_paths = sorted(
        line for line in diff_names["stdout"].decode("utf-8", "replace").splitlines() if line
    )
    path_boundary_ok = changed_paths == EXPECTED_PATHS
    format_check = None
    if format_run is not None and format_run["exit_code"] == 0 and path_boundary_ok:
        format_check = execute(
            ["timeout", "30s", "cargo", "fmt", "--all", "--", "--check"], repo
        )

    route_one_ok = bool(
        apply_check["exit_code"] == 0
        and apply_run is not None
        and apply_run["exit_code"] == 0
        and format_run is not None
        and format_run["exit_code"] == 0
        and path_boundary_ok
        and format_check is not None
        and format_check["exit_code"] == 0
    )
    clippy = None
    if route_one_ok:
        clippy = execute(
            [
                "timeout", "30s", "cargo", "clippy", "--locked", "--workspace",
                "--all-targets", "--all-features", "--", "-D", "warnings",
            ],
            repo,
        )
    route_two_ok = bool(clippy is not None and clippy["exit_code"] == 0)
    tests = None
    parsed_tests = None
    if route_two_ok:
        tests = execute(
            ["timeout", "30s", "cargo", "test", "--locked", "--workspace"], repo
        )
        parsed_tests = parse_tests(tests)
    route_three_ok = bool(
        tests is not None
        and tests["exit_code"] == 0
        and parsed_tests is not None
        and parsed_tests["passed_total"] == 303
        and parsed_tests["failed_total"] == 0
    )

    if route_one_ok and route_two_ok and route_three_ok:
        status = "PromoteFormatIntegrationPassed/StandardRustRoutesGreen"
    elif not route_one_ok:
        status = "UnknownIntegration/FormattingOrPathBoundaryFailed"
    elif not route_two_ok:
        status = "UnknownIntegration/ClippyRouteFailedOrTimedOut"
    else:
        status = "UnknownIntegration/WorkspaceTestRouteFailedOrTimedOut"

    for label, run in [
        ("apply-check", apply_check),
        ("apply", apply_run),
        ("format", format_run),
        ("format-check", format_check),
        ("clippy", clippy),
        ("workspace-test", tests),
    ]:
        if run is not None:
            (output / f"{label}-stdout.txt").write_bytes(run["stdout"])
            (output / f"{label}-stderr.txt").write_bytes(run["stderr"])

    retained = output / "retained"
    file_receipts = []
    if status == "PromoteFormatIntegrationPassed/StandardRustRoutesGreen":
        for relative in EXPECTED_PATHS:
            source = repo / relative
            target = retained / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            file_receipts.append(
                {"path": relative, "bytes": source.stat().st_size, "sha256": digest(source.read_bytes())}
            )
        integration_diff = execute(["git", "diff", "--binary", "--", *EXPECTED_PATHS], repo)
        (output / "integration.patch").write_bytes(integration_diff["stdout"])

    outcome = {
        "schema": "adva.research.promote-format-integration.outcome.v0",
        "status": status,
        "source_commit": "PINNED_BY_WORKFLOW",
        "candidate": "promote-with-lint-inheritance plus deterministic rustfmt",
        "changed_paths": changed_paths,
        "expected_paths": EXPECTED_PATHS,
        "path_boundary_ok": path_boundary_ok,
        "route_1_format": {
            "apply_check": receipt(apply_check),
            "apply": None if apply_run is None else receipt(apply_run),
            "format_construction": None if format_run is None else receipt(format_run),
            "format_check": None if format_check is None else receipt(format_check),
        },
        "route_2_clippy": None if clippy is None else receipt(clippy),
        "route_3_workspace_tests": None if tests is None else receipt(tests, parsed_tests),
        "retained_files": file_receipts,
        "cost": {
            "routes": 3,
            "integration_candidates": 1,
            "candidate_nodes": 1,
            "formation_ns": formation_ns,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "correction_replays": 0,
        },
        "residual": [
            "adva-witness native consumer call",
            "registry insertion and issuer authority",
            "Research 0090 coverage",
            "Research 0092 promotion",
            "arithmetic universality",
            "hypothesized arithmetic truth",
            "M6 filler"
        ],
    }
    serialization_started = time.perf_counter_ns()
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialization_started
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    (output / "outcome.json").write_bytes(encoded)
    print(json.dumps({
        "status": status,
        "changed_paths": changed_paths,
        "passed": 0 if parsed_tests is None else parsed_tests["passed_total"],
        "failed": 0 if parsed_tests is None else parsed_tests["failed_total"],
        "bytes": len(encoded),
        "sha256": digest(encoded),
        "cost": outcome["cost"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()

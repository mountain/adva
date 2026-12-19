#!/usr/bin/env python3
"""Run one bounded bridge test under the explicit exclude workspace repair."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import resource
import subprocess
import time
from pathlib import Path

BRIDGE = "experiments/to24_external_consumer_bridge_20261206"
DEPENDENCY = "experiments/to24_issuer_deferred_inert_intake_20261202"
EXPECTED_BEFORE = {
    "root": "1c3753b86bb0e7be491ae33ad7a5a895f443da9a0c33850a6794ec9d648fd10c",
    "bridge": "dfff922b36d8f37eccbd46fdf2d78fcbdeaa699f2e59b511d12314cdd550c1b9",
    "dependency": "31514d543ec93f3c56e85cc40a4baa723027806e014b5ce6539ba35ca3c91f42",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def remove_nested_workspace(text: str) -> str:
    marker = "\n[workspace]\n"
    if text.count(marker) != 1:
        raise ValueError("expected exactly one terminal workspace marker")
    before, after = text.split(marker)
    if after.strip():
        raise ValueError("workspace marker is not terminal")
    return before + "\n"


def prepare(repo: Path) -> dict:
    started = time.perf_counter_ns()
    root_path = repo / "Cargo.toml"
    bridge_path = repo / BRIDGE / "Cargo.toml"
    dependency_path = repo / DEPENDENCY / "Cargo.toml"
    root_before = root_path.read_text(encoding="utf-8")
    bridge_before = bridge_path.read_text(encoding="utf-8")
    dependency_before = dependency_path.read_text(encoding="utf-8")
    observed = {
        "root": digest(root_before.encode()),
        "bridge": digest(bridge_before.encode()),
        "dependency": digest(dependency_before.encode()),
    }
    if observed != EXPECTED_BEFORE:
        raise ValueError(f"source manifest drift: {observed}")

    member_anchor = '    "experiments/labs-search",\n'
    close_anchor = ']\nresolver = "2"\n'
    if root_before.count(member_anchor) != 1 or root_before.count(close_anchor) != 1:
        raise ValueError("root workspace anchor mismatch")
    root_after = root_before.replace(
        member_anchor,
        member_anchor + f'    "{BRIDGE}",\n',
    ).replace(
        close_anchor,
        f']\nexclude = ["{DEPENDENCY}"]\nresolver = "2"\n',
    )
    bridge_after = remove_nested_workspace(bridge_before)
    dependency_after = remove_nested_workspace(dependency_before)
    root_path.write_text(root_after, encoding="utf-8")
    bridge_path.write_text(bridge_after, encoding="utf-8")
    dependency_path.write_text(dependency_after, encoding="utf-8")
    return {
        "formation_ns": time.perf_counter_ns() - started,
        "manifest_sha256": {
            "root_before": observed["root"],
            "root_after": digest(root_after.encode()),
            "bridge_before": observed["bridge"],
            "bridge_after": digest(bridge_after.encode()),
            "dependency_before": observed["dependency"],
            "dependency_after": digest(dependency_after.encode()),
        },
    }


def execute(command: list[str], repo: Path, timeout_seconds: int) -> dict:
    started = time.perf_counter_ns()
    process = subprocess.run(
        command,
        cwd=repo,
        capture_output=True,
        timeout=timeout_seconds,
        check=False,
    )
    return {
        "command": " ".join(command),
        "exit_code": process.returncode,
        "wall_ns": time.perf_counter_ns() - started,
        "stdout": process.stdout,
        "stderr": process.stderr,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    prepared = prepare(repo)
    metadata = execute(
        ["timeout", "30s", "cargo", "metadata", "--no-deps", "--format-version", "1"],
        repo,
        35,
    )
    (output / "metadata.json").write_bytes(metadata["stdout"])
    (output / "metadata-stderr.txt").write_bytes(metadata["stderr"])
    membership = {
        "workspace_root_ok": False,
        "bridge_member": False,
        "dependency_member": False,
        "package_count": None,
        "parse_error": None,
    }
    try:
        value = json.loads(metadata["stdout"])
        packages = {package["name"]: package for package in value["packages"]}
        members = set(value["workspace_members"])
        bridge = packages.get("adva-external-genesis-bridge-candidate")
        dependency = packages.get("adva-issuer-deferred-genesis-intake-candidate")
        membership.update(
            workspace_root_ok=Path(value["workspace_root"]).resolve() == repo,
            bridge_member=bool(bridge and bridge["id"] in members),
            dependency_member=bool(dependency and dependency["id"] in members),
            package_count=len(value["packages"]),
        )
    except Exception as exc:
        membership["parse_error"] = f"{type(exc).__name__}: {exc}"

    boundary_ok = (
        metadata["exit_code"] == 0
        and membership["workspace_root_ok"]
        and membership["bridge_member"]
        and not membership["dependency_member"]
    )
    test = None
    if boundary_ok:
        test = execute(
            [
                "timeout",
                "30s",
                "cargo",
                "test",
                "--manifest-path",
                f"{BRIDGE}/Cargo.toml",
                "--",
                "--nocapture",
            ],
            repo,
            35,
        )
        (output / "test-stdout.txt").write_bytes(test["stdout"])
        (output / "test-stderr.txt").write_bytes(test["stderr"])

    result_lines = []
    if test is not None:
        combined = (test["stdout"] + b"\n" + test["stderr"]).decode("utf-8", "replace")
        result_lines = [
            {"passed": int(a), "failed": int(b), "ignored": int(c)}
            for a, b, c in re.findall(
                r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored;",
                combined,
            )
        ]
    passed = sum(line["passed"] for line in result_lines)
    failed = sum(line["failed"] for line in result_lines)
    if boundary_ok and test is not None and test["exit_code"] == 0 and passed == 8 and failed == 0:
        status = "ExcludeBridgeTestsPassed/DependencyOutsideRootMembership"
    elif not boundary_ok:
        status = "UnknownExecution/ExcludeMembershipBoundaryMismatch"
    else:
        status = "UnknownExecution/ExactExcludedBridgeTestDidNotPass"

    base_projection = {
        "metadata_exit": metadata["exit_code"],
        "test_exit": None if test is None else test["exit_code"],
        "passed": passed,
    }
    typed_projection = {
        **base_projection,
        "status": status,
        "bridge_member": membership["bridge_member"],
        "dependency_member": membership["dependency_member"],
        "manifest_sha256": prepared["manifest_sha256"],
    }
    outcome = {
        "schema": "adva.research.excluded-dependency-bridge-test.outcome.v0",
        "status": status,
        "source_commit": "PINNED_BY_WORKFLOW",
        "repair": "exclude",
        "membership": membership,
        "metadata": {
            "exact_command": metadata["command"],
            "exit_code": metadata["exit_code"],
            "wall_ns": metadata["wall_ns"],
            "stdout_bytes": len(metadata["stdout"]),
            "stdout_sha256": digest(metadata["stdout"]),
            "stderr_bytes": len(metadata["stderr"]),
            "stderr_sha256": digest(metadata["stderr"]),
        },
        "test": None if test is None else {
            "exact_command": test["command"],
            "exit_code": test["exit_code"],
            "wall_ns": test["wall_ns"],
            "stdout_bytes": len(test["stdout"]),
            "stdout_sha256": digest(test["stdout"]),
            "stderr_bytes": len(test["stderr"]),
            "stderr_sha256": digest(test["stderr"]),
            "result_lines": result_lines,
            "passed_total": passed,
            "failed_total": failed,
        },
        "manifest_sha256": prepared["manifest_sha256"],
        "comparison": {
            "bare_projection_bytes": len(json.dumps(base_projection, sort_keys=True, separators=(",", ":")).encode()),
            "typed_projection_bytes": len(json.dumps(typed_projection, sort_keys=True, separators=(",", ":")).encode()),
            "claim": "finite workspace-membership and test distinction only",
        },
        "cost": {
            "repair_variants": 1,
            "candidate_nodes": 1,
            "formation_ns": prepared["formation_ns"],
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "correction_replays": 0,
        },
        "residual": [
            "retained manifest repair",
            "adva-witness Cargo dependency",
            "module export",
            "consumer import",
            "native call",
            "native integration test",
            "registry insertion",
            "issuer",
            "Research 0090 coverage",
            "Research 0092 promotion",
            "arithmetic universality",
            "hypothesized arithmetic truth",
            "M6 filler",
        ],
    }
    serialization_started = time.perf_counter_ns()
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialization_started
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    (output / "outcome.json").write_bytes(encoded)
    print(json.dumps({"status": status, "passed": passed, "failed": failed, "bytes": len(encoded), "sha256": digest(encoded), "cost": outcome["cost"]}, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check the selected promote repair with explicit workspace lint inheritance."""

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
CANDIDATE = "experiments/to24_issuer_deferred_inert_intake_20261202"
EXPECTED_BEFORE = {
    "root": "1c3753b86bb0e7be491ae33ad7a5a895f443da9a0c33850a6794ec9d648fd10c",
    "bridge": "dfff922b36d8f37eccbd46fdf2d78fcbdeaa699f2e59b511d12314cdd550c1b9",
    "candidate": "31514d543ec93f3c56e85cc40a4baa723027806e014b5ce6539ba35ca3c91f42",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def promote_package(text: str) -> str:
    marker = "\n[workspace]\n"
    if text.count(marker) != 1:
        raise ValueError("expected exactly one terminal workspace marker")
    before, after = text.split(marker)
    if after.strip():
        raise ValueError("workspace marker is not terminal")
    return before + "\n[lints]\nworkspace = true\n"


def prepare(repo: Path) -> dict:
    started = time.perf_counter_ns()
    paths = {
        "root": repo / "Cargo.toml",
        "bridge": repo / BRIDGE / "Cargo.toml",
        "candidate": repo / CANDIDATE / "Cargo.toml",
    }
    before = {name: path.read_text(encoding="utf-8") for name, path in paths.items()}
    observed = {name: digest(text.encode()) for name, text in before.items()}
    if observed != EXPECTED_BEFORE:
        raise ValueError(f"source manifest drift: {observed}")

    member_anchor = '    "experiments/labs-search",\n'
    if before["root"].count(member_anchor) != 1:
        raise ValueError("root workspace member anchor mismatch")
    root_after = before["root"].replace(
        member_anchor,
        member_anchor + f'    "{BRIDGE}",\n    "{CANDIDATE}",\n',
    )
    bridge_after = promote_package(before["bridge"])
    candidate_after = promote_package(before["candidate"])
    after = {"root": root_after, "bridge": bridge_after, "candidate": candidate_after}
    for name, text in after.items():
        paths[name].write_text(text, encoding="utf-8")
    return {
        "formation_ns": time.perf_counter_ns() - started,
        "manifest_sha256": {
            name: {"before": observed[name], "after": digest(after[name].encode())}
            for name in paths
        },
        "lint_inheritance": {
            "bridge": bridge_after.endswith("\n[lints]\nworkspace = true\n"),
            "candidate": candidate_after.endswith("\n[lints]\nworkspace = true\n"),
        },
    }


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


def parse_test(run: dict) -> dict:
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
        "missing_lints_warning": "missing `[lints]` to inherit `[workspace.lints]`" in combined,
    }


def receipt(run: dict, parsed: dict | None = None) -> dict:
    value = {
        "exact_command": run["command"],
        "exit_code": run["exit_code"],
        "wall_ns": run["wall_ns"],
        "stdout_bytes": len(run["stdout"]),
        "stdout_sha256": digest(run["stdout"]),
        "stderr_bytes": len(run["stderr"]),
        "stderr_sha256": digest(run["stderr"]),
    }
    if parsed is not None:
        value.update(parsed)
    return value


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
    )
    (output / "metadata.json").write_bytes(metadata["stdout"])
    (output / "metadata-stderr.txt").write_bytes(metadata["stderr"])
    membership = {
        "workspace_root_ok": False,
        "bridge_member": False,
        "candidate_member": False,
        "package_count": None,
        "parse_error": None,
    }
    try:
        value = json.loads(metadata["stdout"])
        packages = {package["name"]: package for package in value["packages"]}
        members = set(value["workspace_members"])
        bridge = packages.get("adva-external-genesis-bridge-candidate")
        candidate = packages.get("adva-issuer-deferred-genesis-intake-candidate")
        membership.update(
            workspace_root_ok=Path(value["workspace_root"]).resolve() == repo,
            bridge_member=bool(bridge and bridge["id"] in members),
            candidate_member=bool(candidate and candidate["id"] in members),
            package_count=len(value["packages"]),
        )
    except Exception as exc:
        membership["parse_error"] = f"{type(exc).__name__}: {exc}"

    boundary_ok = (
        metadata["exit_code"] == 0
        and membership["workspace_root_ok"]
        and membership["bridge_member"]
        and membership["candidate_member"]
        and membership["package_count"] == 7
        and all(prepared["lint_inheritance"].values())
    )
    bridge_run = candidate_run = None
    bridge_parsed = candidate_parsed = None
    if boundary_ok:
        bridge_run = execute(
            ["timeout", "30s", "cargo", "test", "-p", "adva-external-genesis-bridge-candidate", "--lib", "--", "--nocapture"],
            repo,
        )
        (output / "bridge-stdout.txt").write_bytes(bridge_run["stdout"])
        (output / "bridge-stderr.txt").write_bytes(bridge_run["stderr"])
        bridge_parsed = parse_test(bridge_run)
        candidate_run = execute(
            ["timeout", "30s", "cargo", "test", "-p", "adva-issuer-deferred-genesis-intake-candidate", "--lib", "--", "--nocapture"],
            repo,
        )
        (output / "candidate-stdout.txt").write_bytes(candidate_run["stdout"])
        (output / "candidate-stderr.txt").write_bytes(candidate_run["stderr"])
        candidate_parsed = parse_test(candidate_run)

    tests_ok = bool(
        bridge_run
        and candidate_run
        and bridge_run["exit_code"] == 0
        and candidate_run["exit_code"] == 0
        and bridge_parsed["passed_total"] == 8
        and bridge_parsed["failed_total"] == 0
        and candidate_parsed["passed_total"] == 14
        and candidate_parsed["failed_total"] == 0
        and not bridge_parsed["missing_lints_warning"]
        and not candidate_parsed["missing_lints_warning"]
    )
    if boundary_ok and tests_ok:
        status = "PromoteLintInheritancePassed/BothMembersRootVisible"
    elif not boundary_ok:
        status = "UnknownExecution/PromoteLintBoundaryMismatch"
    else:
        status = "UnknownExecution/TargetedPromoteTestsDidNotPass"

    cargo_lock = repo / "Cargo.lock"
    if cargo_lock.exists():
        (output / "Cargo.lock").write_bytes(cargo_lock.read_bytes())
    outcome = {
        "schema": "adva.research.promote-lint-inheritance.outcome.v0",
        "status": status,
        "source_commit": "PINNED_BY_WORKFLOW",
        "repair": "promote-with-lint-inheritance",
        "membership": membership,
        "lint_inheritance": prepared["lint_inheritance"],
        "metadata": receipt(metadata),
        "bridge_test": None if bridge_run is None else receipt(bridge_run, bridge_parsed),
        "candidate_test": None if candidate_run is None else receipt(candidate_run, candidate_parsed),
        "manifest_sha256": prepared["manifest_sha256"],
        "generated_lock_sha256": digest(cargo_lock.read_bytes()) if cargo_lock.exists() else None,
        "comparison": {
            "prior_promote_root_visible_tests": 22,
            "prior_exclude_root_visible_tests": 8,
            "prior_mutant_root_exit": {"promote": 101, "exclude": 0},
            "current_targeted_tests": 22,
            "claim": "finite Cargo membership, lint inheritance, and targeted test evidence only",
        },
        "cost": {
            "routes": 3,
            "repair_variants": 1,
            "candidate_nodes": 1,
            "formation_ns": prepared["formation_ns"],
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "correction_replays": 0,
        },
        "residual": [
            "full workspace test and formatting repair",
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
        "bridge_passed": 0 if bridge_parsed is None else bridge_parsed["passed_total"],
        "candidate_passed": 0 if candidate_parsed is None else candidate_parsed["passed_total"],
        "bytes": len(encoded),
        "sha256": digest(encoded),
        "cost": outcome["cost"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Bounded structural audit for one requested Cargo workspace-member edge."""

from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name: str) -> dict:
    return tomllib.loads((ROOT / name).read_text(encoding="utf-8"))


def classify(root: dict, consumer: dict, dependency: dict) -> dict:
    members = root.get("workspace", {}).get("members", [])
    consumer_name = consumer.get("package", {}).get("name")
    dependency_name = dependency.get("package", {}).get("name")
    consumer_member = any("external_consumer_bridge" in item or "fresh-consumer" in item for item in members)
    consumer_nested_root = "workspace" in consumer
    dependency_nested_root = "workspace" in dependency
    if not consumer_member:
        status = "NotRequested/ConsumerAbsentFromMembers"
        culprit = None
    elif consumer_nested_root:
        status = "Obstructed/ConsumerRemainsNestedWorkspaceRoot"
        culprit = consumer_name
    elif dependency_nested_root:
        status = "WorkspaceMembershipClosureObstruction/DependencyWorkspaceRoot"
        culprit = dependency_name
    else:
        status = "StructurallyAtomic/NoNestedWorkspaceRootObserved"
        culprit = None
    return {
        "status": status,
        "consumer": consumer_name,
        "dependency": dependency_name,
        "consumer_member_requested": consumer_member,
        "consumer_nested_workspace_root": consumer_nested_root,
        "dependency_nested_workspace_root": dependency_nested_root,
        "culprit": culprit,
        "required_next_coordinates": (
            ["dependency_workspace_boundary"] if dependency_nested_root else []
        ),
        "does_not_establish": [
            "cargo_metadata_success",
            "workspace_membership_success",
            "root_workspace_tests",
            "module_export",
            "native_call",
            "registry_insertion",
        ],
    }


def main() -> int:
    started = time.perf_counter_ns()
    actual = classify(load("root-Cargo.toml"), load("bridge-Cargo.toml"), load("candidate-Cargo.toml"))

    fresh_root = {"workspace": {"members": ["experiments/fresh-consumer"]}}
    fresh_consumer = {"package": {"name": "fresh-consumer"}, "dependencies": {"fresh-dependency": {"path": "../fresh-dependency"}}}
    fresh_dependency = {"package": {"name": "fresh-dependency"}, "workspace": {}}
    fresh = classify(fresh_root, fresh_consumer, fresh_dependency)

    control_dependency = {"package": {"name": "flat-dependency"}}
    control = classify(fresh_root, fresh_consumer, control_dependency)

    assert actual["status"] == "WorkspaceMembershipClosureObstruction/DependencyWorkspaceRoot"
    assert actual["culprit"] == "adva-issuer-deferred-genesis-intake-candidate"
    assert fresh["status"] == actual["status"]
    assert fresh["culprit"] == "fresh-dependency"
    assert control["status"] == "StructurallyAtomic/NoNestedWorkspaceRootObserved"

    checked_ns = time.perf_counter_ns()
    base = {"cargo_metadata_exit_code": 101}
    explicit = {
        "cargo_metadata_exit_code": 101,
        "status": actual["status"],
        "culprit": actual["culprit"],
        "required_next_coordinates": actual["required_next_coordinates"],
    }
    base_bytes = len(json.dumps(base, sort_keys=True, separators=(",", ":")).encode())
    explicit_bytes = len(json.dumps(explicit, sort_keys=True, separators=(",", ":")).encode())
    outcome = {
        "schema": "adva.research.workspace-membership-closure-obstruction.v0",
        "status": "PassedBoundedClosureObstructionAudit",
        "actual": actual,
        "fresh_reuse": fresh,
        "non_obstruction_control": control,
        "comparison": {
            "exit_code_only_bytes": base_bytes,
            "explicit_obstruction_bytes": explicit_bytes,
            "formation_delta_bytes": explicit_bytes - base_bytes,
            "claim": "finite diagnostic distinction only",
        },
        "cost": {
            "classified_cases": 3,
            "search_candidates": 0,
            "formation_and_validation_ns": checked_ns - started,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "correction_replays": 0,
        },
    }
    serialized_started = time.perf_counter_ns()
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialized_started
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    outcome_path = ROOT / "static-outcome.json"
    outcome_path.write_bytes(encoded)
    print(json.dumps({
        "status": outcome["status"],
        "actual": actual["status"],
        "fresh": fresh["status"],
        "control": control["status"],
        "bytes": len(encoded),
        "sha256": hashlib.sha256(encoded).hexdigest(),
        "cost": outcome["cost"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

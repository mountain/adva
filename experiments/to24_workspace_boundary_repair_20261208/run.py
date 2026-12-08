#!/usr/bin/env python3
"""Construct and compare two bounded Cargo workspace-boundary repairs."""

from __future__ import annotations

import argparse
import hashlib
import json
import resource
import subprocess
import time
from pathlib import Path

BRIDGE = "experiments/to24_external_consumer_bridge_20261206"
DEPENDENCY = "experiments/to24_issuer_deferred_inert_intake_20261202"


def remove_nested_workspace(text: str) -> str:
    marker = "\n[workspace]\n"
    if text.count(marker) != 1:
        raise ValueError("expected exactly one terminal workspace marker")
    before, after = text.split(marker)
    if after.strip():
        raise ValueError("workspace marker is not terminal")
    return before + "\n"


def add_members(root_text: str, paths: list[str]) -> str:
    marker = '    "experiments/labs-search",\n'
    if root_text.count(marker) != 1:
        raise ValueError("root member anchor mismatch")
    addition = "".join(f'    "{path}",\n' for path in paths)
    return root_text.replace(marker, marker + addition)


def add_exclude(root_text: str, path: str) -> str:
    marker = "]\nresolver = \"2\"\n"
    if root_text.count(marker) != 1:
        raise ValueError("root workspace close mismatch")
    return root_text.replace(marker, f']\nexclude = ["{path}"]\nresolver = "2"\n')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def prepare(repo: Path, mode: str) -> dict:
    root_path = repo / "Cargo.toml"
    bridge_path = repo / BRIDGE / "Cargo.toml"
    dependency_path = repo / DEPENDENCY / "Cargo.toml"
    root_before = root_path.read_text(encoding="utf-8")
    bridge_before = bridge_path.read_text(encoding="utf-8")
    dependency_before = dependency_path.read_text(encoding="utf-8")

    if mode == "promote":
        root_after = add_members(root_before, [BRIDGE, DEPENDENCY])
    elif mode == "exclude":
        root_after = add_exclude(add_members(root_before, [BRIDGE]), DEPENDENCY)
    else:
        raise ValueError(mode)
    bridge_after = remove_nested_workspace(bridge_before)
    dependency_after = remove_nested_workspace(dependency_before)

    root_path.write_text(root_after, encoding="utf-8")
    bridge_path.write_text(bridge_after, encoding="utf-8")
    dependency_path.write_text(dependency_after, encoding="utf-8")
    return {
        "mode": mode,
        "coordinate_changes": (
            ["bridge_member", "dependency_member", "bridge_nested_root_removed", "dependency_nested_root_removed"]
            if mode == "promote"
            else ["bridge_member", "dependency_excluded", "bridge_nested_root_removed", "dependency_nested_root_removed"]
        ),
        "manifest_sha256": {
            "root_before": sha256(root_before.encode()),
            "root_after": sha256(root_after.encode()),
            "bridge_before": sha256(bridge_before.encode()),
            "bridge_after": sha256(bridge_after.encode()),
            "dependency_before": sha256(dependency_before.encode()),
            "dependency_after": sha256(dependency_after.encode()),
        },
    }


def run_variant(repo: Path, mode: str, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    prepared = prepare(repo, mode)
    command = ["timeout", "30s", "cargo", "metadata", "--no-deps", "--format-version", "1"]
    started = time.perf_counter_ns()
    process = subprocess.run(command, cwd=repo, capture_output=True, timeout=35, check=False)
    ended = time.perf_counter_ns()
    stdout = process.stdout
    stderr = process.stderr
    (output / "metadata.json").write_bytes(stdout)
    (output / "stderr.txt").write_bytes(stderr)

    bridge_member = False
    dependency_member = False
    workspace_root_ok = False
    package_count = None
    parse_error = None
    try:
        metadata = json.loads(stdout)
        by_name = {p["name"]: p for p in metadata["packages"]}
        member_ids = set(metadata["workspace_members"])
        bridge = by_name.get("adva-external-genesis-bridge-candidate")
        dependency = by_name.get("adva-issuer-deferred-genesis-intake-candidate")
        bridge_member = bool(bridge and bridge["id"] in member_ids)
        dependency_member = bool(dependency and dependency["id"] in member_ids)
        workspace_root_ok = Path(metadata["workspace_root"]).resolve() == repo.resolve()
        package_count = len(metadata["packages"])
    except Exception as exc:
        parse_error = f"{type(exc).__name__}: {exc}"

    record = {
        "schema": "adva.research.workspace-boundary-repair.variant.v0",
        **prepared,
        "exact_command": "timeout 30s cargo metadata --no-deps --format-version 1",
        "exit_code": process.returncode,
        "wall_ns": ended - started,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        "stdout_bytes": len(stdout),
        "stdout_sha256": sha256(stdout),
        "stderr_bytes": len(stderr),
        "stderr_sha256": sha256(stderr),
        "metadata_parse_error": parse_error,
        "workspace_root_ok": workspace_root_ok,
        "bridge_member": bridge_member,
        "dependency_member": dependency_member,
        "package_count": package_count,
    }
    (output / "variant.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"mode": mode, "exit_code": process.returncode, "bridge_member": bridge_member, "dependency_member": dependency_member, "wall_ns": ended - started}, sort_keys=True))


def compare(output: Path) -> None:
    started = time.perf_counter_ns()
    promote = json.loads((output / "promote" / "variant.json").read_text(encoding="utf-8"))
    exclude = json.loads((output / "exclude" / "variant.json").read_text(encoding="utf-8"))
    if promote["exit_code"] == 0 and exclude["exit_code"] == 0:
        status = "BothRepairsMetadataValid/DifferentDependencyMembership"
    elif promote["exit_code"] == 0:
        status = "PromoteOnlyMetadataValid"
    elif exclude["exit_code"] == 0:
        status = "ExcludeOnlyMetadataValid"
    else:
        status = "NeitherRepairMetadataValid"
    assertions = {
        "promote_bridge_member": promote["bridge_member"],
        "promote_dependency_member": promote["dependency_member"],
        "exclude_bridge_member": exclude["bridge_member"],
        "exclude_dependency_not_member": not exclude["dependency_member"],
        "both_workspace_roots_match": promote["workspace_root_ok"] and exclude["workspace_root_ok"],
    }
    base = {"promote_exit": promote["exit_code"], "exclude_exit": exclude["exit_code"]}
    typed = {**base, "status": status, "assertions": assertions, "coordinate_changes": {"promote": promote["coordinate_changes"], "exclude": exclude["coordinate_changes"]}}
    formation_ns = time.perf_counter_ns() - started
    outcome = {
        "schema": "adva.research.workspace-boundary-repair-comparison.outcome.v0",
        "status": status,
        "assertions": assertions,
        "variants": {"promote": promote, "exclude": exclude},
        "comparison": {
            "exit_only_bytes": len(json.dumps(base, sort_keys=True, separators=(",", ":")).encode()),
            "typed_comparison_bytes": len(json.dumps(typed, sort_keys=True, separators=(",", ":")).encode()),
            "claim": "finite authority-residual distinction only"
        },
        "cost": {"variants": 2, "search_candidates": 2, "comparison_formation_ns": formation_ns, "correction_replays": 0},
        "residual": ["cargo tests", "module export", "module import", "native call", "registry insertion", "issuer", "Research 0090 coverage", "Research 0092 promotion", "arithmetic universality", "hypothesized arithmetic truth", "M6 filler"]
    }
    serialization_started = time.perf_counter_ns()
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialization_started
    encoded = json.dumps(outcome, indent=2, sort_keys=True).encode() + b"\n"
    (output / "outcome.json").write_bytes(encoded)
    print(json.dumps({"status": status, "bytes": len(encoded), "sha256": sha256(encoded), "assertions": assertions, "cost": outcome["cost"]}, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path)
    parser.add_argument("--mode", choices=["promote", "exclude"])
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    if args.compare:
        compare(args.output)
    else:
        if args.repo is None or args.mode is None:
            parser.error("--repo and --mode are required for a variant")
        run_variant(args.repo.resolve(), args.mode, args.output.resolve() / args.mode)


if __name__ == "__main__":
    main()

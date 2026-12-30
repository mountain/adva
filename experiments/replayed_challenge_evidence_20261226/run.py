"""Replay one pinned checker case and apply its evidence at two occurrences."""
import hashlib
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "role_binding_crosscheck_20261223"
MARKER = b"const started = now();"
DRIVER = r"""
const root = process.argv[2];
const plan = JSON.parse(process.argv[3]);
const base = JSON.parse(fs.readFileSync(path.join(root, "binding.json")));
const reference = fs.readFileSync(path.join(root, "source-reference-receipt.json"));
const native = fs.readFileSync(path.join(root, "source-native-evidence.json"));
const mutated = mutateBinding(base, (copy) => {
  for (const field of plan.reverse_fields) copy[field].reverse();
});
process.stdout.write(JSON.stringify({
  plan, binding: mutated,
  verdict: evaluate(mutated, reference, native),
}) + "\n");
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, name):
    if not ok:
        raise ValueError(name)


def apply(pending, target, observation, obligation):
    # The submitted target is a separate label: compare the observed input
    # itself so that changing the label alone cannot turn it into new evidence.
    if pending[target]["reverse_fields"] != observation["plan"]["reverse_fields"]:
        return {"reason": "ObservationMismatch", "pending": list(pending)}
    if observation["verdict"] != obligation:
        return {"reason": "VerdictMismatch", "pending": list(pending)}
    return {"reason": "Resolved", "pending": [item for item in pending if item != target]}


def main():
    start = time.perf_counter_ns()
    raw_contract = (HERE / "contract.json").read_bytes()
    contract = json.loads(raw_contract)
    parts = {file: (INPUT / file).read_bytes() for file in contract["fixture_pins"]}
    actual_pins = {file: sha(raw) for file, raw in parts.items()}
    require(actual_pins == contract["fixture_pins"], "source pins")
    require(parts["verifier.mjs"].count(MARKER) == 1, "definition boundary")
    input_ns = time.perf_counter_ns() - start
    phase = time.perf_counter_ns()
    r1, r2 = contract["occurrences"]
    pending = {item["id"]: item for item in (r1, r2)}
    require(list(pending) == ["R1", "R2"], "exact two occurrences")
    require(r1["reverse_fields"] == ["source_order"] and
            r2["reverse_fields"] == ["source_order", "sources"], "frozen grammar")
    prefix = parts["verifier.mjs"].split(MARKER)[0]
    module = prefix + DRIVER.encode()
    construction_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    child = subprocess.run(
        ["node", "--input-type=module", "-", str(INPUT), json.dumps(r1)],
        input=module, capture_output=True, check=True,
        timeout=contract["budget"]["child_timeout_seconds"],
    )
    checker_wall_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    observed = json.loads(child.stdout)
    original = json.loads(parts["binding.json"])
    mutated = observed["binding"]
    require(observed["plan"] == r1, "observed plan")
    require(mutated["source_order"] == original["source_order"][::-1], "observed role order")
    require(mutated["sources"] == original["sources"], "observed source order")
    require({k for k in original if original[k] != mutated[k]} == {"source_order", "binding_sha256"},
            "unexpected edit")
    require(observed["verdict"] == contract["obligation"], "obligation not established")
    require(all((INPUT / file).read_bytes() == raw for file, raw in parts.items()), "inputs changed")
    verification_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    primary = apply(pending, "R1", observed, contract["obligation"])
    primary_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    reuse = apply(pending, "R2", observed, contract["obligation"])
    reuse_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    # Both targets are declared under the same case scope and expected verdict.
    baseline_allows = observed["verdict"] == contract["obligation"]
    baseline_ns = time.perf_counter_ns() - phase
    require(primary == {"reason": "Resolved", "pending": ["R2"]}, "primary")
    require(reuse == {"reason": "ObservationMismatch", "pending": ["R1", "R2"]}, "retarget")
    require(baseline_allows, "coarse observer expected to admit both")
    phase = time.perf_counter_ns()
    data = (json.dumps({
        "status": "PassedOneLiveCheckerObservation",
        "inputs": {"contract_sha256": sha(raw_contract), "source_sha256": actual_pins, "scope": contract["scope"]},
        "module_sha256": sha(module), "checker_stdout": child.stdout.decode(),
        "checker_output": observed,
        "applied_to_R1": primary, "retargeted_to_R2": reuse,
        "coarse_would_allow_both": baseline_allows,
        "R2_checker_executed": False, "launch_authorized": False,
    }, indent=2, sort_keys=True) + "\n").encode()
    serialization_ns = time.perf_counter_ns() - phase
    print(json.dumps({
        "input_validation_ns": input_ns, "construction_ns": construction_ns,
        "checker_wall_ns": checker_wall_ns, "verification_ns": verification_ns,
        "primary_ns": primary_ns, "fresh_reuse_ns": reuse_ns, "baseline_ns": baseline_ns,
        "serialization_ns": serialization_ns, "total_before_output_ns": time.perf_counter_ns() - start,
        "supervisor_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "child_max_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        "search_candidates": 0, "checker_calls": 1, "applications": 2,
        "correction_replays": 0, "evidence_bytes": len(data), "evidence_sha256": sha(data),
    }, sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    main()

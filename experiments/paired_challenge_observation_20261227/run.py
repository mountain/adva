"""One R2 replay and exhaustive paired role-projection check."""
import hashlib
import itertools
import json
import resource
import runpy
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "replayed_challenge_evidence_20261226"
INPUT = HERE.parent / "role_binding_crosscheck_20261223"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def main():
    start = phase = time.perf_counter_ns()
    raw = (HERE / "contract.json").read_bytes()
    plan = json.loads(raw)
    archived = (PARENT / "evidence.json").read_bytes()
    check(digest(archived) == plan["parent_evidence_sha256"], "R1 archive")
    check(digest((PARENT / "run.py").read_bytes()) ==
          "99aceb88fa9edda48bb98b9f4d2693017a1ed746d5b28f9de0f6f4bffe23b470", "driver pin")
    parts = {name: (INPUT / name).read_bytes() for name in plan["fixture_pins"]}
    check({k: digest(v) for k, v in parts.items()} == plan["fixture_pins"], "fixture pins")
    intake_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    inherited = runpy.run_path(str(PARENT / "run.py"))
    marker = inherited["MARKER"]
    check(parts["verifier.mjs"].count(marker) == 1, "driver marker")
    script = parts["verifier.mjs"].split(marker)[0] + inherited["DRIVER"].encode()
    previous = json.loads(archived)
    check(digest(script) == previous["module_sha256"], "same module as R1")
    r1, r2 = plan["occurrences"]
    pending = {x["id"]: x for x in (r1, r2)}
    construction_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    proc = subprocess.run(["node", "--input-type=module", "-", str(INPUT), json.dumps(r2)],
                          input=script, capture_output=True, check=True,
                          timeout=plan["budget"]["child_timeout_seconds"])
    checker_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    observed = [previous["checker_output"], json.loads(proc.stdout)]
    base = json.loads(parts["binding.json"])
    check(json.loads(previous["checker_stdout"]) == observed[0], "R1 archived stdout")
    features = []
    for case, result in zip((r1, r2), observed, strict=True):
        check(result["plan"] == case, "observed mutation")
        wanted = base.copy()
        for field in case["reverse_fields"]:
            wanted[field] = wanted[field][::-1]
        actual = result["binding"].copy()
        actual.pop("binding_sha256")
        wanted.pop("binding_sha256")
        check(actual == wanted, "observed binding")
        features.append({"source_order": actual["source_order"],
                         "source_roles": [x["role"] for x in actual["sources"]]})
    check(observed[0]["verdict"] == observed[1]["verdict"] == plan["expected_verdict"], "paired verdict")
    check(all((INPUT / name).read_bytes() == value for name, value in parts.items()), "inputs unchanged")
    verification_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    matrix = [[inherited["apply"](pending, target, result, plan["expected_verdict"])
               for target in pending] for result in observed]
    reuse_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    keys = ("source_order", "source_roles")
    proposals = [fields for count in range(3) for fields in itertools.combinations(keys, count)]
    check(len(proposals) == plan["budget"]["projection_candidates"], "projection budget")
    projections = [{"fields": fields, "separates": any(features[0][f] != features[1][f] for f in fields)}
                   for fields in proposals]
    minimal = [p["fields"] for p in projections if p["separates"] and not any(
        q["separates"] and set(q["fields"]) < set(p["fields"]) for q in projections)]
    search_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    check(matrix == [[{"reason": "Resolved", "pending": ["R2"]},
                      {"reason": "ObservationMismatch", "pending": ["R1", "R2"]}],
                     [{"reason": "ObservationMismatch", "pending": ["R1", "R2"]},
                      {"reason": "Resolved", "pending": ["R1"]}]], "reuse matrix")
    check(minimal == [("source_roles",)], "minimum in frozen grammar")
    verification_ns += time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    data = (json.dumps({
        "status": "PairedVerdictCollisionWithSeparatingRoleCoordinate",
        "contract_sha256": digest(raw), "input_pins": plan["fixture_pins"],
        "archived_r1_sha256": digest(archived), "checker_module_sha256": digest(script),
        "observed_r2_stdout": proc.stdout.decode(), "verdict": observed[1]["verdict"],
        "features_r1_r2": features, "scope_and_verdict_distinguishes": False,
        "applications_r1_r2_by_r1_r2": matrix, "finite_projections": projections,
        "minimal_projections": minimal, "launch_authorized": False,
    }, indent=2, sort_keys=True) + "\n").encode()
    serialization_ns = time.perf_counter_ns() - phase
    print(json.dumps({
        "routes": 1, "checker_calls": 1, "projection_candidates": len(proposals), "applications": 4,
        "input_validation_ns": intake_ns, "construction_ns": construction_ns,
        "checker_wall_ns": checker_ns, "verification_ns": verification_ns,
        "projection_search_ns": search_ns, "reuse_ns": reuse_ns, "serialization_ns": serialization_ns,
        "total_before_output_ns": time.perf_counter_ns() - start, "correction_replays": 0,
        "supervisor_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "child_peak_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        "evidence_bytes": len(data), "evidence_sha256": digest(data),
    }, sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    main()

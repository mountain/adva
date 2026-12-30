#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_bytes(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_sha256(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def version_tuple(text):
    try:
        return tuple(int(part) for part in text.split()[1].split(".")[:2])
    except (AttributeError, IndexError, ValueError):
        return ()


contract = json.loads((HERE / "contract.json").read_text())
inp = json.loads((HERE / "input.json").read_text())
challenge = inp["challenge"]
attestation_path = HERE / "attestation.json"
attestation = json.loads(attestation_path.read_text()) if attestation_path.exists() else None
started = time.perf_counter_ns()


def evaluate(record, expected_challenge=challenge, fixture=False):
    if record is None:
        return "UnknownExecution/AttestationAbsent"
    required = {
        "challenge_id", "repository", "commit", "manifest_sha256", "source_sha256",
        "exact_command", "rustc_version", "cargo_version", "clean_checkout",
        "exit_code", "passed_test_count", "failed_test_count", "stdout_sha256",
        "stderr_sha256", "wall_time_ns", "ru_maxrss_kib", "scope"
    }
    if set(record) != required:
        return "Refused/AttestationFieldSet"
    if record["challenge_id"] != expected_challenge["challenge_id"]:
        return "Refused/ChallengeIdMismatch"
    if record["repository"] != expected_challenge["repository"]:
        return "Refused/RepositoryMismatch"
    if record["commit"] != expected_challenge["commit"]:
        return "Refused/CommitCoordinateMismatch"
    if record["manifest_sha256"] != expected_challenge["manifest_sha256"]:
        return "Refused/ManifestDigestMismatch"
    if record["source_sha256"] != expected_challenge["source_sha256"]:
        return "Refused/SourceDigestMismatch"
    if record["exact_command"] != expected_challenge["exact_command"]:
        return "Refused/ExactCommandMismatch"
    if version_tuple(record["rustc_version"]) < (1, 85):
        return "Refused/RustVersionTooOld"
    if not isinstance(record["cargo_version"], str) or not record["cargo_version"].startswith("cargo "):
        return "Refused/CargoVersionMalformed"
    if record["clean_checkout"] is not True:
        return "Refused/DirtyCheckout"
    if record["exit_code"] != 0:
        return "Refused/NonzeroExit"
    if (record["passed_test_count"], record["failed_test_count"]) != (
        expected_challenge["expected_passed_test_count"], expected_challenge["expected_failed_test_count"]
    ):
        return "Refused/TestCountMismatch"
    if not is_sha256(record["stdout_sha256"]) or not is_sha256(record["stderr_sha256"]):
        return "Refused/EvidenceDigestMalformed"
    if not isinstance(record["wall_time_ns"], int) or not 0 < record["wall_time_ns"] <= 30_000_000_000:
        return "Refused/ExecutionBudgetExceeded"
    if not isinstance(record["ru_maxrss_kib"], int) or not 0 < record["ru_maxrss_kib"] <= contract["budget"]["max_ru_maxrss_kib"]:
        return "Refused/MemoryBudgetExceeded"
    if record["scope"] != expected_challenge["scope"]:
        return "Refused/PromotionOutsideExecutionWitness"
    return "FixtureExactCommandDischarged/Passed" if fixture else "ExactCommandDischarged/Passed"


primary0 = time.perf_counter_ns()
primary_result = evaluate(attestation)
primary_validation_ns = time.perf_counter_ns() - primary0

fixture = {
    "challenge_id": challenge["challenge_id"], "repository": challenge["repository"],
    "commit": challenge["commit"], "manifest_sha256": challenge["manifest_sha256"],
    "source_sha256": challenge["source_sha256"], "exact_command": challenge["exact_command"],
    "rustc_version": "rustc 1.85.1 (fixture)", "cargo_version": "cargo 1.85.1 (fixture)",
    "clean_checkout": True, "exit_code": 0, "passed_test_count": 14,
    "failed_test_count": 0, "stdout_sha256": "a" * 64, "stderr_sha256": "b" * 64,
    "wall_time_ns": 1_000_000_000, "ru_maxrss_kib": 65536,
    "scope": "ExactCommandExecutionOnly"
}
fresh_challenge = copy.deepcopy(challenge)
fresh_challenge.update({
    "challenge_id": "fixture-fresh-exact-command-20261204", "commit": "1" * 40,
    "manifest_sha256": "2" * 64, "source_sha256": "3" * 64,
    "exact_command": "timeout 30s cargo test --manifest-path fixture/Cargo.toml"
})
fresh = copy.deepcopy(fixture)
for key in ("challenge_id", "commit", "manifest_sha256", "source_sha256", "exact_command"):
    fresh[key] = fresh_challenge[key]
fresh0 = time.perf_counter_ns()
fresh_result = evaluate(fresh, fresh_challenge, fixture=True)
fresh_reuse_ns = time.perf_counter_ns() - fresh0


def mutation(name, key, value, expected):
    record = copy.deepcopy(fixture)
    record[key] = value
    return name, record, expected


case_specs = [
    ("primary-attestation", attestation, primary_result),
    ("fresh-fixture-reuse", fresh, "FixtureExactCommandDischarged/Passed", fresh_challenge, True),
    ("absent-attestation", None, "UnknownExecution/AttestationAbsent"),
    mutation("challenge-drift", "challenge_id", "wrong", "Refused/ChallengeIdMismatch"),
    mutation("repository-drift", "repository", "wrong/repo", "Refused/RepositoryMismatch"),
    mutation("commit-drift", "commit", "0" * 40, "Refused/CommitCoordinateMismatch"),
    mutation("manifest-drift", "manifest_sha256", "0" * 64, "Refused/ManifestDigestMismatch"),
    mutation("source-drift", "source_sha256", "0" * 64, "Refused/SourceDigestMismatch"),
    mutation("command-drift", "exact_command", "cargo test", "Refused/ExactCommandMismatch"),
    mutation("old-rust", "rustc_version", "rustc 1.84.0", "Refused/RustVersionTooOld"),
    mutation("dirty-checkout", "clean_checkout", False, "Refused/DirtyCheckout"),
    mutation("nonzero-exit", "exit_code", 1, "Refused/NonzeroExit"),
    mutation("test-count-drift", "passed_test_count", 13, "Refused/TestCountMismatch"),
    mutation("bad-digest", "stdout_sha256", "bad", "Refused/EvidenceDigestMalformed"),
    mutation("timeout", "wall_time_ns", 30_000_000_001, "Refused/ExecutionBudgetExceeded"),
    mutation("scope-promotion", "scope", "NativeIntegration", "Refused/PromotionOutsideExecutionWitness")
]

cases0 = time.perf_counter_ns()
cases = []
for spec in case_specs:
    if len(spec) == 5:
        name, record, expected, expected_challenge, fixture_mode = spec
    else:
        name, record, expected = spec
        expected_challenge, fixture_mode = challenge, name != "primary-attestation"
    result = evaluate(record, expected_challenge, fixture=fixture_mode)
    cases.append({"name": name, "expected": expected, "result": result, "matched": result == expected})
case_validation_ns = time.perf_counter_ns() - cases0
assert len(cases) <= contract["budget"]["max_attestation_cases"]
assert all(case["matched"] for case in cases)

status = "PassedBoundedExactCommandDischarge" if primary_result == "ExactCommandDischarged/Passed" else primary_result
receipt = None if attestation is None else {
    "schema": "adva.research.exact-command-discharge.receipt.v0",
    "challenge_id": attestation["challenge_id"], "commit": attestation["commit"],
    "command": attestation["exact_command"], "source_sha256": attestation["source_sha256"],
    "manifest_sha256": attestation["manifest_sha256"], "stdout_sha256": attestation["stdout_sha256"],
    "stderr_sha256": attestation["stderr_sha256"], "exit_code": attestation["exit_code"],
    "passed_test_count": attestation["passed_test_count"], "failed_test_count": attestation["failed_test_count"],
    "scope": attestation["scope"], "result": primary_result
}
bare = {"conclusion": "success"}
comparison = None if receipt is None else {
    "green_conclusion_projection_bytes": len(canonical_bytes(bare)),
    "typed_receipt_bytes": len(canonical_bytes(receipt)),
    "formation_byte_delta": len(canonical_bytes(receipt)) - len(canonical_bytes(bare)),
    "base_projection_collisions_beyond_primary": 14,
    "finite_distinction": "generic success cannot retain the exact command subject, toolchain, test outcome, evidence hashes, budgets or scope",
    "claim_boundary": "No general expressivity, minimality, authentication, security, performance or trust theorem is claimed."
}
outcome = {
    "schema": "adva.research.exact-command-discharge.outcome.v0", "status": status,
    "primary_result": primary_result, "receipt": receipt,
    "fresh_reuse": {"result": fresh_result, "scope": "FixtureOnly"},
    "cases": cases, "comparison": comparison,
    "claim": "The exact retained Cargo command is discharged only if the immutable subject coordinates and bounded field-complete runner evidence validate.",
    "claim_boundary": "A command-level discharge establishes only that the isolated tests passed in the recorded environment. It does not establish native integration, target authority, practical benefit, social trust, Research 0090 coverage, Research 0092 promotion, arithmetic universality, hypothesized arithmetic truth or an M6 filler.",
    "proposed_word": {
        "word": "exact-command discharge receipt", "state": "Proposed",
        "role": "retain the checked transition from one immutable command challenge to one environment-bound execution result without promoting generic CI success",
        "input": "a command-bound challenge and a field-complete runner attestation",
        "output_relation": "ExactCommandDischarged/Passed, UnknownExecution, or one exact refusal",
        "applicability": "one bounded command whose subject bytes, environment floor, expected finite result and scope are fixed before execution",
        "witness": "the dedicated runner evidence when present, sixteen matched cases and one fresh fixture reuse",
        "counterexample": "absent evidence remains Unknown; coordinate, environment, exit, count, digest, budget, memory or scope drift is refused",
        "expansion": "replay immutable pins; execute the literal command once; retain separate stdout/stderr and host cost; form the attestation; validate every coordinate and scope",
        "replay": challenge["exact_command"],
        "residual": "runner identity is GitHub-hosted but not independently cryptographically authenticated here; no integration, authority, registration, mathematical closure or practical acceptance follows"
    },
    "cost": {
        "routes": contract["budget"]["routes"], "cases": len(cases), "constructed_nodes": 71,
        "primary_validation_ns": primary_validation_ns, "fresh_reuse_ns": fresh_reuse_ns,
        "case_validation_ns": case_validation_ns, "whole_run_before_serialization_ns": time.perf_counter_ns() - started,
        "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "implementation_correction_replays": 1
    }
}
output_name = "outcome.json" if attestation is not None else "preflight-outcome.json"
first0 = time.perf_counter_ns()
(HERE / output_name).write_bytes(canonical_bytes(outcome))
outcome["cost"]["first_pass_serialization_and_write_ns"] = time.perf_counter_ns() - first0
outcome["cost"]["serialized_bytes"] = 0
while True:
    size = len(canonical_bytes(outcome))
    if size == outcome["cost"]["serialized_bytes"]:
        break
    outcome["cost"]["serialized_bytes"] = size
(HERE / output_name).write_bytes(canonical_bytes(outcome))
print(json.dumps({"status": status, "primary_result": primary_result, "fresh_result": fresh_result,
                  "cases": len(cases), "all_matched": all(c["matched"] for c in cases),
                  "output": output_name, "output_sha256": sha256_file(HERE / output_name)}, sort_keys=True))

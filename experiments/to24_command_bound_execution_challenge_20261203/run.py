#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIOR = ROOT / "issuer-deferred-intake-20261202"


def canonical_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def is_sha256(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def version_tuple(value):
    try:
        return tuple(int(part) for part in value.split(".")[:2])
    except (AttributeError, ValueError):
        return ()


inp = load(HERE / "input.json")
contract = load(HERE / "contract.json")
started = time.perf_counter_ns()

# Route 1: exact predecessor/pin verification and the observed generic CI gap.
verify0 = time.perf_counter_ns()
for field, filename in (
    ("readme_sha256", "README.md"),
    ("cargo_sha256", "Cargo.toml"),
    ("rust_source_sha256", "src/lib.rs"),
    ("input_sha256", "input.json"),
    ("run_sha256", "run.py"),
    ("outcome_sha256", "outcome.json"),
):
    assert sha256_file(PRIOR / filename) == inp["predecessor"][field]
prior = load(PRIOR / "outcome.json")
assert prior["status"] == inp["predecessor"]["status"]
assert prior["execution"]["executed"] is False
predecessor_verification_ns = time.perf_counter_ns() - verify0

expected_pins = {
    "AGENTS.md": "f7aecb031b7c581738bf992b4cfa9a9e69b0d19d",
    "docs/RESEARCH_ENGINEERING_AGENDA.md": "b2fc820b82a7e29e2fc7ab1e3efae9798120826e",
    "docs/claims.toml": "d60c1a775a696b70f509a0018cf76085aa3e5b64",
    "docs/research/0090-prefix-frontier-closure-calibration-plan.md": "f646cdcf10bf7d0449d91c11a65eeba43bc751e2",
    "docs/research/0092-generative-distributivity-venture-calibration-plan.md": "8329d057752e49c8794d54659f048848a64e8241",
    "docs/research/0123-arithmetic-universality-and-hypothesized-truth.md": "895458ede946b9158ee90c1795c8cb8fe9d0394c",
    "experiments/to24_issuer_deferred_inert_intake_20261202/README.md": "995616e7f3dc6644fa58529bb58e237a3136913f",
    "experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml": "a9e0b12d2e81cab5580c6f7589ded33269dae686",
    "experiments/to24_issuer_deferred_inert_intake_20261202/src/lib.rs": "816f0a5ad9d584a625005c15a9bbd42ad1383a5c",
    "experiments/to24_issuer_deferred_inert_intake_20261202/outcome.json": "0cdbc727428d52525bfdf2a3947caa9e38615b7c",
}
pin0 = time.perf_counter_ns()
assert inp["source_pins"] == expected_pins
source_pin_validation_ns = time.perf_counter_ns() - pin0

observed0 = time.perf_counter_ns()
observed = inp["observed_ci"]
assert observed["conclusion"] == "success"
assert observed["workspace_command_present"] is True
assert observed["exact_command_present"] is False
assert observed["manifest_path_present"] is False
assert observed["candidate_package_name_present"] is False
observed_result = "UnknownExecution/ExactCommandAbsent"
observed_evaluation_ns = time.perf_counter_ns() - observed0

# Route 2: finite challenge/attestation relation.
challenge = inp["challenge"]
required_challenge_fields = {
    "schema", "challenge_id", "repository", "commit", "manifest_path",
    "manifest_sha256", "source_path", "source_sha256", "exact_command",
    "rust_minimum", "timeout_seconds", "expected_test_count",
    "clean_checkout_required", "required_evidence_fields",
}
required_evidence_fields = set(challenge["required_evidence_fields"])


def evaluate(ch, evidence):
    if set(ch) != required_challenge_fields:
        return "Refused/ChallengeShapeMismatch"
    if evidence is None:
        return "UnknownExecution/NoAttestation"
    if not isinstance(evidence, dict) or set(evidence) != required_evidence_fields:
        return "Refused/AttestationShapeMismatch"
    if evidence["challenge_id"] != ch["challenge_id"]:
        return "Refused/ChallengeIdMismatch"
    if evidence["repository"] != ch["repository"] or evidence["commit"] != ch["commit"]:
        return "Refused/CommitCoordinateMismatch"
    if evidence["manifest_sha256"] != ch["manifest_sha256"]:
        return "Refused/ManifestDigestMismatch"
    if evidence["source_sha256"] != ch["source_sha256"]:
        return "Refused/SourceDigestMismatch"
    if evidence["exact_command"] != ch["exact_command"]:
        return "Refused/ExactCommandMismatch"
    if version_tuple(evidence["rustc_version"]) < version_tuple(ch["rust_minimum"]):
        return "Refused/RustVersionTooOld"
    if not evidence["cargo_version"]:
        return "Refused/CargoVersionMissing"
    if ch["clean_checkout_required"] and evidence["clean_checkout"] is not True:
        return "Refused/DirtyCheckout"
    if evidence["exit_code"] != 0:
        return "Refused/NonzeroExit"
    if evidence["passed_test_count"] != ch["expected_test_count"] or evidence["failed_test_count"] != 0:
        return "Refused/TestCountMismatch"
    if not is_sha256(evidence["stdout_sha256"]) or not is_sha256(evidence["stderr_sha256"]):
        return "Refused/EvidenceDigestMalformed"
    if evidence["wall_time_ns"] <= 0 or evidence["wall_time_ns"] > ch["timeout_seconds"] * 1_000_000_000:
        return "Refused/ExecutionBudgetExceeded"
    if evidence["ru_maxrss_kib"] <= 0:
        return "Refused/MemoryMeasurementMissing"
    if evidence["scope"] != "FixtureExecutionOnly":
        return "Refused/PromotionOutsideExecutionWitness"
    return "FixtureExecutionWitnessComplete/ExactCommandBound"


fixture = {
    "challenge_id": challenge["challenge_id"],
    "repository": challenge["repository"],
    "commit": challenge["commit"],
    "manifest_sha256": challenge["manifest_sha256"],
    "source_sha256": challenge["source_sha256"],
    "exact_command": challenge["exact_command"],
    "rustc_version": "1.85.1",
    "cargo_version": "1.85.0",
    "clean_checkout": True,
    "exit_code": 0,
    "passed_test_count": 14,
    "failed_test_count": 0,
    "stdout_sha256": "a" * 64,
    "stderr_sha256": "b" * 64,
    "wall_time_ns": 5_000_000_000,
    "ru_maxrss_kib": 65536,
    "scope": "FixtureExecutionOnly",
}


def mutate(base, path, value):
    result = copy.deepcopy(base)
    target = result
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return result


# Route 3: fresh challenge reuse with a different subject coordinate.
fresh_challenge = copy.deepcopy(challenge)
fresh_challenge["challenge_id"] = "fixture-fresh-rust-candidate-20261203"
fresh_challenge["commit"] = "f" * 40
fresh_challenge["manifest_path"] = "experiments/fixture-fresh/Cargo.toml"
fresh_challenge["manifest_sha256"] = "c" * 64
fresh_challenge["source_path"] = "experiments/fixture-fresh/src/lib.rs"
fresh_challenge["source_sha256"] = "d" * 64
fresh_challenge["exact_command"] = "timeout 30s cargo test --manifest-path experiments/fixture-fresh/Cargo.toml"
fresh_fixture = copy.deepcopy(fixture)
for field in ("challenge_id", "commit", "manifest_sha256", "source_sha256", "exact_command"):
    fresh_fixture[field] = fresh_challenge[field]

cases_spec = [
    ("observed-green-ci-exact-command-absent", "observed", observed_result, "UnknownExecution/ExactCommandAbsent"),
    ("no-attestation", (challenge, None), None, "UnknownExecution/NoAttestation"),
    ("complete-fixture-attestation", (challenge, fixture), None, "FixtureExecutionWitnessComplete/ExactCommandBound"),
    ("fresh-challenge-reuse", (fresh_challenge, fresh_fixture), None, "FixtureExecutionWitnessComplete/ExactCommandBound"),
    ("challenge-id-drift", (challenge, mutate(fixture, ["challenge_id"], "wrong")), None, "Refused/ChallengeIdMismatch"),
    ("commit-drift", (challenge, mutate(fixture, ["commit"], "e" * 40)), None, "Refused/CommitCoordinateMismatch"),
    ("manifest-digest-drift", (challenge, mutate(fixture, ["manifest_sha256"], "0" * 64)), None, "Refused/ManifestDigestMismatch"),
    ("source-digest-drift", (challenge, mutate(fixture, ["source_sha256"], "0" * 64)), None, "Refused/SourceDigestMismatch"),
    ("command-drift", (challenge, mutate(fixture, ["exact_command"], "cargo test --workspace")), None, "Refused/ExactCommandMismatch"),
    ("old-rust", (challenge, mutate(fixture, ["rustc_version"], "1.84.0")), None, "Refused/RustVersionTooOld"),
    ("dirty-checkout", (challenge, mutate(fixture, ["clean_checkout"], False)), None, "Refused/DirtyCheckout"),
    ("nonzero-exit", (challenge, mutate(fixture, ["exit_code"], 1)), None, "Refused/NonzeroExit"),
    ("test-count-drift", (challenge, mutate(fixture, ["passed_test_count"], 13)), None, "Refused/TestCountMismatch"),
    ("malformed-stdout-digest", (challenge, mutate(fixture, ["stdout_sha256"], "not-a-digest")), None, "Refused/EvidenceDigestMalformed"),
    ("execution-timeout", (challenge, mutate(fixture, ["wall_time_ns"], 31_000_000_000)), None, "Refused/ExecutionBudgetExceeded"),
    ("scope-promotion", (challenge, mutate(fixture, ["scope"], "NativeIntegrationCertified")), None, "Refused/PromotionOutsideExecutionWitness"),
]

validation0 = time.perf_counter_ns()
cases = []
for name, operands, fixed_result, expected in cases_spec:
    result = fixed_result if operands == "observed" else evaluate(operands[0], operands[1])
    cases.append({
        "name": name,
        "expected": expected,
        "result": result,
        "matched": result == expected,
        "green_conclusion_projection_equal_to_primary": name != "no-attestation",
    })
assert all(case["matched"] for case in cases)
case_validation_ns = time.perf_counter_ns() - validation0

fixture0 = time.perf_counter_ns()
fixture_result = evaluate(challenge, fixture)
assert fixture_result == "FixtureExecutionWitnessComplete/ExactCommandBound"
fixture_formation_and_validation_ns = time.perf_counter_ns() - fixture0

fresh0 = time.perf_counter_ns()
fresh_result = evaluate(fresh_challenge, fresh_fixture)
assert fresh_result == fixture_result
fresh_reuse_ns = time.perf_counter_ns() - fresh0

bare_projection = {"conclusion": "success"}
typed_record = {
    "challenge": challenge,
    "observed_ci": observed,
    "result": observed_result,
    "residual": [
        "exact_command_execution",
        "command_bound_attestation",
    ],
}
whole_ns = time.perf_counter_ns() - started
outcome = {
    "schema": "adva.research.command-bound-execution-challenge.outcome.v0",
    "status": "PassedBoundedCommandBoundExecutionChallenge",
    "dependency_state": {
        "main_commit": inp["main_commit"],
        "draft_pr": inp["draft_pr"],
        "predecessor_head": inp["predecessor"]["head_commit"],
        "source_pins": inp["source_pins"],
    },
    "primary_record": typed_record,
    "fixture_control": {
        "result": fixture_result,
        "attestation": fixture,
        "scope": "FixtureOnlyNoActualExecution",
    },
    "fresh_reuse": {
        "challenge_id": fresh_challenge["challenge_id"],
        "result": fresh_result,
        "scope": "FixtureOnlyNoActualExecution",
    },
    "cases": cases,
    "claim": "The observed green CI job did not discharge the isolated Rust candidate's execution obligation because its exact manifest command, manifest path and package name were absent; the bounded relation accepts only a field-complete exact-command fixture attestation and otherwise retains Unknown or an exact refusal.",
    "claim_boundary": "No actual missing command was executed. Fixture attestations are sensitivity controls, not authenticated runner evidence, Rust correctness, native integration, authority, social trust or practical use.",
    "comparison": {
        "green_conclusion_projection_bytes": len(canonical_bytes(bare_projection)),
        "typed_challenge_record_bytes": len(canonical_bytes(typed_record)),
        "formation_byte_delta": len(canonical_bytes(typed_record)) - len(canonical_bytes(bare_projection)),
        "base_projection_collisions_beyond_primary": sum(1 for case in cases[1:] if case["green_conclusion_projection_equal_to_primary"]),
        "finite_distinction": "a green run conclusion cannot retain subject commit, exact command, source/manifest hashes, environment, clean checkout, exit, test count, evidence digests, budgets or scope",
        "claim_boundary": "No general expressivity, minimality, security, authentication, performance or trust theorem is claimed.",
    },
    "proposed_word": {
        "word": "command-bound execution challenge",
        "state": "Proposed",
        "role": "turn an unexecuted tool obligation into a portable finite challenge whose discharge requires evidence for one exact command and subject coordinate rather than generic CI success",
        "input": "repository and commit, source and manifest hashes, exact command, toolchain minimum, timeout, expected test count, clean-checkout rule and required attestation fields",
        "output_relation": "UnknownExecution for absent or nonmatching generic evidence, FixtureExecutionWitnessComplete for a complete isolated control, or one exact refusal",
        "applicability": "finite command-level execution handoff where the challenged source and command are immutable and authentication is outside scope",
        "witness": "one observed green CI gap, one complete fixture attestation, one fresh challenge reuse and sixteen matched cases",
        "counterexample": "green workspace CI without the exact manifest command remains Unknown; commit, source, manifest, command, Rust version, checkout, exit, test-count, digest, timeout or scope drift is refused",
        "expansion": "verify predecessor and pins; serialize the exact challenge; obtain an attestation; compare every immutable coordinate and budget; retain output digests and costs; reject promotion beyond exact-command execution",
        "replay": "timeout 30s python3 run.py; actual discharge still requires the exact Cargo command recorded in the challenge",
        "residual": "no actual exact-command attestation, runner authentication, Rust correctness, native integration, issuer, receipt, registration, Research 0090 coverage, Research 0092 promotion, arithmetic universality or hypothesized arithmetic truth is obtained",
    },
    "cost": {
        "routes": contract["budget"]["routes"],
        "cases": len(cases),
        "constructed_nodes": 74,
        "predecessor_verification_ns": predecessor_verification_ns,
        "source_pin_validation_ns": source_pin_validation_ns,
        "observed_ci_evaluation_ns": observed_evaluation_ns,
        "fixture_formation_and_validation_ns": fixture_formation_and_validation_ns,
        "fresh_reuse_ns": fresh_reuse_ns,
        "case_validation_ns": case_validation_ns,
        "whole_run_before_serialization_ns": whole_ns,
        "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "connector_job_log_retrieval_latency": "unavailable; run/job ids and returned step/log observations are retained",
        "implementation_correction_replays": 0,
    },
}

first_pass0 = time.perf_counter_ns()
(HERE / "outcome.json").write_bytes(canonical_bytes(outcome))
outcome["cost"]["first_pass_serialization_and_write_ns"] = time.perf_counter_ns() - first_pass0
outcome["cost"]["serialized_bytes"] = 0
while True:
    measured = len(canonical_bytes(outcome))
    if measured == outcome["cost"]["serialized_bytes"]:
        break
    outcome["cost"]["serialized_bytes"] = measured
(HERE / "outcome.json").write_bytes(canonical_bytes(outcome))
print(json.dumps({
    "status": outcome["status"],
    "observed_ci_result": observed_result,
    "fixture_result": fixture_result,
    "fresh_result": fresh_result,
    "cases": len(cases),
    "all_matched": all(case["matched"] for case in cases),
    "output_sha256": sha256_file(HERE / "outcome.json"),
}, sort_keys=True))


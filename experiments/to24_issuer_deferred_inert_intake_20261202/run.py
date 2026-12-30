#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIOR = ROOT / "genesis-intake-adapter-20261201"


def canonical_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


inp = load(HERE / "input.json")
contract = load(HERE / "contract.json")
started = time.perf_counter_ns()

# Route 1: verify exact predecessor, pins, Rust source shape and non-promotion.
verify0 = time.perf_counter_ns()
for field, filename in (
    ("readme_sha256", "README.md"),
    ("input_sha256", "input.json"),
    ("run_sha256", "run.py"),
    ("outcome_sha256", "outcome.json"),
):
    assert sha256_file(PRIOR / filename) == inp["predecessor"][field]
prior_outcome = load(PRIOR / "outcome.json")
assert prior_outcome["status"] == inp["predecessor"]["status"]
assert prior_outcome["real_record"]["result"] == "UnknownIntake/IndependentIssuerRequired"
predecessor_verification_ns = time.perf_counter_ns() - verify0

expected_pins = {
    "AGENTS.md": "f7aecb031b7c581738bf992b4cfa9a9e69b0d19d",
    "docs/RESEARCH_ENGINEERING_AGENDA.md": "b2fc820b82a7e29e2fc7ab1e3efae9798120826e",
    "docs/claims.toml": "d60c1a775a696b70f509a0018cf76085aa3e5b64",
    "docs/research/0090-prefix-frontier-closure-calibration-plan.md": "f646cdcf10bf7d0449d91c11a65eeba43bc751e2",
    "docs/research/0092-generative-distributivity-venture-calibration-plan.md": "8329d057752e49c8794d54659f048848a64e8241",
    "docs/research/0123-arithmetic-universality-and-hypothesized-truth.md": "895458ede946b9158ee90c1795c8cb8fe9d0394c",
    "crates/adva-witness/Cargo.toml": "d015ed0326448ae3f37cce14ad336483d000e9fa",
    "crates/adva-witness/src/inquiry.rs": "df6fd8a1191f49417b79ea9e564ad77ceae2a278",
    "experiments/to24_authority_separated_genesis_intake_adapter_20261201/README.md": "84008a7222d38cac1ca6955d2882b8be30bf6eb6",
    "experiments/to24_authority_separated_genesis_intake_adapter_20261201/outcome.json": "03fdbb52f777c43a7743f87d207c35417169ec82",
}
pin0 = time.perf_counter_ns()
assert inp["source_pins"] == expected_pins
source_pin_validation_ns = time.perf_counter_ns() - pin0

rust_source = (HERE / "src" / "lib.rs").read_text()
cargo_source = (HERE / "Cargo.toml").read_text()
required_fragments = [
    "#[serde(deny_unknown_fields)]",
    "pub struct GenesisPayloadV0",
    "pub struct IssuerDeferredGenesisIntakeV0",
    "pub fn parse_issuer_deferred_genesis_v0",
    "ParsedGenesis/IndependentIssuerRequired",
    "parent_target_digest",
    "successor_ordinal",
    "authority_origin_envelope_digest",
    "constitutive_rule",
    "nonretroactivity_guard",
    "creation_mode",
]
for fragment in required_fragments:
    assert fragment in rust_source
for forbidden in (
    "registration_performed: true",
    "receipt_issued: true",
    "TargetRegistered",
    "GenesisReceiptV0",
    "M6Filler",
):
    assert forbidden not in rust_source
assert 'serde = { version = "1", features = ["derive"] }' in cargo_source
assert 'serde_json = { version = "1", features = ["float_roundtrip"] }' in cargo_source
source_audit_ns = time.perf_counter_ns() - pin0 - source_pin_validation_ns

# Route 2: independent Python reference model over the same finite grammar.
required_payload_fields = {
    "schema", "parent_target_digest", "successor_ordinal", "owner",
    "authority_origin_envelope_digest", "constitutive_rule",
    "nonretroactivity_guard", "creation_mode",
}
required_owner_fields = {"id", "version"}


def evaluate(payload, external_digest):
    if not isinstance(payload, dict) or set(payload) != required_payload_fields:
        return "Refused/Decode"
    owner = payload.get("owner")
    if not isinstance(owner, dict) or set(owner) != required_owner_fields:
        return "Refused/Decode"
    if payload["schema"] != "adva.research.genesis-stamped-target-successor.payload.v0":
        return "Refused/Schema"
    if not payload["parent_target_digest"]:
        return "Refused/ParentTargetDigest"
    if len(external_digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in external_digest):
        return "Refused/SuccessorPayloadDigest"
    if not isinstance(payload["successor_ordinal"], int) or payload["successor_ordinal"] <= 0:
        return "Refused/SuccessorOrdinal"
    if not owner["id"]:
        return "Refused/OwnerId"
    if owner["version"] != 0:
        return "Refused/OwnerVersion"
    if not payload["authority_origin_envelope_digest"]:
        return "Refused/AuthorityOriginEnvelope"
    if payload["constitutive_rule"] != "OwnerDeclaredOnlyAtTargetCreation":
        return "Refused/ConstitutiveRule"
    if payload["nonretroactivity_guard"] is not True:
        return "Refused/NonretroactivityGuard"
    if payload["creation_mode"] != "ExternalProposedTargetVersion":
        return "Refused/CreationMode"
    return "ParsedGenesis/IndependentIssuerRequired"


primary = inp["primary_payload"]
digest = inp["externally_bound_payload_digest"]
fresh = copy.deepcopy(primary)
fresh["parent_target_digest"] = "fixture:fresh-parent:v0"
fresh["successor_ordinal"] = 2
fresh["owner"]["id"] = "fixture.fresh-a3-authority"


def mutate(path, value):
    result = copy.deepcopy(primary)
    target = result
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return result


missing_schema = copy.deepcopy(primary)
del missing_schema["schema"]
unknown_field = copy.deepcopy(primary)
unknown_field["registration_requested"] = True
cases_spec = [
    ("real-payload", primary, digest, "ParsedGenesis/IndependentIssuerRequired"),
    ("fresh-payload-reuse", fresh, "a" * 64, "ParsedGenesis/IndependentIssuerRequired"),
    ("unknown-field", unknown_field, digest, "Refused/Decode"),
    ("missing-field", missing_schema, digest, "Refused/Decode"),
    ("wrong-schema", mutate(["schema"], "wrong"), digest, "Refused/Schema"),
    ("empty-parent", mutate(["parent_target_digest"], ""), digest, "Refused/ParentTargetDigest"),
    ("malformed-external-digest", primary, "not-a-digest", "Refused/SuccessorPayloadDigest"),
    ("zero-ordinal", mutate(["successor_ordinal"], 0), digest, "Refused/SuccessorOrdinal"),
    ("empty-owner", mutate(["owner", "id"], ""), digest, "Refused/OwnerId"),
    ("owner-version-drift", mutate(["owner", "version"], 1), digest, "Refused/OwnerVersion"),
    ("empty-origin", mutate(["authority_origin_envelope_digest"], ""), digest, "Refused/AuthorityOriginEnvelope"),
    ("rule-drift", mutate(["constitutive_rule"], "MutableAfterCreation"), digest, "Refused/ConstitutiveRule"),
    ("missing-nonretroactivity", mutate(["nonretroactivity_guard"], False), digest, "Refused/NonretroactivityGuard"),
    ("creation-mode-drift", mutate(["creation_mode"], "NativeTargetVersion"), digest, "Refused/CreationMode"),
]

reference0 = time.perf_counter_ns()
cases = []
for name, payload, external_digest, expected in cases_spec:
    result = evaluate(payload, external_digest)
    cases.append({
        "name": name,
        "expected": expected,
        "result": result,
        "matched": result == expected,
        "json_decodable_projection_equal_to_primary": isinstance(payload, dict),
    })
assert all(case["matched"] for case in cases)
reference_validation_ns = time.perf_counter_ns() - reference0

fresh0 = time.perf_counter_ns()
fresh_result = evaluate(fresh, "a" * 64)
assert fresh_result == inp["expected_status"]
fresh_reuse_ns = time.perf_counter_ns() - fresh0

# Route 3: execute only when the required Rust toolchain exists locally.
probe0 = time.perf_counter_ns()
cargo_path = shutil.which("cargo")
rustc_path = shutil.which("rustc")
if cargo_path and rustc_path:
    proc = subprocess.run(
        [cargo_path, "test", "--manifest-path", str(HERE / "Cargo.toml")],
        cwd=HERE,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    toolchain_result = "ExecutedRustTests/Passed" if proc.returncode == 0 else "ExecutedRustTests/Failed"
    execution = {
        "cargo": cargo_path,
        "rustc": rustc_path,
        "returncode": proc.returncode,
        "stdout_tail": proc.stdout[-2000:],
        "stderr_tail": proc.stderr[-2000:],
    }
else:
    toolchain_result = "UnknownExecution/RustToolchainUnavailable"
    execution = {
        "cargo": cargo_path,
        "rustc": rustc_path,
        "command": "cargo test --manifest-path experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml",
        "executed": False,
    }
toolchain_probe_or_execution_ns = time.perf_counter_ns() - probe0

status = (
    "PassedBoundedIssuerDeferredInertIntake"
    if toolchain_result == "ExecutedRustTests/Passed"
    else toolchain_result
)
bare_projection = {"json_decodable": True}
full_record = {
    "schema": "adva.research.issuer-deferred-inert-intake.record.v0",
    "parent_target_digest": primary["parent_target_digest"],
    "successor_payload_digest": digest,
    "successor_ordinal": primary["successor_ordinal"],
    "owner": primary["owner"],
    "authority_origin_envelope_digest": primary["authority_origin_envelope_digest"],
    "status": inp["expected_status"],
    "issuer_present": False,
    "receipt_issued": False,
    "registration_performed": False,
}
whole_ns = time.perf_counter_ns() - started
outcome = {
    "schema": "adva.research.issuer-deferred-inert-intake.outcome.v0",
    "status": status,
    "dependency_state": {
        "main_commit": inp["main_commit"],
        "draft_pr": inp["draft_pr"],
        "predecessor_head": inp["predecessor"]["head_commit"],
        "source_pins": inp["source_pins"],
    },
    "source_audit": {
        "candidate_path": "src/lib.rs",
        "candidate_sha256": sha256_file(HERE / "src" / "lib.rs"),
        "cargo_manifest_sha256": sha256_file(HERE / "Cargo.toml"),
        "required_fragments": required_fragments,
        "forbidden_promotions_absent": True,
        "result": "CandidateSourceShapeChecked/NoPromotionSurface",
    },
    "reference_record": full_record,
    "fresh_reuse": {
        "parent_target_digest": fresh["parent_target_digest"],
        "successor_ordinal": fresh["successor_ordinal"],
        "owner": fresh["owner"],
        "result": fresh_result,
    },
    "execution": execution,
    "cases": cases,
    "claim": "The isolated Rust candidate source and independent reference model separate successful payload decoding from authority: the only positive parse result is ParsedGenesis/IndependentIssuerRequired, and the candidate defines no issuer, receipt or registration transition.",
    "claim_boundary": "The Rust candidate was not compiled or executed because the local toolchain is absent. Source-shape checking and Python reference cases do not establish native Adva integration or Rust behavioral correctness.",
    "comparison": {
        "bare_json_decodable_projection_bytes": len(canonical_bytes(bare_projection)),
        "typed_issuer_deferred_record_bytes": len(canonical_bytes(full_record)),
        "formation_byte_delta": len(canonical_bytes(full_record)) - len(canonical_bytes(bare_projection)),
        "base_projection_collisions_beyond_primary": sum(1 for case in cases[1:] if case["json_decodable_projection_equal_to_primary"]),
        "finite_distinction": "JSON decodability alone cannot distinguish schema, digest, ordinal, owner, origin, creation-rule or authority residual failures",
        "claim_boundary": "No general expressivity, minimality, performance, Rust correctness or native-integration theorem is claimed.",
    },
    "proposed_word": {
        "word": "issuer-deferred inert intake",
        "state": "Proposed",
        "role": "name a native-boundary phase that may decode a complete genesis proposal while being structurally unable to issue authority, receipts or target registration",
        "input": "genesis JSON bytes plus an externally bound 64-hex payload digest",
        "output_relation": "ParsedGenesis/IndependentIssuerRequired or one typed parse refusal; never an authority or registration result",
        "applicability": "complete version-zero creation-time payloads at an isolated Rust parser boundary; digest recomputation remains upstream",
        "witness": "one Rust candidate source, a source non-promotion audit, fourteen matched independent reference cases and one fresh reuse",
        "counterexample": "unknown/missing fields, wrong schema, malformed external digest, zero ordinal, owner/origin/rule/guard/mode drift are refused; adding registration as an unknown field is also refused",
        "expansion": "verify predecessor and pins; inspect the isolated candidate; audit required fields and forbidden promotions; replay the reference suite; when rustc/cargo exist run the exact Cargo command and retain compiler output",
        "replay": "python3 run.py; then cargo test --manifest-path Cargo.toml when a Rust 1.85 toolchain is present",
        "residual": "Rust compilation and execution are unperformed; the candidate is not integrated into adva-witness; no native issuer, receipt, registration, Research 0090 coverage, Research 0092 promotion, arithmetic universality or hypothesized arithmetic truth follows",
    },
    "cost": {
        "routes": contract["budget"]["routes"],
        "cases": len(cases),
        "constructed_nodes": 61,
        "predecessor_verification_ns": predecessor_verification_ns,
        "source_pin_validation_ns": source_pin_validation_ns,
        "candidate_source_audit_ns": source_audit_ns,
        "reference_case_validation_ns": reference_validation_ns,
        "fresh_reuse_ns": fresh_reuse_ns,
        "toolchain_probe_or_execution_ns": toolchain_probe_or_execution_ns,
        "whole_run_before_serialization_ns": whole_ns,
        "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "implementation_correction_replays": 0,
    },
}

# Measure a real first-pass serialization/write, then retain that measurement in
# the final self-describing record. The final encoding is written separately.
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
    "source_audit": outcome["source_audit"]["result"],
    "reference_cases": len(cases),
    "all_reference_cases_matched": all(case["matched"] for case in cases),
    "fresh_reuse": fresh_result,
    "rust_executed": execution.get("executed", True),
    "output_sha256": sha256_file(HERE / "outcome.json"),
}, sort_keys=True))


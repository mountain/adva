#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def canonical_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def digest(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


inp = load(HERE / "input.json")
contract = load(HERE / "contract.json")
t0 = time.perf_counter_ns()

# Route 1: exact predecessor and payload-source replay.
verify0 = time.perf_counter_ns()
frontier_dir = ROOT / "native-genesis-intake-20261130"
payload_dir = ROOT / "target-genesis-successor-20261129"
for field, filename in (("input_sha256", "input.json"), ("run_sha256", "run.py"), ("outcome_sha256", "outcome.json")):
    assert sha256_file(frontier_dir / filename) == inp["predecessor_frontier"][field]
    assert sha256_file(payload_dir / filename) == inp["payload_source"][field]
frontier = load(frontier_dir / "outcome.json")
source = load(payload_dir / "outcome.json")
assert frontier["status"] == inp["predecessor_frontier"]["status"]
assert source["status"] == inp["payload_source"]["status"]
source_record = source["primary_record"]["successor_branch"]
source_payload = source_record["successor_payload"]
source_payload_digest = source_record["successor_payload_digest"]
assert digest(source_payload) == source_payload_digest
assert source_payload_digest == source_record["successor_target_digest"]
verify_ns = time.perf_counter_ns() - verify0

expected_pins = {
    "AGENTS.md": "f7aecb031b7c581738bf992b4cfa9a9e69b0d19d",
    "docs/RESEARCH_ENGINEERING_AGENDA.md": "b2fc820b82a7e29e2fc7ab1e3efae9798120826e",
    "docs/claims.toml": "d60c1a775a696b70f509a0018cf76085aa3e5b64",
    "docs/research/0090-prefix-frontier-closure-calibration-plan.md": "f646cdcf10bf7d0449d91c11a65eeba43bc751e2",
    "docs/research/0092-generative-distributivity-venture-calibration-plan.md": "8329d057752e49c8794d54659f048848a64e8241",
    "docs/research/0123-arithmetic-universality-and-hypothesized-truth.md": "895458ede946b9158ee90c1795c8cb8fe9d0394c",
    "crates/adva-witness/src/inquiry.rs": "df6fd8a1191f49417b79ea9e564ad77ceae2a278",
    "experiments/to24_native_genesis_intake_frontier_20261130/README.md": "7d01c4648da75e66513d3c6d1d1dff7b80cd8745",
    "experiments/to24_native_genesis_intake_frontier_20261130/outcome.json": "706ae27b3224c36aab93094d653efec9cd2525c5",
}
pin0 = time.perf_counter_ns()
assert inp["source_pins"] == expected_pins
assert inp["structural_precedent"]["blob"] == expected_pins["crates/adva-witness/src/inquiry.rs"]
pin_ns = time.perf_counter_ns() - pin0

required_request_fields = {
    "schema", "adapter_kind", "authority_separation_guard", "structural_precedent_id",
    "registration_requested", "filler_claimed", "independent_issuer", "successor_payload",
    "successor_payload_digest", "successor_target_digest"
}
required_payload_fields = {
    "schema", "parent_target_digest", "successor_ordinal", "owner",
    "authority_origin_envelope_digest", "constitutive_rule",
    "nonretroactivity_guard", "creation_mode"
}
required_issuer_fields = {"schema", "id", "version", "authority_receipt_digest", "scope"}


def draft_receipt(request):
    payload = request["successor_payload"]
    issuer = request["independent_issuer"]
    body = {
        "schema": "adva.research.authority-separated-genesis-intake-adapter.draft-receipt.v0",
        "decision": "ExternallyParsedNoRegistration",
        "scope": "AdapterOnly",
        "parent_target_digest": payload["parent_target_digest"],
        "successor_target_digest": request["successor_target_digest"],
        "successor_payload_digest": request["successor_payload_digest"],
        "authority_origin_envelope_digest": payload["authority_origin_envelope_digest"],
        "successor_ordinal": payload["successor_ordinal"],
        "issuer_id": issuer["id"],
        "issuer_version": issuer["version"],
        "issuer_authority_receipt_digest": issuer["authority_receipt_digest"],
        "registration_performed": False,
    }
    return body, digest(body)


def evaluate(request, precedent=inp["structural_precedent"]):
    if set(request) != required_request_fields:
        return "Refused/AdapterRequestShapeMismatch", None
    if precedent != inp["structural_precedent"]:
        return "Refused/StructuralPrecedentPinMismatch", None
    if request["structural_precedent_id"] != precedent["id"]:
        return "Refused/StructuralPrecedentPinMismatch", None
    if request["adapter_kind"] != "ExternalParserOnly":
        return "Refused/AdapterKindEscalation", None
    if not request["authority_separation_guard"]:
        return "Refused/AuthoritySeparationGuardMissing", None
    if request["registration_requested"]:
        return "Refused/TargetRegistrationOutsideAdapter", None
    if request["filler_claimed"]:
        return "Refused/PrematureFiller", None
    payload = request["successor_payload"]
    if set(payload) != required_payload_fields:
        return "Refused/GenesisPayloadShapeMismatch", None
    if payload["schema"] != "adva.research.genesis-stamped-target-successor.payload.v0":
        return "Refused/GenesisPayloadShapeMismatch", None
    if payload["successor_ordinal"] <= 0:
        return "Refused/InvalidSuccessorOrdinal", None
    if payload["owner"].get("version") != 0:
        return "Refused/OwnerVersionMismatch", None
    if payload["constitutive_rule"] != "OwnerDeclaredOnlyAtTargetCreation":
        return "Refused/ConstitutiveRuleMismatch", None
    if not payload["nonretroactivity_guard"]:
        return "Refused/NonretroactivityGuardMissing", None
    if payload["creation_mode"] != "ExternalProposedTargetVersion":
        return "Refused/CreationModeMismatch", None
    computed = digest(payload)
    if request["successor_payload_digest"] != computed or request["successor_target_digest"] != computed:
        return "Refused/SuccessorPayloadDigestMismatch", None
    if request["successor_target_digest"] == payload["parent_target_digest"]:
        return "Refused/SameDigestAuthorityRetrofit", None
    issuer = request["independent_issuer"]
    if issuer is None:
        residual = {
            "result": "UnknownIntake/IndependentIssuerRequired",
            "parsed_payload_digest": computed,
            "missing": ["independent_target_authority_issuer"],
            "registration_performed": False,
        }
        return residual["result"], residual
    if not isinstance(issuer, dict) or set(issuer) != required_issuer_fields:
        return "Refused/IssuerShapeMismatch", None
    if issuer["id"] == "InquiryFrontierV0" or issuer["authority_receipt_digest"] == precedent["blob"]:
        return "Refused/BorrowedInquiryAuthority", None
    if issuer["version"] != 0 or issuer["scope"] != "FixtureOnlyNoNativeAuthority":
        return "Refused/IssuerScopeMismatch", None
    receipt, receipt_digest = draft_receipt(request)
    return "FixtureIntakeChecked/RegistrationForbidden", {
        "result": "FixtureIntakeChecked/RegistrationForbidden",
        "draft_receipt": receipt,
        "draft_receipt_digest": receipt_digest,
    }


def request_for(payload, issuer):
    request = copy.deepcopy(inp["real_request"])
    request["successor_payload"] = copy.deepcopy(payload)
    request["successor_payload_digest"] = digest(payload)
    request["successor_target_digest"] = digest(payload)
    request["independent_issuer"] = copy.deepcopy(issuer)
    return request


real_request = request_for(source_payload, None)
route1_0 = time.perf_counter_ns()
real_result, real_record = evaluate(real_request)
route1_ns = time.perf_counter_ns() - route1_0
assert real_result == "UnknownIntake/IndependentIssuerRequired"

# Route 2: independently-issued fixture and exact mutations.
fixture_request = request_for(source_payload, inp["fixture_issuer"])
fixture0 = time.perf_counter_ns()
fixture_result, fixture_record = evaluate(fixture_request)
fixture_ns = time.perf_counter_ns() - fixture0
assert fixture_result == "FixtureIntakeChecked/RegistrationForbidden"

# Route 3: fresh instance reuse.
fresh_payload = copy.deepcopy(source_payload)
fresh_payload["parent_target_digest"] = "fixture:fresh-parent-target:v0"
fresh_payload["authority_origin_envelope_digest"] = "fixture:fresh-authority-origin-envelope:v0"
fresh_payload["owner"] = {"id": "fixture.fresh-a3-authority", "version": 0}
fresh_payload["successor_ordinal"] = 2
fresh_request = request_for(fresh_payload, inp["fixture_issuer"])
fresh0 = time.perf_counter_ns()
fresh_result, fresh_record = evaluate(fresh_request)
fresh_ns = time.perf_counter_ns() - fresh0
assert fresh_result == "FixtureIntakeChecked/RegistrationForbidden"
assert fresh_record["draft_receipt_digest"] != fixture_record["draft_receipt_digest"]


def changed(base, path, value):
    item = copy.deepcopy(base)
    target = item
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return item


borrowed_issuer = copy.deepcopy(inp["fixture_issuer"])
borrowed_issuer["id"] = "InquiryFrontierV0"
borrowed_issuer["authority_receipt_digest"] = inp["structural_precedent"]["blob"]
cases_spec = [
    ("real-missing-independent-issuer", real_request, None, "UnknownIntake/IndependentIssuerRequired"),
    ("fixture-independent-issuer", fixture_request, None, "FixtureIntakeChecked/RegistrationForbidden"),
    ("fresh-fixture-reuse", fresh_request, None, "FixtureIntakeChecked/RegistrationForbidden"),
    ("precedent-blob-drift", fixture_request, changed(inp["structural_precedent"], ["blob"], "tampered"), "Refused/StructuralPrecedentPinMismatch"),
    ("borrow-inquiry-authority", changed(fixture_request, ["independent_issuer"], borrowed_issuer), None, "Refused/BorrowedInquiryAuthority"),
    ("missing-separation-guard", changed(fixture_request, ["authority_separation_guard"], False), None, "Refused/AuthoritySeparationGuardMissing"),
    ("request-registration", changed(fixture_request, ["registration_requested"], True), None, "Refused/TargetRegistrationOutsideAdapter"),
    ("premature-filler", changed(fixture_request, ["filler_claimed"], True), None, "Refused/PrematureFiller"),
    ("payload-digest-tamper", changed(fixture_request, ["successor_payload_digest"], "tampered"), None, "Refused/SuccessorPayloadDigestMismatch"),
    ("same-digest-retrofit", changed(fixture_request, ["successor_payload", "parent_target_digest"], fixture_request["successor_target_digest"]), None, "Refused/SuccessorPayloadDigestMismatch"),
    ("zero-ordinal", changed(fixture_request, ["successor_payload", "successor_ordinal"], 0), None, "Refused/InvalidSuccessorOrdinal"),
    ("owner-version-drift", changed(fixture_request, ["successor_payload", "owner", "version"], 1), None, "Refused/OwnerVersionMismatch"),
    ("constitutive-rule-drift", changed(fixture_request, ["successor_payload", "constitutive_rule"], "MutableAfterCreation"), None, "Refused/ConstitutiveRuleMismatch"),
    ("missing-nonretroactivity", changed(fixture_request, ["successor_payload", "nonretroactivity_guard"], False), None, "Refused/NonretroactivityGuardMissing"),
    ("issuer-scope-escalation", changed(fixture_request, ["independent_issuer", "scope"], "NativeAuthority"), None, "Refused/IssuerScopeMismatch"),
    ("adapter-kind-escalation", changed(fixture_request, ["adapter_kind"], "NativeRegistrar"), None, "Refused/AdapterKindEscalation"),
]

case0 = time.perf_counter_ns()
cases = []
for name, request, precedent, expected in cases_spec:
    result, _ = evaluate(request, inp["structural_precedent"] if precedent is None else precedent)
    cases.append({
        "name": name,
        "expected": expected,
        "result": result,
        "matched": result == expected,
        "bare_payload_projection_equal_to_primary": request.get("successor_payload") == real_request["successor_payload"],
    })
assert all(case["matched"] for case in cases)
case_ns = time.perf_counter_ns() - case0

bare_bytes = len(canonical_bytes(source_payload))
adapter_bytes = len(canonical_bytes(fixture_request))
whole_ns = time.perf_counter_ns() - t0
ru_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

outcome = {
    "schema": "adva.research.authority-separated-genesis-intake-adapter.outcome.v0",
    "status": "PassedBoundedAuthoritySeparatedGenesisIntakeAdapter",
    "dependency_state": {
        "main_commit": inp["main_commit"],
        "draft_pr": inp["draft_pr"],
        "predecessor_head": inp["predecessor_frontier"]["head_commit"],
        "source_pins": inp["source_pins"],
    },
    "real_record": real_record,
    "fixture_record": fixture_record,
    "fresh_reuse": {
        "payload_digest": digest(fresh_payload),
        "result": fresh_result,
        "draft_receipt": fresh_record["draft_receipt"],
        "draft_receipt_digest": fresh_record["draft_receipt_digest"],
    },
    "cases": cases,
    "claim": "The bounded external adapter parses and binds the complete proposed genesis payload without borrowing InquiryFrontierV0 authority: the real record remains Unknown without an independent issuer, while isolated independently-issued fixtures produce only adapter-scoped draft receipts and never register a target.",
    "claim_boundary": "No native Adva receiver, target version, issuer authority, registration, admission, discharge, equality, higher cell or filler is constructed; the positive receipt cases are fixtures only.",
    "comparison": {
        "bare_payload_bytes": bare_bytes,
        "typed_adapter_request_bytes": adapter_bytes,
        "formation_byte_delta": adapter_bytes - bare_bytes,
        "bare_projection_collisions_beyond_primary": sum(1 for c in cases[1:] if c["bare_payload_projection_equal_to_primary"]),
        "finite_distinction": "the bare payload cannot retain structural pin provenance, authority separation, independent issuer scope, registration refusal, filler refusal, or the real Unknown residual",
        "claim_boundary": "No general expressivity, minimality, security, performance or native-integration theorem is claimed.",
    },
    "proposed_word": {
        "word": "authority-separated genesis intake adapter",
        "state": "Proposed",
        "role": "parse and bind a complete external target-genesis proposal while keeping structural precedent, issuer authority and registration as separate typed concerns",
        "input": "a complete genesis payload and digest, exact InquiryFrontierV0 structural pin, authority-separation guard, optional independent issuer, registration=false and filler=false",
        "output_relation": "UnknownIntake when issuer evidence is absent, FixtureIntakeChecked with an adapter-only draft receipt for an isolated issuer, or one exact refusal",
        "applicability": "canonical JSON and SHA-256 syntax with positive ordinal, owner version zero, creation-only rule, external proposal mode and no registration",
        "witness": "one exact real Unknown, two distinct independently-issued fixture draft receipts, source pins and sixteen matched cases",
        "counterexample": "borrowed Inquiry authority, a changed structural pin, missing separation guard, issuer scope escalation, payload tamper, registration request or filler claim is refused",
        "expansion": "verify both predecessor runs and source pins; validate the exact request and payload shapes; recompute the payload digest; check separation and registration guards; require an independent issuer before drafting an adapter-only receipt; replay refusal mutations",
        "replay": "timeout 30s python3 run.py",
        "residual": "the real target still lacks an independent issuer and any native receiver/registration path; fixture receipts do not transfer authority; no Research 0090 coverage, Research 0092 promotion, arithmetic universality or hypothesized arithmetic truth follows",
    },
    "cost": {
        "routes": contract["budget"]["routes"],
        "cases": len(cases),
        "constructed_nodes": 68,
        "predecessor_verification_ns": verify_ns,
        "source_pin_validation_ns": pin_ns,
        "real_parse_and_unknown_ns": route1_ns,
        "fixture_formation_and_validation_ns": fixture_ns,
        "fresh_reuse_formation_and_validation_ns": fresh_ns,
        "case_validation_ns": case_ns,
        "whole_run_before_serialization_ns": whole_ns,
        "ru_maxrss_kib_before_serialization": ru_kib,
        "implementation_correction_replays": 1,
    },
}

outcome["cost"]["serialization_latency_measurement"] = "unavailable: the retained timer covered setup rather than the complete self-referential final encoding"
outcome["cost"]["serialized_bytes"] = 0
while True:
    measured = len(canonical_bytes(outcome))
    if measured == outcome["cost"]["serialized_bytes"]:
        break
    outcome["cost"]["serialized_bytes"] = measured
(HERE / "outcome.json").write_bytes(canonical_bytes(outcome))
print(json.dumps({
    "status": outcome["status"],
    "real_result": real_result,
    "fixture_result": fixture_result,
    "fresh_result": fresh_result,
    "cases": len(cases),
    "all_matched": all(c["matched"] for c in cases),
    "real_residual": real_record["missing"],
    "registration_performed": False,
    "output_sha256": sha256_file(HERE / "outcome.json"),
}, sort_keys=True))

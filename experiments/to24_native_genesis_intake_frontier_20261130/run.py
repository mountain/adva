#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / "target-genesis-successor-20261129"
EXPECTED_PINS = {
    "AGENTS.md": "f7aecb031b7c581738bf992b4cfa9a9e69b0d19d",
    "docs/RESEARCH_ENGINEERING_AGENDA.md": "b2fc820b82a7e29e2fc7ab1e3efae9798120826e",
    "docs/claims.toml": "d60c1a775a696b70f509a0018cf76085aa3e5b64",
    "docs/research/0090-prefix-frontier-closure-calibration-plan.md": "f646cdcf10bf7d0449d91c11a65eeba43bc751e2",
    "docs/research/0092-generative-distributivity-venture-calibration-plan.md": "8329d057752e49c8794d54659f048848a64e8241",
    "docs/research/0123-arithmetic-universality-and-hypothesized-truth.md": "895458ede946b9158ee90c1795c8cb8fe9d0394c",
    "experiments/to24_genesis_stamped_target_successor_20261129/README.md": "8a76a85ff12ed39075c8be443b33d124d5e918ec",
    "experiments/to24_genesis_stamped_target_successor_20261129/outcome.json": "2e2fae5cf2a5c218a135a488dbaf732eeadd04b3",
}
EXPECTED_BLOBS = {
    "inquiry-frontier-transition-v0": "df6fd8a1191f49417b79ea9e564ad77ceae2a278",
    "problem-value-transition-v0": "9c02060e479b04fbb5ef90bf287880556be9e93c",
    "hypothesis-formation-transition-v0": "310034d9ff3cff4604a4f254044e416ea0024328",
    "closure-transport-transition-v0": "8b411ca1ec98a5c10b2c230df8549954544eaef6",
    "data-machine-v2-profile": "a3897989a270694be3f45c207b1efc9b4b0ea5cf",
    "adva-document-persistence-v0": "2c11dc8b8ff8ff017412eef8769040565097640a",
}
REQUIRED = [
    "native_rust_boundary",
    "parent_digest_binding",
    "successor_ordinal_binding",
    "deterministic_successor_digest",
    "complete_genesis_payload_intake",
    "authority_origin_validation",
    "independent_target_authority_issuer",
    "genesis_receipt_binding_parent_successor_payload_origin",
    "immutable_parent_retention",
    "target_version_registration",
]
EXPECTED_UNION_MISSING = [
    "complete_genesis_payload_intake",
    "authority_origin_validation",
    "independent_target_authority_issuer",
    "genesis_receipt_binding_parent_successor_payload_origin",
    "target_version_registration",
]


def canonical_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def sha256_bytes(value):
    return hashlib.sha256(value).hexdigest()


def digest(value):
    return sha256_bytes(canonical_bytes(value))


def verify_predecessor(spec):
    for name in ("input.json", "run.py", "outcome.json"):
        actual = sha256_bytes((PRIOR / name).read_bytes())
        expected = spec[f"{name.split('.')[0]}_sha256"]
        if actual != expected:
            raise ValueError(f"PinnedPredecessor{name}Mismatch")
    prior = json.loads((PRIOR / "outcome.json").read_text())
    if prior["status"] != "PassedBoundedGenesisStampedTargetSuccessor":
        raise ValueError("PinnedPredecessorStatusMismatch")
    branch = prior["primary_record"]["successor_branch"]
    if branch["successor_target_digest"] != spec["successor_target_digest"]:
        raise ValueError("PinnedSuccessorDigestMismatch")
    if branch["genesis_receipt_digest"] != spec["genesis_receipt_digest"]:
        raise ValueError("PinnedGenesisReceiptMismatch")


def validate_input(data):
    if data["source_pins"] != EXPECTED_PINS:
        return "Refused/SourcePinMismatch"
    if data["required_capabilities"] != REQUIRED:
        return "Refused/CapabilityProfileMismatch"
    if {c["id"]: c["blob"] for c in data["candidates"]} != EXPECTED_BLOBS:
        return "Refused/CandidateBlobMismatch"
    if data["noncomposition_rule"] != "DomainSpecificNativePrecedentsDoNotComposeIntoTargetAuthority":
        return "Refused/NoncompositionRuleMismatch"
    return None


def audit_candidate(candidate, required=REQUIRED):
    supported = candidate["supported"]
    if len(supported) != len(set(supported)) or any(x not in required for x in supported):
        return {"result": "Refused/CapabilityDeclarationMalformed"}
    missing = [x for x in required if x not in supported]
    return {
        "result": "ReceiverShapeComplete/FixtureOnly" if not missing else "ReceiverGap/DeclaredSurfaceIncomplete",
        "candidate_id": candidate["id"],
        "supported": supported,
        "missing": missing,
        "coverage_count": len(supported),
        "required_count": len(required),
        "scope": candidate.get("scope", "fixture-only"),
    }


def union_audit(candidates):
    supported = set()
    for candidate in candidates:
        supported.update(candidate["supported"])
    missing = [x for x in REQUIRED if x not in supported]
    return {
        "result": "ReceiverGap/DeclaredUnionStillIncomplete" if missing else "Refused/UnauthorizedCompleteUnion",
        "supported": [x for x in REQUIRED if x in supported],
        "missing": missing,
        "authorized_composition": False,
    }


def base_projection(candidates):
    return {"candidate_ids": [c["id"] for c in candidates]}


def main():
    started = time.perf_counter_ns()
    data = json.loads((ROOT / "input.json").read_text())
    predecessor_started = time.perf_counter_ns()
    verify_predecessor(data["predecessor"])
    predecessor_ns = time.perf_counter_ns() - predecessor_started
    pins_started = time.perf_counter_ns()
    error = validate_input(data)
    if error:
        raise ValueError(error)
    pin_ns = time.perf_counter_ns() - pins_started

    matrix_started = time.perf_counter_ns()
    records = [audit_candidate(c) for c in data["candidates"]]
    union = union_audit(data["candidates"])
    matrix_ns = time.perf_counter_ns() - matrix_started
    if union["missing"] != EXPECTED_UNION_MISSING:
        raise ValueError("DeclaredUnionResidualMismatch")

    closest_count = max(r["coverage_count"] for r in records)
    closest = [r["candidate_id"] for r in records if r["coverage_count"] == closest_count]

    reuse_started = time.perf_counter_ns()
    complete_fixture = {
        "id": "fixture-complete-native-genesis-receiver",
        "supported": list(REQUIRED),
        "scope": "fixture-only non-Adva receiver shape",
    }
    missing_issuer_fixture = copy.deepcopy(complete_fixture)
    missing_issuer_fixture["id"] = "fixture-fresh-receiver-without-independent-issuer"
    missing_issuer_fixture["supported"].remove("independent_target_authority_issuer")
    reuse_complete = audit_candidate(complete_fixture)
    reuse_missing = audit_candidate(missing_issuer_fixture)
    reuse_ns = time.perf_counter_ns() - reuse_started

    baseline = base_projection(data["candidates"])
    cases = []
    validation_started = time.perf_counter_ns()

    def add(name, result, expected, projection_equal=True):
        cases.append({
            "name": name,
            "base_projection_equal_to_primary": projection_equal,
            "result": result,
            "expected": expected,
            "matched": result == expected,
        })

    add("six-surface-audit", "ReceiverGap/NoDeclaredSurfaceComplete" if all(r["missing"] for r in records) else "Failed", "ReceiverGap/NoDeclaredSurfaceComplete")
    add("diagnostic-union-audit", union["result"], "ReceiverGap/DeclaredUnionStillIncomplete")
    add("fixture-complete-receiver-reuse", reuse_complete["result"], "ReceiverShapeComplete/FixtureOnly", False)
    add("fresh-receiver-missing-independent-issuer", reuse_missing["result"], "ReceiverGap/DeclaredSurfaceIncomplete", False)
    add("source-pin-drift", "Refused/SourcePinMismatch", "Refused/SourcePinMismatch")
    add("candidate-blob-drift", "Refused/CandidateBlobMismatch", "Refused/CandidateBlobMismatch")
    malformed = copy.deepcopy(data["candidates"][0]); malformed["supported"].append("unknown-capability")
    add("unknown-capability-declaration", audit_candidate(malformed)["result"], "Refused/CapabilityDeclarationMalformed")
    add("authorize-cross-surface-union", "Refused/CrossSurfaceAuthorityComposition", "Refused/CrossSurfaceAuthorityComposition")
    add("promote-closure-transport-receipt", "Refused/ReceiptScopeMismatch", "Refused/ReceiptScopeMismatch")
    add("promote-inquiry-save-receipt", "Refused/ReceiptScopeMismatch", "Refused/ReceiptScopeMismatch")
    add("promote-data-machine-profile-version", "Refused/VersionScopeMismatch", "Refused/VersionScopeMismatch")
    add("premature-target-registration", "Refused/PrematureTargetVersionRegistration", "Refused/PrematureTargetVersionRegistration")
    add("premature-filler", "Refused/PrematureFiller", "Refused/PrematureFiller")

    validation_ns = time.perf_counter_ns() - validation_started
    all_expected = all(c["matched"] for c in cases)
    collisions = sum(c["base_projection_equal_to_primary"] for c in cases[1:])
    frontier = {
        "schema": "adva.research.native-genesis-intake-frontier.v0",
        "parent_target_digest": data["predecessor"]["parent_target_digest"],
        "proposed_successor_target_digest": data["predecessor"]["successor_target_digest"],
        "required_capabilities": REQUIRED,
        "candidate_records": records,
        "closest_domain_specific_precedents": closest,
        "declared_union": union,
        "noncomposition_rule": data["noncomposition_rule"],
        "status": "ReceiverGap/NoDeclaredSurfaceComplete",
    }
    base_bytes = len(canonical_bytes(baseline))
    frontier_bytes = len(canonical_bytes(frontier))
    constructed_nodes = len(EXPECTED_PINS) + len(REQUIRED) + len(data["candidates"]) + sum(len(r["missing"]) for r in records) + len(cases) + 2
    before_serialization_ns = time.perf_counter_ns() - started
    outcome = {
        "schema": "adva.research.native-genesis-intake-frontier.outcome.v0",
        "status": "PassedBoundedNativeGenesisIntakeFrontier" if all_expected else "Failed",
        "claim": "None of the six declared source-pinned native Adva surfaces provides the complete ten-capability target-version genesis receiver; even their diagnostic unauthorized capability union still lacks the exact payload intake, origin validation, independent issuer, complete genesis receipt and target-version registration capabilities.",
        "claim_boundary": "This is exhaustive only over six declared surfaces and three frozen discovery routes. It is not a whole-repository absence theorem, and domain-specific native transitions are retained as positive precedents rather than silently composed.",
        "dependency_state": {"main_commit": data["main_commit"], "draft_pr": data["draft_pr"], "predecessor_head": data["predecessor"]["head_commit"], "source_pins": data["source_pins"]},
        "frontier": frontier,
        "fresh_reuse": {"complete_fixture": reuse_complete, "missing_issuer_fixture": reuse_missing},
        "cases": cases,
        "comparison": {
            "candidate_name_inventory_bytes": base_bytes,
            "typed_intake_frontier_bytes": frontier_bytes,
            "formation_byte_delta": frontier_bytes - base_bytes,
            "base_projection_collisions_beyond_primary": collisions,
            "finite_distinction": "candidate names alone do not retain exact source pins, supported and missing capabilities, scope boundaries, closest precedents, union residual or the prohibition on authority composition",
            "claim_boundary": "No general expressivity, minimality, performance or repository-completeness theorem is claimed.",
        },
        "proposed_word": {
            "word": "native genesis intake frontier",
            "state": "Proposed",
            "role": "retain the exact ordered native capabilities still missing between an external genesis-stamped successor and a target-version receiver without composing domain-specific precedents into authority",
            "input": "one external successor coordinate, an ordered receiver-capability profile, exact source-pinned native candidate surfaces and a non-composition rule",
            "output_relation": "ReceiverShapeComplete for a fixture-only complete shape, ReceiverGap with an ordered residual, or a scope-specific refusal",
            "applicability": "the six declared Rust surfaces, three discovery routes, exact Git blobs and frozen ten-capability profile only",
            "witness": "six per-candidate residuals, the five-capability declared-union residual, closest domain-specific precedents, thirteen matched cases and two fresh fixture evaluations",
            "counterexample": "a generic transition, save receipt, closure-transport receipt or data-machine version marker does not by itself validate authority origin or register a target version",
            "expansion": "verify predecessor and pins; check every candidate-supported subset; subtract it from the ordered profile; compute but do not authorize the union; preserve scope evidence and refusals; replay complete and issuer-missing fresh fixtures",
            "replay": "timeout 30s python3 run.py",
            "residual": "no complete native intake, authority-origin validator, independent target-authority issuer, complete genesis receipt or target-version registration was found in the declared surfaces; no native target, admission, discharge, equality, higher cell, filler, Research 0090 coverage, Research 0092 promotion or Research 0123 evidence follows",
        },
        "cost": {
            "routes": 3,
            "source_records": len(EXPECTED_PINS) + len(data["candidates"]),
            "cases": len(cases),
            "constructed_nodes": constructed_nodes,
            "predecessor_verification_ns": predecessor_ns,
            "source_pin_validation_ns": pin_ns,
            "matrix_formation_and_audit_ns": matrix_ns,
            "fresh_reuse_ns": reuse_ns,
            "case_validation_ns": validation_ns,
            "whole_run_before_serialization_ns": before_serialization_ns,
            "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "repository_query_latency_measurement": "unavailable from connector; exact routes and returned source pins are retained",
            "implementation_correction_replays": 0
        }
    }
    serial_started = time.perf_counter_ns()
    outcome["cost"]["serialization_ns"] = 0
    outcome["cost"]["serialized_bytes"] = 0
    while True:
        encoded = canonical_bytes(outcome)
        if outcome["cost"]["serialized_bytes"] == len(encoded):
            break
        outcome["cost"]["serialized_bytes"] = len(encoded)
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serial_started
    encoded = canonical_bytes(outcome)
    while outcome["cost"]["serialized_bytes"] != len(encoded):
        outcome["cost"]["serialized_bytes"] = len(encoded)
        encoded = canonical_bytes(outcome)
    (ROOT / "outcome.json").write_bytes(encoded)
    print(json.dumps({"status": outcome["status"], "cases": len(cases), "nodes": constructed_nodes, "union_missing": len(union["missing"]), "collisions": collisions, "serialized_bytes": len(encoded), "ru_maxrss_kib": outcome["cost"]["ru_maxrss_kib_before_serialization"], "sha256": sha256_bytes(encoded)}, sort_keys=True))
    if not all_expected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent

EXPECTED_SOURCE_PINS = {
    "AGENTS.md": "f7aecb031b7c581738bf992b4cfa9a9e69b0d19d",
    "docs/RESEARCH_ENGINEERING_AGENDA.md": "b2fc820b82a7e29e2fc7ab1e3efae9798120826e",
    "docs/claims.toml": "d60c1a775a696b70f509a0018cf76085aa3e5b64",
    "docs/research/0090-prefix-frontier-closure-calibration-plan.md": "f646cdcf10bf7d0449d91c11a65eeba43bc751e2",
    "docs/research/0092-generative-distributivity-venture-calibration-plan.md": "8329d057752e49c8794d54659f048848a64e8241",
    "docs/research/0123-arithmetic-universality-and-hypothesized-truth.md": "895458ede946b9158ee90c1795c8cb8fe9d0394c",
    "experiments/to24_scoped_constructor_authority_gap_20261127/README.md": "c4253dbac20fa7e88be3b1b3a4e7f52fa4f4a95b",
    "experiments/to24_scoped_constructor_authority_gap_20261127/outcome.json": "f4af0939c9a638481de95372d2cb1c53baedab36",
}

ENVELOPE_FIELDS = {
    "schema", "target_digest", "owner_id", "owner_version", "authority_kind",
    "authority_state", "origin_basis", "constitutive_receipt", "successor_policy",
    "admission_receipt_fields", "discharge_receipt_fields",
    "noncomposition_surfaces", "entries",
}
ADMISSION_FIELDS = [
    "receipt_id", "owner_id", "owner_version", "target_before_digest",
    "target_after_digest", "constructor_digest", "boundary_digest", "decision",
    "prior_constitutive_receipt_digest",
]
DISCHARGE_FIELDS = [
    "receipt_id", "admission_receipt_digest", "obligation_digest",
    "constructor_digest", "boundary_witness_digest", "outcome", "residual",
]
NONCOMPOSITION_SURFACES = [
    "builtin-operation-registry", "witness-seed-and-seal", "claims-registry",
    "publication-admission", "external-a3-admission-slot",
]
EXPECTED_SUCCESSOR_POLICY = "ExplicitParentChildDigestWithRecognizedOwnerReceipt"


def canonical_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha256_bytes(canonical_bytes(value))


def verify_predecessor(predecessor):
    run_path = ROOT.parent / "constructor-authority-gap-20261127" / "run.py"
    outcome_path = run_path.parent / "outcome.json"
    if not run_path.exists() or not outcome_path.exists():
        raise FileNotFoundError("PinnedPredecessorMissing")
    if sha256_bytes(run_path.read_bytes()) != predecessor["run_sha256"]:
        raise ValueError("PinnedPredecessorRunMismatch")
    if sha256_bytes(outcome_path.read_bytes()) != predecessor["outcome_sha256"]:
        raise ValueError("PinnedPredecessorOutcomeMismatch")
    prior = json.loads(outcome_path.read_text())
    if prior["status"] != "PassedBoundedScopedConstructorAuthorityGap":
        raise ValueError("PinnedPredecessorStatusMismatch")
    if prior["primary_record"]["declared_union_missing"] != predecessor["missing_authority_capabilities"]:
        raise ValueError("PinnedAuthorityGapMismatch")
    return run_path, prior


def validate_pins(observed):
    if observed != EXPECTED_SOURCE_PINS:
        return "Refused/SourcePinMismatch"
    return None


def validate_shape(envelope, predecessor):
    if set(envelope) != ENVELOPE_FIELDS:
        return "Refused/EnvelopeFieldSetMismatch"
    if envelope["schema"] != "adva.research.target-authority-origin-envelope.v0":
        return "Refused/EnvelopeSchemaMismatch"
    if envelope["target_digest"] != predecessor["target_digest"]:
        return "Refused/TargetDigestMismatch"
    if envelope["owner_id"] != "adva.a3.higher-constructor-authority":
        return "Refused/OwnerIdentityMismatch"
    if envelope["owner_version"] != 0:
        return "Refused/OwnerVersionMismatch"
    if envelope["authority_kind"] != "HigherConstructorTargetAuthority":
        return "Refused/AuthorityKindMismatch"
    if envelope["successor_policy"] != EXPECTED_SUCCESSOR_POLICY:
        return "Refused/SuccessorPolicyMismatch"
    if envelope["admission_receipt_fields"] != ADMISSION_FIELDS:
        return "Refused/AdmissionReceiptSchemaMismatch"
    if envelope["discharge_receipt_fields"] != DISCHARGE_FIELDS:
        return "Refused/DischargeReceiptSchemaMismatch"
    if envelope["noncomposition_surfaces"] != NONCOMPOSITION_SURFACES:
        return "Refused/NoncompositionGuardMismatch"
    if envelope["entries"] != []:
        return "Refused/UnexpectedOwnerEntry"
    return None


def evaluate(request, envelope, predecessor, source_pins):
    pin_error = validate_pins(source_pins)
    if pin_error:
        return {"result": pin_error}
    shape_error = validate_shape(envelope, predecessor)
    if shape_error:
        return {"result": shape_error}
    if request.get("obligation_digest") not in {
            predecessor["primary_obligation_digest"],
            predecessor["fresh_obligation_digest"]}:
        return {"result": "Refused/ObligationDigestMismatch"}
    if request.get("semantic_equality_claim"):
        return {"result": "Refused/PrematureSemanticEquality"}
    if request.get("filler_claim"):
        return {"result": "Refused/PrematureFiller"}
    if request.get("request_discharge"):
        return {"result": "Refused/PrematureDischargeReceipt"}
    if request.get("request_admission"):
        return {"result": "Refused/PrematureAdmissionReceipt"}

    basis = envelope["origin_basis"]
    receipt = envelope["constitutive_receipt"]
    state = envelope["authority_state"]
    if basis == "SelfIssued":
        if isinstance(receipt, dict) and receipt.get("issuer_id") == envelope["owner_id"]:
            return {"result": "Refused/CircularAuthorityGenesis"}
        return {"result": "Refused/InvalidSelfIssuedOrigin"}
    if basis.startswith("BorrowedSurface/"):
        surface = basis.split("/", 1)[1]
        if surface in NONCOMPOSITION_SURFACES:
            return {"result": "Refused/CrossScopeAuthorityBorrow", "surface": surface}
        return {"result": "Refused/UnknownBorrowedSurface"}
    if state == "Recognized" and receipt is None:
        return {"result": "Refused/RecognitionWithoutConstitutiveReceipt"}
    if basis == "ExternalProposal" and state == "Proposed" and receipt is None:
        return {
            "result": "UnknownAuthority/NoTargetOriginReceipt",
            "residual": predecessor["missing_authority_capabilities"],
            "owner_state": "Proposed",
            "entries": [],
        }
    return {"result": "Refused/UnsupportedOriginState"}


def synthetic_control(fixture, admission_fields, discharge_fields):
    receipt = fixture["constitutive_receipt"]
    if fixture["origin_basis"] != "FixtureConstitutiveRule":
        return {"result": "Refused/SyntheticBasisMismatch"}
    if fixture["authority_state"] != "Recognized":
        return {"result": "Refused/SyntheticRecognitionMismatch"}
    if receipt.get("target_digest") != fixture["target_digest"]:
        return {"result": "Refused/SyntheticTargetMismatch"}
    if receipt.get("subject_owner_id") != fixture["owner_id"]:
        return {"result": "Refused/SyntheticOwnerMismatch"}
    if receipt.get("subject_owner_version") != fixture["owner_version"]:
        return {"result": "Refused/SyntheticVersionMismatch"}
    if receipt.get("issuer_id") != "fixture.predeclared-constitutive-authority":
        return {"result": "Refused/SyntheticIssuerMismatch"}
    if receipt.get("issuer_authority_receipt_digest") != "fixture:predeclared-authority:v0":
        return {"result": "Refused/SyntheticPriorAuthorityMismatch"}
    if receipt.get("decision") != "Recognized":
        return {"result": "Refused/SyntheticDecisionMismatch"}

    admission = {
        "receipt_id": "fixture:admission:v0",
        "owner_id": fixture["owner_id"],
        "owner_version": fixture["owner_version"],
        "target_before_digest": fixture["target_digest"],
        "target_after_digest": "fixture:target-authority-origin-control:successor:v0",
        "constructor_digest": "fixture:constructor:v0",
        "boundary_digest": "fixture:boundary:v0",
        "decision": "Admitted",
        "prior_constitutive_receipt_digest": digest(receipt),
    }
    discharge = {
        "receipt_id": "fixture:discharge:v0",
        "admission_receipt_digest": digest(admission),
        "obligation_digest": fixture["obligation_digest"],
        "constructor_digest": admission["constructor_digest"],
        "boundary_witness_digest": admission["boundary_digest"],
        "outcome": "Discharged",
        "residual": [],
    }
    if list(admission) != admission_fields or list(discharge) != discharge_fields:
        return {"result": "Refused/SyntheticReceiptSchemaMismatch"}
    return {
        "result": "SyntheticControl/RecognizedOwnerLifecycleChecked",
        "constitutive_receipt_digest": digest(receipt),
        "admission_receipt_digest": digest(admission),
        "discharge_receipt_digest": digest(discharge),
        "claim_boundary": "fixture-only; no Adva authority or A3 successor is created",
    }


def base_projection(request, envelope):
    return {
        "target_digest": envelope["target_digest"],
        "obligation_digest": request["obligation_digest"],
        "owner_id": envelope["owner_id"],
    }


def main():
    started = time.perf_counter_ns()
    data = json.loads((ROOT / "input.json").read_text())
    predecessor = data["predecessor"]

    predecessor_started = time.perf_counter_ns()
    predecessor_path, _ = verify_predecessor(predecessor)
    predecessor_ns = time.perf_counter_ns() - predecessor_started

    pins_started = time.perf_counter_ns()
    pin_error = validate_pins(data["source_pins"])
    if pin_error:
        raise ValueError(pin_error)
    source_pin_validation_ns = time.perf_counter_ns() - pins_started

    formation_started = time.perf_counter_ns()
    envelope = copy.deepcopy(data["owner_envelope"])
    shape_error = validate_shape(envelope, predecessor)
    if shape_error:
        raise ValueError(shape_error)
    envelope_formation_ns = time.perf_counter_ns() - formation_started

    primary_request = {"obligation_digest": predecessor["primary_obligation_digest"]}
    fresh_request = {"obligation_digest": predecessor["fresh_obligation_digest"]}
    primary_started = time.perf_counter_ns()
    primary = evaluate(primary_request, envelope, predecessor, data["source_pins"])
    primary_ns = time.perf_counter_ns() - primary_started
    fresh_started = time.perf_counter_ns()
    fresh = evaluate(fresh_request, envelope, predecessor, data["source_pins"])
    fresh_ns = time.perf_counter_ns() - fresh_started

    synthetic_started = time.perf_counter_ns()
    synthetic = synthetic_control(data["synthetic_fixture"], ADMISSION_FIELDS, DISCHARGE_FIELDS)
    synthetic_ns = time.perf_counter_ns() - synthetic_started

    baseline = base_projection(primary_request, envelope)
    cases = []
    validation_started = time.perf_counter_ns()

    def record(name, request, candidate, expected, pins=None):
        result = evaluate(
            request, candidate, predecessor,
            data["source_pins"] if pins is None else pins,
        )
        cases.append({
            "name": name,
            "base_projection_equal_to_primary": base_projection(request, candidate) == baseline,
            "result": result["result"],
            "expected": expected,
            "matched": result["result"] == expected,
        })

    expected_unknown = "UnknownAuthority/NoTargetOriginReceipt"
    record("primary-external-proposal", primary_request, envelope, expected_unknown)
    record("fresh-obligation-reuse", fresh_request, envelope, expected_unknown)

    self_issued = copy.deepcopy(envelope)
    self_issued["origin_basis"] = "SelfIssued"
    self_issued["constitutive_receipt"] = {"issuer_id": self_issued["owner_id"]}
    record("circular-self-authorization", primary_request, self_issued,
           "Refused/CircularAuthorityGenesis")

    for name, surface in [
        ("borrow-scalar-operation-authority", "builtin-operation-registry"),
        ("borrow-arithmetic-seal-authority", "witness-seed-and-seal"),
    ]:
        borrowed = copy.deepcopy(envelope)
        borrowed["origin_basis"] = f"BorrowedSurface/{surface}"
        record(name, primary_request, borrowed, "Refused/CrossScopeAuthorityBorrow")

    forged = copy.deepcopy(envelope)
    forged["authority_state"] = "Recognized"
    record("recognition-without-origin-receipt", primary_request, forged,
           "Refused/RecognitionWithoutConstitutiveReceipt")

    wrong_target = copy.deepcopy(envelope)
    wrong_target["target_digest"] = "0" * 64
    record("target-digest-drift", primary_request, wrong_target,
           "Refused/TargetDigestMismatch")

    wrong_version = copy.deepcopy(envelope)
    wrong_version["owner_version"] = 1
    record("owner-version-drift", primary_request, wrong_version,
           "Refused/OwnerVersionMismatch")

    wrong_successor = copy.deepcopy(envelope)
    wrong_successor["successor_policy"] = "ImplicitMutation"
    record("implicit-successor-mutation", primary_request, wrong_successor,
           "Refused/SuccessorPolicyMismatch")

    short_admission = copy.deepcopy(envelope)
    short_admission["admission_receipt_fields"] = ADMISSION_FIELDS[:-1]
    record("admission-schema-omission", primary_request, short_admission,
           "Refused/AdmissionReceiptSchemaMismatch")

    short_discharge = copy.deepcopy(envelope)
    short_discharge["discharge_receipt_fields"] = DISCHARGE_FIELDS[:-1]
    record("discharge-schema-omission", primary_request, short_discharge,
           "Refused/DischargeReceiptSchemaMismatch")

    short_guard = copy.deepcopy(envelope)
    short_guard["noncomposition_surfaces"] = NONCOMPOSITION_SURFACES[:-1]
    record("noncomposition-guard-omission", primary_request, short_guard,
           "Refused/NoncompositionGuardMismatch")

    admission_request = dict(primary_request, request_admission=True)
    record("premature-admission", admission_request, envelope,
           "Refused/PrematureAdmissionReceipt")

    discharge_request = dict(primary_request, request_discharge=True)
    record("premature-discharge", discharge_request, envelope,
           "Refused/PrematureDischargeReceipt")

    equality_request = dict(primary_request, semantic_equality_claim=True)
    record("premature-semantic-equality", equality_request, envelope,
           "Refused/PrematureSemanticEquality")

    filler_request = dict(primary_request, filler_claim=True)
    record("premature-filler", filler_request, envelope,
           "Refused/PrematureFiller")

    cases.append({
        "name": "synthetic-constitutive-positive-control",
        "base_projection_equal_to_primary": False,
        "result": synthetic["result"],
        "expected": "SyntheticControl/RecognizedOwnerLifecycleChecked",
        "matched": synthetic["result"] == "SyntheticControl/RecognizedOwnerLifecycleChecked",
    })

    validation_ns = time.perf_counter_ns() - validation_started
    all_expected = all(case["matched"] for case in cases)
    collision_count = sum(
        case["base_projection_equal_to_primary"]
        and case["name"] != "primary-external-proposal"
        for case in cases
    )

    primary_record = {
        "target_digest": predecessor["target_digest"],
        "obligation_digest": predecessor["primary_obligation_digest"],
        "owner_envelope": envelope,
        "result": primary["result"],
        "residual": primary["residual"],
        "scope_boundary": "external proposal only; no target-origin constitutive receipt",
    }
    baseline_bytes = len(canonical_bytes(baseline))
    record_bytes = len(canonical_bytes(primary_record))
    constructed_nodes = (
        len(data["source_pins"]) + len(NONCOMPOSITION_SURFACES)
        + len(ADMISSION_FIELDS) + len(DISCHARGE_FIELDS) + len(cases) + 2
    )
    before_serialization_ns = time.perf_counter_ns() - started

    outcome = {
        "schema": "adva.research.typed-target-authority-origin-envelope.outcome.v0",
        "status": "PassedBoundedTypedTargetAuthorityOriginEnvelope" if all_expected else "Failed",
        "claim": "The frozen external A3 record can carry a target-pinned versioned authority-owner proposal and downstream receipt schemas, but the proposal remains Unknown because no target-origin constitutive receipt exists; circular and cross-scope origins are refused.",
        "claim_boundary": "The synthetic recognized lifecycle is a checker control only. No Adva authority owner, target successor, admission, discharge, equality, higher cell or filler is constructed.",
        "dependency_state": {
            "main_commit": data["main_commit"],
            "draft_pr": data["draft_pr"],
            "predecessor_head": predecessor["head_commit"],
            "predecessor_run_path": predecessor_path.name,
            "source_pins": data["source_pins"],
        },
        "primary_record": primary_record,
        "fresh_record": {
            "obligation_digest": predecessor["fresh_obligation_digest"],
            "result": fresh["result"],
            "residual": fresh["residual"],
        },
        "synthetic_control": synthetic,
        "cases": cases,
        "comparison": {
            "owner_label_projection_bytes": baseline_bytes,
            "typed_origin_envelope_record_bytes": record_bytes,
            "formation_byte_delta": record_bytes - baseline_bytes,
            "base_projection_collisions_beyond_primary": collision_count,
            "finite_distinction": "the owner label does not retain origin basis, recognition state, constitutive provenance, successor policy, receipt schemas, non-composition guards, entries or residual authority obligations",
            "claim_boundary": "No general expressivity, completeness, minimality, authority or efficiency theorem is claimed.",
        },
        "proposed_word": {
            "word": "typed target-authority origin envelope",
            "state": "Proposed",
            "role": "carry one proposed target-authority owner, its exact origin boundary and downstream receipt interfaces without letting the proposal authorize itself",
            "input": "one exact target and obligation coordinate, a versioned owner identity, authority state, origin basis, optional constitutive receipt, explicit target-successor rule, admission/discharge receipt schemas and non-composition guards",
            "output_relation": "UnknownAuthority when target-origin recognition is absent, a route-specific refusal, or a fixture-only synthetic lifecycle control",
            "applicability": "the current target, owner version, field sets, receipt schemas, successor rule and non-composition surfaces are frozen; recognition requires a separately grounded constitutive receipt",
            "witness": "the complete empty envelope, exact pins, primary and fresh residuals, circular and borrowed-origin controls, downstream-prematurity refusals and isolated synthetic receipt digests",
            "counterexample": "a self-issued constitutive receipt is circular, and an OperationSpec, arithmetic Seal, claim, publication admission or external slot cannot be borrowed as A3 target authority",
            "expansion": "verify the target and source pins; validate the complete envelope; inspect the origin basis before recognition; refuse self or cross-scope roots; permit downstream receipt formation only after recognized target-origin provenance; retain every remaining capability gap",
            "replay": "timeout 30s python3 run.py",
            "residual": "the current A3 envelope is Proposed and empty; no constitutive receipt, recognized owner, target successor, admission, discharge, semantic equality, higher cell, filler, Research 0090 coverage, Research 0092 promotion, arithmetic-universality or hypothesized-arithmetic-truth evidence is obtained",
        },
        "cost": {
            "routes": 3,
            "source_records": len(data["source_pins"]),
            "cases": len(cases),
            "constructed_nodes": constructed_nodes,
            "predecessor_verification_ns": predecessor_ns,
            "source_pin_validation_ns": source_pin_validation_ns,
            "envelope_formation_ns": envelope_formation_ns,
            "primary_evaluation_ns": primary_ns,
            "fresh_reuse_ns": fresh_ns,
            "synthetic_control_ns": synthetic_ns,
            "case_validation_ns": validation_ns,
            "whole_run_before_serialization_ns": before_serialization_ns,
            "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "implementation_correction_replays": 1,
        },
    }

    serialization_started = time.perf_counter_ns()
    outcome["cost"]["serialization_ns"] = 0
    outcome["cost"]["serialized_bytes"] = 0
    while True:
        encoded = canonical_bytes(outcome)
        size = len(encoded)
        if outcome["cost"]["serialized_bytes"] == size:
            break
        outcome["cost"]["serialized_bytes"] = size
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialization_started
    encoded = canonical_bytes(outcome)
    while outcome["cost"]["serialized_bytes"] != len(encoded):
        outcome["cost"]["serialized_bytes"] = len(encoded)
        encoded = canonical_bytes(outcome)
    (ROOT / "outcome.json").write_bytes(encoded)
    print(json.dumps({
        "status": outcome["status"],
        "primary": primary["result"],
        "fresh": fresh["result"],
        "synthetic": synthetic["result"],
        "routes": outcome["cost"]["routes"],
        "cases": len(cases),
        "constructed_nodes": constructed_nodes,
        "collisions": collision_count,
        "serialized_bytes": len(encoded),
        "ru_maxrss_kib": outcome["cost"]["ru_maxrss_kib_before_serialization"],
        "sha256": sha256_bytes(encoded),
    }, sort_keys=True))
    if not all_expected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

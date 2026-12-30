#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / "target-authority-origin-20261128"
EXPECTED_PINS = {
    "AGENTS.md": "f7aecb031b7c581738bf992b4cfa9a9e69b0d19d",
    "docs/RESEARCH_ENGINEERING_AGENDA.md": "b2fc820b82a7e29e2fc7ab1e3efae9798120826e",
    "docs/claims.toml": "d60c1a775a696b70f509a0018cf76085aa3e5b64",
    "docs/research/0090-prefix-frontier-closure-calibration-plan.md": "f646cdcf10bf7d0449d91c11a65eeba43bc751e2",
    "docs/research/0092-generative-distributivity-venture-calibration-plan.md": "8329d057752e49c8794d54659f048848a64e8241",
    "docs/research/0123-arithmetic-universality-and-hypothesized-truth.md": "895458ede946b9158ee90c1795c8cb8fe9d0394c",
    "experiments/to24_typed_target_authority_origin_envelope_20261128/README.md": "1b1dea14d43b75faae8956cb23dfe7e5ad909b94",
    "experiments/to24_typed_target_authority_origin_envelope_20261128/outcome.json": "5a6d12773363c2ed395d84233f5d43b9047f35be",
}
REQUEST_FIELDS = {
    "parent_target_digest", "owner_id", "owner_version",
    "authority_origin_envelope_digest", "constitutive_rule",
    "successor_ordinal", "nonretroactivity_guard", "creation_mode",
}
RULE = "OwnerDeclaredOnlyAtTargetCreation"
MODE = "ExternalProposedTargetVersion"
BORROWED = {"builtin-operation-registry", "witness-seed-and-seal"}


def canonical_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def sha256_bytes(value):
    return hashlib.sha256(value).hexdigest()


def digest(value):
    return sha256_bytes(canonical_bytes(value))


def verify_predecessor(spec):
    for name in ("input.json", "run.py", "outcome.json"):
        expected = spec[f"{name.split('.')[0]}_sha256"]
        actual = sha256_bytes((PRIOR / name).read_bytes())
        if actual != expected:
            raise ValueError(f"PinnedPredecessor{name}Mismatch")
    prior = json.loads((PRIOR / "outcome.json").read_text())
    if prior["status"] != "PassedBoundedTypedTargetAuthorityOriginEnvelope":
        raise ValueError("PinnedPredecessorStatusMismatch")
    if prior["primary_record"]["target_digest"] != spec["target_digest"]:
        raise ValueError("PinnedParentTargetMismatch")
    return prior


def immutable_branch(req):
    return {
        "result": "FrozenParent/ExternalProposalRetained",
        "parent_target_digest": req["parent_target_digest"],
        "parent_bytes_changed": False,
        "successor_target_digest": None,
        "authority_origin_envelope_digest": req["authority_origin_envelope_digest"],
        "scope": "ExternalProposalOnly",
    }


def construct(req, expected_parent=None, flags=None, transplanted_receipt=None):
    flags = flags or {}
    if set(req) != REQUEST_FIELDS:
        return {"result": "Refused/SuccessorRequestFieldSetMismatch"}
    if not req["parent_target_digest"]:
        return {"result": "Refused/MissingParentDigest"}
    if expected_parent is not None and req["parent_target_digest"] != expected_parent:
        return {"result": "Refused/ParentDigestMismatch"}
    if not req["authority_origin_envelope_digest"]:
        return {"result": "Refused/MissingAuthorityOriginEnvelope"}
    if req["owner_version"] != 0:
        return {"result": "Refused/OwnerVersionMismatch"}
    if req["constitutive_rule"] != RULE:
        return {"result": "Refused/ConstitutiveRuleMismatch"}
    if not isinstance(req["successor_ordinal"], int) or req["successor_ordinal"] <= 0:
        return {"result": "Refused/InvalidSuccessorOrdinal"}
    if req["nonretroactivity_guard"] is not True:
        return {"result": "Refused/NonretroactivityGuardMissing"}
    if req["creation_mode"] != MODE:
        return {"result": "Refused/ImplicitTargetMutation"}
    if flags.get("borrowed_surface") in BORROWED:
        return {"result": "Refused/CrossScopeAuthorityBorrow"}
    if flags.get("native_authority") or flags.get("admission") or flags.get("discharge"):
        return {"result": "Refused/PrematureNativePromotion"}
    if flags.get("filler"):
        return {"result": "Refused/PrematureFiller"}

    payload = {
        "schema": "adva.research.genesis-stamped-target-successor.payload.v0",
        "parent_target_digest": req["parent_target_digest"],
        "successor_ordinal": req["successor_ordinal"],
        "owner": {"id": req["owner_id"], "version": req["owner_version"]},
        "authority_origin_envelope_digest": req["authority_origin_envelope_digest"],
        "constitutive_rule": req["constitutive_rule"],
        "nonretroactivity_guard": req["nonretroactivity_guard"],
        "creation_mode": req["creation_mode"],
    }
    payload_digest = digest(payload)
    successor_digest = payload_digest
    if flags.get("declared_same_digest"):
        successor_digest = req["parent_target_digest"]
    if successor_digest == req["parent_target_digest"]:
        return {"result": "Refused/SameDigestAuthorityRetrofit"}
    if flags.get("payload_digest_tamper"):
        payload_digest = "0" * 64

    receipt = {
        "schema": "adva.research.genesis-stamped-target-successor.receipt.v0",
        "parent_target_digest": req["parent_target_digest"],
        "successor_target_digest": successor_digest,
        "successor_payload_digest": payload_digest,
        "authority_origin_envelope_digest": req["authority_origin_envelope_digest"],
        "owner_id": req["owner_id"],
        "owner_version": req["owner_version"],
        "successor_ordinal": req["successor_ordinal"],
        "decision": "ProposedExternalSuccessor",
        "scope": "ExternalSyntaxOnly",
    }
    if receipt["successor_payload_digest"] != digest(payload):
        return {"result": "Refused/SuccessorPayloadDigestMismatch"}
    if transplanted_receipt is not None:
        receipt = copy.deepcopy(transplanted_receipt)
        if (receipt["parent_target_digest"] != req["parent_target_digest"] or
                receipt["successor_target_digest"] != successor_digest or
                receipt["successor_payload_digest"] != digest(payload)):
            return {"result": "Refused/GenesisReceiptTransplant"}
    return {
        "result": "ProposedSuccessor/GenesisStampedExternalSyntax",
        "successor_payload": payload,
        "successor_payload_digest": digest(payload),
        "successor_target_digest": successor_digest,
        "genesis_receipt": receipt,
        "genesis_receipt_digest": digest(receipt),
    }


def projection(req):
    return {"parent_target_digest": req.get("parent_target_digest"), "owner_id": req.get("owner_id")}


def main():
    started = time.perf_counter_ns()
    data = json.loads((ROOT / "input.json").read_text())
    predecessor_started = time.perf_counter_ns()
    verify_predecessor(data["predecessor"])
    predecessor_ns = time.perf_counter_ns() - predecessor_started
    pins_started = time.perf_counter_ns()
    if data["source_pins"] != EXPECTED_PINS:
        raise ValueError("SourcePinMismatch")
    pin_ns = time.perf_counter_ns() - pins_started

    real = data["real_branch_request"]
    fresh_req = data["fresh_branch_request"]
    immutable_started = time.perf_counter_ns()
    frozen = immutable_branch(real)
    immutable_ns = time.perf_counter_ns() - immutable_started
    formation_started = time.perf_counter_ns()
    primary = construct(real, expected_parent=data["predecessor"]["target_digest"])
    formation_ns = time.perf_counter_ns() - formation_started
    reuse_started = time.perf_counter_ns()
    fresh = construct(fresh_req, expected_parent=fresh_req["parent_target_digest"])
    reuse_ns = time.perf_counter_ns() - reuse_started
    baseline = projection(real)
    cases = []
    validation_started = time.perf_counter_ns()

    def record(name, req, expected, flags=None, expected_parent=None, transplanted=None, direct=None):
        result = direct if direct is not None else construct(
            req, expected_parent=expected_parent, flags=flags, transplanted_receipt=transplanted)
        cases.append({
            "name": name,
            "base_projection_equal_to_primary": projection(req) == baseline,
            "result": result["result"],
            "expected": expected,
            "matched": result["result"] == expected,
        })

    good = "ProposedSuccessor/GenesisStampedExternalSyntax"
    record("real-immutable-parent", real, "FrozenParent/ExternalProposalRetained", direct=frozen)
    record("real-genesis-stamped-successor", real, good, expected_parent=data["predecessor"]["target_digest"])
    record("fresh-parent-reuse", fresh_req, good, expected_parent=fresh_req["parent_target_digest"])
    record("same-digest-retrofit", real, "Refused/SameDigestAuthorityRetrofit", {"declared_same_digest": True}, data["predecessor"]["target_digest"])
    changed = copy.deepcopy(real); changed["parent_target_digest"] = "changed-parent"
    record("changed-real-parent", changed, "Refused/ParentDigestMismatch", expected_parent=data["predecessor"]["target_digest"])
    missing = copy.deepcopy(real); missing["parent_target_digest"] = ""
    record("missing-parent", missing, "Refused/MissingParentDigest")
    no_origin = copy.deepcopy(real); no_origin["authority_origin_envelope_digest"] = ""
    record("missing-origin-envelope", no_origin, "Refused/MissingAuthorityOriginEnvelope")
    version = copy.deepcopy(real); version["owner_version"] = 1
    record("owner-version-drift", version, "Refused/OwnerVersionMismatch")
    rule = copy.deepcopy(real); rule["constitutive_rule"] = "RetrofitAllowed"
    record("constitutive-rule-drift", rule, "Refused/ConstitutiveRuleMismatch")
    ordinal = copy.deepcopy(real); ordinal["successor_ordinal"] = 0
    record("zero-successor-ordinal", ordinal, "Refused/InvalidSuccessorOrdinal")
    guard = copy.deepcopy(real); guard["nonretroactivity_guard"] = False
    record("missing-nonretroactivity-guard", guard, "Refused/NonretroactivityGuardMissing")
    implicit = copy.deepcopy(real); implicit["creation_mode"] = "ImplicitMutation"
    record("implicit-target-mutation", implicit, "Refused/ImplicitTargetMutation")
    record("borrow-scalar-authority", real, "Refused/CrossScopeAuthorityBorrow", {"borrowed_surface": "builtin-operation-registry"})
    record("borrow-seal-authority", real, "Refused/CrossScopeAuthorityBorrow", {"borrowed_surface": "witness-seed-and-seal"})
    record("receipt-transplant-to-fresh", fresh_req, "Refused/GenesisReceiptTransplant", transplanted=primary["genesis_receipt"])
    record("payload-digest-tamper", real, "Refused/SuccessorPayloadDigestMismatch", {"payload_digest_tamper": True})
    record("premature-native-promotion", real, "Refused/PrematureNativePromotion", {"native_authority": True, "admission": True, "discharge": True})
    record("premature-filler", real, "Refused/PrematureFiller", {"filler": True})

    validation_ns = time.perf_counter_ns() - validation_started
    all_expected = all(c["matched"] for c in cases)
    collisions = sum(c["base_projection_equal_to_primary"] for c in cases[1:])
    primary_record = {
        "parent_target_digest": real["parent_target_digest"],
        "immutable_branch": frozen,
        "successor_branch": primary,
        "scope_boundary": "two external decisions; the current parent is never mutated",
    }
    base_bytes = len(canonical_bytes(baseline))
    typed_bytes = len(canonical_bytes(primary_record))
    constructed_nodes = len(EXPECTED_PINS) + len(cases) + len(primary["successor_payload"]) + len(primary["genesis_receipt"]) + 3
    before_serialization_ns = time.perf_counter_ns() - started
    outcome = {
        "schema": "adva.research.genesis-stamped-target-successor.outcome.v0",
        "status": "PassedBoundedGenesisStampedTargetSuccessor" if all_expected else "Failed",
        "claim": "The frozen external contract distinguishes retaining the existing A3 parent from proposing a distinct genesis-stamped successor, and it refuses retroactive same-digest authority, receipt transplant and borrowed authority.",
        "claim_boundary": "No native Adva target version, authority, constructor admission, obligation discharge, semantic equality, higher cell or filler is constructed.",
        "dependency_state": {"main_commit": data["main_commit"], "draft_pr": data["draft_pr"], "predecessor_head": data["predecessor"]["head_commit"], "source_pins": data["source_pins"]},
        "primary_record": primary_record,
        "fresh_record": fresh,
        "cases": cases,
        "comparison": {
            "parent_owner_projection_bytes": base_bytes,
            "typed_two_branch_record_bytes": typed_bytes,
            "formation_byte_delta": typed_bytes - base_bytes,
            "base_projection_collisions_beyond_primary_successor": collisions,
            "finite_distinction": "the base projection cannot express immutable versus successor choice, creation-time origin, ordinal, non-retroactivity, payload binding or receipt provenance",
            "claim_boundary": "No general expressivity, minimality, authority, security or efficiency theorem is claimed.",
        },
        "proposed_word": {
            "word": "genesis-stamped target successor",
            "state": "Proposed",
            "role": "separate immutable retention from a new externally proposed target version whose canonical creation bytes bind the authority origin",
            "input": "one parent target digest, successor ordinal, versioned owner, authority-origin envelope digest, constitutive rule, non-retroactivity guard and explicit creation mode",
            "output_relation": "FrozenParent with no successor, ProposedSuccessor with deterministic payload and genesis receipt, or one exact refusal",
            "applicability": "finite canonical JSON and SHA-256 syntax with owner version zero, a positive ordinal, creation-only authority and an explicit external version mode",
            "witness": "the unchanged-parent record, distinct primary and fresh successor digests, complete payload and genesis receipts, exact pins and eighteen matched cases",
            "counterexample": "same-digest authority retrofit, a receipt transplanted between parents, borrowed scalar/Seal authority, payload tamper or implicit mutation is refused",
            "expansion": "verify predecessor and pins; choose immutable or successor branch; for a successor validate every field; serialize the complete payload; derive its digest; bind it with parent and origin in the receipt; replay all refusal guards",
            "replay": "timeout 30s python3 run.py",
            "residual": "external syntax only; no native successor/authority/admission/discharge/equality/higher cell/filler, no Research 0090 coverage, no Research 0092 promotion, and no arithmetic-universality or hypothesized-arithmetic-truth evidence",
        },
        "cost": {
            "routes": 2,
            "source_records": len(EXPECTED_PINS),
            "cases": len(cases),
            "constructed_nodes": constructed_nodes,
            "predecessor_verification_ns": predecessor_ns,
            "source_pin_validation_ns": pin_ns,
            "immutable_branch_ns": immutable_ns,
            "successor_formation_ns": formation_ns,
            "fresh_reuse_formation_and_validation_ns": reuse_ns,
            "case_validation_ns": validation_ns,
            "whole_run_before_serialization_ns": before_serialization_ns,
            "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "implementation_correction_replays": 0,
        },
    }
    serial_started = time.perf_counter_ns()
    outcome["cost"]["serialization_ns"] = 0
    outcome["cost"]["serialized_bytes"] = 0
    while True:
        encoded = canonical_bytes(outcome)
        size = len(encoded)
        if outcome["cost"]["serialized_bytes"] == size:
            break
        outcome["cost"]["serialized_bytes"] = size
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serial_started
    encoded = canonical_bytes(outcome)
    while outcome["cost"]["serialized_bytes"] != len(encoded):
        outcome["cost"]["serialized_bytes"] = len(encoded)
        encoded = canonical_bytes(outcome)
    (ROOT / "outcome.json").write_bytes(encoded)
    print(json.dumps({"status": outcome["status"], "cases": len(cases), "nodes": constructed_nodes, "collisions": collisions, "serialized_bytes": len(encoded), "ru_maxrss_kib": outcome["cost"]["ru_maxrss_kib_before_serialization"], "sha256": sha256_bytes(encoded)}, sort_keys=True))
    if not all_expected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

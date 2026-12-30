"""Bounded pure checker for common-context drift in one receiving pair."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import resource
import time


HERE = Path(__file__).resolve().parent
PAIR_PATH = HERE / "input-pair.json"
JOIN_KEYS = (
    "program_sha256",
    "input_sha256",
    "fuel",
    "checkpoint_sha256",
)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def digest(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def changed_coordinates(expected: dict, proposed: dict) -> list[dict]:
    return [
        {
            "coordinate": key,
            "expected": expected[key],
            "observed": proposed[key],
        }
        for key in JOIN_KEYS
        if expected[key] != proposed[key]
    ]


def evaluate(pair: dict, pair_sha256: str, proposed: dict) -> dict:
    expected = pair["common_context"]
    missing = sorted(set(JOIN_KEYS) - proposed.keys())
    extra = sorted(proposed.keys() - set(JOIN_KEYS))
    if missing or extra:
        return {
            "status": "Refused/ContextKeySetMismatch",
            "missing": missing,
            "extra": extra,
            "certificate": None,
        }
    changed = changed_coordinates(expected, proposed)
    if not changed:
        return {
            "status": "ExactJoinKey/DriftCertificateNotIssued",
            "certificate": None,
        }
    unchanged = {
        key: expected[key]
        for key in JOIN_KEYS
        if expected[key] == proposed[key]
    }
    certificate = {
        "schema": "adva.common-context-drift-certificate.v0",
        "status": "Refused/CommonContextDrift",
        "scope": "profile-split-receiving-pair.v0 join key only",
        "pair_sha256": pair_sha256,
        "expected_context_sha256": digest(expected),
        "proposed_context_sha256": digest(proposed),
        "changed_coordinates": changed,
        "unchanged_context_sha256": digest(unchanged),
        "claim_boundary": {
            "historical_witness_changed": False,
            "live_refusal_changed": False,
            "pair_transferred_to_proposed_context": False,
            "semantic_inequivalence_proved": False,
            "new_execution_claimed": False,
        },
        "replay": "Recompute the four-coordinate diff and all four bound digests.",
        "residual": "The proposed context needs its own historical/live evidence before a receiving pair can be formed.",
    }
    return {"status": certificate["status"], "certificate": certificate}


def verify(pair: dict, pair_sha256: str, proposed: dict, certificate: dict) -> bool:
    if set(proposed) != set(JOIN_KEYS):
        return False
    expected = pair["common_context"]
    changed = changed_coordinates(expected, proposed)
    if not changed:
        return False
    unchanged = {
        key: expected[key]
        for key in JOIN_KEYS
        if expected[key] == proposed[key]
    }
    return (
        certificate.get("schema") == "adva.common-context-drift-certificate.v0"
        and certificate.get("status") == "Refused/CommonContextDrift"
        and certificate.get("pair_sha256") == pair_sha256
        and certificate.get("expected_context_sha256") == digest(expected)
        and certificate.get("proposed_context_sha256") == digest(proposed)
        and certificate.get("changed_coordinates") == changed
        and certificate.get("unchanged_context_sha256") == digest(unchanged)
        and certificate.get("claim_boundary", {}).get(
            "pair_transferred_to_proposed_context"
        )
        is False
    )


def main() -> dict:
    started = time.perf_counter_ns()
    pair_raw = PAIR_PATH.read_bytes()
    pair = json.loads(pair_raw)
    assert sha256(pair_raw) == "90a6c129c7603cda54e32dde83b0ba870da14155abc2545dbb3289933dd1c9e4"
    assert pair["schema"] == "adva.profile-split-receiving-pair.v0"
    assert tuple(pair["common_context"].keys()) == (
        "checkpoint_sha256",
        "fuel",
        "input_sha256",
        "program_sha256",
    )
    pair_sha256 = sha256(pair_raw)
    input_validation_ns = time.perf_counter_ns() - started

    exact = deepcopy(pair["common_context"])
    fuel_drift = deepcopy(exact)
    fuel_drift["fuel"] -= 1
    input_drift = deepcopy(exact)
    input_drift["input_sha256"] = "0" + input_drift["input_sha256"][1:]
    unknown_key = {**exact, "profile": pair["live_refusal"]["profile"]}

    formed = time.perf_counter_ns()
    exact_result = evaluate(pair, pair_sha256, exact)
    primary = evaluate(pair, pair_sha256, fuel_drift)
    primary_formation_ns = time.perf_counter_ns() - formed
    reused = time.perf_counter_ns()
    fresh = evaluate(pair, pair_sha256, input_drift)
    fresh_reuse_formation_ns = time.perf_counter_ns() - reused
    boundary = evaluate(pair, pair_sha256, unknown_key)

    verified = time.perf_counter_ns()
    assert exact_result["status"] == "ExactJoinKey/DriftCertificateNotIssued"
    assert primary["certificate"] is not None
    assert fresh["certificate"] is not None
    assert verify(pair, pair_sha256, fuel_drift, primary["certificate"])
    assert verify(pair, pair_sha256, input_drift, fresh["certificate"])
    assert [entry["coordinate"] for entry in primary["certificate"]["changed_coordinates"]] == ["fuel"]
    assert [entry["coordinate"] for entry in fresh["certificate"]["changed_coordinates"]] == ["input_sha256"]
    assert boundary["status"] == "Refused/ContextKeySetMismatch"
    tampered = deepcopy(primary["certificate"])
    tampered["changed_coordinates"][0]["expected"] -= 1
    tampered_refused = not verify(pair, pair_sha256, fuel_drift, tampered)
    assert tampered_refused
    verification_ns = time.perf_counter_ns() - verified

    serialized = time.perf_counter_ns()
    generic_refusal_bytes = len(canonical({"status": "Refused"}))
    primary_certificate_bytes = len(canonical(primary["certificate"]))
    fresh_certificate_bytes = len(canonical(fresh["certificate"]))
    certificate_serialization_ns = time.perf_counter_ns() - serialized
    result = {
        "schema": "adva.research.common-context-drift-certificate-result.v0",
        "status": "PassedBoundedCommonContextDriftCertificate",
        "vocabulary": {
            "term": "common-context drift certificate",
            "status": "Proposed",
            "role": "Retain exactly which join-key coordinates prevent a receiving pair from being transferred to a proposed context.",
            "input": "One profile-split receiving pair v0 and one complete proposed four-coordinate common context.",
            "output": "Either exact-key/no-certificate, a digest-bound drift certificate, or a key-set refusal.",
            "applicability": "The pair schema and all four declared join-key coordinates are present; at least one value differs.",
            "witness": "fuel 200000 -> 199999",
            "fresh_reuse": "input_sha256 changed in one nibble",
            "counterexample": "An exact context issues no drift certificate.",
            "refusal": "Unknown/missing coordinates or a certificate whose bound diff is altered.",
            "replay": "Run this file and recompute all canonical SHA-256 bindings.",
            "residual": "A drift certificate blocks transfer; it neither proves semantic inequivalence nor constructs evidence for the proposed context.",
        },
        "cases": {
            "exact": exact_result["status"],
            "fuel_drift": primary["status"],
            "input_digest_drift": fresh["status"],
            "unknown_key": boundary["status"],
            "tampered_certificate": "Refused/InvalidDriftCertificate" if tampered_refused else "UnexpectedlyAccepted",
        },
        "primary_certificate": primary["certificate"],
        "fresh_reuse_certificate": fresh["certificate"],
        "comparison": {
            "generic_refusal_bytes": generic_refusal_bytes,
            "typed_certificate_bytes": primary_certificate_bytes,
            "fresh_typed_certificate_bytes": fresh_certificate_bytes,
            "added_bytes": primary_certificate_bytes - generic_refusal_bytes,
            "formal_expressive_power_claimed": False,
            "solver_cost_reduction_claimed": False,
            "finite_distinction": "The typed record identifies the changed coordinate and binds both contexts; a generic refusal does not.",
        },
        "cost": {
            "input_validation_ns": input_validation_ns,
            "primary_formation_ns": primary_formation_ns,
            "fresh_reuse_formation_ns": fresh_reuse_formation_ns,
            "verification_ns": verification_ns,
            "search_candidates": 0,
            "finite_cases": 5,
            "rust_calls": 0,
            "implementation_correction_replays": 1,
            "certificate_serialization_ns": certificate_serialization_ns,
        },
        "claim_boundary": {
            "mathematical_theorem": False,
            "cross_profile_semantic_equivalence": False,
            "arithmetic_universality_supported": False,
            "hypothesized_arithmetic_truth_supported": False,
            "research_0090_coverage_discharged": False,
            "research_0092_promoted": False,
            "m6_filler_constructed": False,
        },
    }
    result["cost"]["total_ns_before_final_encoding"] = time.perf_counter_ns() - started
    result["cost"]["peak_rss_kib_process_linux"] = resource.getrusage(
        resource.RUSAGE_SELF
    ).ru_maxrss
    result["cost"]["outcome_bytes"] = 0
    while True:
        size = len(json.dumps(result, indent=2, sort_keys=True).encode() + b"\n")
        if size == result["cost"]["outcome_bytes"]:
            break
        result["cost"]["outcome_bytes"] = size
    return result


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))

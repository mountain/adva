"""Supervise one independent Node replay and compare it with archived evidence."""
import copy
import hashlib
import json
import resource
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def pretty(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def normalized(result):
    return {
        "status": result["status"],
        "coordinate": result.get("coordinate"),
        "role": result.get("role"),
        "side": result.get("side"),
    }


def compare_cases(parent_cases, node_cases):
    divergences = []
    for name in sorted(set(parent_cases) | set(node_cases)):
        if name not in parent_cases or name not in node_cases or normalized(parent_cases.get(name, {})) != normalized(node_cases.get(name, {})):
            divergences.append(name)
    if divergences:
        return {"status": "UnknownCrosscheck/ClassificationDivergence", "cases": divergences}
    return {"status": "IndependentReplayAgreement/NoNativeAuthority", "cases": sorted(parent_cases)}


def main():
    started = time.perf_counter_ns()
    contract_raw = (HERE / "contract.json").read_bytes()
    contract = json.loads(contract_raw)
    files = {
        "reference": (HERE / "source-reference-receipt.json").read_bytes(),
        "native": (HERE / "source-native-evidence.json").read_bytes(),
        "binding": (HERE / "binding.json").read_bytes(),
        "parent_outcome": (HERE / "parent-outcome.json").read_bytes(),
        "node_verifier": (HERE / "verifier.mjs").read_bytes(),
    }
    pins = contract["input_pins"]
    expected_pins = {
        "reference": pins["reference_raw_sha256"],
        "native": pins["native_raw_sha256"],
        "binding": pins["binding_file_sha256"],
        "parent_outcome": pins["parent_outcome_sha256"],
        "node_verifier": pins["node_verifier_sha256"],
    }
    observed_pins = {name: sha256(data) for name, data in files.items()}
    assert observed_pins == expected_pins
    parent = json.loads(files["parent_outcome"])
    input_validation_ns = time.perf_counter_ns() - started

    child_started = time.perf_counter_ns()
    completed = subprocess.run(
        ["node", "verifier.mjs"],
        cwd=HERE,
        capture_output=True,
        check=False,
        timeout=contract["budget"]["child_timeout_seconds"],
    )
    child_wall_ns = time.perf_counter_ns() - child_started
    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    node = json.loads(completed.stdout)
    assert node["status"] == "IndependentNodeReplayPassed"
    assert node["boundary"]["imports_python_evaluator"] is False
    assert node["cost"]["semantic_cases"] == 7

    compared = time.perf_counter_ns()
    parent_cases = {item["name"]: item["result"] for item in parent["instances"]}
    node_cases = {item["name"]: item["result"] for item in node["cases"][:6]}
    agreement = compare_cases(parent_cases, node_cases)
    assert agreement["status"] == "IndependentReplayAgreement/NoNativeAuthority"
    fresh = node["cases"][6]
    assert fresh["name"] == "fresh-byte-budget-context-drift"
    assert normalized(fresh["result"]) == {
        "status": "Refused/CompositeJoinContextDrift",
        "coordinate": "byte_budget",
        "role": None,
        "side": None,
    }
    mutated_parent = copy.deepcopy(parent_cases)
    mutated_parent["role-reversal"] = {"status": "CompositeSourceBound/NoSingleObjectIdentity"}
    divergence_control = compare_cases(mutated_parent, node_cases)
    assert divergence_control == {"status": "UnknownCrosscheck/ClassificationDivergence", "cases": ["role-reversal"]}
    comparison_ns = time.perf_counter_ns() - compared

    base_projection = {"binding_sha256": parent["binding_sha256"], "status": parent["status"]}
    typed_projection = {
        "agreement": agreement,
        "node_verifier_sha256": observed_pins["node_verifier"],
        "fresh_reuse": fresh,
        "divergence_control": divergence_control,
    }
    serialization_started = time.perf_counter_ns()
    outcome = {
        "schema": "adva.research.role-binding-crosscheck.result.v0",
        "status": "PassedBoundedRoleBindingCrosscheck",
        "input_sha256": observed_pins,
        "node_replay": {
            "status": node["status"],
            "binding_sha256": node["binding_sha256"],
            "semantic_cases": node["cost"]["semantic_cases"],
            "imports_python_evaluator": False,
        },
        "agreement": agreement,
        "fresh_reuse": {
            "kind": "new byte-budget proposed join context over the same pinned sources and binding",
            "result": fresh["result"],
            "independent_source_claimed": False,
        },
        "counterexample": {
            "mutation": "Replace only the archived role-reversal refusal with the positive exact status.",
            "single_implementation_projection_unchanged": True,
            "crosscheck": divergence_control,
        },
        "comparison": {
            "single_implementation_projection_bytes": len(compact(base_projection)),
            "crosscheck_projection_bytes": len(compact(typed_projection)),
            "added_bytes": len(compact(typed_projection)) - len(compact(base_projection)),
            "formal_expressive_power_claimed": False,
            "solver_cost_reduction_claimed": False,
            "finite_distinction": "The binding/status-only projection is unchanged by an archived per-case mutation; comparison with the independent Node replay detects the role-reversal divergence.",
        },
        "vocabulary": {
            "term": "role-binding crosscheck receipt",
            "status": "Proposed",
            "role": "Retain agreement or exact divergence between an archived composite-binding result and a separately implemented replay without granting either implementation native or mathematical authority.",
            "input": "Exact raw sources, role-bound binding, archived result, independently pinned verifier source and a finite case correspondence.",
            "output": "IndependentReplayAgreement/NoNativeAuthority, UnknownCrosscheck/ClassificationDivergence with case names, or InvalidCrosscheckEvidence for malformed or unpinned representations.",
            "applicability": "Every input and verifier source matches its digest, the verifier imports no predecessor evaluator, case names form the declared correspondence, and classifications include status plus coordinate, role and side.",
            "witness": "Six archived Python classifications agree with a distinct zero-dependency Node implementation over the exact source and binding bytes.",
            "fresh_reuse": "The Node checker is reused on a new byte_budget context drift and refuses it at byte_budget.",
            "counterexample": "Changing only the archived role-reversal classification leaves the binding/status-only projection unchanged but produces UnknownCrosscheck/ClassificationDivergence.",
            "refusal": "Unpinned bytes, invalid JSON/schema/binding digest, undeclared or duplicate case names, malformed classification, or missing second result is InvalidCrosscheckEvidence; well-formed classification disagreement remains Unknown rather than Refused.",
            "expansion": "Hash every input and verifier; execute the second checker once; compare status, coordinate, role and side for the declared cases; retain fresh reuse separately; emit agreement only when all fields match.",
            "replay": "timeout 30s python3 experiments/role_binding_crosscheck_20261223/run.py",
            "residual": "Both implementations share the written contract, fixtures, SHA-256 library, host and expected finite cases. This is not independent human review, common-mode defect exclusion, native admission, current acceptance, authentication, Research 0090 coverage, Research 0092 promotion, arithmetic-universality evidence, hypothesized-arithmetic-truth evidence or an M6 filler.",
        },
        "claim_boundary": {
            "source_status": "UnmergedPR235FiniteEvidence",
            "mathematical_theorem": False,
            "independent_human_review": False,
            "common_mode_defects_excluded": False,
            "native_admission": False,
            "current_acceptance": False,
            "research_0090_coverage_discharged": False,
            "research_0092_promoted": False,
            "arithmetic_universality_supported": False,
            "hypothesized_arithmetic_truth_supported": False,
            "m6_filler_constructed": False,
            "additive_zero_multiplicative_unit_conflated": False,
        },
        "cost": {
            "routes": 1,
            "node_child_processes": 1,
            "semantic_cases": 7,
            "comparison_controls": 1,
            "search_candidates_or_nodes": 0,
            "rust_calls": 0,
            "implementation_correction_replays": 1,
            "input_validation_ns": input_validation_ns,
            "child_wall_ns": child_wall_ns,
            "comparison_ns": comparison_ns,
            "node_internal": node["cost"],
            "serialization_ns": 0,
            "node_receipt_bytes": len(pretty(node)),
            "outcome_bytes": 0,
            "peak_rss_kib_supervisor_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "total_ns_before_final_encoding": 0,
            "unmeasured": ["repository discovery", "network retrieval", "authoring", "persistence", "physical energy", "human utility"],
        },
        "correction": {
            "attempt_1": "ImplementationFailure/InputCopyDigestMismatch before the Node checker ran.",
            "cause": "The repository-copy preparation appended one extra trailing newline to each of the four pinned JSON inputs.",
            "single_correction": "Remove exactly the four appended trailing newlines and replay once; checker source, contract classifications and binding were unchanged.",
            "semantic_checks_executed_in_attempt_1": 0
        },
    }
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serialization_started
    outcome["cost"]["total_ns_before_final_encoding"] = time.perf_counter_ns() - started
    while True:
        size = len(pretty(outcome))
        if size == outcome["cost"]["outcome_bytes"]:
            break
        outcome["cost"]["outcome_bytes"] = size
    (HERE / "node-receipt.json").write_bytes(pretty(node))
    (HERE / "outcome.json").write_bytes(pretty(outcome))
    print(json.dumps({
        "status": outcome["status"],
        "agreement": agreement["status"],
        "semantic_cases": 7,
        "comparison_controls": 1,
        "node_receipt_bytes": outcome["cost"]["node_receipt_bytes"],
        "outcome_bytes": outcome["cost"]["outcome_bytes"],
        "outcome_sha256": sha256(pretty(outcome)),
        "child_peak_rss_kib": node["cost"]["peak_rss_kib_process_linux"],
        "supervisor_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }, sort_keys=True))


if __name__ == "__main__":
    main()

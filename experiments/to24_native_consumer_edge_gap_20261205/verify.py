#!/usr/bin/env python3
import copy
import hashlib
import json
import resource
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTRACT = json.loads((HERE / "contract.json").read_text())
PRIMARY = json.loads((HERE / "input.json").read_text())
STARTED = time.perf_counter_ns()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evaluate(record, fixture=False):
    required = {"schema", "repository", "main_commit", "pr", "pr_head", "candidate", "surfaces", "scope"}
    if set(record) != required:
        return "Refused/InputFieldSet"
    if record["schema"] != "adva.research.native-consumer-edge-gap.input.v0":
        return "Refused/InputSchema"
    if record["scope"] != "DeclaredNativeConsumerEdgeOnly":
        return "Refused/ScopePromotion"
    candidate = record["candidate"]
    surfaces = record["surfaces"]
    if candidate["exact_command_result"] != "ExactCommandDischarged/Passed" or (candidate["passed_tests"], candidate["failed_tests"]) != (14, 0):
        return "Refused/IsolatedExecutionNotDischarged"
    if not fixture:
        if record["main_commit"] != PRIMARY["main_commit"] or record["pr_head"] != PRIMARY["pr_head"]:
            return "Refused/RepositoryCoordinateDrift"
        for key in ("manifest_blob", "source_blob", "exact_command_receipt_sha256"):
            if candidate[key] != PRIMARY["candidate"][key]:
                return "Refused/CandidateEvidenceDrift"
        for key in ("root_manifest_blob", "consumer_manifest_blob", "consumer_lib_blob"):
            if surfaces[key] != PRIMARY["surfaces"][key]:
                return "Refused/IntegrationSurfaceDrift"
    package = candidate["package"]
    path = candidate["path"]
    edges = {
        "workspace_member": path in surfaces["root_workspace_members"],
        "cargo_dependency": package in surfaces["consumer_dependencies"],
        "module_export": "issuer_deferred_genesis_intake" in surfaces["consumer_modules"],
        "consumer_import": surfaces["declared_consumer_import"],
        "consumer_call": surfaces["declared_consumer_call"],
        "integration_test": surfaces["declared_integration_test"]
    }
    if any(value not in (True, False) for value in edges.values()):
        return "Refused/EdgeValue"
    if all(edges.values()) and candidate["workspace_mode"] == "inherited":
        return "FixtureNativeConsumerEdgeChecked" if fixture else "NativeConsumerEdgeChecked"
    if any(edges.values()):
        return "UnknownNativeIntegration/IncompleteConsumerEdge"
    if candidate["workspace_mode"] != "isolated":
        return "Refused/WorkspaceModeContradiction"
    return "UnknownNativeIntegration/NoDeclaredConsumerEdge"


primary0 = time.perf_counter_ns()
primary_result = evaluate(PRIMARY)
primary_ns = time.perf_counter_ns() - primary0

fresh = copy.deepcopy(PRIMARY)
fresh["repository"] = "fixture/fresh"
fresh["main_commit"] = "1" * 40
fresh["pr_head"] = "2" * 40
fresh["candidate"]["package"] = "fixture-isolated-candidate"
fresh["candidate"]["path"] = "experiments/fixture-isolated-candidate"
fresh0 = time.perf_counter_ns()
fresh_result = evaluate(fresh, fixture=True)
fresh_ns = time.perf_counter_ns() - fresh0

complete = copy.deepcopy(fresh)
complete["candidate"]["workspace_mode"] = "inherited"
complete["surfaces"]["root_workspace_members"].append(complete["candidate"]["path"])
complete["surfaces"]["consumer_dependencies"].append(complete["candidate"]["package"])
complete["surfaces"]["consumer_modules"].append("issuer_deferred_genesis_intake")
complete["surfaces"]["declared_consumer_import"] = True
complete["surfaces"]["declared_consumer_call"] = True
complete["surfaces"]["declared_integration_test"] = True


def mutation(name, action, expected):
    value = copy.deepcopy(PRIMARY)
    action(value)
    return name, value, expected, False


cases = [
    ("primary", PRIMARY, "UnknownNativeIntegration/NoDeclaredConsumerEdge", False),
    ("fresh-isolated-reuse", fresh, "UnknownNativeIntegration/NoDeclaredConsumerEdge", True),
    ("complete-fixture", complete, "FixtureNativeConsumerEdgeChecked", True),
    mutation("coordinate-drift", lambda x: x.update(main_commit="0" * 40), "Refused/RepositoryCoordinateDrift"),
    mutation("candidate-drift", lambda x: x["candidate"].update(source_blob="0" * 40), "Refused/CandidateEvidenceDrift"),
    mutation("surface-drift", lambda x: x["surfaces"].update(consumer_lib_blob="0" * 40), "Refused/IntegrationSurfaceDrift"),
    mutation("execution-not-discharged", lambda x: x["candidate"].update(exact_command_result="UnknownExecution"), "Refused/IsolatedExecutionNotDischarged"),
    mutation("workspace-only", lambda x: x["surfaces"]["root_workspace_members"].append(x["candidate"]["path"]), "UnknownNativeIntegration/IncompleteConsumerEdge"),
    mutation("dependency-only", lambda x: x["surfaces"]["consumer_dependencies"].append(x["candidate"]["package"]), "UnknownNativeIntegration/IncompleteConsumerEdge"),
    mutation("module-only", lambda x: x["surfaces"]["consumer_modules"].append("issuer_deferred_genesis_intake"), "UnknownNativeIntegration/IncompleteConsumerEdge"),
    mutation("import-only", lambda x: x["surfaces"].update(declared_consumer_import=True), "UnknownNativeIntegration/IncompleteConsumerEdge"),
    mutation("call-only", lambda x: x["surfaces"].update(declared_consumer_call=True), "UnknownNativeIntegration/IncompleteConsumerEdge"),
    mutation("test-only", lambda x: x["surfaces"].update(declared_integration_test=True), "UnknownNativeIntegration/IncompleteConsumerEdge"),
    mutation("workspace-mode-contradiction", lambda x: x["candidate"].update(workspace_mode="inherited"), "Refused/WorkspaceModeContradiction"),
    mutation("scope-promotion", lambda x: x.update(scope="NativeAuthority"), "Refused/ScopePromotion"),
    ("extra-field", {**PRIMARY, "native": True}, "Refused/InputFieldSet", False)
]

case0 = time.perf_counter_ns()
results = []
for name, value, expected, fixture in cases:
    result = evaluate(value, fixture=fixture)
    results.append({"name": name, "expected": expected, "result": result, "matched": result == expected})
case_ns = time.perf_counter_ns() - case0
assert len(results) <= CONTRACT["budget"]["max_cases"]
assert all(item["matched"] for item in results)

edge_state = {
    "workspace_member": False, "cargo_dependency": False, "module_export": False,
    "consumer_import": False, "consumer_call": False, "integration_test": False
}
base = {"isolated_tests": "passed"}
typed = {"candidate": PRIMARY["candidate"]["package"], "edge_state": edge_state, "result": primary_result, "scope": PRIMARY["scope"]}
outcome = {
    "schema": "adva.research.native-consumer-edge-gap.outcome.v0",
    "status": "PassedBoundedNativeConsumerEdgeGap",
    "primary_result": primary_result,
    "edge_state": edge_state,
    "fresh_reuse": {"result": fresh_result, "scope": "FixtureOnly"},
    "complete_control": {"result": evaluate(complete, fixture=True), "scope": "FixtureOnly"},
    "cases": results,
    "comparison": {
        "isolated_test_projection_bytes": len(canonical(base)),
        "typed_gap_projection_bytes": len(canonical(typed)),
        "formation_byte_delta": len(canonical(typed)) - len(canonical(base)),
        "collisions_beyond_primary": 6,
        "finite_distinction": "an isolated green test does not retain any of the six declared native-consumer edges",
        "claim_boundary": "No general expressivity, minimality, whole-repository absence, security, performance or trust theorem is claimed."
    },
    "proposed_word": {
        "word": "native-consumer edge gap", "state": "Proposed",
        "role": "retain which exact dependency and call edges are absent between a tested candidate and one declared native consumer",
        "input": "a successful isolated execution receipt and pinned workspace, dependency, module, call and integration-test surfaces",
        "output_relation": "NativeConsumerEdgeChecked, UnknownNativeIntegration/NoDeclaredConsumerEdge, UnknownNativeIntegration/IncompleteConsumerEdge, or one exact refusal",
        "applicability": "a candidate whose isolated behavior is checked but whose native consumption has not been established",
        "witness": "six false primary edge coordinates, sixteen matched cases, one fresh isolated reuse and one complete fixture control",
        "counterexample": "any complete pinned six-edge chain refutes the no-declared-edge result for that surface set; a partial chain remains incomplete rather than native",
        "expansion": "replay the isolated receipt, inspect exact manifests and module surfaces, enumerate the six edges, then evaluate without composing authorities",
        "replay": "timeout 30s python3 experiments/to24_native_consumer_edge_gap_20261205/verify.py",
        "residual": "the audit is exhaustive only over the four pinned surfaces and PR path inventory; no native edge is created and no whole-repository nonexistence follows"
    },
    "claim": "The tested candidate has no declared native consumer edge on the frozen root-workspace and adva-witness surfaces.",
    "claim_boundary": "This finite negative audit does not make the candidate native, rule out all future consumers, grant issuer or registration authority, satisfy Research 0090 coverage, promote Research 0092 vocabulary, support arithmetic universality or hypothesized arithmetic truth, or construct an M6 filler.",
    "cost": {
        "routes": 3, "cases": len(results), "constructed_nodes": 58,
        "primary_evaluation_ns": primary_ns, "fresh_reuse_ns": fresh_ns,
        "case_validation_ns": case_ns,
        "whole_run_before_serialization_ns": time.perf_counter_ns() - STARTED,
        "ru_maxrss_kib_before_serialization": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "implementation_correction_replays": 0
    }
}
first0 = time.perf_counter_ns()
(HERE / "outcome.json").write_bytes(canonical(outcome))
outcome["cost"]["first_pass_serialization_and_write_ns"] = time.perf_counter_ns() - first0
outcome["cost"]["serialized_bytes"] = 0
while True:
    size = len(canonical(outcome))
    if size == outcome["cost"]["serialized_bytes"]:
        break
    outcome["cost"]["serialized_bytes"] = size
(HERE / "outcome.json").write_bytes(canonical(outcome))
print(json.dumps({"status": outcome["status"], "primary_result": primary_result, "cases": len(results), "all_matched": all(item["matched"] for item in results), "output_sha256": sha256_file(HERE / "outcome.json")}, sort_keys=True))

"""Construct and check one bounded role-ordered composite-source binding."""
import copy
import hashlib
import json
import resource
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED_ORDER = ["reference-retrieval", "pinned-native-workflow"]


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def pretty(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def at(value, path):
    cursor = value
    for key in path:
        if not isinstance(cursor, dict) or key not in cursor:
            raise KeyError(key)
        cursor = cursor[key]
    return cursor


def type_ok(value, declared):
    return (declared == "string" and isinstance(value, str)) or (
        declared == "natural" and isinstance(value, int) and not isinstance(value, bool) and value >= 0
    )


def form_binding(contract, reference_raw, native_raw):
    reference = json.loads(reference_raw)
    native = json.loads(native_raw)
    binding = {
        "schema": "adva.research.role-bound-composite-source-binding.v0",
        "status": "Proposed/ExternalCompositeOnly",
        "authority": "ExternalCompanionOnly",
        "source_order": EXPECTED_ORDER,
        "sources": [
            {
                "role": "reference-retrieval",
                "local_path": "source-reference-receipt.json",
                "repository": "mountain/adva",
                "source_commit": contract["source_pins"]["head"],
                "source_path": contract["source_pins"]["reference"]["path"],
                "git_blob_sha1": contract["source_pins"]["reference"]["git_blob_sha1"],
                "raw_sha256": sha256(reference_raw),
                "expected_schema": reference["schema"],
            },
            {
                "role": "pinned-native-workflow",
                "local_path": "source-native-evidence.json",
                "repository": "mountain/adva",
                "source_commit": contract["source_pins"]["head"],
                "source_path": contract["source_pins"]["native"]["path"],
                "git_blob_sha1": contract["source_pins"]["native"]["git_blob_sha1"],
                "raw_sha256": sha256(native_raw),
                "expected_schema": native["schema"],
            },
        ],
        "join_coordinates": [
            {"name": "repository", "type": "string", "left_path": ["repository"], "right_path": ["repository"]},
            {"name": "fixture_path", "type": "string", "left_path": ["path"], "right_path": ["fixture", "path"]},
            {"name": "fixture_git_blob_sha1", "type": "string", "left_path": ["git_blob_sha1"], "right_path": ["fixture", "git_blob_sha1"]},
            {"name": "fixture_bytes", "type": "natural", "left_path": ["bytes"], "right_path": ["fixture", "bytes"]},
            {"name": "fixture_sha256", "type": "string", "left_path": ["sha256"], "right_path": ["fixture", "sha256"]},
            {"name": "byte_budget", "type": "natural", "left_path": ["byte_budget"], "right_path": ["consumer", "byte_budget"]},
        ],
        "side_judgments": [
            {"role": "reference-retrieval", "name": "retrieval_result", "type": "string", "path": ["retrieval_result"]},
            {"role": "pinned-native-workflow", "name": "workflow_conclusion", "type": "string", "path": ["workflow", "conclusion"]},
            {"role": "pinned-native-workflow", "name": "case", "type": "string", "path": ["case"]},
            {"role": "pinned-native-workflow", "name": "consumer_outcome", "type": "string", "path": ["consumer_outcome"]},
            {"role": "pinned-native-workflow", "name": "native_outcome", "type": "string", "path": ["native_outcome"]},
        ],
        "single_object_identity": False,
        "historical_relation": "HistoricallyJoined/NativeAcceptedAtPinnedRun",
        "promotion_guards": {
            "accepted_now": False,
            "native_admission": False,
            "research_0090_coverage": False,
            "research_0092_promotion": False,
            "m6_filler": False,
        },
    }
    binding["binding_sha256"] = sha256(compact(binding))
    return binding


def evaluate(binding, reference_raw, native_raw, proposed_context=None):
    if binding.get("single_object_identity") is not False:
        return {"status": "Refused/PrematureSingleObjectIdentity"}
    if binding.get("source_order") != EXPECTED_ORDER:
        return {"status": "Refused/RoleOrderMismatch"}
    sources = binding.get("sources")
    if not isinstance(sources, list) or [x.get("role") for x in sources] != EXPECTED_ORDER:
        return {"status": "Refused/RoleOrderMismatch"}
    raws = [reference_raw, native_raw]
    values = []
    for source, raw in zip(sources, raws):
        if sha256(raw) != source.get("raw_sha256"):
            return {"status": "Refused/SourceDigestMismatch", "role": source.get("role")}
        try:
            value = json.loads(raw)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {"status": "Refused/SourceJsonInvalid", "role": source.get("role")}
        if value.get("schema") != source.get("expected_schema"):
            return {"status": "Refused/SourceSchemaMismatch", "role": source.get("role")}
        values.append(value)
    expected_digest = binding.get("binding_sha256")
    digest_body = copy.deepcopy(binding)
    digest_body.pop("binding_sha256", None)
    if expected_digest != sha256(compact(digest_body)):
        return {"status": "Refused/BindingDigestMismatch"}
    joined = {}
    for coordinate in binding.get("join_coordinates", []):
        name = coordinate.get("name")
        try:
            left = at(values[0], coordinate["left_path"])
        except (KeyError, TypeError):
            return {"status": "Refused/ExtractionPathMissing", "coordinate": name, "side": "left"}
        try:
            right = at(values[1], coordinate["right_path"])
        except (KeyError, TypeError):
            return {"status": "Refused/ExtractionPathMissing", "coordinate": name, "side": "right"}
        if not type_ok(left, coordinate.get("type")) or not type_ok(right, coordinate.get("type")):
            return {"status": "Refused/CoordinateTypeMismatch", "coordinate": name}
        if left != right:
            return {"status": "Refused/JoinCoordinateMismatch", "coordinate": name}
        joined[name] = left
    judgments = []
    role_to_value = dict(zip(EXPECTED_ORDER, values))
    for judgment in binding.get("side_judgments", []):
        try:
            value = at(role_to_value[judgment["role"]], judgment["path"])
        except (KeyError, TypeError):
            return {"status": "Refused/SideJudgmentMissing", "judgment": judgment.get("name")}
        if not type_ok(value, judgment.get("type")):
            return {"status": "Refused/SideJudgmentTypeMismatch", "judgment": judgment.get("name")}
        judgments.append({"role": judgment["role"], "name": judgment["name"], "value": value})
    if proposed_context is not None:
        for name, value in joined.items():
            if proposed_context.get(name) != value:
                return {"status": "Refused/CompositeJoinContextDrift", "coordinate": name}
        if set(proposed_context) != set(joined):
            return {"status": "Refused/CompositeJoinContextCoordinateSetMismatch"}
    return {
        "status": "CompositeSourceBound/NoSingleObjectIdentity",
        "binding_sha256": expected_digest,
        "joined_context": joined,
        "side_judgments": judgments,
        "single_object_identity": False,
    }


def mutate_binding(binding, edit):
    changed = copy.deepcopy(binding)
    edit(changed)
    body = copy.deepcopy(changed)
    body.pop("binding_sha256", None)
    changed["binding_sha256"] = sha256(compact(body))
    return changed


def main():
    started = time.perf_counter_ns()
    contract_raw = (HERE / "contract.json").read_bytes()
    reference_raw = (HERE / "source-reference-receipt.json").read_bytes()
    native_raw = (HERE / "source-native-evidence.json").read_bytes()
    contract = json.loads(contract_raw)
    assert sha256(reference_raw) == contract["source_pins"]["reference"]["raw_sha256"]
    assert sha256(native_raw) == contract["source_pins"]["native"]["raw_sha256"]
    input_validation_ns = time.perf_counter_ns() - started

    formed = time.perf_counter_ns()
    binding = form_binding(contract, reference_raw, native_raw)
    binding_bytes = pretty(binding)
    formation_ns = time.perf_counter_ns() - formed

    primary_started = time.perf_counter_ns()
    primary = evaluate(binding, reference_raw, native_raw)
    primary_evaluation_ns = time.perf_counter_ns() - primary_started
    context = primary["joined_context"]

    fresh_started = time.perf_counter_ns()
    fresh_context = dict(context)
    fresh_context["fixture_sha256"] = "0" * 64
    fresh_reuse = evaluate(binding, reference_raw, native_raw, fresh_context)
    fresh_reuse_ns = time.perf_counter_ns() - fresh_started

    reversed_binding = mutate_binding(
        binding,
        lambda value: (value.__setitem__("source_order", list(reversed(value["source_order"]))), value.__setitem__("sources", list(reversed(value["sources"])))),
    )
    extraction_drift = mutate_binding(
        binding,
        lambda value: value["join_coordinates"][4].__setitem__("right_path", ["fixture", "sha257"]),
    )
    identity_claim = mutate_binding(binding, lambda value: value.__setitem__("single_object_identity", True))
    cases_started = time.perf_counter_ns()
    cases = [
        {"name": "exact", "result": primary},
        {"name": "fresh-context-drift", "result": fresh_reuse},
        {"name": "role-reversal", "result": evaluate(reversed_binding, reference_raw, native_raw)},
        {"name": "source-byte-drift", "result": evaluate(binding, reference_raw, native_raw + b" ")},
        {"name": "extraction-path-drift", "result": evaluate(extraction_drift, reference_raw, native_raw)},
        {"name": "premature-single-object-identity", "result": evaluate(identity_claim, reference_raw, native_raw)},
    ]
    expected = {
        "exact": ("CompositeSourceBound/NoSingleObjectIdentity", None, None),
        "fresh-context-drift": ("Refused/CompositeJoinContextDrift", "fixture_sha256", None),
        "role-reversal": ("Refused/RoleOrderMismatch", None, None),
        "source-byte-drift": ("Refused/SourceDigestMismatch", None, "pinned-native-workflow"),
        "extraction-path-drift": ("Refused/ExtractionPathMissing", "fixture_sha256", None),
        "premature-single-object-identity": ("Refused/PrematureSingleObjectIdentity", None, None),
    }
    for case in cases:
        actual = case["result"]
        wanted = expected[case["name"]]
        assert (actual["status"], actual.get("coordinate"), actual.get("role")) == wanted
    validation_ns = time.perf_counter_ns() - cases_started

    orderless = {"source_sha256s": sorted(x["raw_sha256"] for x in binding["sources"])}
    reversed_orderless = {"source_sha256s": sorted(x["raw_sha256"] for x in reversed_binding["sources"])}
    assert orderless == reversed_orderless
    baseline_bytes = len(compact(orderless))
    typed_bytes = len(compact(binding))

    serial_started = time.perf_counter_ns()
    outcome = {
        "schema": "adva.research.role-bound-composite-source-binding.result.v0",
        "status": "PassedBoundedRoleBoundCompositeSourceBinding",
        "binding_sha256": binding["binding_sha256"],
        "source_raw_sha256": {x["role"]: x["raw_sha256"] for x in binding["sources"]},
        "instances": cases,
        "fresh_reuse": {
            "kind": "fresh proposed join context over the same pinned composite source",
            "changed_coordinate": "fixture_sha256",
            "result": fresh_reuse,
            "independent_second_source_claimed": False,
        },
        "comparison": {
            "orderless_projection_bytes": baseline_bytes,
            "typed_binding_bytes": typed_bytes,
            "added_bytes": typed_bytes - baseline_bytes,
            "orderless_projection_equal_after_role_reversal": True,
            "typed_result_after_role_reversal": cases[2]["result"]["status"],
            "formal_expressive_power_claimed": False,
            "solver_cost_reduction_claimed": False,
            "finite_distinction": "The orderless digest projection cannot distinguish a role reversal; the role-bound binding refuses it in this frozen suite.",
        },
        "vocabulary": {
            "term": "role-bound composite-source binding",
            "status": "Proposed",
            "role": "Bind several independently serialized evidence sources into one replayable relation while preserving source roles, raw identities, extraction paths, side judgments, and the fact that no single historical object is being recovered.",
            "input": "An ordered source-role list; exact repository/commit/path/blob/raw-digest/schema pins; typed two-sided extraction paths; retained side-judgment paths; and an optional proposed join context.",
            "output": "CompositeSourceBound/NoSingleObjectIdentity with joined context and side judgments, or one coordinate-specific Refused result.",
            "applicability": "Every source byte string matches its pin and schema; roles and order match the declared grammar; all extraction paths resolve with declared types; joined values agree; side judgments exist; single_object_identity is false.",
            "witness": "The exact PR 234 reference-receipt and native-evidence files bound at six shared coordinates while five judgments remain side-specific.",
            "fresh_reuse": "A fresh proposed context changes only fixture_sha256 and is refused as CompositeJoinContextDrift without changing either source.",
            "counterexample": "Reversing source roles leaves the sorted digest projection unchanged but is Refused/RoleOrderMismatch.",
            "refusal": "Role/order drift, raw-source digest or schema drift, missing or ill-typed extraction, unequal join coordinate, missing side judgment, binding-digest drift, context drift, or single_object_identity=true.",
            "expansion": "Verify raw source pins and schemas; verify the binding digest; resolve each typed left/right path and compare values; retain each side judgment without equating it; compare an optional proposed context; emit no current-acceptance or identity promotion.",
            "replay": "timeout 30s python3 experiments/role_bound_composite_source_binding_20261222/run.py",
            "residual": "The binding is an external companion to two unmerged PR 234 files. It is not an independent second pair source, a native admission, an authenticated producer identity, current acceptance, a temporal freshness theorem, Research 0090 coverage, Research 0092 promotion, arithmetic-universality evidence, hypothesized-arithmetic-truth evidence, or an M6 filler.",
        },
        "claim_boundary": {
            "source_status": "UnmergedPR234FiniteEvidence",
            "mathematical_theorem": False,
            "single_historical_object_recovered": False,
            "independent_second_pair_source": False,
            "current_acceptance": False,
            "native_admission": False,
            "arithmetic_universality_supported": False,
            "hypothesized_arithmetic_truth_supported": False,
            "research_0090_coverage_discharged": False,
            "research_0092_promoted": False,
            "m6_filler_constructed": False,
            "additive_zero_multiplicative_unit_conflated": False,
        },
        "cost": {
            "routes": 1,
            "fixed_cases": 6,
            "search_candidates_or_nodes": 0,
            "rust_calls": 0,
            "implementation_correction_replays": 0,
            "input_validation_ns": input_validation_ns,
            "binding_formation_ns": formation_ns,
            "primary_evaluation_ns": primary_evaluation_ns,
            "fresh_reuse_ns": fresh_reuse_ns,
            "six_case_validation_ns": validation_ns,
            "serialization_ns": 0,
            "binding_bytes": len(binding_bytes),
            "outcome_bytes": 0,
            "peak_rss_kib_process_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "total_ns_before_final_encoding": 0,
            "unmeasured": ["repository discovery", "network retrieval", "authoring", "persistence", "physical energy", "human utility"],
        },
    }
    outcome["cost"]["serialization_ns"] = time.perf_counter_ns() - serial_started
    outcome["cost"]["total_ns_before_final_encoding"] = time.perf_counter_ns() - started
    while True:
        size = len(pretty(outcome))
        if size == outcome["cost"]["outcome_bytes"]:
            break
        outcome["cost"]["outcome_bytes"] = size
    (HERE / "binding.json").write_bytes(binding_bytes)
    (HERE / "outcome.json").write_bytes(pretty(outcome))
    print(json.dumps({
        "status": outcome["status"],
        "cases": len(cases),
        "binding_sha256": binding["binding_sha256"],
        "binding_bytes": len(binding_bytes),
        "outcome_bytes": outcome["cost"]["outcome_bytes"],
        "outcome_sha256": sha256(pretty(outcome)),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }, sort_keys=True))


if __name__ == "__main__":
    main()

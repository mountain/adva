"""Bounded audit for exact-format second-pair eligibility."""
import hashlib, json, resource, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
def canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()

def classify(candidate, required):
    coords=candidate["coordinates"]
    if set(coords)!=set(required):
        return {"status":"Refused/EligibilityCoordinateSetMismatch","missing":sorted(set(required)-set(coords)),"extra":sorted(set(coords)-set(required))}
    missing=[k for k in required if coords[k] is not True]
    if not missing:
        return {"status":"EligibleIndependentSecondPairSchema","missing":[]}
    if missing==["independent_existing_source"]:
        return {"status":"ReferenceOnly/ExistingPairSchema","missing":missing}
    return {"status":"UnknownPairSchema/MissingEligibilityCoordinates","missing":missing}

def main():
    started=time.perf_counter_ns(); raw=(HERE/"input.json").read_bytes(); inventory=json.loads(raw); required=inventory["required_coordinates"]
    input_validation_ns=time.perf_counter_ns()-started
    formed=time.perf_counter_ns(); results=[{"id":c["id"],"source_status":c["status"],**classify(c,required)} for c in inventory["candidates"]]; formation_ns=time.perf_counter_ns()-formed
    checked=time.perf_counter_ns()
    expected={
      "profile-split-reference":("ReferenceOnly/ExistingPairSchema",["independent_existing_source"]),
      "golden-ratio-operator-lift-receipt":("UnknownPairSchema/MissingEligibilityCoordinates",["two_typed_sides","side_outcomes_retained"]),
      "two-diagram-adapter-obligation":("UnknownPairSchema/MissingEligibilityCoordinates",["raw_source_bytes_pinned","side_outcomes_retained","shared_context_explicit","non_placeholder_evidence"]),
      "historical-acceptance-join":("UnknownPairSchema/MissingEligibilityCoordinates",["single_pair_serialization"])
    }
    for r in results: assert (r["status"],r["missing"])==expected[r["id"]]
    independent=[r for r in results if r["id"]!="profile-split-reference"]
    assert not any(r["status"]=="EligibleIndependentSecondPairSchema" for r in independent)
    closest=min(independent,key=lambda r:len(r["missing"])); assert closest["id"]=="historical-acceptance-join"
    verification_ns=time.perf_counter_ns()-checked
    ser=time.perf_counter_ns(); generic=len(canonical({"status":"Unknown"})); frontier_projection={"status":"Unknown/NoIndependentSecondPairSchema","closest":closest,"results":results,"required_coordinates":required}; typed=len(canonical(frontier_projection)); serialization_ns=time.perf_counter_ns()-ser
    out={
      "schema":"adva.research.pair-schema-eligibility-frontier.result.v0",
      "status":"Unknown/NoIndependentSecondPairSchema",
      "inventory_sha256":hashlib.sha256(raw).hexdigest(),
      "required_coordinates":required,
      "results":results,
      "closest_residual":{"candidate":"historical-acceptance-join","missing":["single_pair_serialization"],"next_step":"Define and test a versioned composite-source binding, or serialize one pair object without rewriting either source judgment."},
      "vocabulary":{
        "term":"pair-schema eligibility frontier","status":"Proposed",
        "role":"Prevent a context receipt, placeholder two-sided interface, or multi-file join from being treated as an independent pair schema before every exact-format coordinate is present.",
        "input":"A finite source-pinned candidate inventory and an ordered eligibility-coordinate grammar.",
        "output":"EligibleIndependentSecondPairSchema, ReferenceOnly, or UnknownPairSchema with exact missing coordinates.",
        "applicability":"The inventory is finite, source-pinned, and each candidate exposes the exact declared Boolean coordinate set.",
        "witness":"The profile-split reference satisfies every structural coordinate but is not independent.",
        "fresh_reuse":"The same classifier is applied without modification to operator-lift, two-diagram adapter, and historical-acceptance candidates.",
        "counterexample":"A complete context_sha256 alone does not supply two typed sides; two diagram slots with placeholder digests do not supply evidence.",
        "refusal":"Coordinate-set mismatch is Refused; incomplete but well-formed candidates remain Unknown with residuals.",
        "replay":"Run this file and compare all four results to the frozen expected frontier.",
        "residual":"The closest candidate needs a single pair serialization or a separately specified composite-source binding; neither is constructed here."
      },
      "comparison":{"generic_unknown_bytes":generic,"typed_frontier_bytes":typed,"added_bytes":typed-generic,"formal_expressive_power_claimed":False,"solver_cost_reduction_claimed":False,"finite_distinction":"The typed frontier distinguishes four materially different reasons that generic Unknown collapses."},
      "cost":{"input_validation_ns":input_validation_ns,"formation_ns":formation_ns,"verification_ns":verification_ns,"serialization_ns":serialization_ns,"candidates":4,"eligibility_coordinate_checks":28,"search_candidates":4,"rust_calls":0,"implementation_correction_replays":0},
      "claim_boundary":{"whole_repository_absence_theorem":False,"mathematical_theorem":False,"second_pair_constructed":False,"composite_binding_constructed":False,"native_admission":False,"arithmetic_universality_supported":False,"hypothesized_arithmetic_truth_supported":False,"research_0090_coverage_discharged":False,"research_0092_promoted":False,"m6_filler_constructed":False}
    }
    out["cost"]["total_ns_before_final_encoding"]=time.perf_counter_ns()-started; out["cost"]["peak_rss_kib_process_linux"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss; out["cost"]["outcome_bytes"]=0
    while True:
        n=len((json.dumps(out,indent=2,sort_keys=True)+"\n").encode())
        if n==out["cost"]["outcome_bytes"]: break
        out["cost"]["outcome_bytes"]=n
    return out

if __name__=="__main__": print(json.dumps(main(),indent=2,sort_keys=True))

"""Pure bounded checker for one external join-key schema binding."""
from copy import deepcopy
import hashlib, json, re, resource, time
from pathlib import Path

HERE = Path(__file__).resolve().parent

def canonical(x): return json.dumps(x, sort_keys=True, separators=(",", ":")).encode()
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()
def sha(raw): return hashlib.sha256(raw).hexdigest()

def validate_type(kind, value):
    if kind == "sha256-hex": return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None
    if kind == "u32": return isinstance(value, int) and not isinstance(value, bool) and 0 <= value < 2**32
    return False

def schema_check(pair, pair_raw, binding):
    if binding is None: return "Refused/MissingJoinKeySchemaBinding"
    if binding.get("schema") != "adva.join-key-schema-binding.v0" or binding.get("join_key_schema", {}).get("version") != 0:
        return "Refused/UnsupportedJoinKeySchemaVersion"
    if binding.get("authority") != "ExternalCompanionOnly" or binding.get("pair_sha256") != sha(pair_raw) or binding.get("pair_schema") != pair.get("schema"):
        return "Refused/SchemaBindingMismatch"
    spec = binding["join_key_schema"]
    names = [x.get("name") for x in spec.get("coordinates", [])]
    if spec.get("container") != "common_context" or set(names) != set(pair["common_context"]) or len(names) != len(set(names)):
        return "Refused/SchemaDoesNotCoverPairContext"
    return "SchemaBindingChecked/PairUnchanged"

def evaluate(pair, pair_raw, binding, proposed):
    status = schema_check(pair, pair_raw, binding)
    if status != "SchemaBindingChecked/PairUnchanged": return {"status": status, "certificate": None}
    coords = binding["join_key_schema"]["coordinates"]
    names = [x["name"] for x in coords]
    if set(proposed) != set(names): return {"status": "Refused/ContextKeySetMismatch", "certificate": None}
    for spec in coords:
        if not validate_type(spec["type"], proposed[spec["name"]]):
            return {"status": "Refused/CoordinateTypeMismatch", "coordinate": spec["name"], "certificate": None}
    expected = pair["common_context"]
    changed = [{"coordinate": n, "expected": expected[n], "observed": proposed[n]} for n in names if expected[n] != proposed[n]]
    if not changed: return {"status": "ExactJoinKey/DriftCertificateNotIssued", "certificate": None}
    unchanged = {n: expected[n] for n in names if expected[n] == proposed[n]}
    cert = {"schema": "adva.common-context-drift-certificate.v1-schema-bound", "status": "Refused/CommonContextDrift", "binding_sha256": digest(binding), "pair_sha256": sha(pair_raw), "expected_context_sha256": digest(expected), "proposed_context_sha256": digest(proposed), "changed_coordinates": changed, "unchanged_context_sha256": digest(unchanged), "claim_boundary": {"pair_mutated": False, "binding_authority": "ExternalCompanionOnly", "semantic_inequivalence_proved": False}, "replay": "Validate binding, derive coordinates from its declared ordered schema, then recompute the diff and digests.", "residual": "The proposed context still needs its own historical and live evidence."}
    return {"status": cert["status"], "certificate": cert}

def main():
    started=time.perf_counter_ns(); pair_raw=(HERE/"input-pair.json").read_bytes(); pair=json.loads(pair_raw); binding=json.loads((HERE/"schema.json").read_bytes())
    assert sha(pair_raw)=="90a6c129c7603cda54e32dde83b0ba870da14155abc2545dbb3289933dd1c9e4"
    input_validation_ns=time.perf_counter_ns()-started
    exact=deepcopy(pair["common_context"]); fuel=deepcopy(exact); fuel["fuel"]-=1; fresh=deepcopy(exact); fresh["input_sha256"]="0"+fresh["input_sha256"][1:]
    formed=time.perf_counter_ns(); exact_r=evaluate(pair,pair_raw,binding,exact); primary=evaluate(pair,pair_raw,binding,fuel); primary_formation_ns=time.perf_counter_ns()-formed
    reused=time.perf_counter_ns(); fresh_r=evaluate(pair,pair_raw,binding,fresh); fresh_reuse_ns=time.perf_counter_ns()-reused
    missing=evaluate(pair,pair_raw,None,exact); bad_version=deepcopy(binding); bad_version["join_key_schema"]["version"]=1; unsupported=evaluate(pair,pair_raw,bad_version,exact); bad_type=deepcopy(exact); bad_type["fuel"]="200000"; type_r=evaluate(pair,pair_raw,binding,bad_type)
    checked=time.perf_counter_ns()
    cases={"exact":exact_r["status"],"fuel_drift":primary["status"],"fresh_input_digest_drift":fresh_r["status"],"missing_binding":missing["status"],"unsupported_version":unsupported["status"],"fuel_type_mismatch":type_r["status"]}
    expected={"exact":"ExactJoinKey/DriftCertificateNotIssued","fuel_drift":"Refused/CommonContextDrift","fresh_input_digest_drift":"Refused/CommonContextDrift","missing_binding":"Refused/MissingJoinKeySchemaBinding","unsupported_version":"Refused/UnsupportedJoinKeySchemaVersion","fuel_type_mismatch":"Refused/CoordinateTypeMismatch"}
    assert cases==expected; verification_ns=time.perf_counter_ns()-checked
    ser=time.perf_counter_ns(); binding_bytes=len(canonical(binding)); old_hidden_keys_bytes=len(canonical(["program_sha256","input_sha256","fuel","checkpoint_sha256"])); cert_bytes=len(canonical(primary["certificate"])); serialization_ns=time.perf_counter_ns()-ser
    out={"schema":"adva.research.join-key-schema-binding-result.v0","status":"PassedBoundedJoinKeySchemaBinding","vocabulary":{"term":"join-key schema binding","status":"Proposed","role":"Move a comparison key from checker-local constants into a versioned digest-bound external companion without rewriting the witnessed pair.","input":"Pair bytes, external binding, and one proposed context.","output":"Exact/no-certificate, schema-bound drift certificate, or a specific refusal.","applicability":"Supported binding version, matching pair digest/schema, exact coordinate coverage, and declared coordinate types.","witness":"fuel 200000 -> 199999","fresh_reuse":"one-nibble input_sha256 drift under the same binding","counterexample":"missing binding cannot infer a join key","refusal":"missing binding, unsupported version, pair/schema mismatch, incomplete key, or coordinate type mismatch","replay":"Run this file; coordinates are read only from schema.json.","residual":"External companion only; no pair-native adoption, registry, second pair-schema reuse, semantic theorem, or authority."},"cases":cases,"primary_certificate":primary["certificate"],"fresh_reuse_certificate":fresh_r["certificate"],"comparison":{"hardcoded_key_list_bytes":old_hidden_keys_bytes,"serialized_binding_bytes":binding_bytes,"binding_added_bytes":binding_bytes-old_hidden_keys_bytes,"schema_bound_certificate_bytes":cert_bytes,"formal_expressive_power_claimed":False,"solver_cost_reduction_claimed":False,"finite_distinction":"The coordinate names and types are now replayable data rather than an unversioned checker constant."},"cost":{"input_validation_ns":input_validation_ns,"primary_formation_ns":primary_formation_ns,"fresh_reuse_formation_ns":fresh_reuse_ns,"verification_ns":verification_ns,"serialization_ns":serialization_ns,"search_candidates":0,"finite_cases":6,"rust_calls":0,"implementation_correction_replays":1},"claim_boundary":{"pair_mutated":False,"native_schema_adopted":False,"mathematical_theorem":False,"arithmetic_universality_supported":False,"hypothesized_arithmetic_truth_supported":False,"research_0090_coverage_discharged":False,"research_0092_promoted":False,"m6_filler_constructed":False}}
    out["cost"]["total_ns_before_final_encoding"]=time.perf_counter_ns()-started; out["cost"]["peak_rss_kib_process_linux"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss; out["cost"]["outcome_bytes"]=0
    while True:
        n=len((json.dumps(out,indent=2,sort_keys=True)+"\n").encode())
        if n==out["cost"]["outcome_bytes"]: break
        out["cost"]["outcome_bytes"]=n
    return out

if __name__=="__main__": print(json.dumps(main(),indent=2,sort_keys=True))

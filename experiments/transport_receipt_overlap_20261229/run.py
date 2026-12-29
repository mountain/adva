"""Audit two archived coefficient reads without rerunning the native verifier."""
import hashlib
import json
import resource
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(value, reason):
    if not value:
        raise ValueError(reason)


def expand(ast):
    kind = ast["kind"]
    if kind == "variable":
        return Counter({(ast["name"],): 1})
    lhs, rhs = expand(ast["left"]), expand(ast["right"])
    if kind == "add":
        return lhs + rhs
    if kind == "multiply":
        result = Counter()
        for x, a in lhs.items():
            for y, b in rhs.items():
                result[tuple(sorted(x + y))] += a * b
        return result
    raise ValueError(kind)


def stored_polynomial(content):
    result = Counter()
    for term in content["normal_form"]["terms"]:
        require(term["coefficient"] == [1, [1]], "outside coefficient encoding")
        powers = term["monomial"]["powers"]
        require(all(type(p["exponent"]) is int and 1 <= p["exponent"] <= 16 for p in powers),
                "outside exponent grammar")
        monomial = tuple(sorted(v for p in powers for v in [p["variable"]] * p["exponent"]))
        require(monomial not in result, "duplicate monomial")
        result[monomial] = 1
    return result


def coordinate(receipt, side):
    field = "result_certificate_digest" if side == "target" else "source_certificate_digest"
    return [receipt[f"{side}_scope"], receipt[f"{side}_occurrence"], receipt[field]]


def audit(output, case):
    sides = []
    for path, side, body in (case["left"], case["right"]):
        receipt = output["history"][path]
        require(not ({"before", "after", "normal_form"} & receipt.keys()), "bare receipt changed")
        coord = coordinate(receipt, side)
        content = output["result"][body]["content"]
        require(coord[:2] == [content["scope"]["coordinate"], content["scope"]["occurrence"]], "body scope")
        require(content["unit"] == "exact_polynomial_identity", "body unit")
        before, after, recorded = expand(content["before"]), expand(content["after"]), stored_polynomial(content)
        require(before == after == recorded, "archived polynomial mismatch")
        key = tuple(case["monomial"])
        require(before[key] == 1, "selected coefficient")
        sides.append({"receipt_path": f"output.history.{path}", "receipt_side": side,
                      "certificate_path": f"output.result.{body}", "coordinate": coord,
                      "map_coordinate": receipt["map_coordinate"],
                      "coefficient_before_after_normal_form": [before[key], after[key], recorded[key]]})
    same_coord = sides[0]["coordinate"] == sides[1]["coordinate"]
    require(same_coord, "shared coordinate")
    frontier = output["evidence"]["residual_frontier"]
    require(sides[0]["coordinate"][0] in frontier["reopened_after_challenge"], "expected reopened")
    return {"case": case["id"], "monomial": case["monomial"], "sides": sides,
            "bare_receipt_contains_polynomial": False, "scope_state_in_archive": frontier["state"]}


def main():
    start = time.perf_counter_ns()
    contract_raw = (HERE / "contract.json").read_bytes()
    contract = json.loads(contract_raw)
    raw = (HERE.parents[1] / contract["archive"]).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == contract["archive_sha256"], "archive pin")
    output = json.loads(raw)["output"]
    intake_ns = time.perf_counter_ns() - start
    phase = time.perf_counter_ns()
    primary = audit(output, contract["cases"][0])
    primary_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    fresh = audit(output, contract["cases"][1])
    reuse_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    hist = output["history"]
    relabel = hist["stage_two"].copy()
    relabel["source_occurrence"] = hist["direct"]["source_occurrence"]
    rejected = coordinate(hist["stage_one"], "target") != coordinate(relabel, "source")
    require(rejected, "relabel acceptance")
    require(output["evidence"]["counterevidence_proves_falsity"] == "unchecked", "falsity boundary")
    control_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    evidence = (json.dumps({
        "contract_sha256": hashlib.sha256(contract_raw).hexdigest(),
        "archive_sha256": contract["archive_sha256"],
        "status": "CoefficientRecoverableFromPinnedArchiveNotBareReceipt",
        "primary": primary, "fresh": fresh,
        "control": {"only_change": "stage_two.source_occurrence", "submitted": coordinate(relabel, "source"),
                    "result": "CoordinateMismatch"},
        "challenge_proves_falsity": "unchecked", "native_replayed": False,
    }, sort_keys=True, indent=2) + "\n").encode()
    serialization_ns = time.perf_counter_ns() - phase
    print(json.dumps({"intake_ns": intake_ns, "primary_check_ns": primary_ns, "fresh_reuse_ns": reuse_ns,
                      "control_ns": control_ns, "serialization_ns": serialization_ns,
                      "total_before_output_ns": time.perf_counter_ns() - start,
                      "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      "evidence_sha256": hashlib.sha256(evidence).hexdigest(),
                      "search_candidates": 0, "cases": 3, "correction_replays": 0},
                     sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(evidence)


if __name__ == "__main__":
    main()

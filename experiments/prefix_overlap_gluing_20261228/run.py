"""Finite overlap/coverage diagnostic with a separate completion oracle."""
import hashlib
import itertools
import json
import resource
import sys
import time
from pathlib import Path


def need(condition, message):
    if not condition:
        raise ValueError(message)


def glue(universe, left, right, a, b):
    x = {k: v for k, v in zip(left, a, strict=True) if v != "?"}
    y = {k: v for k, v in zip(right, b, strict=True) if v != "?"}
    conflict = [[k, x[k], y[k]] for k in sorted(x.keys() & y.keys()) if x[k] != y[k]]
    missing = sorted(set(universe) - x.keys() - y.keys())
    if conflict:
        status, count = "Incompatible", 0
    elif missing:
        status, count = "CertificateObstruction", 2 ** len(missing)
    else:
        status, count = "ObjectClosed", 1
    return {"status": status, "conflict": conflict, "missing": missing,
            "completions": count, "coverage_only_closes": not missing}


def run_family(config, pairs, remaining):
    depth, left, right = config["depth"], config["left"], config["right"]
    universe = [format(i, f"0{depth}b") for i in range(2 ** depth)]
    need(set(left) | set(right) == set(universe), "window union")
    worlds = [dict(zip(universe, state, strict=True))
              for state in itertools.product("+-", repeat=len(universe))]
    rows, oracle_ns, rule_ns, nodes = [], 0, 0, 0
    for a, b in pairs:
        nodes += 1 + len(worlds)
        need(nodes <= remaining, "candidate cap")
        start = time.perf_counter_ns()
        result = glue(universe, left, right, a, b)
        rule_ns += time.perf_counter_ns() - start
        start = time.perf_counter_ns()
        constraints = list(zip(left, a, strict=True)) + list(zip(right, b, strict=True))
        count = sum(all(v == "?" or w[k] == v for k, v in constraints) for w in worlds)
        expected = ("Incompatible" if count == 0 else
                    "ObjectClosed" if count == 1 else "CertificateObstruction")
        need((result["status"], result["completions"]) == (expected, count),
             (a, b, count))
        oracle_ns += time.perf_counter_ns() - start
        rows.append({"local_tables": [a, b], "positive_counts": [a.count("+"), b.count("+")],
                     "oracle_completions": count, **result})
    return rows, nodes, rule_ns, oracle_ns


def main():
    start = time.perf_counter_ns()
    here = Path(__file__).resolve().parent
    raw = (here / "contract.json").read_bytes()
    config = json.loads(raw)
    n = len(config["primary"]["left"])
    m = len(config["primary"]["right"])
    tables = ["".join(x) for x in itertools.product("?+-", repeat=n + m)]
    need(len(tables) + len(config["fresh"]["cases"]) == config["budget"]["inputs"], "input count")
    construction_ns = time.perf_counter_ns() - start
    primary, count, rules, oracle = run_family(config["primary"], ((x[:n], x[n:]) for x in tables),
                                               config["budget"]["candidate_limit"])
    phase = time.perf_counter_ns()
    fresh, extra, reuse_rules, reuse_oracle = run_family(config["fresh"], config["fresh"]["cases"],
                                                         config["budget"]["candidate_limit"] - count)
    reuse_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    bad = next(r for r in primary if r["local_tables"] == ["+-+", "+-+"])
    good = next(r for r in primary if r["local_tables"] == ["+-+", "-++"])
    need(bad["status"] == "Incompatible" and good["status"] == "ObjectClosed"
         and bad["coverage_only_closes"] and good["coverage_only_closes"]
         and bad["positive_counts"] == good["positive_counts"] == [2, 2], "paired control")
    need([r["status"] for r in fresh] ==
         ["ObjectClosed", "Incompatible", "CertificateObstruction"], "fresh controls")
    false_closes = sum(r["coverage_only_closes"] and r["status"] != "ObjectClosed" for r in primary)
    witness_verification_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    data = (json.dumps({
        "contract_sha256": hashlib.sha256(raw).hexdigest(),
        "primary_inputs": len(primary), "fresh_inputs": len(fresh),
        "counted_nodes": count + extra, "primary_coverage_only_false_closes": false_closes,
        "equal_count_pair": [good, bad], "fresh": fresh, "primary": primary,
    }, sort_keys=True, separators=(",", ":")) + "\n").encode()
    serialization_ns = time.perf_counter_ns() - phase
    print(json.dumps({
        "construction_ns": construction_ns, "primary_rule_ns": rules,
        "primary_oracle_ns": oracle, "fresh_total_ns": reuse_ns,
        "fresh_rule_ns": reuse_rules, "fresh_oracle_ns": reuse_oracle,
        "witness_verification_ns": witness_verification_ns, "serialization_ns": serialization_ns,
        "total_before_output_ns": time.perf_counter_ns() - start,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "inputs": len(primary) + len(fresh), "counted_nodes": count + extra,
        "primary_false_closes": false_closes, "routes": 1, "correction_replays": 0,
        "evidence_bytes": len(data), "evidence_sha256": hashlib.sha256(data).hexdigest(),
    }, sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    main()

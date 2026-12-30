"""One explicit missing-evidence/resumption boundary for archived 0118."""
import copy
import hashlib
import json
import resource
import runpy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def receive(packet, archive, audit, coordinate):
    case = packet["query"]
    receipts = packet["receipts"]
    left = coordinate(receipts[0], case["left"][1])
    right = coordinate(receipts[1], case["right"][1])
    if left != right:
        return {"status": "CoordinateMismatch"}
    if archive is None:
        return {"status": "Unknown/MissingArchive", "query": case, "coordinate": left,
                "needed": packet["archive_pin"],
                "body_paths": ["output.result." + case[s][2] for s in ("left", "right")]}
    if sha(archive) != packet["archive_pin"]["sha256"]:
        return {"status": "ArchivePinMismatch"}
    output = json.loads(archive)["output"]
    if any(receipt != output["history"][case[side][0]]
           for receipt, side in zip(receipts, ("left", "right"), strict=True)):
        return {"status": "ReceiptArchiveMismatch"}
    checked = audit(output, case)
    return {"status": "ScopedCoefficientChecked", "readout": checked, "closure_authorized": False}


def main():
    start = time.perf_counter_ns()
    raw = (HERE / "contract.json").read_bytes()
    contract = json.loads(raw)
    source = ROOT / contract["archive_path"]
    archive = source.read_bytes()
    check(sha(archive) == contract["archive_sha256"], "source pin")
    audit_path = ROOT / contract["audit_path"]
    check(sha(audit_path.read_bytes()) == contract["audit_sha256"], "audit pin")
    intake_ns = time.perf_counter_ns() - start
    phase = time.perf_counter_ns()
    inherited = runpy.run_path(str(audit_path))
    history = json.loads(archive)["output"]["history"]
    pin = {"path": contract["archive_path"], "commit": contract["archive_commit"],
           "sha256": contract["archive_sha256"]}
    packets = [{"query": case, "archive_pin": pin,
                "receipts": [history[case[s][0]] for s in ("left", "right")]}
               for case in contract["cases"]]
    b, c = packets
    changed = copy.deepcopy(c)
    changed["receipts"][1]["map_coordinate"] = changed["receipts"][0]["map_coordinate"]
    jobs = [(b, None), (b, archive + b" "), (b, archive),
            (c, None), (c, archive), (changed, archive)]
    check(len(jobs) == contract["budget"]["calls"], "case cap")
    construction_ns = time.perf_counter_ns() - phase
    times, outputs = [], []
    for packet, attachment in jobs:
        phase = time.perf_counter_ns()
        outputs.append(receive(packet, attachment, inherited["audit"], inherited["coordinate"]))
        times.append(time.perf_counter_ns() - phase)
    phase = time.perf_counter_ns()
    check([v["status"] for v in outputs] == [
        "Unknown/MissingArchive", "ArchivePinMismatch", "ScopedCoefficientChecked",
        "Unknown/MissingArchive", "ScopedCoefficientChecked", "ReceiptArchiveMismatch",
    ], "status contract")
    for idx in (0, 3):
        check(outputs[idx]["needed"] == pin and outputs[idx]["query"] == jobs[idx][0]["query"], "residual")
    for idx in (2, 4):
        out = outputs[idx]
        check(out["closure_authorized"] is False and out["readout"]["scope_state_in_archive"] == "reopened",
              "scope state")
        check(all(s["coefficient_before_after_normal_form"] == [1, 1, 1]
                  for s in out["readout"]["sides"]), "coefficient")
    for idx in (0, 1, 3, 5):
        check("readout" not in outputs[idx] and "coefficient" not in outputs[idx], "unexpected disclosure")
    verification_ns = time.perf_counter_ns() - phase
    phase = time.perf_counter_ns()
    rows = [{"packet": packet, "attachment_sha256": sha(att) if att is not None else None, "output": out}
            for (packet, att), out in zip(jobs, outputs, strict=True)]
    data = (json.dumps({"contract_sha256": sha(raw), "calls": rows, "native_replayed": False},
                       indent=2, sort_keys=True) + "\n").encode()
    serialization_ns = time.perf_counter_ns() - phase
    print(json.dumps({"input_validation_ns": intake_ns, "construction_ns": construction_ns,
                      "call_ns_in_order": times, "fresh_pair_reuse_ns": sum(times[3:5]),
                      "output_verification_ns": verification_ns, "serialization_ns": serialization_ns,
                      "total_before_output_ns": time.perf_counter_ns() - start, "routes": 1,
                      "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      "calls": 6, "search_candidates": 0, "correction_replays": 0,
                      "evidence_sha256": sha(data)}, sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    main()

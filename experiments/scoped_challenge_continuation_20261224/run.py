"""Check a two-scope, finite continuation policy against explicit positions."""
import hashlib
import itertools
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "role_binding_crosscheck_20261223" / "outcome.json"
TARGET = {"ChallengeRole": "role-reversal", "ChallengePath": "extraction-path-drift"}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def fold(word, scope):
    ledger = []
    for position, event in enumerate(word, 1):
        if event in TARGET:
            ledger.append([position, TARGET[event]])
    positions = [p for p, target in ledger if target == scope]
    return ("Challenged" if positions else "ConditionalReuse"), positions, ledger


def last_event(word, scope):
    return "Challenged" if word and TARGET.get(word[-1]) == scope else "ConditionalReuse"


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def main():
    start = time.perf_counter_ns()
    contract = json.loads((HERE / "contract.json").read_bytes())
    raw = PARENT.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == contract["parent_sha256"], "UnpinnedParent")
    receipt = json.loads(raw)
    require(receipt["agreement"]["status"] == "IndependentReplayAgreement/NoNativeAuthority", "ParentNotAgreement")
    require(receipt["claim_boundary"]["native_admission"] is False, "UnexpectedNativeAdmission")
    scopes = contract["scopes"]
    require(scopes == list(TARGET.values()) and all(s in receipt["agreement"]["cases"] for s in scopes), "UnexpectedScopes")
    require(contract["alphabet"] == ["Agree", *TARGET] and contract["depth"] == 3, "UnexpectedGrammar")
    intake_ns = time.perf_counter_ns() - start

    phase = time.perf_counter_ns()
    words = [word for length in range(4) for word in itertools.product(contract["alphabet"], repeat=length)]
    require(len(words) * len(scopes) == contract["budget"]["candidates"], "CandidateLimitMismatch")
    construction_ns = time.perf_counter_ns() - phase
    rows = []
    scoped_costs = {}
    for scope in scopes:
        phase = time.perf_counter_ns()
        for word in words:
            decision, positions, ledger = fold(word, scope)
            rows.append({
                "word": list(word), "scope": scope, "last_event_only": last_event(word, scope),
                "decision": decision, "challenge_positions": positions, "full_challenge_ledger": ledger,
                "next": "resolve-named-challenge-with-new-evidence" if positions else "reuse-archived-classification-only",
            })
        scoped_costs[scope] = time.perf_counter_ns() - phase

    phase = time.perf_counter_ns()
    witnesses = []
    for scope, event, other in [(scopes[0], "ChallengeRole", "ChallengePath"), (scopes[1], "ChallengePath", "ChallengeRole")]:
        by_word = {tuple(row["word"]): row for row in rows if row["scope"] == scope}
        for word, row in by_word.items():
            expected = [i + 1 for i in range(len(word)) if word[i] == event]
            require(row["challenge_positions"] == expected, ("PositionDisagreement", scope, word))
            require(row["decision"] == ("Challenged" if expected else "ConditionalReuse"), ("DecisionDisagreement", scope, word))
            expanded = [(i + 1, scope) for i, item in enumerate(word) if item == event]
            expanded.extend((i + 1, next(s for s in scopes if s != scope)) for i, item in enumerate(word) if item == other)
            require(row["full_challenge_ledger"] == [list(x) for x in sorted(expanded)], ("LedgerDisagreement", scope, word))
        clean, challenged = by_word[("Agree",)], by_word[(event, "Agree")]
        require(clean["last_event_only"] == challenged["last_event_only"] == "ConditionalReuse"
                and clean["decision"] != challenged["decision"], "NoErasureWitness")
        require(by_word[(other,)]["decision"] == "ConditionalReuse", "CrossScopeOverblocking")
        witnesses.append({"scope": scope, "clean": clean, "challenged": challenged, "other_scope_only": by_word[(other,)]})
    disagreements = sum(row["decision"] != row["last_event_only"] for row in rows)
    require(disagreements == 24, "UnexpectedErasureCount")
    require(PARENT.read_bytes() == raw, "ParentBytesChanged")
    verification_ns = time.perf_counter_ns() - phase

    outcome = {
        "status": "PassedFiniteScopedChallengeContinuation",
        "parent_sha256": digest, "scope_word_decisions": len(rows), "words": len(words),
        "last_event_false_reuses": disagreements, "rows": rows, "witnesses": witnesses,
        "authority": "ResearchLocalOnly",
        "residual": "No challenge-resolution event; no log-completeness, identity, mathematical or effect authority.",
    }
    phase = time.perf_counter_ns()
    data = encode(outcome)
    serialization_ns = time.perf_counter_ns() - phase
    print(json.dumps({
        "intake_ns": intake_ns, "word_construction_ns": construction_ns,
        "primary_and_baseline_ns": scoped_costs[scopes[0]], "fresh_scope_reuse_and_baseline_ns": scoped_costs[scopes[1]],
        "verification_ns": verification_ns, "serialization_ns": serialization_ns,
        "total_before_output_ns": time.perf_counter_ns() - start,
        "rss_kib_process_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "evidence_bytes": len(data), "evidence_sha256": hashlib.sha256(data).hexdigest(),
        "model_words": len(words), "decisions": len(rows), "false_reuses": disagreements,
    }, sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    main()

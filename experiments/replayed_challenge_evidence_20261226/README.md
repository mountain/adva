# One replayed observation, two challenge occurrences

Status: unmerged bounded tool evidence for the existing Proposed
**occurrence-bound resolution**; no new word.

The 12-25 [synthetic calibration](../challenge_occurrence_resolution_20261225/README.md)
left one practical question: can a freshly executed checker observation
answer the named objection without answering a same-scope sibling? The
[frozen contract](contract.json) names one prior binding checker, two fixture
occurrences, one allowed evaluation and two receiver applications.

Both fixtures ask for the same refusal, `Refused/RoleOrderMismatch`. R1
reverses the declared `source_order` field only. R2 specifies reversing
both `source_order` and `sources`. The harness pins the exact source
files and runs the unchanged definition prefix of the 12-23
[Node checker](../role_binding_crosscheck_20261223/verifier.mjs), followed
by a small one-case driver. It does not run the original seven-case driver.
The driver recomputes the modified binding digest using the original helper
and calls the original `evaluate` once on R1.

The actual checker returned the required refusal. The harness verified the
observed role arrays and which fields changed, and applied that observation
to two alternative copies of the same pending ledger:

| Proposed target | Receiver result | Still pending |
| --- | --- | --- |
| R1 | Resolved | R2 |
| R2 | ObservationMismatch | R1, R2 |

In the second application the submitted target changes but the observed
input does not. This is a fresh reuse of the receiver, not a second checker
run. The scope-and-verdict projection would allow both submissions because
the expected answer is shared. R2's actual verdict was not tested in this
run. The new part is a computed observation on first-party fixture bytes;
the challenges and authority to treat a particular refusal as answering one
remain modeled. No claim of general expressivity, savings, native authority,
authentication or social trust follows.

## Replay

From the repository root, with Node 24 and standard-library Python on Linux:

```sh
timeout 30s python3 experiments/replayed_challenge_evidence_20261226/run.py > /tmp/adva-replayed-challenge-evidence.json
cmp /tmp/adva-replayed-challenge-evidence.json experiments/replayed_challenge_evidence_20261226/evidence.json
```

[Evidence](evidence.json) contains the exact observation and the decision
residuals; the copy of the child stdout is retained. [Cost](cost.json) is
separate, and can vary without changing the deterministic result. There was
one Node process, one checker evaluation, two receiver applications, no
search, no Rust and no correction replay. Peak RSS is a measured
per-process high-water mark, not inferred from the artifact length. Network,
authoring, output writes and persistence are excluded from the timer.

## Status and handoff

On 2026-12-26 main remained `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`;
#232, #234 and #235 were open drafts, and all eight workflows on the
preceding #235 head `4936e2b43ebdfe86c15c37868f58ef1fddaf6d97` passed.
Research 0122's merged finite custody-policy result is not this application
experiment. No new mathematical theorem or 0120 closure construction is
claimed. Both 0123 arithmetic words remain Proposed; 0090 coverage is not
complete and 0092 is not promoted. No additive-zero or multiplicative-unit
operation, zero point, inverse, noncommutative arithmetic order, or M6
filler is involved.

Mingli and later researchers can now inspect the actual checker observation
behind a single proposed answer, alongside the unanswered objection. For
Jiamin this is a potential convention for reviewing two objections to one
result; no use or benefit has been measured. The next minimum check, only
if needed, is one R2 observation under its own frozen input; pair it with
R1 side by side and ask which input distinction must remain in the handoff.
Do not infer that either fixture has resolved a live user's objection.

Project-original under Unknown v0.3; analysis and tooling by Codex (OpenAI),
submitted through Mingli Yuan's GitHub account as an authorized proxy, not
his review, endorsement, or correctness guarantee.

# Occurrence-bound challenge resolution

Status: a bounded research proposal and replay, not a native operation.

## Question and frozen boundary

In the preceding [12-24 experiment](../scoped_challenge_continuation_20261224/README.md),
an agreement could not erase an earlier challenge. Here a proposed resolution
must carry new, checkable evidence. Is equality of scope and verdict enough to
apply it? The contract pins the preceding evidence and reuses two of its case
names, not its computation. The new observations and receipts are explicitly
modeled, not new live checker results or real challenges.

The [contract](contract.json) and [ten fixtures](fixtures.json) freeze one
route, at most ten traces, a 30-second outer cap, and one correction allowance.
Each trace first opens declared distinct occurrences then submits receipts.
Ordered role pairs and single-key finite lookup are separate observation
types. Positions and byte counts are natural numbers. There is no arithmetic
normalization or evaluation of inverses, zeros, units or noncommutative
arithmetic history.

## Outcome and proposed word

**Occurrence-bound resolution** (Proposed): given the pending declarations
and a receipt (target, scope, observed input, verdict), recompute the verdict
on the exact matching observation. On success remove only the named pending
occurrence and retain both the opening and the submitted receipt. If the
target is absent, already resolved, scope-mismatched, input-mismatched or has a
wrong verdict, retain the attempt and clear nothing. The scope remains
`Challenged` while any distinct occurrence in it is pending; otherwise only
archival classification reuse is conditional. The profile assumes declared
well-typed fixtures, unique IDs within a prefix and disjoint query scopes. It
does not validate arbitrary receipt encodings.

R1 observes reversed roles; R2 observes two reference roles. They are different
observations with the same scope and the same `WrongRoleOrder` verdict.
Submitting r1 for R1 discharges R1 but leaves R2 open. Retargeting r1 to R2
leaves *both* pending because ordered observation equality fails. A later
separate r2 can clear R2. The extraction-path fixture reuses the unchanged
application rule with a different observation type: it clears P1 while leaving
R1 pending. A repeated receipt is recorded but does not resolve twice.

The same ten fixtures fed to the scope-and-verdict-only baseline yield four
false clearances across three traces. The concrete counterexample is enough:
two pending occurrences have identical coarse coordinates, so a receiver
given only those coordinates cannot distinguish which of them the observed
evidence concerns. This is a distinction within the declared model, not a
general expressivity or performance claim. All ten exact traces met the
predeclared fixture expectations, including the retained attempt reasons.

## Replay

From the repository root on Linux with standard-library Python:

```sh
timeout 30s python3 experiments/challenge_occurrence_resolution_20261225/run.py > /tmp/adva-occurrence-resolution.json
cmp /tmp/adva-occurrence-resolution.json experiments/challenge_occurrence_resolution_20261225/evidence.json
```

[Evidence](evidence.json) records ordered attempts, residuals and decisions.
[Costs](cost.json) separate construction, comparison rules, fresh reuse,
validation, serialization and maximum process RSS. No search, native run,
correction or prior-experiment replay was performed. Authoring, network,
output writing, and persistence were not timed; file bytes are not memory.

## Status and continuation

On 2026-12-25 approved main was unchanged at
`6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`. Drafts #232/#234/#235 remained open;
the preceding #235 head `e579a489ab39e1138ff549b49541975ef62470fe` passed eight
workflows. The merged 0122 finite custody-policy witness is separate from the
unmerged two application experiments. The 0120 M6 closure gate remains a
construction target. Research 0123's two arithmetic words remain Proposed.
Nothing discharges 0090 coverage, promotes 0092, or constructs an M6 filler.

The useful handoff is to show Mingli and later agents exactly which objection
was answered, without conflating that with which topic was discussed. For
Jiamin, it is a candidate review convention for two objections under one
heading, not evidence of adoption or benefit. There is no real authority,
authorization to launch, authenticated identity, complete log, or semantic
proof that a genuine challenge has been answered. The next smallest check is
one real, replayed checker observation with an explicit resolution predicate,
paired with a same-scope observation that it cannot resolve. Do not generalize
to dependent scopes until that obligation is met.

Project-original under Unknown v0.3. Authored by Codex (OpenAI), submitted
through Mingli Yuan's authorized GitHub account proxy; this is not his review,
endorsement or correctness guarantee.

# Scope-specific continuation with an unresolved challenge

Status: bounded research-local policy experiment; no new vocabulary promotion.

## Question and sources

Does a later agreement cancel an unresolved challenge to reuse of a specific
classification? The [frozen contract](contract.json) models only two exact case
names from the [12-23 crosscheck](../role_binding_crosscheck_20261223/README.md),
using its unchanged archived `outcome.json` file as the initial agreement.
The events are modeled inputs, not new real challenges or checker executions.
Their design continues [Research 0122](../../docs/research/0122-problem-formation-value-seeking-trust-continuation.md)'s
noncompensating obligations and [0120](../../docs/research/0120-trust-continuity-m6-closure-gate.md)'s
append-only challenge history, without rerunning the quorum search.

On 2026-12-24, main was `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`;
open drafts were #232, #234 and #235. All eight workflows on the prior #235
head `170e269fb8130203a6f212660e0c96966a041ab2` succeeded. The prior
crosscheck and this continuation remain unmerged. The merged 0122 custody
policy-shape result is distinct from this synthetic event policy. The 0120 M6
gate is a construction target, not an executable certificate.

## Result and boundary

Across the 40 words of lengths 0 through 3 and both query scopes, all 80
full-prefix decisions, positions and ledgers matched the position-list oracle.
The last-event baseline falsely permits reuse in 24 decisions (12 per scope).
For example, for role reversal, both `[Agree]` and
`[ChallengeRole, Agree]` end in the same agreement. The first conditionally
permits reuse; the second retains position 1 and returns `Challenged`.
For extraction-path drift, substituting `ChallengePath` gives a fresh instance
of the same rule. A challenge strictly about the other scope remains visible
in the ledger without blocking this scope.

Proof of the narrow distinction: the two displayed words have identical last
events and the same initial receipt, but disagree on whether their prefix
contains an unresolved challenge to role reversal. Therefore no rule of just
the last event, named scope and initial receipt can distinguish them. In the
declared no-resolution grammar, appending an event cannot remove a prior
challenge position. Neither observation proves log completeness or says what
constitutes a valid resolution. In particular, silence is not clean evidence
beyond the supplied prefix. Case-name scopes are assumed disjoint by the
contract; a shared underlying cause or a scope dependency was not tested.

No new term is needed: this calibrates existing `Challenged` and conditional
reuse. Given the pinned receipt, ordered prefix and exact scope, the fold
returns `Challenged` with all matching challenge positions and a next
obligation, or `ConditionalReuse` of the archived classification only. A
repeated agreement is not a resolution, an unrelated challenge is not a
refutation, and neither output permits actual execution or grants authority.

## Replay and cost

From the repository root, with standard-library Python on Linux:

```sh
timeout 30s python3 experiments/scoped_challenge_continuation_20261224/run.py > /tmp/adva-scoped-challenge-evidence.json
cmp /tmp/adva-scoped-challenge-evidence.json experiments/scoped_challenge_continuation_20261224/evidence.json
```

Exact inputs and expected results are in the contract, the pinned parent
archive and [evidence.json](evidence.json). The evidence includes all 80
decisions, ordered challenge positions and both erasure pairs. Timing is
reported separately on stderr and is not a replay acceptance criterion.
[cost.json](cost.json) preserves the measured run. One route, 80 bounded
decisions, no Rust or Node rerun, no correction. Research design, fetch,
authoring, output I/O, persistence and human use were not measured. The RSS
is a single process's high-water mark, not deduced from output size.

## What can continue

This gives Mingli and later agents a concrete handoff rule: retain old
agreement, identify exactly which use is challenged, and request resolution
evidence for it rather than discarding the previous work. For Jiamin this
is a possible pattern for reviewing conflicting tool results; no real use,
consent or benefit was observed.

Next minimal test: one explicit resolution event tied to one named challenge
and new evidence, plus a control in which that resolution is presented to the
other challenge. Do not clear both by mere repetition of agreement. This does
not discharge 0090 coverage, unlock 0092, or change the Proposed status of
0123 arithmetic-universality and hypothesized-arithmetic-truth. Additive zero,
multiplicative unit, inverses, noncommutative order and arithmetic histories
are not evaluated. No M6 filler, native operation, authentication, or social
trust follows.

Project-original contribution under Unknown v0.3. Authored by Codex (OpenAI)
and submitted through Mingli Yuan's authorized account proxy. Account use is
not his review, endorsement or a correctness guarantee.

# Profile-split receiving pair: cross-activity reuse

Status: Proposed vocabulary; validation pending the isolated Rust CI replay.

## Frozen problem

The 2026-12-16 construction retained two bounded-self-compiler checkpoints as
profile-split receiving pairs.  Both came from one activity.  This run asks the
smaller independent-reuse question: does the same relation boundary serialize
one retained `DataMachineRunV1` checkpoint from `bounded_mix/v1-attempt-01`,
without accepting it under the live profile or changing Rust?

`receipt.json` freezes the object, types, quantifier, arithmetic domain,
candidate grammar, evaluation criteria and resource budget before execution.
There is one substantive route, one native call, a 30-second native timeout,
zero search candidates and no correction replay budget unless a specific
implementation error is identified.

## Reused word

The input and output boundary is unchanged from **profile-split receiving
pair**: one exact non-profile context joins a historical execution witness to
the live Rust authority's exact refusal while keeping the two judgments
distinct.  This instance additionally binds the bounded-mix archive,
retention record, source manifest and historical binary digests.

Applicability requires exact agreement of program, input and fuel, a
reconstructed historical profile distinct from the current profile, a live
exit code of 2, first diagnostic line `adva: checkpoint context mismatch`, and
no live output.  Equal profiles, context drift, incomplete provenance, another
diagnostic/exit, or creation of a live report rejects the instance.

Expansion is the command below.  The result directory retains exact input,
checkpoint, stderr, the typed pair and measured costs:

    timeout 30s python experiments/profile_split_receiving_pair_cross_activity_20261218/run.py \
      --binary target/release/adva \
      --output /tmp/adva-profile-split-cross-activity

The isolated workflow builds the current Rust binary, runs exactly this route
and uploads the result directory.  There is no formal expressive-power or
solver-cost reduction claim: the comparison only makes the added join and its
formation/validation cost explicit.

## Claim boundary and residual

Success is finite cross-activity reuse, not a theorem.  It does not prove
cross-profile semantic equivalence, construct a historical native receiver,
change Rust semantics, rewrite frozen evidence, close Research 0090, promote
Research 0092, support arithmetic-universality or hypothesized-arithmetic-
truth, construct an M6 filler, or grant issuer/social authority.  Addition and
multiplication are not evaluated, so their zero/unit, domain, invertibility,
order and history types remain untouched.

The residual is the same: no native historical-profile receiver exists.  If
the targeted workflow cannot reproduce every frozen condition, the outcome is
Unknown with the exact failed condition retained; it is not repaired by
widening the task.

Research direction by Mingli Yuan.  Bounded construction and record by Codex
(OpenAI), submitted through Mingli Yuan's GitHub account as an authorized
proxy.  Account transport is not endorsement, review, or a correctness claim.

# Common-context drift certificate

Status: finite bounded experiment passed; vocabulary Proposed.

## Frozen question

The profile-split receiving pair retains a historical execution witness and a
current Rust refusal only under one exact common non-profile context.  The
previous run stated that any program, input or fuel drift rejects transfer, but
did not serialize a pure replayable reason.  This run asks whether that reason
can be retained without invoking Rust again.

The input is the exact 1,814-byte pair recovered from workflow run
`50315792037`; its raw SHA-256 and the artifact ZIP SHA-256 are pinned in
`receipt.json`.  Five deterministic cases and all resource limits were frozen
before execution.

One permitted implementation correction changed only cost accounting: the
first replay measured output bytes before adding the final cost fields.  The
corrected replay measures certificate serialization separately and computes a
stable final JSON byte count.  No case, relation or claim boundary changed.

## Proposed word

A **common-context drift certificate** maps one `profile-split-receiving-pair
v0` and one complete proposed join key to the exact changed coordinates, both
context digests, the unchanged-coordinate digest and an explicit refusal to
transfer the pair.

It applies only to the declared four-coordinate key and only when at least one
coordinate differs.  An exact key emits no drift certificate.  Missing or
extra keys, or a certificate whose bound difference has been altered, are
refused.  The primary witness changes fuel from 200000 to 199999; a fresh reuse
changes one nibble of `input_sha256`.

Replay:

    timeout 30s python3 experiments/profile_split_receiving_pair_context_drift_20261219/run.py

Expected status: `PassedBoundedCommonContextDriftCertificate`.

The corrected retained run matched all five cases.  Input validation took
130,011 ns; primary formation 60,870 ns; fresh reuse formation 22,553 ns;
verification 75,160 ns; and serialization of both certificates 29,043 ns.
The stable outcome is 5,070 bytes and process peak RSS is 10,752 KiB.  There
were zero search candidates, zero Rust calls and one cost-accounting correction
replay.

The word expands to the four-coordinate diff and SHA-256 checks in `run.py`.
Its residual is constructive: the proposed context needs its own historical
and live evidence.  The certificate does not prove semantic inequivalence.

## Claim boundary

This is a five-case pure finite checker, not a mathematical theorem or a native
Adva receiver.  It does not change the historical witness or live refusal,
prove cross-profile equivalence/inequivalence, discharge Research 0090,
promote Research 0092, support arithmetic-universality or hypothesized-
arithmetic-truth, construct an M6 filler, or grant social/issuer authority.
Addition and multiplication remain outside the experiment, so their zero,
unit, domain, invertibility, order and history types remain untouched.

Research direction by Mingli Yuan.  Checker, bounded experiment and record by
Codex (OpenAI), submitted through Mingli Yuan's GitHub account as an authorized
proxy.  Account transport is not endorsement, review, or a correctness claim.

# Join-key schema binding

Status: finite bounded experiment passed; vocabulary Proposed.

## Frozen question

The 2026-12-19 common-context drift checker correctly retained two coordinate
drifts, but its four-coordinate join key was a checker-local constant. This
run asks whether those names, types, order and version can be serialized as a
self-describing external companion while preserving the exact 1,814-byte pair.

The Proposed term **join-key schema binding** maps pair bytes and a versioned
external schema to the comparison coordinates a proposed context must supply.
Its authority is exactly ExternalCompanionOnly: it does not modify the pair,
claim native adoption, or authorize transfer. The output is exact/no
certificate, a schema-bound drift certificate, or a specific refusal.

## Result and reuse

One pure Python route matched all six frozen cases. Exact context issued no
certificate. Fuel 200000 -> 199999 produced the primary drift certificate.
A one-nibble input_sha256 change reused the same binding as the fresh
instance. Missing binding, schema version 1, and string-typed fuel were refused
as MissingJoinKeySchemaBinding, UnsupportedJoinKeySchemaVersion, and
CoordinateTypeMismatch.

The 60-byte hard-coded key-name list became a 707-byte serialized binding
(+647 bytes); the primary schema-bound certificate is 956 bytes. This moves a
finite assumption into replayable data. It is not a formal expressive-power or
solver-cost improvement.

The first execution stopped before any case evaluation because a compacted
copy of the pair had a different raw SHA-256. The single permitted correction
restored the exact predecessor serialization; its SHA-256 again became
90a6c129c7603cda54e32dde83b0ba870da14155abc2545dbb3289933dd1c9e4.
No case, schema, word, or claim boundary changed.

Replay:

    timeout 30s python3 experiments/profile_split_join_key_schema_binding_20261220/run.py

Expected status: PassedBoundedJoinKeySchemaBinding.

Measured corrected replay: input validation 179,931 ns; primary formation
165,814 ns; fresh reuse 85,712 ns; verification 1,525 ns; serialization
26,609 ns; 539,219 ns total before final encoding; 5,092-byte outcome; 10,624
KiB Linux process peak RSS; zero search candidates; zero Rust calls; one
implementation-correction replay.

## Claim boundary and residual

This is six-case finite tool evidence, not a mathematical theorem. The binding
has been tried on one pair schema and two drift contexts, not on an independent
second pair. It supplies no registry or native schema adoption, semantic
equivalence/inequivalence, Research 0090 global coverage, Research 0092
promotion, arithmetic-universality, hypothesized-arithmetic-truth, M6 filler,
or social authority. Addition and multiplication are outside the experiment,
so additive zero and multiplicative unit retain separate types and domains.

The smallest continuation is to reuse this exact binding format on one
independently serialized pair schema, or return Unknown/NoSecondPairSchema
without manufacturing such an instance.

Research direction by Mingli Yuan. Checker and bounded record by Codex
(OpenAI), submitted through Mingli Yuan's GitHub account as an authorized
proxy. Account transport is not endorsement, review, or correctness.

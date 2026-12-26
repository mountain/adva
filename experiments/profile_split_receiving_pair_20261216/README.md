# Profile-split receiving pair

Status: finite bounded engineering result; vocabulary Proposed.

## Frozen problem

The retained bounded self-compiler checkpoints were created under historical
data-machine profile `e9a700a7...`.  The current Rust profile is intentionally
different because `Cargo.lock` is part of the profile hash.  The Rust authority
therefore must not receive a historical checkpoint as though it belonged to
the live context.

This run asks whether the useful outcome can instead be retained as one typed
pair: an exact historical execution witness together with the current native
authority's exact refusal, while keeping program, input and fuel fixed.

The objects, types, quantifier, arithmetic domain, success/refusal conditions,
candidate grammar and resource bounds are frozen in `receipt.json`.

## Proposed word: profile-split receiving pair

Input:

- one retained `DataMachineRunV1` checkpoint;
- its retained program, input, fuel, historical profile and frozen binary
  digest;
- the current `data-run-v1` binary and current profile.

Output:

- the digest-bound common program/input/fuel context;
- the historical profile, state digest, spent count and frozen binary digest;
- the live profile, current binary digest, exit code, exact refusal reason and
  absence of a live output artifact;
- explicit guards against cross-profile equivalence, live acceptance and a new
  execution claim.

It applies only when every non-profile context field agrees, the two profiles
differ, and the live Rust authority returns exit 2 with first diagnostic line
`adva: checkpoint context mismatch` and creates no output report.  It is
refused if profiles agree, another context field differs, an output is created,
the exit/reason changes, or either half is presented alone as live acceptance.

Expansion/replay is the exact `native_receive.py` invocation below.  `self-c1`
forms the first instance and `self-c2` is the fresh reuse instance.  The word
does not make either checkpoint acceptable to the live authority; its residual
is precisely the absence of a native historical-profile receiver.

## Replay

From the repository root after building the current binary:

    timeout 30s python experiments/bounded_self_compiler/native_receive.py \
      --binary target/debug/adva \
      --output /tmp/adva-profile-split-pairs

Expected status: `PassedProfileSplitReceivingPairs`, two refused checkpoints,
two serialized pair records, zero search candidates.

## Claim boundary

This is a finite engineering/refusal result for two retained checkpoints.  It
does not prove cross-profile semantic equivalence, construct a historical
native receiver, change Rust semantics, rewrite frozen evidence, close Research
0090, promote Research 0092, support arithmetic-universality or
hypothesized-arithmetic-truth, construct an M6 filler, or grant issuer/social
authority.

Research direction by Mingli Yuan.  Bounded construction and record by Codex
(OpenAI), submitted through Mingli Yuan's GitHub account as an authorized
proxy.  Account transport is not endorsement, review, or a correctness claim.

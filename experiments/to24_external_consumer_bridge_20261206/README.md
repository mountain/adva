# External consumer bridge receipt

Date: 2026-12-06

This preflight follows the 2026-12-05 `native-consumer edge gap`. It constructs
one isolated Rust crate that depends on both the tested issuer-deferred
candidate and `adva-witness`. The crate calls the actual candidate parser and
binds the `adva-witness` research schema, but its only positive scope is
`ExternalBridgeOnly`. A native-registration request is refused before parsing.

The candidate word `external-consumer bridge receipt` is Proposed. It is
intended to witness actual cross-crate callability without turning an external
consumer into a workspace member, native module, issuer or registrar.

The frozen execution is:

```sh
timeout 30s cargo test --manifest-path experiments/to24_external_consumer_bridge_20261206/Cargo.toml
```

The exact command ran once at source commit
`72112e91949e24dffcbee2d8cb9aafc9722563c6` and passed all eight tests.
Workflow run [47661104839](https://github.com/mountain/adva/actions/runs/47661104839)
retains job `146118612648` and artifact `15992373673` (ZIP SHA-256
`c4ff7812171b33ea3b6b17455e165762376e5d360c9c319cab8897796911f44e`).

The bounded decision is `PassedBoundedExternalConsumerBridge` with the narrower
relation `ExternalBridgeObserved/NativeRegistrationForbidden`. The positive
path called the actual issuer-deferred parser and retained `adva-witness`
schema/version. A fresh parent/ordinal/owner reused the construction. Native
registration was refused before parsing; malformed digest and schema retained
the candidate parser's own refusal variants.

Measured exact-command cost was 23,156,388,402 ns wall, 32.37 s user, 4.64 s
system and 1,064,420 KiB peak RSS. The retained artifact is 2,373 bytes. There
were zero search candidates and zero correction replays. Receipt-only formation
and validation time were not separately instrumented and are not claimed.

The canonical bare candidate-status projection is 62 bytes; the typed receipt
is 250 bytes (+188). The extra fields make witness surface, external scope and
registration denial explicit in this finite comparison. This is not a global
expressivity, minimality or solve-cost result.

`external-consumer bridge receipt` remains Proposed. Its input is payload bytes,
bound digest, registration flag and the two dependency surfaces. Its output is
an external-only receipt or a typed refusal. It applies only to isolated
consumers at the pinned source. Replay is the exact command above. Registration
request, invalid schema and invalid digest are its declared refusal conditions.
Its residual is native membership/export/import/call, issuer, registry,
Research 0090 coverage, Research 0092 promotion, both arithmetic directions
and any M6 filler.

No root workspace, `adva-witness` source, target registry, Research 0090/0092
claim, arithmetic vocabulary state or M6 boundary is modified.

Authorship: research direction by Mingli Yuan; contract, consumer, controls
and report authored by Codex (OpenAI), submitted through Mingli Yuan's account
as an authorized proxy.

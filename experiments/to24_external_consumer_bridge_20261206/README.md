# External consumer bridge preflight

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

Expected finite result: eight passing tests. Until runner evidence exists, the
overall state remains `UnknownExecution/ExactBridgeCommandAbsent`.

No root workspace, `adva-witness` source, target registry, Research 0090/0092
claim, arithmetic vocabulary state or M6 boundary is modified.

Authorship: research direction by Mingli Yuan; contract, consumer, controls
and report authored by Codex (OpenAI), submitted through Mingli Yuan's account
as an authorized proxy.

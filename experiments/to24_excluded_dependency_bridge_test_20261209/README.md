# Excluded-dependency bridge test preflight

Date: 2026-12-09

The preceding bounded comparison showed that two Cargo metadata repairs are
valid but preserve different membership authority. This round takes only the
`exclude` alternative: the bridge becomes a root workspace member, its direct
issuer-deferred candidate dependency is explicitly excluded, and both nested
workspace markers are removed in one temporary worktree.

The run first checks the membership boundary with:

```sh
timeout 30s cargo metadata --no-deps --format-version 1
```

If and only if that boundary matches, it executes exactly once:

```sh
timeout 30s cargo test --manifest-path experiments/to24_external_consumer_bridge_20261206/Cargo.toml -- --nocapture
```

The expected finite observation is eight existing bridge tests. Until remote
execution, the result is `UnknownExecution/ExactExcludedBridgeTestAbsent`.
No repaired manifest is retained.

Passing would establish only that this temporary Cargo boundary compiles and
replays those tests. It would not add an `adva-witness` dependency, module
export, import, call, native integration test, registry entry, issuer receipt,
Research 0090 coverage, Research 0092 promotion, arithmetic universality,
hypothesized arithmetic truth, or an M6 filler.

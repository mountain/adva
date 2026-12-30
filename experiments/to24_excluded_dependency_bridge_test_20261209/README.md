# Excluded-dependency bridge test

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

Remote run 48322740783 returned
`ExcludeBridgeTestsPassed/DependencyOutsideRootMembership`:

- metadata exit 0 in 118,926,405 ns;
- bridge root membership `true` and dependency root membership `false`;
- test exit 0 in 22,611,067,247 ns;
- 8 unit tests passed, 0 failed; the separate doc-test group contained 0 tests;
- 1,081,448 KiB process peak RSS;
- repair formation took 422,997 ns and receipt serialization took 32,902 ns;
- zero correction replays.

Cargo also emitted one non-blocking manifest warning: the bridge did not
explicitly inherit or decline `[workspace.lints]`. That choice is a remaining
coordinate of any retained repair, not evidence against the eight tests.

No repaired manifest is retained. The 678-byte typed projection costs 634
bytes beyond a 44-byte exit/count projection and retains the membership and
manifest coordinates that generic green omits.

Passing would establish only that this temporary Cargo boundary compiles and
replays those tests. It would not add an `adva-witness` dependency, module
export, import, call, native integration test, registry entry, issuer receipt,
Research 0090 coverage, Research 0092 promotion, arithmetic universality,
hypothesized arithmetic truth, or an M6 filler.

## Replay

The manual-only workflow `.github/workflows/to24-excluded-dependency-bridge-test.yml`
checks out the pinned preflight, constructs the repair in a temporary worktree,
verifies membership, runs the exact test command once, and serializes the
receipt. `attestation.json` binds the workflow, job and artifact;
`outcome.json` retains the measured result.

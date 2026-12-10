# Promoted workspace lint inheritance

Date: 2026-12-10

This bounded continuation consumes the user-side route comparison rather than
rerunning it. That comparison selected `promote`: both the external bridge and
its issuer-deferred candidate become root workspace members, so the root test
surface catches the candidate's `zero_ordinal_is_refused` negative control.
The selected patch left one explicit residual: both promoted package manifests
warned that they had not chosen whether to inherit `[workspace.lints]`.

This round freezes one repair only. In a temporary worktree it applies the
selected promotion, removes the two terminal nested workspace markers, and
adds `[lints] workspace = true` to both promoted packages. It then runs at most
three routes, each capped at 30 seconds:

```sh
timeout 30s cargo metadata --no-deps --format-version 1
timeout 30s cargo test -p adva-external-genesis-bridge-candidate --lib -- --nocapture
timeout 30s cargo test -p adva-issuer-deferred-genesis-intake-candidate --lib -- --nocapture
```

Acceptance requires seven root packages, both promoted packages in the root
member set, explicit lint inheritance in both manifests, 8 bridge tests and 14
candidate tests passing, and no missing-lints-inheritance warning in either
test run. The full 303-test workspace suite is deliberately not repeated: the
selected-route receipt already retains it and its ordinal mutation control.

The result is finite Cargo integration evidence. It does not establish a
native `adva-witness` consumer call, issuer authority, registry admission,
Research 0090 coverage, Research 0092 promotion, arithmetic universality,
hypothesized arithmetic truth, or an M6 filler. No new vocabulary word is
proposed by this run.

## Replay

The bounded workflow checks out its pinned preflight, constructs the repair in
an isolated worktree, records exact outputs and hashes, and uploads the updated
lock plus the typed outcome. The final retained manifests and lock, if any,
must match that evidence exactly.

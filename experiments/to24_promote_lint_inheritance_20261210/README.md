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

Remote run
[48568831121](https://github.com/mountain/adva/actions/runs/48568831121)
returned `PromoteLintInheritancePassed/BothMembersRootVisible`:

- metadata exited 0 in 126,066,879 ns and reported seven packages;
- bridge and candidate were both root workspace members;
- bridge tests exited 0 in 19,555,515,427 ns with 8 passed and 0 failed;
- candidate tests exited 0 in 3,091,743,910 ns with 14 passed and 0 failed;
- both manifests explicitly inherited workspace lints and neither test emitted
  the missing-lints-inheritance warning;
- repair formation took 389,439 ns and receipt serialization took 64,949 ns;
- child-process peak RSS was 1,084,540 KiB;
- zero implementation correction replays were used.

The generated root lock has SHA-256
`c2294c9af1f94f0fd35eb04c1f64edc842499946d77a1bd5b58f7004369fb815`,
equal to the lock retained by the selected-route replay. The manifest hashes
after repair are retained in `outcome.json`.

The result is finite Cargo integration evidence. It does not establish a
native `adva-witness` consumer call, issuer authority, registry admission,
Research 0090 coverage, Research 0092 promotion, arithmetic universality,
hypothesized arithmetic truth, or an M6 filler. No new vocabulary word is
proposed by this run.

The retained branch carries the exact verified three-manifest patch and a copy
of the generated lock, but does not apply them to the live workspace. The prior
route receipt observed that `cargo fmt --check` fails on both promoted
packages. Applying a known CI-breaking integration while excluding formatting
from this contract would hide a real residual. A future integration run can
apply `promote-with-lints.patch`, install `Cargo.lock.promoted` as the root
lock, repair only the reported formatting, and then replay the normal Rust CI.

## Replay

The bounded workflow checks out its pinned preflight, constructs the repair in
an isolated worktree, records exact outputs and hashes, and uploads the updated
lock plus the typed outcome. The final retained manifests and lock, if any,
must match that evidence exactly.

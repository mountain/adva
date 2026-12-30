# Promoted workspace format integration

Date: 2026-12-11

The previous continuation selected and verified one Cargo boundary: promote
the external bridge and issuer-deferred candidate into the root workspace, and
make both packages explicitly inherit workspace lints. It retained the exact
patch and lock but did not apply them because the newly visible packages were
not yet rustfmt-clean under the root workspace.

This round freezes one integration candidate. In an isolated worktree it:

1. verifies and applies the exact predecessor patch;
2. installs the exact predecessor root lock;
3. runs rustfmt once and requires the changed path set to be exactly the root
   manifest, root lock, two package manifests, and two package `lib.rs` files;
4. checks formatting;
5. runs workspace Clippy with warnings denied; and
6. runs the full root workspace test selection.

The three substantive routes are capped independently at 30 seconds:

```sh
timeout 30s cargo fmt --all -- --check
timeout 30s cargo clippy --locked --workspace --all-targets --all-features -- -D warnings
timeout 30s cargo test --locked --workspace
```

Rustfmt formation is also capped at 30 seconds and charged to route one.
Failure of a route prevents later routes. Acceptance requires exactly 303
passing workspace tests and no failures. No semantic source edit is permitted;
the only source-byte changes may be rustfmt output in the two promoted crates.

This is a repository integration experiment, not a mathematical theorem or a
vocabulary-learning result. Passing cannot establish a native consumer call,
issuer authority, Research 0090 coverage, Research 0092 promotion, arithmetic
universality, hypothesized arithmetic truth, or an M6 filler. No new word is
proposed.

## Observed bounded result

Remote run
[48806305230](https://github.com/mountain/adva/actions/runs/48806305230)
returned `UnknownIntegration/WorkspaceTestRouteFailedOrTimedOut`.

- the predecessor patch and lock digests matched;
- rustfmt formation exited 0 in 695,357,311 ns;
- the changed path set matched the six declared paths exactly;
- the subsequent format check exited 0 in 246,551,578 ns;
- workspace Clippy with warnings denied exited 0 in 13,359,540,189 ns;
- the workspace test route reached its fixed 30-second limit and exited 124
  after 210 tests had passed and none had failed;
- formation took 698,952,302 ns, serialization took 64,267 ns, and child
  process peak RSS was 1,032,676 KiB;
- no correction replay was used.

The timeout is not a refutation of the integration, but it is also not a
passing workspace-test receipt. The formatted integration bytes are therefore
not applied or retained as an admissible live repair. The partial stdout and
stderr are retained so the 210 completed tests and the exact stopping point can
be replayed rather than summarized as generic green.

The next minimum continuation is a new frozen contract that partitions the
same 303-test selection into non-overlapping package or test-target shards,
each independently bounded by 30 seconds. It must preserve exact test-target
names and demonstrate union coverage without double counting. The formatting
and Clippy routes need not be rediscovered; their present receipts can be
reused as pinned predecessors.

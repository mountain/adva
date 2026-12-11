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

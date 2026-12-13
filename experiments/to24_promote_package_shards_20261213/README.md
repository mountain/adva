# Promoted workspace package shards

Date: 2026-12-13

The preceding exact-target sharding retained the promoted-and-formatted
workspace candidate and proved that the two witness integration selector sets
were disjoint and complete. Four bounded commands passed 197 tests with no
failures, but the single six-package non-witness command reached its fixed
30-second wall limit during cold compilation before executing a test. The 106
unexecuted tests left the integration status Unknown.

This continuation freezes the same candidate, selectors and expected 303-test
union. It changes only the schedule of route 1:

1. the four core packages, the external bridge package, the Python package and
   the witness lib/bin units are four independently bounded commands;
2. the first eleven witness integration targets remain unchanged; and
3. the remaining eleven integration targets and witness docs remain unchanged.

The three non-witness package sets must be pairwise disjoint and their union
must equal exactly the same six packages selected by the predecessor. The two
integration-target sets retain their previous exact inventory proof. One
separately bounded `cargo fetch --locked` formation step remains outside the
test windows. Every Cargo test command is wrapped by `timeout 30s`, and
acceptance still requires exactly 303 passed and zero failed tests.

Replay in an isolated worktree:

```sh
python3 experiments/to24_promote_package_shards_20261213/run.py \
  --repo /path/to/worktree --output /path/to/evidence
```

This is engineering integration evidence, not a theorem or a learned word.
Even a passing result cannot create a native consumer call, grant issuer
authority, discharge Research 0090 coverage, promote Research 0092, support
`arithmetic-universality` or `hypothesized-arithmetic-truth`, or produce an M6
filler. The three predecessor executions and their costs remain part of the
lineage; this run does not reset them.

Authorship: research direction by Mingli Yuan; bounded contract, runner and
record authored by Codex (OpenAI), submitted through Mingli Yuan's account as
an authorized proxy. Account transport is not endorsement, review, or a
correctness claim.

# Promoted workspace exact test shards

Date: 2026-12-12

The preceding bounded integration reconstructed one promoted root workspace,
formatted it deterministically, passed the exact path boundary and workspace
Clippy, then reached a fixed 30-second wall limit after 210 of the expected 303
tests had passed. That timeout was neither a failure witness nor a passing
receipt.

This continuation freezes the same candidate and reuses the pinned format and
Clippy evidence. It inventories the promoted Cargo metadata before execution,
then partitions only the test surface:

1. all six non-`adva-witness` packages with their default test surfaces, plus
   `adva-witness` lib and bin unit targets;
2. the lexicographically first eleven `adva-witness` integration targets; and
3. the remaining eleven integration targets plus `adva-witness` doc tests.

The two explicit integration-target sets must be disjoint and their union must
equal the complete twenty-two-target metadata inventory. Every Cargo command is
wrapped independently by `timeout 30s`. Acceptance additionally requires the
five command receipts to sum to exactly 303 passing tests and zero failures.
Thus target sharding may change scheduling but not the selected finite test
surface.

The first remote execution mixed registry download into route 1's first test
window and timed out before a test began. The single allowed implementation
correction adds one separately bounded `cargo fetch --locked` formation step;
it does not change a test selector, expected count, or acceptance condition.

Replay in an isolated worktree:

```sh
python3 experiments/to24_promote_test_shards_20261212/run.py \
  --repo /path/to/worktree --output /path/to/evidence
```

This is an engineering integration check, not a theorem or a new learned word.
Even a passing result does not construct a native consumer call, grant issuer
authority, discharge Research 0090 coverage, promote Research 0092, support
arithmetic universality or hypothesized arithmetic truth, or produce an M6
filler.

Authorship: research direction by Mingli Yuan; bounded contract, runner and
record authored by Codex (OpenAI), submitted through Mingli Yuan's account as
an authorized proxy. Account transport is not endorsement, review, or a
correctness claim.

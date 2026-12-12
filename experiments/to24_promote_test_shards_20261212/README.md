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

## Observed bounded result

The initial run
[48986926857](https://github.com/mountain/adva/actions/runs/48986926857)
returned `UnknownShardedIntegration/TestShardFailedOrTimedOut`. Its target
inventory was exact and disjoint, but route 1 spent its 30-second test window
fetching and compiling dependencies and exited 124 before a test began. The
other four commands passed 197 tests with no failures.

The one allowed implementation correction replay
[48987347383](https://github.com/mountain/adva/actions/runs/48987347383)
separated `cargo fetch --locked` from the test window. Fetch completed in
1,040,668,853 ns, and the package and target inventories again matched exactly.
The route-1 non-witness command nevertheless reached its fixed limit in
30,005,017,622 ns during cold compilation and again executed no tests. The
remaining fixed commands passed 31, 73, 93 and 0 tests respectively, for 197
passed and zero failed. Formation took 2,720,728,669 ns, serialization took
129,177 ns, and child-process peak RSS was 1,099,848 KiB.

No integration bytes are applied: 106 expected tests remain unexecuted in the
accepted finite schedule, and the result is Unknown rather than a negative
certificate. The next smallest continuation is not another replay of this
contract. It is a newly frozen route-1 package partition that separates cold
compilation-heavy packages while retaining exactly the same six-package
default test surface, or a separately justified compile-cache receipt. Either
continuation must account for the present two attempts and cannot reset their
costs.

The evidence commit still satisfied the then-active `pull_request` path filter
and unintentionally triggered run
[48987917734](https://github.com/mountain/adva/actions/runs/48987917734).
It repeated the same Unknown result (197 passed, zero failed, route 1 exit 124)
and is not treated as an additional correction or as support for the claim.
Its formation/fetch times were 3,190,882,359/1,197,766,883 ns and peak child
RSS was 1,069,300 KiB. The final workflow is manual-only, preventing later
evidence commits from repeating the exhausted contract. This unintended run is
reported as process debt rather than hidden or used to strengthen confidence.

Authorship: research direction by Mingli Yuan; bounded contract, runner and
record authored by Codex (OpenAI), submitted through Mingli Yuan's account as
an authorized proxy. Account transport is not endorsement, review, or a
correctness claim.

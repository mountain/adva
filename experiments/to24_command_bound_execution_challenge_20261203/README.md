# Bounded command-bound execution challenge

Date: 2026-12-03

## Dependency snapshot

- `mountain/adva` main: `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`
- continuation: open draft PR #235 at predecessor head
  `07a380877336a743747686381342e634caa5e4cd`
- predecessor experiment:
  `experiments/to24_issuer_deferred_inert_intake_20261202/`
- predecessor outcome SHA-256:
  `139262b367a2dc010be8bfd71c32d756f0ab33016158871b99ad836dcf1ae12d`

Main, the open draft set, `AGENTS.md`, the research engineering agenda, claim
registry, Research 0090, 0092 and 0123, and the 2026-12-02 continuation were
reread before freezing this run. PR #235 remained open, draft, unmerged and
mergeable. Its predecessor CI, publication-boundary and machine-dependency
continuity workflows all completed successfully.

The relevant CI run was `46903247034`; its Rust job was `143538324950`. The
returned 737,117-character job log contains `cargo test --workspace`, but does
not contain the predecessor's exact isolated Cargo command, manifest path, or
package name. A green workspace job therefore does not show that this excluded
manifest ran.

The finite TO24 fourteen-face boundary remains merged mathematics. PR #235
contains unmerged finite experiments. Research 0090 coverage remains open;
Research 0092 all-fillings closure and vocabulary promotion remain blocked.
Research 0123's `arithmetic-universality` and
`hypothesized-arithmetic-truth` remain Proposed. This continuation changes no
stable semantic code and adds no claim-registry entry.

## Frozen question and budget

Can the predecessor's unexecuted Rust obligation be transferred as one exact,
finite challenge such that generic green CI remains Unknown, a complete
command-bound fixture is recognized, and every relevant drift receives an
exact refusal?

The frozen object is an immutable tuple of repository, commit, source and
manifest SHA-256 identities, exact command, minimum Rust version, clean-checkout
rule, timeout, expected test count, required evidence fields, and a deliberately
narrow execution-only scope.

The three routes were:

1. evaluate the observed green CI evidence;
2. mutate one field at a time in a complete fixture attestation;
3. reuse the relation on a fresh synthetic challenge.

The run declared sixteen cases, 74 constructed nodes, at most 30 seconds per
route, at most 100,000 nodes, and one possible correction replay. No correction
replay was used. The arithmetic domain is unsigned counts and durations,
version tuples, exact strings, booleans, and 64-character hexadecimal syntax.
It uses neither additive cancellation nor multiplicative normalization, and it
asserts no arithmetic truth.

## Result

Bounded relation status:
`PassedBoundedCommandBoundExecutionChallenge`.

Primary real-world status:
`UnknownExecution/ExactCommandAbsent`.

All sixteen declared cases matched. The observed green CI was kept Unknown.
A field-complete fixture and one fresh synthetic reuse both yielded
`FixtureExecutionWitnessComplete/ExactCommandBound`. Fourteen controls retained
separate outcomes for absent attestation; challenge, commit, source, manifest
or command drift; an old toolchain; dirty checkout; nonzero exit; test-count
drift; malformed output digest; timeout; and scope promotion.

The fixture result is a sensitivity control, not evidence that the Cargo
command ran. This experiment did **not** execute the missing Rust command and
does not authenticate a runner.

## Proposed word

**command-bound execution challenge** is retained as Proposed.

- **Role:** turn one unexecuted tool obligation into a portable finite
  challenge whose discharge requires evidence for the exact command and exact
  subject coordinates, not a generic successful run.
- **Input:** repository and commit; source and manifest hashes; exact command;
  minimum toolchain; timeout; expected test count; clean-checkout rule; and
  required attestation fields.
- **Output relation:** `UnknownExecution` for absent or irrelevant evidence,
  `FixtureExecutionWitnessComplete` for a complete isolated control, or one
  exact typed refusal.
- **Applicability:** finite command-level handoff where challenged source and
  command are immutable and runner authentication is explicitly outside the
  current scope.
- **Witness:** one observed green-CI gap, one complete fixture, one fresh
  challenge reuse, and sixteen matched cases.
- **Counterexample/refusal:** green workspace CI without the exact command
  remains Unknown; coordinate, toolchain, checkout, exit, test-count, digest,
  budget, or scope drift is refused.
- **Expansion/replay:** verify predecessor and source pins; serialize the exact
  challenge; obtain an attestation; compare each immutable coordinate and
  budget; retain output digests and measured costs; reject promotion beyond
  exact-command execution.
- **Residual:** no actual exact-command attestation, runner authentication,
  Rust correctness, native integration, issuer, receipt, registration,
  Research 0090 coverage, Research 0092 promotion, arithmetic universality, or
  hypothesized arithmetic truth was obtained.

## Finite comparison

The bare `{"conclusion":"success"}` projection is 30 bytes. Beyond the primary
case, fourteen controls collide under that projection. It cannot retain the
subject commit, exact command, source and manifest hashes, environment, clean
checkout, exit, test count, evidence digests, budgets, or scope.

The typed challenge record is 1,829 bytes, an additional 1,799 bytes. It
separates the declared coordinates in this finite suite. This is not a general
expressivity, minimality, security, authentication, performance, or trust
theorem.

## Measured costs

| Component | Retained cost |
|---|---:|
| predecessor verification | 289,527 ns |
| source-pin validation | 961 ns |
| observed-CI evaluation | 671 ns |
| fixture formation and validation | 8,773 ns |
| fresh reuse | 7,422 ns |
| sixteen-case validation | 70,346 ns |
| whole run before serialization | 497,542 ns |
| first-pass serialization and write | 624,123 ns |
| serialized outcome | 11,950 bytes |
| process `ru_maxrss` before serialization | 10,240 KiB |
| correction replays | 0 |

File size is not used as a peak-memory proxy. Repository-connector and job-log
retrieval latency was not exposed and is unmeasured. An attempted external
`/usr/bin/time` wrapper was unavailable before program execution; the retained
Python process measurement is the run's internal `ru_maxrss`. No wait for new
CI was used.

## Claim boundary and next obligation

This is process evidence about keeping an execution obligation attached to an
exact command. It does not improve the mathematical judgment of the Rust
candidate, demonstrate transferable native implementation ability, or provide
real user value beyond making the remaining handoff precise and falsifiable.
Local image equality, generic CI success, or a fixture result does not produce
an M6 filler or any other higher cell.

The minimum next step is exactly one run in a clean checkout with Rust 1.85 or
newer:

```sh
timeout 30s cargo test --manifest-path experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml
```

The executor must return the challenge id, repository, commit, source and
manifest hashes, literal command, `rustc` and `cargo` versions, checkout state,
exit code, passed and failed counts, stdout and stderr SHA-256 identities,
wall-time, `ru_maxrss`, and `FixtureExecutionOnly` scope. A failed compile, test,
or coordinate check is a useful replayable refusal and must not be hidden.

## Replay

```sh
timeout 30s python3 experiments/to24_command_bound_execution_challenge_20261203/run.py
```

Expected bounded status: `PassedBoundedCommandBoundExecutionChallenge`.
Expected primary real-world status: `UnknownExecution/ExactCommandAbsent`.

Authorship: research direction by Mingli Yuan; challenge contract, checker,
controls, outcome and report authored by Codex (OpenAI), submitted through
Mingli Yuan's account as an authorized proxy.

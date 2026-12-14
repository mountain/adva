# Exact evidence-profile succession after workspace integration

Status: engineering repair proposed; mathematical vocabulary unchanged.

## Frozen question and boundary

The 2026-12-13 workspace integration intentionally changed Cargo.lock.
Generic CI then exposed seven Python outcomes: four bounded-mix fixture setup
errors, two bounded-self-compiler receiving failures, and one stale
symbol-surface base boundary. Rust, publication, dependency, arithmetic,
Metamath, finite-world, and bootstrap-runtime jobs passed. The failed run is
[49121713302](https://github.com/mountain/adva/actions/runs/49121713302).

This repair asks only whether four named historical bundles can remain exact
historical evidence while the current executable profile advances to the new
lock. The objects, types, quantifiers, profile arithmetic, candidate grammar,
success/refusal conditions, residual, and resource budget are frozen in
receipt.json.

The key distinction is:

- a retained report is checked against the profile reconstructed from its own
  retained machine and lock bytes;
- the current checkout is checked against an explicit succession receipt;
- the two profiles must be different, and no semantic equivalence between them
  is inferred.

The old evidence directories are not edited. Rust remains the semantic
authority. Python only reconstructs the already-defined Rust profile hash and
checks Git and byte boundaries.

## Three bounded routes

1. **Symbol-surface contract successor.** Contract v12 moves the base to exact
   integration commit 3453983 and keeps pins, authorization, controls, and
   limits unchanged. The v11 digest remains in the successor chain.
2. **Bounded self-compiler receiving.** Historical replay now supplies the
   profile recorded by its retained result. A separate check reconstructs that
   profile from retained bytes and verifies the exact live succession.
3. **Bounded-mix receiving.** Each archive reconstructs its v1 or v2 profile
   from its own retained bytes. The live Cargo lock is no longer falsely
   required to equal the historical snapshot; its exact one-file succession is
   checked instead.

Each route has a 30-second validation budget and a 100,000-candidate ceiling;
these are deterministic checks with zero search candidates. At most one
implementation-correction replay is permitted. Full historical campaigns are
not rerun.

## Replay

From the repository root:

    python -m pytest -q tests/python/test_advance_surface_contract_chain.py
    python -m pytest -q tests/python/test_bounded_self_compiler.py
    python -m pytest -q tests/python/test_bounded_mix_evidence.py
    python experiments/evidence_profile_succession_20261214/check.py

The host used to author this record lacked the project Python dependencies.
Python bytecode compilation of the five changed modules took 0.040 seconds.
A dependency-free preflight then passed 39 assertions in 0.661 seconds,
covering the complete contract digest chain, base ancestry and diff, exact
profile-input Git delta, live SHA-256 pins, and retained archive/manifest
bytes. It used zero search candidates and zero correction replays. Peak memory
was not measured; file size is not substituted for it. The dependency-enabled
BLAKE3 reconstruction and receiving outcomes remain for CI.

## Result boundary

This repair forms no new word. It does not rerun or reinterpret the finite
campaigns, prove cross-profile semantic equivalence, close Research 0090,
promote Research 0092, support arithmetic-universality or
hypothesized-arithmetic-truth, construct an M6 filler, or grant native/issuer
authority. The 0123 vocabulary remains externally proposed only.

Research direction by Mingli Yuan. Bounded repair, checker, and record authored
by Codex (OpenAI), submitted through Mingli Yuan's GitHub account as an
authorized proxy. Account transport is not endorsement, review, or a
correctness claim.

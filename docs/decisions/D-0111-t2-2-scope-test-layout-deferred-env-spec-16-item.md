# D-0111: T2.2: scope, test layout, deferred env_spec 16 items, runner CLI and test dependencies

- Date: 2026-12-24T00:32:29Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.2's acceptance names ten properties. env_spec 16 lists 22 items for T2.2. Protocol 10.10 binds T2.2 to the seal tests (4.1 control 1) and the runner's order-invariance test (4.7); D-0103 binds a static_profit-null test of the runner. The brief quoted neither. Some items test components that other tasks build from inputs that do not exist yet. The lock has no numpy, gymnasium or hypothesis, and pyproject.toml belongs to sim-engineer.

## Options considered

Layout: everything in tests/sim, or simulator tests in tests/sim and runner tests apart. Deferred items: pin formats now for T2.4/T2.5/T2.6/T2.7 inputs, or defer with owners. Dependencies: wait for sim-engineer, or run through uv's --with overlay and name the pins.

## Decision

tests/sim (the T2.3 gate; test_text_wrapper.py also gates T2.7): acceptance's ten properties and env_spec 16 items 1-14, 16-19 and 22 (P31, P32, P45, refusals). tests/runner (gates T2.8, T3.6, T3.7, T4.7): D-0103 and protocol 4.7, against the CLI 'python -m experiments.evaluate --arm A --world W.json --seeds S...' run from the repository root with HARNESS_RUN_KIND, HARNESS_WORLDS, HARNESS_RUN_DIR set, writing episodes.jsonl in seed order; arms naive and random, others added as they land. Deferred, each to be written test-first before G2 by test-engineer when its input exists: item 15 (parameter-file loader; file format from T2.4/T2.5); item 20 (world draws; T2.6's generator); item 22's P42 pack effects (T2.6); item 19's 'draw r for an edge SKU' break (T2.6); 14.2's reply parsing, fallbacks and tokens (T2.7 fixes the reply format); 'only the three reference arms receive a privileged handle' (the runner, T2.8, T3.3). Item 21 is an audit by the spec's own words, not a unit test (T2.9, T3.9). Test dependencies: sim-engineer adds hypothesis==6.177.3, numpy==2.5.5 and gymnasium==1.4.0 under D-0003's exact pins; until then the suite runs as 'uv run --locked --with hypothesis==6.177.3 --with numpy==2.5.5 --with gymnasium==1.4.0 pytest tests/sim tests/runner'. D-0004: the lead removes the Makefile's exit-5 mapping in the commit that merges these tests.

## Why

A runner test inside tests/sim would make T2.3's 'passes every T2.2 test' impossible until T2.8. Pinning another task's input format before that task fixes it would make the test the design. The --with overlay demonstrates failure for the right reason (storegym missing) without editing a file outside tests/.

## How we would know it was wrong

G2 is requested while any deferred item above has no test; or sim-engineer cannot satisfy tests/sim in T2.3 without T2.7's wrapper, in which case the lead routes test_text_wrapper.py to T2.7 by name.

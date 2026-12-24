# D-0128: T2.2: the pre-implementation mutation self-check is not committed and not cited; item 19's evidence comes from breaking storegym after T2.3

- Date: 2026-12-24T01:24:22Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

To test the tests before any simulator exists, test-engineer wrote a throwaway reference simulator, text wrapper and runner in its scratchpad and ran the suite against it and against deliberate breaks of it (runs R-20261224-005959-0b3372 and R-20261224-012133-9e5f58, both executing a driver outside the repository). The lead pointed out that nobody can reproduce or review those runs. Committing only the driver would not fix that: it patches the scratch reference.

## Options considered

(a) commit the driver and the reference under tests/mutation/ and rerun: reproducible, but it puts a test-engineer-written simulator in the repository before T2.3, which T2.3 could be built to or read, so the tests would no longer be independent of the implementation; (b) keep both out, cite neither run, and say what the self-check found as uncited context; (c) delete the runs' mention entirely.

## Decision

(b). R-20261224-005959-0b3372 and R-20261224-012133-9e5f58 are not evidence for T2.2. T2.2's evidence is the fail-first run R-20261224-012055-4bbba4. env_spec 16 item 19 (breaks turn tests red) is evidenced when storegym exists: test-engineer commits a mutation driver under tests/mutation/ that applies named breaks to storegym in a scratch git worktree and runs tests/sim, and runs it under ./h run exec as part of reviewing T2.3. The scratch reference stays in test-engineer's scratchpad and is never committed or shared with sim-engineer.

## Why

Independence is what makes tests written first worth having: a reference simulator from the same reader of the spec, in the repository, would let T2.3 pass by agreeing with that reading rather than with the spec. The registered item-19 evidence belongs to breaking the code that will actually run.

## How we would know it was wrong

A reviewer judges that T2.2 cannot pass without reproducible evidence that its tests catch breaks before T2.3 exists; then Hari or the lead decides whether to commit the reference under a written do-not-read rule for sim-engineer.

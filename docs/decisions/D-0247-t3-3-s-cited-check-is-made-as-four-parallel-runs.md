# D-0247: T3.3's cited check is made as four parallel runs, one per group of sections, instead of one run of about three hours

- Date: 2026-12-24T23:51:05Z
- Actor: lead
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

docs/review_responses/T3.3-expected.md names one cited command, python -m experiments.bounds_check with all seven sections. Its sections took 6,506 s, 2,006 s and 3,623 s in three scratch runs, one after another. The expected values are already split by section: each reference scratch run covers only the sections whose code it ran. The machine has 10 cores and is now idle.

## Options considered

(a) One run of all sections, as written: about three hours in one process, and nothing can be compared before the end. (b) Four runs from the same commit with --sections: expectimax sequences hindsight monte_carlo; quality; full_size; lead_time. (c) Skip the sections that already ran in scratch: not citable (Q-026).

## Decision

(b): four registered runs from one commit on main, kind dev, in parallel, together covering all seven sections exactly once

## Why

The sections do not feed each other: every computation is seeded or deterministic, and HiGHS stops at a node limit, not a time limit, so running side by side changes only the CPU seconds. The pass flags are per section. 'complete' and 'all_pass' then hold per run, so T3.3 passes only if all four runs are complete, all four all_pass flags are true, and the four section lists together are the seven sections.

## How we would know it was wrong

A value other than CPU seconds differs from its reference run, or a section turns out to read another section's output. CPU seconds measured side by side may be higher than alone; if protocol 8.7's cost projection needs clean timings, full_size is timed again on an idle machine.

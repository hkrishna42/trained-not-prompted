# D-0173: Who checks the counts passed to Recorder.summary: T2.7 for counts it can derive itself, T4.5 for runner-only counts

- Date: 2026-12-24T05:16:53Z
- Actor: lead
- Session: S-0001
- Task: T2.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.3b r2 major: no task or test checks that the clip and fallback counts passed to storegym.text.Recorder.summary (protocol 9.4's eight keys, D-0169) match the episode's own flags before they reach the practice arm's reflection call. Some counts can be derived by the wrapper from the view's observations, info and the actions sent. Others (whole-day fallbacks, notes truncations) are known only to the runner of the language-model arm (T4.5).

## Options considered

(a) T2.7's Recorder cross-checks every count it can derive from the view against the count passed in and refuses a mismatch, tested in T2.7. Runner-only counts are tested in T4.5 against the runner's own per-day log before the reflection call. (b) T4.5 checks all counts. (c) no check.

## Decision

(a): T2.7 tests that Recorder refuses a passed count that disagrees with what it derives from the view (price and order clips, and any other derivable key). T4.5 tests that the runner-only counts it passes (whole-day fallbacks, notes truncations) equal its own per-day log, before the reflection call reads the summary. Both briefs and both review packages cite this decision.

## Why

Each count is checked by the component that can see its source, so no count reaches the practice arm unverified. T2.7 alone cannot see runner-only counts, and T4.5 alone would duplicate what the wrapper can derive.

## How we would know it was wrong

A practice-arm reflection call receives a summary whose counts disagree with the episode's flags or the runner's log, or T2.7 or T4.5 closes without its test.

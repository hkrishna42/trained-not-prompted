# D-0177: The summary's eight counts are produced and checked by T4.5's runner, and Recorder prints them as given

- Date: 2026-12-24T05:19:51Z
- Actor: lead
- Session: S-0001
- Task: T2.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0173

## Context

prof-or T2.3b r3 blocking: D-0173 told T2.7's Recorder to refuse counts that disagree with the episode's own flags, but T2.3b's tests, which bind T2.7 under D-0171, pass fixed counts (price_clips 11, order_clips 5) on purpose and require them printed as given (tests/sim/test_text_wrapper.py, docstring lines 20 to 24, the COUNTS fixture). The lead wrote D-0173 without checking the tests. prof-or also notes that D-0173 named no owner for fallback_sku_fields, and that whether order_clips includes the parser setting an order above Q_max to Q_max is undecided.

## Options considered

(a) Recorder prints the counts as given, as the tests pin, and T4.5's runner, which builds all eight counts, tests each against its own per-day log and the episode's info flags before calling summary. (b) revise the T2.3b tests with a new fail-first run so that Recorder checks the counts. (c) split the check as D-0173 did.

## Decision

(a): storegym.text.Recorder prints protocol 9.4's eight counts as given (T2.3b's tests stand). T4.5's runner produces all eight (the four fallback_days kinds, fallback_sku_fields, price_clips, order_clips, notes_truncations) and tests, before the reflection call reads the summary, that each equals its own per-day log and, for the clip counts, the episode's info flags. The definition of order_clips (whether the parser's set-to-Q_max counts) goes to protocol-author for protocol 9.4 and env_spec 14.2 before the freeze.

## Why

The component that builds a count is the one that can check it. Keeping Recorder a printer matches the merged and reviewed tests, so no new fail-first run is needed. One owner covers all eight counts, closing the gap that D-0173 left for fallback_sku_fields.

## How we would know it was wrong

A practice-arm reflection call receives a summary whose counts disagree with the runner's per-day log or the episode's info flags, or T4.5 closes without that test.

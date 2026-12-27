# D-0272: What T3.7a's analysis checks on official runs of model arms: attempts, replays after a budget stop, and the frozen files

- Date: 2026-12-25T03:13:05Z
- Actor: lead
- Session: S-0445
- Task: T3.7a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0257

## Context

integrity-auditor T4.2a r2, minors 1 to 3. D-0257 stops the analysis on any attempt after the first without an earlier ledger note and on any third attempt. D-0264 rule 3 lets an episode that ended in a budget stop be played again without a note and without using up 10.4's one retry. The two disagree. D-0265 leaves three comparisons to T3.7a that no record under T3.7a names. An official command that sets HARNESS_MOCK=1 inside itself would skip the runner's new checks while the ledger says official and not a mock. No official run exists.

## Options considered

(a) Ask a note for every replay, and leave attempts that ended in a budget stop out of the count of two. (b) Keep D-0257 and treat a budget stop as an attempt. (c) Keep D-0264 rule 3 without a note.

## Decision

(a). For each key of protocol 7.1 the analysis takes every official run in the ledger, ended or not, and counts as attempts the finished records and the episodes named in playing (for model arms, D-0264 makes this a count of runs). It lists, and stops on: (1) any attempt after the first without a ledger note made before that attempt started, where the note cites either the failed run and its cause under 10.4, or the run that ended in a budget stop and Hari's answer that raised the cap under 10.5; (2) a 10.5 note whose cited run does not show a budget stop in result.json; (3) more than two attempts that did not end in a budget stop; (4) an episode on the brief's list, or in not_started, that no run played. It also stops on an official run of a model arm where (5) the ledger's arm differs from the record's arm; (6) the ledger's config_sha or result.json's prompt_file_sha256 is not the frozen file's, or a label has more than one of either; (7) llm.mock is not false. Tests on constructed run folders show each of the seven, one with llm.mock true, and show that a noted single retry and a noted replay after a budget stop are accepted. This amends D-0264 rule 3 in one point: such a replay needs its note first. T3.7a's brief and package quote this decision, and T4.7's official run waits for it. T4.7's brief fixes the exact command: uv run --locked, no HARNESS_ variable set inside it, and a --cap-usd that leaves 38 reserves; how T4.9 replays test-world prompts is settled before T4.7.

## Why

A note costs a line and makes every replay visible before its score exists. (b) could reject an episode that 10.5 says is to be completed. (c) leaves a replay that nobody announced. The auditor also asked for a registered run that shows the HARNESS_MOCK case; it is not made, because the code already shows it and check (7) is what catches it, with its own test.

## How we would know it was wrong

T3.7a's package does not quote this decision or its tests miss one of the seven; or an official episode's folder exists that the analysis did not count; or a budget stop turns out not to be visible in result.json.

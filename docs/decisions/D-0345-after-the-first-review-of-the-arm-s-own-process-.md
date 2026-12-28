# D-0345: After the first review of the arm's own process (T4.2d): who closes which point, and what is checked where

- Date: 2026-12-28T05:01:02Z
- Actor: lead
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl (docs/reviews/task-T4.2d__prof-rl__r1.md) and the integrity-auditor (docs/reviews/task-T4.2d__integrity-auditor__r1.md, with event 3379) both say revise. Neither found an error in what the code does. Six points reach beyond the branch, so they are settled here: (1) the static check lets the module os through under the name _os, which tempfile, random and others give it; I tried it, with nothing but an echo: tempfile._os, random._os, statistics.random._os, uuid, pydoc, pipes, mailcap, _osx_support and webbrowser each start a given program and hold no refused word. (2) PPO's dev checkpoints are still scored beside the simulator, by evaluate() in experiments/ppo/crosscheck.py, while env_spec 14.5 as amended asks for a process of its own in every scored episode. (3) The input counts of ppo and ppo-ref and a model arm's fallback counts are the arm's process's own word; protocol 4.3 and 5.5 print them. (4) The clean replay of a reference arm hands hindsight_bound and reference_report back unchanged, so it does not check them. (5) --train-seed is taken for any arm. (6) An arm that goes looking can read the harness's ledger, which holds the run's command, or /proc on Linux. T2.9b's text waits for Hari's signature and says of the static check: the list does not claim to be complete, and it changes only by decision, with a test.

## Options considered

(1) (a) a new version of T2.9b's text with more names, which would go to its four reviewers and to Hari again; (b) more names by decision with a test, as 14.5 provides; (c) an allow-list of imports for every arm, a new rule that needs the text. (2) (a) these episodes go through the runner; (b) the text exempts them openly. (3) (a) the runner compares the counts itself; (b) a recount from the trajectory and from the call log, by the integrity-auditor; (c) nothing, since no score rests on them. (4) (a) the clean process solves the planner's problem again; (b) the checks that exist are named and one is added. (5) (a) refused on this branch; (b) left to T3.5a, whose acceptance has it. (6) (a) harness, ledger and /proc on the word list; (b) the reading at each freeze for the arms that we write, and T4.6's allow-list for files that a model writes.

## Decision

1b, 2a, 3b, 4b, 5b, 6b.
(1) llm-engineer searches Python 3.12.13's standard library and the packages that an arm file imports for every name under which a listed module stands, and for every module that starts a program or imports code by name, and files the names with a decision; a word of ordinary language, such as platform, is refused as an import only, as signal is. exec, eval, pickle and names put together from pieces stay with the auditor's reading. T2.9b's text is not opened.
(2) Every scored dev episode of PPO is played by the runner, through episode() and read_checkpoint() as T3.5a writes them: the 20 checkpoints of a curve, T3.5's pilot and every tuning attempt's. Owner rl-engineer; T3.5a brings the functions, T3.5 uses them from its first run. crosscheck.evaluate() stays the tool of T3.4's cross-check, and nothing that it gives chooses anything or is printed. The time of these episodes counts in the 8 hours from which protocol 4.3 fixes E, because it is part of one training run.
(3) In T3.10, and T6.1a for ppo-ref, the integrity-auditor counts again for every ppo and ppo-ref run of its sample, from the trajectory's actions and the frozen checkpoint. In T4.9 it counts a model arm's fallbacks, truncated notes and set-downs again for every official run, from the call log; llm-engineer adds this to experiments/llm_replay.py before T4.4. If a count differs, no figure from that field is used until every run is counted again and a decision names the cause; for ppo that includes S8's check and 4.3's rule on held inputs.
(4) What checks the bound: T3.3's runs against brute force and the exact programme, the runner's refusal of a bound below the plan's own profit, and T3.10's repeat from a clean clone. Added: the analysis code of T3.7d stops if any arm's profit on a pair is above hindsight_bound, or a SKU's profit in by_sku.jsonl above that SKU's bound.
(5) T3.5a refuses it. Until T3.5a is on main nobody starts a run with --train-seed.
(6) The route by the ledger file is written down where the limit stands (T4.2d's page), in T3.6's list for the audit at each freeze and in T4.6's brief. Official scored episodes are played on the lab's Mac only; one on Linux needs a decision first, which deals with /proc.

## Why

(1) 14.5 gives this way itself, and the list is a second line: the seal does not rest on it. A new version would cost Hari's signature another round for names that no arm uses. A list of names cannot be complete, so it takes what a reader would miss (an alias) and leaves what a reader sees (exec, a name in two pieces). (2) The exemption is for training views, and these scores choose E, the keep rule and the word converged. Measured, the 600 episodes of one curve take about 0.46 CPU hours more (R-20261228-044836-e7ba78, planning only). Counting that time makes E smaller if anything, which leans against ppo. (3) The counts enter no score, but the paper prints them. The arm's code is ours and frozen, so a sample is enough for ppo; for a model arm the log has every reply, so all runs can be counted. (4) The planner needs the closed channel and runs beside the simulator by 14.5; solving it twice would double the most expensive runs and use the same solver. That no arm earns more than the bound is a property that a wrong bound or a wrong score would break. (5) The refusal exists on branch t35a with its tests, and that branch is merged right after this one. (6) A word list stops nobody who writes the path in two pieces, and no hand-written arm opens a file that it was not given.

## How we would know it was wrong

An arm that is allowed needs one of the new names; the auditor or the red team finds an alias that the search missed; a recount gives other counts than the record; an arm's profit is above hindsight's bound; or T3.5 finds that the time of the checkpoints through the runner makes E much smaller than a curve needs.

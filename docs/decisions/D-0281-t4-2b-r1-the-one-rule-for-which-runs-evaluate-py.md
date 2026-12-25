# D-0281: T4.2b r1: the one rule for which runs evaluate.py plays, in the runner and in the episode's own process; replaces D-0280 and the rule in D-0277

- Date: 2026-12-25T06:08:14Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2b
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0280

## Context

Round 1 of T4.2b. integrity-auditor and test-engineer both found that a folder inside a run's own escaped the comparison with the ledger, though the harness hashes subfolders into the run's record. D-0277 says nothing in such a folder can be cited, and that is wrong. Checked on 735eb50's runner in a throwaway lab with the real ./h (scratch): naive played in a subfolder of a run filed as official basestock, the run ended ok, and a claim on an analysis of it was accepted. test-engineer also found that evaluate.py opened a test-family world outside a live run: its --episode mode from a plain shell with no run at all, and the runner itself in the folder of an official run that had already failed, with no new ledger event. Two reasons in the T4.2b package do not hold: a plain shell leaves no cmd in the ledger, and the episode's process can look its run up, because it has HARNESS_RUN_ID. No test world exists, and no ledger run has an episodes.jsonl in a subfolder, so no result is affected.

## Options considered

For the folder: (a) refuse what is not a run's own folder; (b) compare a subfolder with the record of the run that holds it. For the seal: (c) the episode's process makes the runner's comparison when the run declares test or shift worlds; (d) it makes it for every episode; (e) leave it to the reader of cmd

## Decision

(a) and (c). THE RULE. One: a run plays only in its own folder, which lies directly in a results folder with no other results folder above it, whatever the letter case. The ledger must hold a record under that name that has not ended, with the same run ID, kind, declared worlds, campaign and mock flag, outside a mock run the same arm, and for a model arm the same configuration hash. This holds for every arm and kind. Two: without a record only a test plays, in a folder with no results folder anywhere above it, with worlds undeclared, train or dev, and with no live model. Everything else is refused before any episode, a --remote run included. Three: when test or shift worlds are declared, the episode's process makes the comparison of point one again by HARNESS_RUN_ID, the configuration hash aside, before it reads the world. D-0277 stays in force for what it says of --remote runs, T5.5 and storegym. OPEN BY DESIGN: a program that is not evaluate.py can set HARNESS_RUN_KIND and HARNESS_WORLDS and import storegym, and the seal opens. From a command under ./h run exec, cmd shows it, and Q-035 asks Hari whether the harness should refuse it. From a plain shell nothing in the lab notices: no ledger event is written, the guard hook does not look at these two variables, C14 reads only filed runs, C4 reports a new folder directly in the results folder or a changed file of an ended run but not a file added to one, and protocol 4.1's audit lists only runs. What is left is outside the record: the shell's history or the agent's session transcript, if someone reads it.

## Why

(b) would let one run hold several episodes.jsonl files for every later reader to find, and the lead confirms that no planned program calls the runner twice in one run. (d) costs a ./h call for every episode and would refuse the tests that play without a record. (e) sees nothing from a plain shell. One comparison for both processes is one list to keep right. STILL POSSIBLE with evaluate.py itself: while an official run that declares those worlds is live, or if its ./h was killed so that its record never ended, a shell that gives the same run ID, arm and campaign can play an extra episode; HARNESS_HOME can point to another ledger, which the guard refuses to agents; a command can play as a test outside the results folder and copy the files into the run's folder afterwards, which only a reader of cmd can see. A checkout below a folder called results is refused, which fails on the safe side.

## How we would know it was wrong

an episode record is found whose run had ended, or whose kind, worlds, campaign or arm differs from its ledger record; or an episodes.jsonl that evaluate.py wrote is found below a run folder's top level; or evaluate.py plays a test or shift world with no live official run; or a correct run is refused; or a planned program needs two calls of the runner in one run

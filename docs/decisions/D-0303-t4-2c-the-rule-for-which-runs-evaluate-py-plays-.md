# D-0303: T4.2c: the rule for which runs evaluate.py plays, now with the results folder of the lab whose ledger is read, and the whole list of what is still possible (replaces D-0281)

- Date: 2026-12-27T20:07:10Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2c
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0281

## Context

T4.2b passed in round 2 with minors, and T4.2c closes them before evaluate.py is frozen. D-0281 takes any folder called results for a run's place. Checked on that runner in a throwaway lab with the real ./h (scratch): a live official run whose command called the runner a second time, with HARNESS_RUN_DIR at a folder named after the run inside another folder called results, played an extra test-family episode, and the ledger does not list its files (integrity-auditor, T4.2b r2, found by reading). A second gap of the same kind is in no review: where the lab's results folder is itself a link to a folder of another name, every run counted as a test and nothing was compared, so naive played in a run filed as official basestock and the run ended ok. The results folder is no link today, no run of the runner in the ledger moved its folder, and none was official, so no result is affected. D-0281's list of what is still possible leaves out the episode's process started by hand on train and dev worlds (test-engineer, T4.2b r2), and names an extra sealed episode for a shell only, where the run's own command can play one too.

## Options considered

For the lab: (a) take its root from the harness's own code, by running tools/harness.py as a module with runpy, (b) write the harness's rule a second time in evaluate.py, (c) take the checkout the runner's own code is in. For the episode's process on train and dev worlds: (d) name it on the list, (e) compare every episode with the ledger

## Decision

(a) and (d). THE RULE, in full. One: a run plays only in its own folder, which lies directly in the results folder of the lab whose ledger ./h reads. A link counts as the folder it leads to, for the run's folder and for the results folder. The ledger must hold a record under that name that has not ended, with the same run ID, kind, declared worlds, campaign and mock flag, outside a mock run the same arm, and for a model arm the same configuration hash. This holds for every arm and kind. Two: without a record only a test plays, outside that results folder and below no folder called results, whatever the letter case, with worlds undeclared, train or dev, and with no live model. Everything else is refused before any episode, a --remote run included. Three: when test or shift worlds are declared, the episode's process makes the comparison of point one again by HARNESS_RUN_ID, the configuration hash aside, before it reads the world. D-0265's rule that an official run of a model arm starts from the main checkout now compares that lab with the runner's own checkout directly. D-0277 stays in force for what it says of --remote runs, T5.5 and storegym. STILL POSSIBLE, and what would notice it. (i) --episode started by hand on train or dev worlds, or with none declared, is compared with nothing. With the kind set to official it prints naive's static_profit (D-0103), and in a run its output lands in the recorded stdout.log, so an official run filed as heuristic can hold an episode of naive there and stay ok. In a run, cmd shows it, and D-0103's audit searches every recorded file for a static_profit that is not null (ledger note 2369). From a plain shell nothing shows it. (ii) --episode started by hand on a test or shift world plays an extra episode for the run ID, arm and campaign of a live official run that declares those worlds, from that run's own command or from a shell beside it. A run whose ./h was killed counts as live, because its record never ends. cmd shows a command. For a shell there is only the list of runs still running, made before and after each campaign on those worlds (note 2369). (iii) The runner plays as a test outside the results folder, on train and dev worlds, as official too, and a command can bring its files or its printout into the run's folder afterwards. Only a reader of cmd sees that (note 2340). (iv) HARNESS_HOME can point ./h to another ledger, which the guard refuses to agents, and so can git's GIT_DIR, which the guard does not look at. (v) A program that is not evaluate.py can set HARNESS_RUN_KIND and HARNESS_WORLDS and import storegym, and the seal opens. In a command cmd shows it. From a plain shell nothing in the lab does: no ledger event is written, the guard does not look at the two variables, C14 and protocol 4.1's audit read only filed runs, and C4 does not report a file added to an ended run's folder. Q-035 is with Hari.

## Why

(b) is a second copy of a rule that can drift from the first, and the runner must look in the lab that ./h reads. (c) refuses every run started from a git worktree, whose folder and ledger are the main checkout's. (e) costs a ./h call for every episode and refuses the tests that play without a record. COST: about 0.05 s for each start of the runner (scratch), and evaluate.py now uses one name of the harness, ROOT, so a change of it there stops every run at once and turns the tests red. A checkout that itself lies below a folder called results is no longer refused (checked, scratch).

## How we would know it was wrong

an episode record is found whose run had ended, or whose kind, worlds, campaign or arm differs from its ledger record, or evaluate.py is found to have written into a folder named after a run that is not that run's own, or it plays a test or shift world with no live official run, or the runner and ./h read different labs, or a correct run is refused, or a planned program needs two calls of the runner in one run

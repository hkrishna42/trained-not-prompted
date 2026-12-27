# D-0277: T4.2b: the runner compares every arm's run with the ledger's record, worlds and campaign included; a run without a record plays only as a test, so a --remote run of the runner is refused; adds to D-0274

- Date: 2026-12-25T04:51:28Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor T4.2a r3 and the lead's notes under T3.7 and T2.6. The seal in src/storegym/world.py opens on HARNESS_RUN_KIND and HARNESS_WORLDS as the environment gives them. A scratch check on the runner as merged for T4.2a, in a throwaway lab: an official llm-A run filed --worlds dev whose command set HARNESS_WORLDS=test, and a tune run of naive whose command also set HARNESS_RUN_KIND=official, both played a test-family world built by the test kit; C14 passed; the tuning run's record held static_profit, against D-0103. No test world exists. The open question is a run whose folder has no ledger record: the unit tests of tests/runner and experiments/tests, and every --remote run, which the harness enters in the ledger only when it is imported.

## Options considered

(a) without a record only a test plays: a folder that is not in a results/ folder, worlds undeclared, train or dev, and no live model; (b) as (a), but a --remote run may also play train and dev worlds; (c) refuse every run without a record; (d) let them play and compare after the import, in T3.7a

## Decision

(a). WITH A RECORD, for every arm: refused before any episode unless the run ID, the kind, the declared worlds, the campaign and the mock flag are the ledger's, and, outside a mock run, the arm. The configuration's hash stays with the model arms, the only ones whose runner reads it. WITHOUT ONE: refused if the folder lies directly in a results/ folder, or if HARNESS_WORLDS is anything but empty, train or dev, or if the arm would call a live model. What is left is a test in a folder of its own: it opens no sealed world, and nothing in it can be cited, since no ledger run has that folder. FOR --remote: every remote run of experiments/evaluate.py is refused, of any arm and kind, because its folder is in results/ and has no record while it runs. No remote run exists. T3.7 needs no GPU. T5.5 may want one; the runner then needs no change if ./h run exec --remote first leaves its start record where ./h run show finds it on that machine, which is Hari's to change. Until then the small model is served from the rented machine and the runner stays here, or T5.5 waits. STOREGYM: the comparison with src/storegym is made in the runner's process and again in each episode's, whose search path can differ (test-engineer's probe R). A run refused there has made no call, but its result.json names the episode under playing, so by D-0264's rule 5 it is an attempt and a second one needs its note first.

## Why

(b) leaves a way to a citable result: a remote official run on dev worlds whose command changes the kind or the mock flag is imported as official and ok, with nothing having compared the two. (c) would refuse the tests of three authors, which play all kinds without a record, and would gain nothing over (a). (d) finds a look at a test world after it has happened, and no import undoes that. The folder's place decides, not the kind, because a command can change the kind. Comparing the arm for every arm goes one step past T4.2b's list: the once-per-arm limit on test worlds (C14) reads the label, it costs no code, and all five past runs of the runner outside mock runs were filed under the arm they played. NOT COVERED: a program that is not evaluate.py's main(), such as its own --episode mode or a one-line script that sets both variables and imports storegym; the ledger's cmd shows it. A command that moves HARNESS_RUN_DIR out of results/ is a test to the runner and can play train or dev worlds as official there, static_profit included. An official run of another arm from a git worktree is still not refused (T3.7).

## How we would know it was wrong

an episode record exists whose declared_worlds, campaign, arm or kind of run differs from its ledger record; or a run with no ledger record is found among the inputs of a claim; or a correct run is refused; or T5.5 or a GPU evaluation is held up because the remote record cannot be given

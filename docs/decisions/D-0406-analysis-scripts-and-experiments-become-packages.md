# D-0406: analysis, scripts and experiments become packages of their own, so that nothing of the same name in the environment plays in their place

- Date: 2026-12-28T10:19:01Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Finding 1 (major) of test-engineer's second review of T3.5a (event 3874, passed). Our three code folders have no __init__.py. Python then prefers a regular package of the same name from any later place on its path, and the environment's packages are such a place. One planted file, site-packages/experiments/__init__.py, added 1000 to the profit that the runner writes, in all three processes, for kind dev and for the test kit's official runs. The runner's checks, git, the run's record and the three commands of event 3831 showed nothing of it. That is D-0395's own sign of being wrong: Python loads our code from a kind of file that no command names. It takes intent, and no such package lies in the lab's environments (the reviewer looked at eight run environments, .venv and Python's own folder; the lead again at three of them today, 10:20 UTC). What would rest on it first: T2.4's fits on the M5 sales (python -m analysis.calibration.fit), the secret draw and the generator (python -m scripts.draw_secret, scripts.worlds), and every run through the runner.

## Options considered

(a) An __init__.py in each of the three folders, in git: Python then stays with the checkout's package, and its parts are looked for in the checkout only; nobody has to look at anything. (b) A fourth command in the look of event 3831 that lists such names in the environment: it works only if it is called at every run that counts. (c) Name it on the page as open, like the others: an official set has the rerun of a tenth in another environment (protocol 10.8) as a sign, T2.4 and the pilot have none.

## Decision

(a). analysis/__init__.py and scripts/__init__.py come now, as task T2.4c (calibration-analyst, reviewed by test-engineer), with a test that plants such a package behind the checkout; both are on main before the fitting code and the generator are frozen, so before T2.4 reads a sale and before the secret is drawn. experiments/__init__.py comes with T3.5b, as point (6) of D-0400's list, with the reviewer's own test (probe_env_package.py); until then D-0400's stop holds, no run that counts goes through the runner. The look of event 3831 does not grow. tests/ stays as it is: its programs are started by path or by pytest, and no freeze, choice or claim rests on a program started as python -m tests.

## Why

It is the smallest repair, it closes the gap for good, and it costs nothing per run, while a look by hand has now had to grow three times. The reviewer tried it for experiments: Python stays with the checkout's package, experiments/__init__.pyc is shut out too, and the 26 tests of the runner's check pass.

## How we would know it was wrong

A file outside the checkout still plays in place of a module of analysis, scripts or experiments; or a program or a test kit breaks because it had put a second folder of the same name beside ours.

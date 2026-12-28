# D-0395: A compiled file outside __pycache__ that plays in place of our code: who looks for it, when and how

- Date: 2026-12-28T08:52:54Z
- Actor: lead
- Session: S-0445
- Task: T3.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The integrity-auditor's review of T3.5a (r1, major) shows a route that nobody had closed. Python also loads NAME.pyc where a source would lie, and it takes a folder NAME/ that holds only __init__.pyc before NAME.py. A planted experiments/evaluate/__main__.pyc replaced the whole runner, its own check included, and the run ended with exit 0. .gitignore has *.pyc, so git shows nothing and the ledger calls the run clean. The variable of D-0382 has no effect on such files. The same holds for a module at the first level of the checkout, which python -m searches first, and for sitecustomize or a .pth file in the environment. Python writes no such file by itself. On 28 December there was none in the main checkout and none in the environment of T3.5a's four runs (the auditor's search and the lead's).

## Options considered

(a) The auditor looks, at fixed moments. (b) The harness looks at the checkout before every run, and the auditor looks at the environment, which is not git's. (c) A refusal in the runner as well.

## Decision

(b). (1) THE CHECKOUT: the harness patch for Hari's signature lets run exec count as uncommitted code every file that git does not have, ignored or not, that Python could load (.py, .pyc, .so, outside __pycache__), under the code paths or at the first level of the checkout. Such a run is dirty, and an official one is refused. (2) THE ENVIRONMENT, and the checkout until the patch is in force: the integrity-auditor looks, outside the harness and outside the runner, with two commands from the main checkout, E being the folder of the environment that plays. First: git ls-files --others -- src experiments analysis scripts tests ':(top,glob)*.*' ':(top,glob)*/__init__.*' | grep -v __pycache__ | grep -E '\.(py|pyc|so)$' and it prints nothing. Second: find "$E" -type f \( -name '*.pyc' -o -name '*.pth' -o -name '*customize*' -o -path '*/storegym/*' ! -name '*.py' \) ! -path '*/__pycache__/*' and it prints distutils-precedence.pth and _virtualenv.pth, which setuptools and uv put there, and nothing else. (3) WHEN: before the first run and after the last run of T3.3a's pilot; before each run that reads data/raw/m5; at T2.12 and at every freeze of an arm (T3.6, T4.4, T5's arms, T6.2); before the closing note of every block. The auditor's report or note names E, the time and what was printed. (4) WHAT D-0382 GIVES: its variable keeps Python from reading the compiled files that Python itself writes into __pycache__, and no others. Its title says more than that; this point corrects it. The sentence in section 5 of T3.5a-expected.md is corrected by its author. (5) No refusal is added to the runner.

## Why

(a) alone leaves every run between two looks open, although the harness can see the checkout at no cost (0.3 seconds). (c) buys nothing: a replaced runner leaves out its own check, which is how the auditor got in. The environment is outside git, so a program that asks git cannot see into it, and a look at the moments on which a result comes to rest is enough against accidents and makes a hand visible in time. The search was tried on a scratch copy with six planted files: git status showed one of them, the first command all six.

## How we would know it was wrong

A run is found whose checkout or environment held such a file while its record says clean and no look had reported it; or Python loads our code from a kind of file that neither command names.

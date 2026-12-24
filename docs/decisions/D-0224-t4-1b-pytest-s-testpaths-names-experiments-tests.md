# D-0224: T4.1b: pytest's testpaths names experiments/tests (not all of experiments/), and make test runs a bare pytest, so pyproject.toml alone says what is collected; the Makefile line is the lead's to change

- Date: 2026-12-24T20:29:47Z
- Actor: sim-engineer
- Session: S-0445
- Task: T4.1b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

At de55b07 the Makefile's test recipe runs pytest -q tests --ignore=tests/harness, and pyproject.toml has testpaths = ["tests"]. So experiments/tests (T4.1's 120 tests) runs in neither make test nor a bare uv run pytest, while each place's comment said it matched the other. T3.4's acceptance names agents/ppo/train.py with unit tests, a new top-level folder beside experiments/. D-0218 places T3.4's cross-check code at experiments/refdp.py. The guard lets only the lead write the Makefile; sim-engineer may write pyproject.toml. A path given on pytest's command line overrides testpaths, so pyproject.toml alone cannot change what make test collects, except by putting paths in addopts.

## Options considered

Folders: (a) testpaths ["tests", "experiments/tests"]; (b) ["tests", "experiments"]: every test_*.py and *_test.py anywhere under experiments/; (c) the repository root, with ignores for the protected and vendored folders. Makefile: (i) make test runs a bare uv run --locked pytest -q, so testpaths and addopts are the only list; (ii) make test keeps its own list of folders, with experiments/tests added; (iii) the folders go into addopts.

## Decision

(a) and (i). pyproject.toml: testpaths = ["tests", "experiments/tests"], addopts unchanged (--ignore=tests/harness). Its comment says what is collected, and that a new test folder goes into testpaths in the commit that creates it. Makefile (the lead's): the test recipe becomes @uv run --locked pytest -q, and its help comment says so. Collected: every test under tests/ except tests/harness, and every test under experiments/tests. Not collected: a test anywhere else in experiments/ (experiments/sft/, any experiments/<x>/tests), a new top-level folder such as T3.4's agents/, analysis/, scripts/, src/, and tests/harness.

## Why

(i) makes the two agree by construction. The drift that hid 120 tests came from two lists, each claimed to match the other. (ii) keeps two lists. (iii) adds the whole suite to every targeted pytest call, the break drivers included, which run pytest on chosen files. (a) over (b): experiments/ holds modules run as python -m experiments.<module>, and in this lab 'test' also names the sealed test worlds. So a module there named test_*.py or *_test.py that is not a pytest file is plausible, and collecting it would import it and run its top-level code. experiments/tests exists only for tests. The cost of (a): a test put elsewhere is silently left out, the fault this task fixes. The commit-time rule in the comment and the reviewer's --collect-only check carry that cost. (b) would cover it only in part anyway, since T3.4's tests go under agents/, beside experiments/. (c) would collect vendored tests under .claude/ and needs a long list of ignores. Collecting both folders in one session changes no outcome. Scratch, at de55b07 with this pyproject.toml: 517 ids, the union of tests/'s 397 and experiments/tests' 120; per test, the same outcome as each folder run alone.

## How we would know it was wrong

A test file merges outside the testpaths folders and make test does not collect it (for example T3.4's agents/ppo tests, or a T3.3 test beside experiments/): then the commit-time rule is not enough, and (b), a wider list or a collection check is needed. Or make test and a bare uv run pytest collect different ids after the Makefile line lands. Or collecting the folders in one session changes any test's outcome.

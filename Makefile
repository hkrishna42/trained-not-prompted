# Project targets. Agents extend this file as the code appears (T0.3 onward).
include harness.mk

.PHONY: check test lint data reproduce-tier1 paper test-harness-pinned
check: lint test h-check   ## everything that must pass before a commit is called done

test-harness-pinned: ## the harness self-tests on the Python ./h runs on (3.12.13; Q-016, Q-017). make test-harness uses system python3
	py=$$(uv python find --system 3.12.13) && $$py tests/harness/test_harness.py && $$py tests/harness/test_plan_walk.py

lint:            ## ruff over the whole repo; protected and vendored paths are excluded in pyproject.toml (D-0001)
	uv run --locked ruff check .

test:            ## every project test folder; pytest exit 5 ("no tests collected") is the only non-zero code let through
	@uv run --locked pytest -q tests --ignore=tests/harness; s=$$?; [ $$s -eq 5 ] && echo "test: no project tests yet" && exit 0; exit $$s

data:            ## T2.1 fills this in: fetch the public data set and verify it against the manifest
	@echo "data: defined in T2.1" && ./h data verify

reproduce-tier1: ## T3.7/T7.7 fill this in: regenerate every CPU table and figure from a clean clone
	@echo "reproduce-tier1: defined in T3.7"

paper:           ## T7.3 fills this in: build paper/main.pdf
	@echo "paper: defined in T7.3"

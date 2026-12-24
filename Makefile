# Project targets. Agents extend this file as the code appears (T0.3 onward).
include harness.mk

# storegym is installed non-editable: on this machine the installed .pth files get the hidden flag and
# Python 3.12 skips them, so an editable install never imports (D-0147). uv rebuilds it on a source edit.
export UV_NO_EDITABLE := 1

.PHONY: check test lint data reproduce-tier1 paper test-harness-pinned
check: lint test h-check   ## everything that must pass before a commit is called done

test-harness-pinned: ## the harness self-tests on the Python ./h runs on (3.12.13; Q-016, Q-017). make test-harness uses system python3
	py=$$(uv python find --system 3.12.13) && $$py tests/harness/test_harness.py && $$py tests/harness/test_plan_walk.py

lint:            ## ruff over the whole repo; protected and vendored paths are excluded in pyproject.toml (D-0001)
	uv run --locked ruff check .

test:            ## a bare pytest: the folders pyproject.toml's testpaths names (D-0224); any non-zero pytest exit fails (the exit-5 mapping went with T2.2's tests, D-0004)
	@uv run --locked pytest -q

data:            ## fetch M5 with your own Kaggle account (accept the competition rules first; token in ~/.kaggle) and verify it against the manifest (T2.1, D-0150)
	uvx --from kaggle==2.2.6 kaggle competitions download m5-forecasting-accuracy -p data/raw/m5
	unzip -n data/raw/m5/m5-forecasting-accuracy.zip -d data/raw/m5
	./h data verify

reproduce-tier1: ## T3.7/T7.7 fill this in: regenerate every CPU table and figure from a clean clone
	@echo "reproduce-tier1: defined in T3.7"

paper:           ## T7.3 fills this in: build paper/main.pdf
	@echo "paper: defined in T7.3"

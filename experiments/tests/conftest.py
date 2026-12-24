"""experiments/ runs from the repository root (python -m experiments.<module>); the root goes on sys.path so
that a bare `pytest experiments/tests` imports it too. T2.8's tests also reuse the simulator tests' kit
(tests/sim/simkit.py) and its no-peek helpers, so tests/sim goes on the path as well, with the same Hypothesis
settings as tests/sim (derandomised, no database). tests/ is test-engineer's folder; `make test` does not
collect these, so run `uv run pytest experiments/tests`."""
import os
import sys
from pathlib import Path

from hypothesis import HealthCheck, settings

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim")]

_common = {"derandomize": True, "deadline": None, "database": None,
           "suppress_health_check": [HealthCheck.too_slow, HealthCheck.data_too_large]}
settings.register_profile("lab", max_examples=40, **_common)
settings.register_profile("deep", max_examples=400, **_common)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "lab"))

"""T2.8's own tests (baseline-engineer): the reference arms and the runner's episode summary. They live
here because tests/ is test-engineer's folder; `make test` does not collect them, so run
`uv run pytest experiments/tests`. They reuse the simulator tests' kit (tests/sim/simkit.py) and its
no-peek helpers, with the same Hypothesis settings as tests/sim (derandomised, no database)."""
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

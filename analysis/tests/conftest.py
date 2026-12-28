"""analysis/ runs from the repository root (python -m analysis.<module>); the root goes on sys.path so that a bare
`pytest analysis/tests` imports it too, and tests/sim for one check of the runner's format. Hypothesis has the settings
of tests/sim (derandomised, no database). `make test` does not collect these until pyproject's testpaths names the
folder (D-0224), so run `uv run pytest analysis/tests`."""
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

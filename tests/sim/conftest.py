"""Hypothesis settings for the simulator tests (T2.2).

derandomize: the same examples on every run, so a registered run is reproducible and a red test stays
red. database=None: nothing is written into the repository. `deep` is for the red-team and for
reviewers who want more examples: HYPOTHESIS_PROFILE=deep.
"""
import os

from hypothesis import HealthCheck, settings

_common = {"derandomize": True, "deadline": None, "database": None,
           "suppress_health_check": [HealthCheck.too_slow, HealthCheck.data_too_large]}
settings.register_profile("lab", max_examples=40, **_common)
settings.register_profile("deep", max_examples=400, **_common)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "lab"))

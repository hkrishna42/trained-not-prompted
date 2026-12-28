"""Probe 5b: spellings that reach a simulator object and that storegym.check_arm_source lets through today."""
import storegym
for src in ('import inspect; inspect.getargvalues(inspect.stack()[1].frame).locals["env"]', 'getattr(f, "__clo" "sure__")', 'getattr(f, "f_lo" + "cals")',
            'import storegym.env as e; e.quantile = g', 'np.random.default_rng = g', 'import sys; sys.settrace(g)', 'import sys; sys.modules["storegym.env"]',
            'import gc; getattr(gc, "get_" "objects")()', 'np.random.SeedSequence([key, seed, demand])', 'open("/some/world.json")'):
    print("passes " if not storegym.check_arm_source("pac", src) else "refused", src)

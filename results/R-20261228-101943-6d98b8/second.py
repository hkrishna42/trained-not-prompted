"""Scratch, SIMULATED sales only (prof-stats, event 3876): does the count's second part, with its fit, go through on the set that stopped the
first count? It says only that: no size, difference or verdict is printed or kept."""
import json
import os
import shutil

from analysis.realism import rates

KIND, OLD_SEED = "zinb", 20271022

if __name__ == "__main__":
    shutil.copy(__file__, os.environ["HARNESS_RUN_DIR"])  # the run's record holds this script
    config = json.loads(rates.CONFIG.read_text())
    second = rates.second_part(rates.first_part(KIND, OLD_SEED, config), config)
    print(f"{KIND} {OLD_SEED}: both parts of the count went through,", "but the fit did not converge" if "failed" in second else "and the fit converged")

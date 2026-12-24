"""T2.3 review probes (test-engineer), storegym at 1a78b8f via the clean checkout's venv.
(a) zero-share transform: for how many pi in a grid does one of the top 64 shock cells map to q == 1.0,
    and what demand does quantile() then return. (b) nbinom.ppf time at small k at the top cell."""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from storegym.env import quantile

out = Path(os.environ["HARNESS_RUN_DIR"])
top = (np.arange(2**52 - 64, 2**52, dtype=np.int64) + 0.5) / 2.0**52
pis = np.linspace(1e-6, 1 - 1e-6, 20001)
q = np.clip((top[None, :] - pis[:, None]) / (1.0 - pis[:, None]), 0.0, 1.0)
cells = (q >= 1.0).sum(axis=1)
first = float(pis[np.argmax(cells > 0)])
d = quantile(top[-1:], np.array([3.0]), np.array([2.0]), np.array([first]))
m = {"pi_grid": len(pis), "share_pi_with_a_top_cell_at_q1": float((cells > 0).mean()),
     "max_cells_at_q1": int(cells.max()), "example_pi": first, "demand_at_top_cell_example_pi": float(d[0])}

CODE = ("import time,sys; from scipy.stats import nbinom; k,lam=float(sys.argv[1]),float(sys.argv[2]); "
        "u=(2**52-0.5)/2.0**52; t=time.perf_counter(); x=nbinom.ppf(u,k,k/(k+lam)); print(x, time.perf_counter()-t)")
for k in ("1e-3", "1e-6", "1e-9"):
    for lam in ("1", "160"):
        try:
            r = subprocess.run([sys.executable, "-c", CODE, k, lam], capture_output=True, text=True, timeout=60)
            x, s = r.stdout.split()
            m[f"ppf_k{k}_lam{lam}"] = {"value": float(x), "seconds": float(s)}
        except subprocess.TimeoutExpired:
            m[f"ppf_k{k}_lam{lam}"] = {"value": None, "seconds": ">60 (timed out)"}
        print(k, lam, m[f"ppf_k{k}_lam{lam}"], flush=True)
(out / "result.json").write_text(json.dumps({"metrics": m}, indent=1) + "\n")
print(json.dumps(m, indent=1))

"""What it costs to have each day on the drive itself and not only with it (T3.5b, round 2; D-0539). Not a test module. Run under ./h run exec:

    uv run --locked --no-editable python experiments/tests/cost_flush_t35b.py

It adds 180 lines, the days of an episode, to a file in the run's folder, as the runner does, and times each flush: with os.fsync alone, as before
round 2, and with the runner's to_drive(). A line has 400 bytes, a day of 50 items, or 20,000, a long line of the call log. Three rounds, the two
flushes in turn. The times are this computer's and are for planning only."""
import json
import os
import time
from pathlib import Path

import numpy as np

from experiments.evaluate import to_drive

DAYS, ROUNDS = 180, 3
folder, times = Path(os.environ["HARNESS_RUN_DIR"]), {}
for turn in range(ROUNDS):
    for size in (400, 20_000):
        for name, flush in (("fsync", lambda f: os.fsync(f.fileno())), ("to_drive", to_drive)):
            path = folder / f"{name}_{size}_{turn}.jsonl"
            with open(path, "x") as f:
                for _ in range(DAYS):
                    print("x" * (size - 1), file=f, flush=True)
                    start = time.perf_counter()
                    flush(f)
                    times.setdefault(f"{name}_{size}", []).append(1000 * (time.perf_counter() - start))
            path.unlink()
metrics = {f"{name}_{what}": value for name, x in times.items() for what, value in (
    ("median_ms", float(np.median(x))), ("p95_ms", float(np.quantile(x, 0.95))), ("max_ms", max(x)), ("episode_s", sum(x) / ROUNDS / 1000))}
(folder / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
print(json.dumps(metrics, indent=1))

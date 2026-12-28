"""Scratch, SIMULATED sales only (D-0405, point 4): the count's own main(), on the seeds of the count that stopped, up to its first fit.

It says for each set whether it goes through, how many of its 50 items protocol 3.4 leaves out and how few items stand behind any row
that needs five. main() then makes its own checks: the same rows in all sets of a kind, the number of marks, a size for every fault in
enough sets. No size, no difference and no verdict is printed.  python trial.py <empty scratch folder> <processes>"""
import json
import os
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from analysis.realism import rates

OLD = {"nb": 20270001, "zinb": 20271001, "edges": 20272001}
real = rates.first_part


def first_part(kind, seed, config):
    made, make = [], rates.make
    rates.make = lambda *a: made.append(make(*a)) or made[-1]
    try:
        x = real(kind, seed, config)
    finally:
        rates.make = make
    m = made[0]
    behind = [len(np.unique(m.record.item[mine])) for rows in rates.groups_of(m, m.sources).values() for mine in rows.values()]
    needed = sum(config["sets"]["common"]["items"].values())
    return x | {"left_out": needed - len(m.sales.panel.items), "fewest": min(n for n in behind if n)}


def stop(first, config):
    raise RuntimeError("the trial ends here, before the first fit")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir()
    config = json.loads(rates.CONFIG.read_text())
    assert config["first_seed"] == {k: x + 3000 for k, x in OLD.items()}
    sets = {"sets_of_each_kind": int(sys.argv[3])} if len(sys.argv) > 3 else {}  # fewer, to try this script
    (folder / "rates.json").write_text(json.dumps(config | {"first_seed": OLD} | sets))
    shutil.copy(__file__, os.environ["HARNESS_RUN_DIR"])  # the run's record holds this script
    rates.CONFIG, rates.recovery.last_commit = folder / "rates.json", lambda path: "the trial's own copy, with the old seeds"
    rates.KINDS = ("zinb", "edges", "nb")  # the first two are the ones that the stopped count never reached
    seen = []
    rates.first_part, rates.second_part = first_part, stop
    went = rates.fit.workers

    @contextmanager
    def workers(jobs):
        with went(jobs) as go:
            def listed(f, *args):
                for x in go(f, *args):
                    seen.append(x)
                    yield x
            yield listed
    rates.fit.workers = workers
    try:
        rates.main(["--workers", sys.argv[2]])
    except RuntimeError as e:
        assert str(e) == "the trial ends here, before the first fit", e
        print("main() came to its first fit: the rows, the marks and the sizes passed its checks")
    for kind in rates.KINDS:
        mine = [x for x in seen if x["kind"] == kind]
        print(kind, len(mine), "sets went through; items left out, by number of sets:", {n: sum(x["left_out"] == n for x in mine) for n in sorted({x["left_out"] for x in mine})},
              "| fewest items behind a row:", min(x["fewest"] for x in mine))

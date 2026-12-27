"""One run of T2.4's program on simulated sales, for the tests that look at what it wrote: the 'small' set with more items
and with what D-0304 asks the fit to handle (calkit.CHANGES)."""
import json
from pathlib import Path

import calkit
import numpy as np

from analysis.calibration import fit, m5, rules, simulate

OPERATING = Path(__file__).resolve().parents[2] / "configs" / "params" / "operating_t25.json"
T, LAST_DEV = 980, 592  # protocol 3.3 at T = 980, by hand


def hide(folder, split):
    """Put '?' where the run may not look: every day of the reserve store, and every day after the last dev day in
    the train-and-dev stores. Code that parsed one of them would stop (protocol 3.5, L1, L2, L4)."""
    path = folder / "sales_train_evaluation.csv"
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines[1:], 1):
        cells = line.split(",")
        if cells[4] == split["reserve"]:
            cells[6:] = ["?"] * len(cells[6:])
        elif cells[4] in split["train_dev"]:
            cells[6 + LAST_DEV:] = ["?"] * len(cells[6 + LAST_DEV:])
        lines[i] = ",".join(cells)
    path.write_text("\n".join(lines) + "\n")


class Done:
    """What the run wrote, and the simulated files as the tests read them on their own."""

    def __init__(self, base):
        s = {**simulate.load_set("small"), **calkit.CHANGES, "items": {"FOODS_1": 24, "FOODS_2": 22, "OTHER_1": 1}}
        simulate.generate("small, with changes", s, base / "files")
        self.folder, self.out = base / "files", base / "out"
        self.files = m5.Files(self.folder, simulated=True)
        self.split = m5.split_stores(self.files.states)
        hide(self.folder, self.split)
        fit.run(self.folder, OPERATING, self.out, simulated=True, jobs=1)
        read = lambda name: json.loads((self.out / name).read_text())
        self.result, self.parameters, self.estimates = read("result.json"), read("parameters.json"), read("estimates.json")
        self.test_stores, self.fitted = read("test_store_parameters.json"), self.parameters["fitted"]
        self.skus = self.fitted["skus"]
        self.items = [x["item"] for x in self.skus]
        self.dept = np.array([x["dept"] for x in self.skus])
        self.week = self.files.week_of_day

    def prices(self, stores):
        """(price, reference price) in cents by item, store and day, on days 1 to T."""
        cents = self.files.prices(self.items, stores)
        return tuple(a[:, :, self.week[:T]] for a in (cents, rules.reference_price(cents)))

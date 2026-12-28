"""The constructed campaign of T3.7e: episodes made of six products (docs/review_responses/T3.7e-expected.md, section 1). Every run of
constructed.py's laboratory gets that section's profits by SKU, recorded days that earn exactly them, its lines of by_sku.jsonl and its world
file. Nothing here is a result, and every file carries the key `constructed`."""
import json

import constructed as C
import numpy as np
from campaigns import BY_CLASS

from analysis import confirm as A
from analysis import describe
from analysis import records as R

LAB, W1, W2 = C.Lab, *C.WORLDS  # LAB: the class itself, since a Shop puts its own in its place
D1, D2 = "D1-1", "D2-1"
DEV_SEEDS = (1000, 1001, 1002, 1003)
FIVE = ("naive", "oracle", "hindsight", "heuristic", "pto")
SOURCES = ("data", "data", "weak", "weak", "edge_inelastic", "wrong_sign")
NAIVE, HEURISTIC, MODEL = np.array([-10.0, 20, 0, 10, 5, 5]), np.array([20.0, 40, 10, 25, 10, 25]), np.array([10.0, 30, 5, 15, 8, 12])
LOST = {"naive": 4, "oracle": 1, "oracle-list": 1, "ppo": 2, "heuristic": 3, "pto": 3}  # units for each SKU
LEFT = {"naive": 4, "oracle": 2, "oracle-list": 2, "ppo": 6, "heuristic": 1, "pto": 1}
GAIN = (4, 6, 0, 2, 8, 0)
AWARE = "age-aware-z1.0:+0.5-g{}"
KINDS = {1: (AWARE.format(1), "exact", "restricted", AWARE.format(0), "exact", "age-blind-3"),
         3: (AWARE.format(0), "exact", "exact", AWARE.format(1), "exact", "restricted")}
LATE = (AWARE.format(1), "base-stock-7", "exact", AWARE.format(0), "exact", "base-stock-10")  # at every level of the lead time


def size(u):
    return 1 if u <= 4 else 3


def values(arm, u, k=0, j=0):
    """An episode's profit by SKU: pair u = 1 to 8, training seed 100 + k, level j of the lead time."""
    m = size(u)
    oracle = NAIVE + [60, 40 if m == 1 else 240, 20, 30, 10, 40 * (1 + j)]
    return {"naive": NAIVE, "oracle": oracle, "bound": oracle + 10, "hindsight": oracle + 5, "heuristic": HEURISTIC,
            "oracle-list": oracle - [20, 10, 5, 40 if u == 1 else 0, -5, 10],
            "ppo": HEURISTIC + [15, (10 + 2 * u) * m - 15 + k - 4.5 - 6 * j * m, j - u, 0, u - 4.5, 0],
            "pto": HEURISTIC + [-10, 0, 2, 0, 0, -4], "llm-A": MODEL, "llm-B": MODEL + [0, 0, 3, 5 + u, 0, 0], "sft-small": HEURISTIC, "sft-base": MODEL}[arm] + 0.0


def days(profit, lost, left):
    """Three days at list price 2.00 and unit cost 1.00 that earn these profits: units sold, or units written off for a loss."""
    a = {name: np.zeros((3, len(profit))) for name in ("order_placed", "sales", "lost", "spoiled", "on_hand_end")}
    a["sales"][0], a["spoiled"][1], a["lost"][1], a["on_hand_end"][2] = np.maximum(profit, 0), np.maximum(-profit, 0), lost, left
    return a | {"price_index": np.full((3, len(profit)), 5), "price": np.full((3, len(profit)), 2.0)}


def world(name, family, m, **moved):
    """A world file. m tells which of the two worlds' dispersions it has. moved: fields that it has otherwise, of the store or by SKU."""
    w = {"constructed": True, "world_id": name, "family": family, "base_world_id": None, "N": 6, "T": 3, "holding_rate": 0.0, "order_fee": 0.0,
            "disposal_rate": 0.0, "lost_sale_penalty": 0.0, "terminal_value": 1.0, "pricing_regime": "free", "shift": None, "variants": [],
            "skus": {"list_price": [2.0] * 6, "unit_cost": [1.0] * 6, "lead_time": [1] * 6, "shelf_life": [3, 0, 5, 6, 14, 9],
                     "dispersion": [0.5, 0.4, 0.51 if m == 1 else 2.0, 0.3, 3.0, 0.2], "zero_share": [0.0, 0.0, 0.0 if m == 1 else 0.6, 0.0, 0.0, 0.0],
                     "source": list(SOURCES)}}
    for field, value in moved.items():
        (w["skus"] if field in w["skus"] else w)[field] = value
    return w


def quality():
    """T3.3's quality.json, section 4: for each problem its shelf life, the kind of plan, and by seed the exact pricing share and the planner's own.
    None: the exact method did not solve it, S3 with free prices and S7 at list prices. A gap of zero has no share."""
    problems = {"S1-mu1.0": (1, "exact", (0.30, 0.25), (0.30, 0.25), (0.36, 0.31)), "S2-mu1.0": (2, "exact", (0.10, 0.20), (0.20, 0.20), (0.15, 0.20)),
                "S3-mu2.5": (3, "restricted", (0.50, 0.40), None, None), "S5-mu6.0": (5, "exact", (None, None), (0.24, 0.20), (0.18, 0.14)),
                "S7-mu6.0": (7, "restricted", None, None, None)}
    return [{"constructed": True, "instance": name, "seed": seed, "S": life, "method_free": kind, "method_list": "exact",
             "exact_free": 100.0 if cell or life == 7 else None, "exact_list": 90.0 if cell or life == 3 else None, **({"ps_exact": cell[0], "ps_planner": cell[1]} if cell else {})}
            for name, (life, kind, *cells) in problems.items() for seed, cell in enumerate(cells)]


def twenty():
    """The rows of pto's 20 cases, section 7: a row with the optimum alone, then the comparison."""
    ratio = {n: 1.0 for n in range(1, 21)} | {1: 0.91, 2: 0.89, 18: 0.87, 19: 0.97, 20: 0.99, 9: None}
    return [row for n, r in ratio.items() for row in (
        {"constructed": True, "section": "new", "case": n, "settings": {}, "agrees": True},
        {"constructed": True, "section": "new", "case": n, "settings": {}, "optimum": 10.0, "arm": {"profit": 10.0}, "ratio": r, "gap": 0.0})]


def shelf(rows):
    return "".join(json.dumps(r) + "\n" for r in rows)


class Shop:
    """The laboratory with its world files. A test changes `add` before it plays:
    {(arm, or "bound", pair u, SKU) or (..., level of the lead time) or (..., pricing regime): what the item earns more}; `units`: {(arm, u): (units more lost,
    units more left at the end)}, all on SKU 0; and `prices`: {(arm, training seed, u, SKU): the price indices of its three days}, with the price itself at list
    all the same, so that no profit moves. A second version of an arm is named by what stands after the arm: "heuristic, attempt 0". `plans`: {(arm, pair u or a
    world's ID): the names of its six plans}, in the place of section 1's."""

    def __init__(self, root, monkeypatch, worlds=None):
        """worlds: {a test world's ID: the fields that its file has otherwise, and with it the files of its twin and of its shifts}."""
        self.fields = worlds or {}
        self.root, self.add, self.units, self.prices, self.plans, self.sha, self.first, self.lab, self.version = root, {}, {}, {}, {}, {}, {}, None, ""
        shop = self

        class Lab(LAB):
            def run(self, arm, name=W1, seeds=C.SEEDS, *, change=None, days=None, version="", **more):
                shop.version = version

                def fill(records, skus):
                    for r, line in zip(records, skus, strict=True):
                        shop.fill(r, line)
                    if change:
                        change(records, skus)
                return super().run(arm, name, seeds, change=fill, days=days or shop.days, **more)

        for w, first in ((W1, 1), (W2, 5)):
            self.file(w, "test", first)
        frozen = {C.path_of(w): self.sha[w] for w in C.WORLDS}
        for name, value in {"Lab": Lab, "bytes_of": self.sha.__getitem__, "FROZEN": frozen,
                            "TREE": C.sha("".join(f"{path}\0{digest}\n" for path, digest in sorted(frozen.items())).encode())}.items():
            monkeypatch.setattr(C, name, value)
        monkeypatch.setattr(R, "ROOT", root)
        monkeypatch.setattr(A, "TEST_WORLDS", 2)
        monkeypatch.setattr(A, "TEST_SEEDS", 4)
        monkeypatch.setattr(describe, "DEV_WORLDS", 2)
        monkeypatch.setattr(describe, "DEV_SEEDS", 4)
        monkeypatch.setitem(A.ALPHA, "H4", 0.025)  # eight pairs cannot reject at 0.025/9

    def file(self, name, family, first, j=0, path=None, **moved):
        """Writes a world file. first: its seed 0 is pair u = first. j: its level of the lead time."""
        file = self.root / (path or C.path_of(name, family))
        file.parent.mkdir(parents=True, exist_ok=True)
        moved = self.fields.get(moved.get("base_world_id", name), {}) | moved
        file.write_text(json.dumps(world(name, family, size(first), **moved)))
        self.sha[name], self.first[name] = R.sha(file), (first, j)
        return file

    def by_sku(self, arm, r):
        first, j = self.first[r["world_id"]]
        u = first + r["eval_seed"] % 1000
        v = values(arm, u, (r["train_seed"] or 100) - 100, j)
        for i in range(6):
            keys = {(arm, u, i), (arm + self.version, u, i), (arm, u, i, j), (arm, u, i, r["pricing_regime"])}
            v[i] += sum(self.add.get(key, 0) for key in keys)
        return u, j, v

    def fill(self, r, line):
        arm, own = r["arm"], self.by_sku(r["arm"], r)
        u, j, v = own
        bound = self.by_sku("bound", r)[2]
        r |= {"profit": float(v.sum()), "days_run": 3, "sku_days": 18, "hindsight_bound": float(bound.sum()) if arm == "hindsight" else None}
        plans = self.plans.get((arm, r["world_id"])) or self.plans.get((arm, u)) or (["exact"] * 6 if arm == "oracle-list" else LATE if j else KINDS[size(u)])
        line |= {"profit_by_sku": v.tolist(), "reference_report":
                 {"bound": float(bound.sum()), "skus": [{"bound": float(b), "status": 0, "method": "dp"} for b in bound]} if arm == "hindsight" else
                 {"replans": int(arm == "oracle" and u <= 4), "skus": [{"method": m} for m in plans]} if arm in ("oracle", "oracle-list") else None,
                 "static_profit": [[None, None, 98.0, 99.0, 100.0 + g, 100.0, 99.0, None] for g in GAIN] if arm == "naive" else None}

    def days(self, r):
        u, _, v = self.by_sku(r["arm"], r)
        lost, left = (np.array([units.get(r["arm"], 0) + more, *[units.get(r["arm"], 0)] * 5], float)
                      for units, more in zip((LOST, LEFT), self.units.get((r["arm"], u), (0, 0)), strict=True))
        played = days(v, lost, left)
        for i in range(6):
            played["price_index"][:, i] = self.prices.get((r["arm"], r["train_seed"], u, i), 5)
        return played

    # -- campaigns -----------------------------------------------------------------------------------------------------
    def repeat(self, name, text, exit=0):
        """An official run of campaign calibration-v1 (X8) that writes one file. Its ID."""
        lab = self.lab
        rid = f"R-{lab.now:%Y%m%d-%H%M%S}-{len(lab.events):06x}"
        lab.event("run_start", "run-operator", {"run_id": rid, "arm": "check", "kind": "official", "worlds": None, "campaign": "calibration-v1", "cmd": [],
                                                "inputs": [], "freezes": {}, "config_sha": None})
        file = lab.runs / rid / name
        file.parent.mkdir()
        file.write_text(text)
        lab.event("run_end", "run-operator", {"run_id": rid, "exit": exit, "seconds": 1.0, "files": {name: {"sha": R.sha(file), "bytes": file.stat().st_size}}})
        return rid

    def play(self, *, study=None, pilot=False, versions=False, dev=False, s8=False, later=None, close=(1, 3), listed=None, **more):
        """Section 1's campaign: blocks 1 and 3 with oracle-list on both worlds; `study` {family: its levels}, block 4; `pilot`, with two `versions` of the
        heuristic; `dev`, S7's runs of dev-v1 without a reference arm; `s8`, with the integrity-auditor's second count of its held-input days."""
        arms = [*((a, None) for a in FIVE), *(("ppo", k) for k in C.PPO)]
        self.add |= {("heuristic, attempt 0", u, 1): -10 for u in range(1, 9)} | {("ppo", u, 0, "constrained"): -6 for u in range(1, 9)}
        shifted = [(w, f, i, f"{w}.{f}.up{i}") for f, levels in (study or {}).items() for i, _ in enumerate(levels, 1) for w in C.WORLDS]

        def on_the_list(lab):
            for w in C.WORLDS if s8 else ():
                twin = {"base_world_id": w, "pricing_regime": "constrained"}
                self.file(f"{w}.constrained", "test", self.first[w][0], **twin)
                for arm, k in arms:
                    lab.line(1, arm, f"{w}.constrained", C.SEEDS, campaign="tier1-v1", tseed=k, **twin)
            C.lists(lab, arms=(*FIVE, "oracle-list"))
            for w, f, i, name in shifted:
                value = study[f][i - 1]
                self.file(name, "shift", self.first[w][0], i if f == "d_L" else 0, base_world_id=w, shift={"factor": f, "value": value})
                for arm, k in arms:
                    lab.line(4, arm, name, C.SEEDS, campaign="shift-v1", tseed=k, family="shift", base_world_id=w, shift_family=f, shift_level=value)
            if shifted:
                lab.write_list(4)
                lab.cut(*(f"{f} up" for f in study))
                d = lab.decision("The levels of each family-direction and the number of shift seeds (8.2, 8.7).")
                lab.config["counts"] = {"levels": [{f"{f} up": len(levels) for f, levels in study.items()}, d], "shift_seeds": [4, d]}
            if listed:
                listed(lab)

        def after(lab):
            for w in C.WORLDS:
                (more.get("swap") or {}).get(("oracle-list", w), lambda lab, w=w: lab.run("oracle-list", w))(lab)
            for w in C.WORLDS if s8 else ():
                for arm, k in arms:
                    run = lab.run(arm, f"{w}.constrained", tseed=k, change=on_held_inputs if arm == "ppo" else None)
                    counted.extend([run["run_id"]] if arm == "ppo" else [])
            for w, first in ((D1, 1), (D2, 5)) if pilot or dev else ():
                path = f"worlds/open/dev/{w}.json"
                self.file(w, "dev", first, path=path)
                lab.moved[w] = dict(C.PLAIN)
                on_dev = {"declared": "dev", "family": "dev", "path": path}
                for arm in (*FIVE[:4], "oracle-list") if pilot else ():
                    frozen = {"freezes": {"arm:heuristic": "tree-heuristic-5"}} if versions and arm == "heuristic" else {}
                    lab.run(arm, w, DEV_SEEDS, campaign="pilot-v1", change=by_class, **on_dev, **frozen)
                if versions:
                    lab.run("heuristic", w, DEV_SEEDS, campaign="pilot-v1", change=by_class, version=", attempt 0", freezes={"arm:heuristic": "tree-heuristic-0"}, **on_dev)
                for arm, k in (("heuristic", None), ("pto", None), *(("ppo", k) for k in (0, *C.PPO))) if dev else ():
                    lab.run(arm, w, DEV_SEEDS, campaign="dev-v1", tseed=k, version=", training seed 0" if k == 0 else "",
                            freezes={f"arm:{x}": f"tree-{x}" for x in (arm, "naive", "oracle", "hindsight")}, **on_dev)
            if versions:
                told = {"heuristic": {"heuristic": "tree-heuristic-5", "heuristic, attempt 0": "tree-heuristic-0"}}
                lab.config["versions"] = {"pilot-v1": [told, lab.decision("The two versions of the heuristic in pilot-v1.")]}
            for _, _, _, name in shifted:
                for arm, k in arms:
                    if later is None or not later(lab, arm, name, k):
                        lab.run(arm, name, C.SEEDS, campaign="shift-v1", declared="shift", family="shift", tseed=k)
            if later and not shifted:
                later(lab)

        def on_held_inputs(records, skus):
            for r in records:
                r["held_input_days"] = r["days_run"]

        def by_class(records, skus):
            for r in records:
                r.update(BY_CLASS)

        counted = []
        lab = self.lab = C.base(self.root, listed=on_the_list, later=after, close=(*close, 4) if study else close, **more)
        self.counted = counted
        if s8:
            self.count_again()
        lab.config |= {"exact_pricing_share": self.repeat("quality.json", json.dumps(quality())), "pto_cases": self.repeat("rows.jsonl", shelf(twenty()))}
        return lab

    def count_again(self):
        """The integrity-auditor's second count of the held-input days of S8's episodes, a note that has to be younger than the block's closing note."""
        note = self.lab.note(f"ppo's held-input days, counted again, agree in {', '.join(self.counted)}.", "integrity-auditor")
        self.lab.config["recount"] = {"S8": note["seq"]}

    def checked(self, families=("H2", "H1"), asked=(), **config):
        """The checked records. asked: blocks read beside those of the families. config: keys of the configuration that this call has and the campaign has not."""
        return R.check(R.load(self.lab.ledger, self.lab.runs, self.lab.save() | config, constructed=True), sorted({*A.blocks(families), *asked}))

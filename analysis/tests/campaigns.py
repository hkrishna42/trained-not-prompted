"""The constructed campaigns of docs/review_responses/T3.7d-expected.md, made with the kit in constructed.py: section 1's, with the parts that a test
asks for. Every value was chosen by hand on that page, and nothing here is a result."""
import json
from types import SimpleNamespace

import constructed as C
from test_results import shifted

from analysis import confirm as A
from analysis import records as R

W1, W2 = C.WORLDS
PAIRS = [(w, s) for w in C.WORLDS for s in C.SEEDS]
DEV, DEV_SEEDS = ("D1-100-1", "D2-100-1"), (1000, 1001)  # two dev worlds with two seeds stand for the evaluator's six with five
DEV_PAIRS = [(w, s) for w in DEV for s in DEV_SEEDS]
CLASSICAL = [(arm, None) for arm in ("naive", "oracle", "hindsight", "heuristic", "pto")]
ARMS = [*CLASSICAL, *(("ppo", k) for k in C.PPO)]
FIELDS = {"on_hand": {"clipped": 90, "input_days": 9000}, "sales_hist": {"clipped": 0, "input_days": 63000}}
OPERATIONS = {"demand_units": 1000, "sales_units": 900, "sku_days": 9000, "stockout_sku_days": 450, "received_units": 1000, "spoiled_units": 50,
              "price_change_sku_days": 900}


def put(**fields):
    """A change of a run's records. A field is a value, or a function of the pair's place among its campaign's pairs and of the training seed."""
    def change(records, skus):
        for r in records:
            pair = r["base_world_id"] or r["world_id"], r["eval_seed"]
            at = (PAIRS if pair in PAIRS else DEV_PAIRS).index(pair), r["train_seed"]
            r.update({name: v(*at) if callable(v) else v for name, v in fields.items()})
    return change


def light(arms, pairs=PAIRS, **config):
    """Checked records without a ledger. arms: {arm: its profit, or its fields; each a value or a function of (the pair's place, the training seed)}.
    A profit of None is an episode that is missing. naive has 100, oracle 200 and the bound 250 unless given."""
    records, missing = {}, {}
    for arm, given in ({"naive": 100.0, "oracle": 200.0, "hindsight": {"profit": 240.0, "hindsight_bound": 250.0}} | arms).items():
        for k in C.PPO if arm == "ppo" else (None,):
            for i, pair in enumerate(pairs):
                fields = {name: v(i, k) if callable(v) else v for name, v in (given if isinstance(given, dict) else {"profit": given}).items()}
                if fields.get("profit", 0.0) is None:
                    missing[arm, *pair, k] = (fields.get("cause", "machine-lost"), None)
                else:
                    records[arm, *pair, k] = {"arm": arm, "world_id": pair[0], "eval_seed": pair[1], "train_seed": k, "days_run": 180, "profit": 100.0,
                                              "run_id": f"R-{arm}-{k}", **dict.fromkeys(C.COUNTS, 0), **fields}
    return R.Checked(records=records, missing=missing, log=SimpleNamespace(config=config, decision=lambda name: {"seq": 1}))


def part(lines=None, after=None, play=None, before=None, blocks=(), swap=None):
    """One part of a campaign: what it puts on the lists of blocks 1 to 3, what it lists after them, what it plays, what it plays before the lists, the
    blocks that it closes, and the runs of the base campaign that it replaces."""
    def nothing(lab):
        pass
    return SimpleNamespace(lines=lines or nothing, after=after or nothing, play=play or nothing, before=before or nothing, blocks=blocks, swap=swap or {})


def whole(root, *parts, swap=None, excused=None, later=None, profit=C.profit, close=()):
    """Section 1's campaign with these parts, and each of its blocks closed."""
    def each(name):
        def run(lab):
            for p in parts:
                getattr(p, name)(lab)
        return run

    def listed(lab):
        each("lines")(lab)
        C.lists(lab)
        each("after")(lab)

    def play(lab):
        each("play")(lab)
        if later:
            later(lab)
    swaps = {k: v for p in parts for k, v in p.swap.items()} | (swap or {})
    return C.base(root, swap=swaps, later=play, excused=excused, close=sorted({1, 3, *close}.union(*(p.blocks for p in parts))), profit=profit,
                  before=each("before"), listed=listed)


def tier2():
    """Blocks 2 and 3 whole: pac-A on all eight pairs, and llm-A-practice beside llm-A."""
    def lines(lab):
        for w, s in PAIRS:
            lab.line(3, "llm-A-practice", w, (s,), campaign="llm-v1", cap=5.0)
        lab.config["models"]["llm-A-practice"] = lab.config["models"]["llm-A"] | {"name": "model-a-1 with practice"}

    def play(lab):
        for w, s in PAIRS:
            lab.run("pac-A", w, (s,))
            lab.run("llm-A-practice", w, (s,), campaign="llm-v1")
    return part(lines, play=play, blocks=(2,))


def small_models():
    """Block 6: sft-small and sft-base on all eight pairs."""
    arms = ("sft-small", "sft-base")

    def lines(lab):
        for arm in arms:
            for w, s in PAIRS:
                lab.line(6, arm, w, (s,), campaign="sft-v1", cap=5.0)
            lab.config["models"][arm] = lab.config["models"]["llm-A"] | {"name": arm}
    return part(lines, after=lambda lab: lab.write_list(6), play=lambda lab: [lab.run(arm, w, (s,), campaign="sft-v1") for arm in arms for w, s in PAIRS], blocks=(6,))


def oracle_list(profit=180.0):
    def lines(lab):
        for w in C.WORLDS:
            lab.line(1, "oracle-list", w, C.SEEDS, campaign="tier1-v1")
    return part(lines, play=lambda lab: [lab.run("oracle-list", w, change=put(profit=profit)) for w in C.WORLDS])


def s8(more=None, pac=True, skip=()):
    """Section 8: the twins of both worlds under the constrained regime. more: {arm: a further change}. skip: (arm, training seed, world) that the
    caller plays."""
    at = {"naive": 100.0, "oracle": 180.0, "hindsight": 240.0, "heuristic": 140.0, "pto": 132.0, "ppo": 156.0, "pac-A": 108.0}
    inputs = {"held_input_days": 180, "untrained_input_days": 18, "clip_input_days": lambda i, k: 9 if k < 105 else 27, "clip_input_days_by_field": FIELDS}

    def lines(lab):
        for w in C.WORLDS:
            for arm, k in ARMS:
                lab.line(1, arm, f"{w}.constrained", C.SEEDS, campaign="tier1-v1", tseed=k, base_world_id=w, pricing_regime="constrained")
            for s in C.SEEDS if pac else ():
                lab.line(2, "pac-A", f"{w}.constrained", (s,), campaign="tier1-v1", base_world_id=w, pricing_regime="constrained")

    def play(lab):
        for w in C.WORLDS:
            for arm, k in ARMS:
                if (arm, k, w) not in skip:
                    lab.run(arm, f"{w}.constrained", tseed=k, change=put(profit=at[arm], **(inputs if arm == "ppo" else {}), **(more or {}).get(arm, {})))
            for s in C.SEEDS if pac else ():
                lab.run("pac-A", f"{w}.constrained", (s,), change=put(profit=at["pac-A"]))
    return part(lines, play=play)


def s9(param="P31", value=0.4, seeds=(0, 1), held=180, **profits):
    """Section 9: one cost at the top of its range, on two of the four seeds. Every arm plays as it does without it, and the cost explains the change in the
    policies' profit."""
    at = {"naive": 100.0, "oracle": 200.0, "hindsight": 240.0, "heuristic": 150.0, "pto": 140.0, "ppo": 130.0, "pac-A": 110.0} | profits
    cost = {"P31": "holding_cost", "P32": "order_cost", "P45": "disposal_cost"}.get(param)
    runs = [(w, arm, k, own) for w in C.WORLDS for arm, k in [*ARMS, ("pac-A", None)] for own in ([(s,) for s in seeds] if arm == "pac-A" else [seeds])]

    def lines(lab):
        for w, arm, k, own in runs:
            lab.line(4, arm, f"{w}.{param}", own, campaign="shift-v1", tseed=k, family="variant", base_world_id=w, variant={"param": param, "value": value})

    def play(lab):
        for w, arm, k, own in runs:
            inputs = {"held_input_days": held, "untrained_input_days": 0, "clip_input_days": 0, "clip_input_days_by_field": FIELDS} if arm == "ppo" else {}
            inputs |= {cost: lambda i, k: C.profit("ppo", i, k - 100) - at["ppo"]} if arm == "ppo" and cost else {}
            lab.run(arm, f"{w}.{param}", own, campaign="shift-v1", declared="shift", family="variant", tseed=k, change=put(profit=at[arm], **inputs),
                    days=lambda r: C.trajectory(C.profit(r["arm"], C.place(r["base_world_id"], r["eval_seed"]), (r["train_seed"] or 100) - 100)))
    return part(lines, play=play, blocks=(4,))


def one_shift_level():
    """Block 4 always has shift levels, and 7.1's stop 12 asks for them."""
    listed, play = shifted({"s_D": [1.0]})
    return part(after=listed, play=play, blocks=(4,))


def inputs(held=lambda i, k: 0, untrained=lambda i, k: 18 if k < 105 else 0, clip=9, fields=FIELDS):
    """Section 19: what the policies' process counted on P_test."""
    change = put(held_input_days=held, untrained_input_days=untrained, clip_input_days=clip, clip_input_days_by_field=fields)
    return part(swap={(k, w): lambda lab, k=k, w=w: lab.run("ppo", w, tseed=k, change=change) for k in C.PPO for w in C.WORLDS})


REFERENCES = {f"arm:{arm}": f"tree-{arm}" for arm in ("naive", "oracle", "hindsight")}  # the harness records every active freeze with each run


def on_dev(lab, arm, campaign, tseed=None, worlds=DEV, seeds=DEV_SEEDS, freeze=None, kind="official", says=None, freezes=None, **fields):
    """One run on each of these dev worlds."""
    lab.moved |= {w: dict(C.PLAIN) for w in worlds}
    frozen = REFERENCES | {f"arm:{arm}": freeze or f"tree-{arm}"} if freezes is None else freezes
    return [lab.run(arm, w, seeds, campaign=campaign, declared="dev", family="dev", tseed=tseed, path=f"worlds/open/dev/{w}.json", kind=kind, freezes=frozen,
                    change=put(**fields), says=says) for w in worlds]


def dev(anchors=True, final=C.PPO, tuning=True, **more):
    """Section 7: S7's runs, all official, of campaign dev-v1. more: {arm: a further change}."""
    def play(lab):
        for arm, value in (("naive", 100.0), ("oracle", 200.0), ("hindsight", 240.0)) if anchors else ():
            on_dev(lab, arm, "dev-v1", profit=value, **({"hindsight_bound": 250.0} if arm == "hindsight" else {}))
        on_dev(lab, "heuristic", "dev-v1", **({"profit": lambda i, k: 150.0 + 2 * i} | more.get("heuristic", {})))
        on_dev(lab, "pto", "dev-v1", profit=140.0)
        for k in final:
            on_dev(lab, "ppo", "dev-v1", k, profit=170.0, held_input_days=0, untrained_input_days=9 if k < 105 else 0, clip_input_days=18,
                   clip_input_days_by_field=FIELDS | {"on_hand": {"clipped": 180, "input_days": 9000}})
        if tuning:
            on_dev(lab, "ppo", "dev-v1", 0, profit=180.0, held_input_days=0, untrained_input_days=180, clip_input_days=180, clip_input_days_by_field=FIELDS)
    return part(before=play)


BY_CLASS = {"sku_days": 9000, "revenue": 1000.0, "cogs": 700.0, "spoilage_cost": 23.0, "received_units_by_class": {"short": 100, "medium": 100, "non_perishable": 800},
            "spoiled_units_by_class": {"short": 12, "medium": 3, "non_perishable": 0},
            "unstocked_sku_days_by_class": {"short": 90, "medium": 18, "non_perishable": 0},
            "order_clips_by_class": {name: {"clipped": 0, "sku_days": n} for name, n in (("short", 900), ("medium", 900), ("non_perishable", 7200))}}
E_C = {"short": 5, "medium": 0}
THE_COUNT = ["nice", "python", "-m", "analysis.pilot", "count", "--ledger", "harness/ledger/events.jsonl", "--runs", "results"]


def counted(lab, played):
    """10.1's count as an official run of pilot-v1 on these runs of attempt 0, which has no episodes.jsonl (T3.3e). The configuration names it."""
    def says(answer):
        answer["metrics"] = {"episodes": 4, "store_days": 720, "e_c": E_C}
        answer["tables"] = {}
    start = lab.run("analysis", seeds=(), campaign="pilot-v1", declared="dev", cmd=THE_COUNT, written=False, freezes=REFERENCES, says=says)
    start["inputs"] = [r["run_id"] for r in played]
    lab.config["e_c_run"] = start["run_id"]


def pilot(kept=(192.0, 194.0, 188.0, 186.0), list_price=190.0, first=None, versions=True, **more):
    """Section 13: naive, oracle, hindsight and oracle-list, heuristic in two versions, attempt 0 and the one kept after attempt 5, and the count on attempt 0. first:
    what changes in attempt 0's fields. more: {arm: a further change}."""
    def play(lab):
        for arm, value in (("naive", 100.0), ("oracle", 200.0), ("hindsight", 240.0), ("oracle-list", list_price)):
            on_dev(lab, arm, "pilot-v1", **({"profit": value} | BY_CLASS | ({"hindsight_bound": 250.0} if arm == "hindsight" else {}) | more.get(arm, {})))
        counted(lab, on_dev(lab, "heuristic", "pilot-v1", freeze="tree-heuristic-0", **({"profit": 150.0} | BY_CLASS | (first or {}))))
        on_dev(lab, "heuristic", "pilot-v1", freeze="tree-heuristic-5", **({"profit": lambda i, k: kept[i]} | BY_CLASS))
        if versions:
            told = {"heuristic": {"heuristic": "tree-heuristic-5", "heuristic, attempt 0": "tree-heuristic-0"}}
            lab.config["versions"] = {"pilot-v1": [told, lab.decision("The two versions of the heuristic in pilot-v1.")]}
    return part(before=play)


def registered(lab):
    """What T3.6 and the integrity-auditor put on file for the input counts (sections 19 and 20). A recount counts if it was filed after the closing notes."""
    d = lab.decision("The frozen configuration: its normaliser, and each checkpoint's inputs that never varied in training (T3.6).")
    never = {str(k): ["day_of_year", *(["shelf_life"] if k < 102 else [])] for k in C.PPO}
    lab.config |= {"normaliser": {"decision": d, "clip": 10, "epsilon": 1e-08, "scales": {"day_of_year": 366, "shelf_life": 30}}, "c_run": [never, d], "recount": {}}
    starts = [(e["data"], " ".join(map(str, e["data"]["cmd"]))) for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "ppo"]
    for name, campaign, folder in (("P_test", "tier1-v1", "/test/"), ("S8", "tier1-v1", "/constrained/"), ("S9", "shift-v1", "/variant/"), ("dev-v1", "dev-v1", "/dev/")):
        runs = [d["run_id"] for d, cmd in starts if d["campaign"] == campaign and folder in cmd and not cmd.endswith("--train-seed 0")]
        note = lab.note(f"ppo's input counts on {name}, counted again from the filed trajectories and checkpoints, agree in {', '.join(runs)}.", "integrity-auditor")
        lab.config["recount"][name] = note["seq"]
    return lab


ATTEMPT_0 = "a" * 64  # the hash of the file with which an arm's loop begins (4.2)


def tuned(lab, arm="heuristic", *, kind="tune", files=None, cost=None, **more):
    """A run of a tuning loop, and what the harness booked for it. files: the hash of the arm's file that its process wrote down for each episode."""
    lab.moved |= {DEV[0]: dict(C.PLAIN)}
    run = lab.run(arm, DEV[0], DEV_SEEDS, campaign=None, declared="dev", family="dev", kind=kind, path=f"worlds/open/dev/{DEV[0]}.json", **more)
    if files:
        file = lab.runs / run["run_id"] / "arm_process.jsonl"
        file.write_text("".join(json.dumps({"constructed": True, "world_id": DEV[0], "eval_seed": s, "files": {"the arm's file": x}}) + "\n"
                                for s, x in zip(DEV_SEEDS, files, strict=True)))
        lab.events[-1]["data"]["files"]["arm_process.jsonl"] = {"sha": R.sha(file), "bytes": file.stat().st_size}
    if cost:
        lab.event("spend", "run-operator", {"kind": "api", "usd": cost, "note": f"run {run['run_id']}", "run": run["run_id"]})
    return run["run_id"]


def loops(attempts):
    """Section 6: for each of these arms attempt 0, whose hash a decision holds, and so many attempts after it."""
    def play(lab):
        for arm, n in attempts.items():
            d = lab.decision(f"Attempt 0 of {arm} is the file with the sha256 {ATTEMPT_0}.")
            zero = tuned(lab, arm, files=[ATTEMPT_0] * 2)
            for _ in range(n):
                tuned(lab, arm)
            lab.config.setdefault("attempts", {})[arm] = {"decision": d, "hash": ATTEMPT_0, "attempt_0": [zero], "stale": {}, "no_attempt": {}}
    return part(before=play)


def trained(lab, seed=103, *, arm="ppo", campaign="train-v1", tree="tree-ppo", config="1" * 64, exit=0, days=1_000_000, began=None):
    """Section 15: a training run as the harness records it. tree: its freeze, or None. exit: None if no end is on record yet. days: the store-days in its
    metrics. began: when it began on another machine, if it is imported now."""
    lab.made += 1
    name = f"R-{began or lab.now:%Y%m%d-%H%M%S}-{lab.made:06x}"
    lab.event("run_start", "run-operator", {
        "run_id": name, "arm": arm, "kind": "official", "worlds": "train", "seed": seed, "campaign": campaign, "config_sha": config, "inputs": [],
        "cmd": ["uv", "run", "--locked", "python", "-m", "experiments.ppo.train"], "freezes": {f"arm:{arm}": tree} if tree else {}, **({"imported": True} if began else {})})
    if exit is not None:
        ended(lab, name, exit, days)
    return name


def ended(lab, name, exit=0, days=1_000_000):
    lab.event("run_end", "run-operator", {"run_id": name, "exit": exit, "seconds": 30.0, "files": {}, "metrics": {"store_days": days} if days and not exit else None})


def as_a_run(lab, monkeypatch, out, inputs):
    """The registered analysis run that writes into `out`: its start in the ledger and what the harness gives it. (The options that every mode takes)"""
    name = "R-20270401-080000-abcdef"
    lab.event("run_start", "stats-analyst", {"run_id": name, "arm": "analysis", "kind": "analysis", "inputs": inputs, "cmd": [], "worlds": None,
                                             "campaign": None, "freezes": {}})
    out.mkdir(exist_ok=True)
    (lab.root / "config.json").write_text(json.dumps(lab.save()))
    for k, v in {"RUN_KIND": "analysis", "RUN_DIR": out, "RUN_ID": name, "CONFIG": lab.root / "config.json", "INPUTS": ",".join(inputs)}.items():
        monkeypatch.setenv(f"HARNESS_{k}", str(v))
    return ["--ledger", str(lab.ledger), "--runs", str(lab.runs)]


def checked(lab, families=("H2",), blocks=()):
    return R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), sorted({*A.blocks(families), *blocks}))


def said(res, place=None, where="results"):
    return [x["text"] for x in res.sentences if x["where"] == where and place in (None, x["place"])]


def rows(res, table, **by):
    return [r for r in res.tables.get(table, []) if all(r.get(k) == v for k, v in by.items())]

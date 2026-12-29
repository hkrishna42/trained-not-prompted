"""analysis/learning_curves.py: the ten final learning curves of ppo (T3.14a; protocol 4.3, 5.4, 7.1). The answers are in
docs/review_responses/T3.14a-expected.md, written before this file and before that code. Every run here is constructed, and nothing is a result."""
import csv
import datetime as dt
import json
from types import SimpleNamespace

import pytest

import experiments.evaluate as ev
from analysis import records as R

SEEDS = range(100, 110)
WORLDS = {"D1": 1400, "D2": 1200}  # what oracle earns there; naive earns 1000
PAIRS = [(w, s) for w in WORLDS for s in range(1000, 1005)]
FILES = {"experiments/ppo/train.py": "a1", "final.json": "c1", "t1.json": "t1", "D1.json": "sha of D1", "D2.json": "sha of D2"}
CONFIG = {"arm": "ppo", "store_days": 200_000, "train_worlds": ["t1.json"], "curve_worlds": ["D1.json", "D2.json"], "curve_seeds": [1000, 1001, 1002, 1003, 1004],
          "side_by_side": 3, "timing": False}
INDEX = {"worlds": [{"family": "train", "sha256": "t1"}, {"family": "dev", "sha256": "sha of D1"}, {"family": "dev", "sha256": "sha of D2"}, {"family": "test", "sha256": "x"}]}
TRAIN, PLAY = ["python", "-m", "experiments.ppo.run"], ["python", "-m", "experiments.evaluate", "--arm", "ppo", "--train-seed"]
FLAT = [200] * 20
CURVES = {100: [0] * 15 + [10] * 5, 101: [0] * 15 + [9] * 5, 102: [0] * 10 + [10] * 5 + [0] * 5, 103: [0] * 10 + [9] * 5 + [0] * 5, 104: FLAT,
          105: [200] * 15 + [240] * 5, 106: [200] * 10 + [240] * 5 + [200] * 5, 107: [3600] * 10 + [200] * 10,
          108: [200] * 10 + [100, 110, 120, 130, 140, 122, 124, 126, 128, 130], 109: [200] * 19 + [280]}  # section 2, in steps of 1/400 of NS
READINGS = dict(zip(SEEDS, ("rising", "flat", "falling", "flat", "flat", "rising", "falling", "flat", "flat", "rising"), strict=True))
DRIFTS = dict(zip(SEEDS, (0.025, 0.0225, -0.025, -0.0225, 0, 0.1, -0.1, 0, 0.015, 0.04), strict=True))
CONVERGED = ("On development worlds, PPO converged: the learning curves of all ten final training seeds were flat. A larger gap between the naive rule and the reference planner "
             "makes every difference in score smaller, and so makes a flat curve, and with it this statement, easier to reach. Neither a stronger reference planner nor a weaker "
             "naive rule is conservative everywhere.")
COUNTED = "On development worlds, the learning curves of PPO's ten final training seeds were rising for {}, flat for {} and falling for {}."
KEY = "sentences.4.3.results.1.of.1"
ME = "R-20270401-080000-abcdef"


def program():
    """Imported here, so that before the code exists each test fails and the file still collects."""
    from analysis import learning_curves
    return learning_curves


def earns(world, n):
    """Section 1: the profit at n / 400 of NS."""
    return 1000 + n * (WORLDS[world] - 1000) / 400


def played(arm, pair, profit, **more):
    world, seed = pair
    return {"constructed": True, "arm": arm, "world_id": world, "eval_seed": seed, "train_seed": None, "world_sha256": f"sha of {world}", "world_family": "dev", "profit": profit} | more


class Lab:
    """A ledger and the folders of its runs. Every event is a minute after the one before it."""

    def __init__(self, root):
        self.root, self.runs, self.events, self.now = root, root / "results", [], dt.datetime(2027, 3, 1, 8)
        self.config, self.index, self.made = {"constructed": True}, INDEX, {}
        self.runs.mkdir()

    def event(self, kind, data):
        self.now += dt.timedelta(minutes=1)
        n = len(self.events) + 1
        self.events.append({"constructed": True, "seq": n, "hash": f"hash {n}", "ts": f"{self.now:%Y-%m-%dT%H:%M:%SZ}", "actor": "constructed", "type": kind, "data": data})
        return self.events[-1]

    def run(self, arm, cmd=(), *, name=None, kind="official", campaign=None, seed=None, exit=0, config="c1", files=None, **start):
        """files: {name: a dict, or the lines of a JSONL file}, or None for a run whose folder is gone. exit: None if no end is on record."""
        name = name or f"R-20270301-0800{len(self.events) % 60:02d}-{len(self.events):06x}"
        self.event("run_start", {"run_id": name, "arm": arm, "kind": kind, "campaign": campaign, "seed": seed, "cmd": list(cmd), "config": "final.json", "config_sha": config,
                                 "worlds": None, "inputs": [], "freezes": {}, **start})
        if files is not None:
            (self.runs / name).mkdir()
            for file, what in files.items():
                (self.runs / name / file).write_text(json.dumps(what) if isinstance(what, dict) else "".join(json.dumps(x) + "\n" for x in what))
        if exit is not None:
            self.event("run_end", {"run_id": name, "exit": exit, "seconds": 9.0, "metrics": None,
                                   "files": {f: {"sha": R.sha(self.runs / name / f)} for f in files or {}}})
        return name

    def decision(self, text):
        n = sum(e["type"] == "decision" for e in self.events) + 1
        file = self.root / f"D-{n:04d}.md"
        file.write_text(text)
        self.event("decision", {"id": f"D-{n:04d}", "title": "constructed", "choice": text[:10], "file": file.name, "sha": R.sha(file)})
        return f"D-{n:04d}"

    def anchor(self, arm, change=None, **more):
        """A reference arm on the ten pairs. change: {pair: its fields, or None for no episode}."""
        own = {"naive": lambda w: {"profit": 1000}, "oracle": lambda w: {"profit": WORLDS[w]},
               "hindsight": lambda w: {"profit": WORLDS[w] - 100, "hindsight_bound": WORLDS[w]}}[arm]
        change = change or {}
        rows = [played(arm, p, 0) | own(p[0]) | change.get(p, {}) for p in PAIRS if change.get(p, {}) is not None]
        return self.run(arm, campaign="pilot-v1", files={"result.json": {"constructed": True}, "episodes.jsonl": rows}, **more)

    def train(self, seed, curve=FLAT, *, change=None, **more):
        """A training run whose checkpoint k has the NS curve[k - 1] / 400 on every pair. change: alters its result and its episodes."""
        rows = [played("ppo", p, earns(p[0], curve[k - 1]), checkpoint=k, train_seed=seed, days_run=10, held_input_days=0, untrained_input_days=0, clip_input_days=0,
                       clip_input_days_by_field={"on_hand": {"clipped": 0, "input_days": 100}}) for k in range(1, 21) for p in PAIRS]
        result = {"constructed": True, "arm": "ppo", "train_seed": seed, "files": dict(FILES), "config": dict(CONFIG),
                  "checkpoints": [{"checkpoint": k, "sha256": f"{seed}-{k}", "store_days": 10_000 * k, "never_varied": ["season[3]"]} for k in range(1, 21)]}
        if change:
            change(result, rows)
        process = [{"checkpoint": e["checkpoint"], "world_id": e["world_id"], "eval_seed": e["eval_seed"], "files": {"checkpoint.pt": f"{seed}-{e['checkpoint']}"}} for e in rows]
        return self.run("ppo", TRAIN, **{"campaign": "train-v1", "seed": seed, "files": {"result.json": result, "episodes.jsonl": rows, "arm_process.jsonl": process}} | more)

    def repeat(self, seed, last, change=None):
        """The run of dev-v1 that plays this seed's last checkpoint, whose NS is last / 400. change: {pair: its profit, or None for no episode}."""
        change = change or {}
        rows = [played("ppo", p, change.get(p, earns(p[0], last)), train_seed=seed) for p in PAIRS if change.get(p, 0) is not None]
        return self.run("ppo", [*PLAY, str(seed)], campaign="dev-v1", files={"result.json": {"constructed": True}, "episodes.jsonl": rows})


def campaign(lab, curves=CURVES, *, top="oracle", named=None, anchors=None, trains=None, repeats=None, before=None):
    """Section 1's campaign: the anchors, the decision that names them, the ten trainings and dev-v1. trains, repeats and anchors: what to change, by seed or arm.
    before: what happens between the decision and the first training."""
    ids = {arm: lab.anchor(arm, (anchors or {}).get(arm)) for arm in ("naive", top)}
    lab.config["campaign_decision"] = lab.decision(named(ids) if named else f"train-v1 is scored with {ids['naive']} and {ids[top]}.")
    if before:
        before(lab)
    curves = dict.fromkeys(SEEDS, curves) if isinstance(curves, list) else curves
    ids |= {k: lab.train(k, curves[k], **(trains or {}).get(k, {})) for k in SEEDS}
    lab.repeat(0, 200)
    ids |= {f"dev {k}": lab.repeat(k, curves[k][-1], (repeats or {}).get(k)) for k in SEEDS}
    lab.made = ids
    return ids


@pytest.fixture
def lab(tmp_path, monkeypatch):
    lab = Lab(tmp_path)

    def record(name):
        """What `./h run show` prints of a run."""
        data = [e["data"] for e in lab.events if e["type"] in ("run_start", "run_end") and e["data"]["run_id"] == name]
        return {k: v for d in data for k, v in d.items()}
    monkeypatch.setattr(ev, "ledger_record", record)
    monkeypatch.setattr(ev, "harness_names", lambda: {"ROOT": lab.root, "read_events": lambda: list(lab.events)})

    def do(*inputs, kind="analysis", constructed=True, index=True, after=None):
        """The registered analysis of these runs, or of all that campaign() made. after: what the ledger gets while it goes on."""
        lab.event("run_start", {"run_id": ME, "arm": "analysis", "kind": kind, "campaign": None, "seed": None, "cmd": [], "config": None, "config_sha": None, "worlds": None,
                                "inputs": list(inputs), "freezes": {}})
        lab.last = lab.events[-1]
        if after:
            after(lab)
        (lab.root / "index.json").write_text(json.dumps(lab.index))
        (lab.root / "config.json").write_text(json.dumps(lab.config))
        lab.out = lab.runs / ME
        lab.out.mkdir()
        for k, v in {"RUN_KIND": kind, "RUN_DIR": lab.out, "RUN_ID": ME, "CONFIG": lab.root / "config.json", "INPUTS": ",".join(inputs or lab.made.values())}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        program().main(["--index", str(lab.root / "index.json")] if index else [], constructed=constructed)
        read = lambda name: json.loads((lab.out / f"constructed_{name}.json").read_text())
        table = lambda name: list(csv.DictReader((lab.out / "tables" / f"constructed_{name}.csv").read_text().splitlines()))
        return SimpleNamespace(result=read("result"), claims=read("claims"), seeds=table("final_curves"), points=table("final_curve_points"))
    lab.do = do
    return lab


def refused(lab, says, *inputs, **how):
    """It stops, names the reason and leaves no file."""
    with pytest.raises((SystemExit, R.Refused)) as e:
        lab.do(*inputs, **how)
    for words in [says] if isinstance(says, str) else says:
        assert words in str(e.value)
    assert not list(lab.out.iterdir())


# ------------------------------------------------------------------ 2 and 3: the readings, the count and the sentence
def test_each_seeds_drift_and_reading_on_the_limits_and_beside_them(lab):
    campaign(lab)
    got = lab.do()
    assert {int(r["training_seed"]): r["reading"] for r in got.seeds} == READINGS
    assert {int(k): s["delta_flat"] for k, s in got.result["seeds"].items()} == pytest.approx(DRIFTS)
    assert {k: got.result["metrics"][k] for k in ("rising", "flat", "falling")} == {"rising": 3, "flat": 5, "falling": 2}
    assert {r["on"] for r in got.seeds + got.points} == {"development worlds"}


def test_the_points_of_a_curve(lab):
    campaign(lab)
    got = lab.do()
    for seed, curve in CURVES.items():
        assert [x["ns"] for x in got.result["seeds"][str(seed)]["curve"]] == pytest.approx([n / 400 for n in curve])
    own = [r for r in got.points if r["training_seed"] == "105"]
    assert {r["training_seed"]: r["last_point"] for r in got.seeds} == {str(k): f"{c[-1] / 400:.3f}" for k, c in CURVES.items()}
    assert len(got.points) == 200 and [(r["checkpoint"], r["store_days"], r["ns"]) for r in (own[0], own[-1])] == [("1", "10000", "0.500"), ("20", "200000", "0.600")]


@pytest.mark.parametrize("changed, text", [
    ({}, CONVERGED), ({109: [200] * 15 + [240] * 5}, COUNTED.format(1, 9, 0)), ({100: [200] * 10 + [240] * 5 + [200] * 5}, COUNTED.format(0, 9, 1)), (CURVES, COUNTED.format(3, 5, 2))],
    ids=["ten_flat", "nine_flat_and_one_rising", "nine_flat_and_one_falling", "section_2"])
def test_the_sentence_is_one_of_two_and_is_one_claim(lab, changed, text):
    campaign(lab, dict.fromkeys(SEEDS, FLAT) | changed)
    got = lab.do()
    assert got.claims == {KEY: text} and got.result["sentence"] == text
    assert ("converged" in text) == (not changed) and "development worlds" in text


def test_no_file_of_a_constructed_analysis_has_a_name_that_the_harness_reads_claims_from(lab):
    campaign(lab)
    lab.do()
    assert sorted(f.relative_to(lab.out).as_posix() for f in lab.out.rglob("*") if f.is_file()) == [
        "constructed_claims.json", "constructed_result.json", "tables/constructed_final_curve_points.csv", "tables/constructed_final_curves.csv"]


# ------------------------------------------------------------------ 3: the fallback of 5.4
WORDS = {"stronger reference planner": "tighter bound", "reference planner": "hindsight bound"}


def test_under_the_fallback_the_bound_ends_the_gap_and_the_decisions_words_stand(lab):
    lab.config |= {"fallback": lab.decision("The fallback of 5.4."), "fallback_words": WORDS}
    campaign(lab, top="hindsight")
    assert {int(r["training_seed"]): r["reading"] for r in lab.do().seeds} == READINGS


def test_the_words_beside_converged_under_the_fallback(lab):
    lab.config |= {"fallback": lab.decision("The fallback of 5.4."), "fallback_words": WORDS}
    campaign(lab, FLAT, top="hindsight")
    assert lab.do().claims == {KEY: CONVERGED.replace("a stronger reference planner", "a tighter bound").replace("reference planner", "hindsight bound")}


@pytest.mark.parametrize("config, says", [({"fallback_words": {}}, "reference planner"), ({"fallback": "D-0099"}, "D-0099"), ({"fallback_words": WORDS | {"naive": "$1"}}, "TeX")],
                         ids=["no_words", "no_such_decision", "words_with_a_sign_of_tex"])
def test_a_fallback_without_its_words_or_its_decision_is_refused(lab, config, says):
    lab.config |= {"fallback": lab.decision("The fallback of 5.4."), "fallback_words": WORDS} | config
    campaign(lab, FLAT, top="hindsight")
    refused(lab, says)


# ------------------------------------------------------------------ 4: the score of a checkpoint
def test_a_pair_without_ns_is_left_out_and_listed(lab):
    def two_levels(result, rows):
        for e in rows[-10:]:
            e["profit"] = earns(e["world_id"], 200 if e["world_id"] == "D1" else 360)
    campaign(lab, anchors={"oracle": {("D1", 1000): {"profit": 1000}, ("D1", 1001): None}}, trains={104: {"change": two_levels}},
             repeats={104: {p: earns(p[0], 360) for p in PAIRS if p[0] == "D2"}})
    got = lab.do().result
    assert got["pairs_without_ns"] == [["D1", 1000, "D <= 0"], ["D1", 1001, "no episode of oracle"]]
    assert (got["metrics"]["pairs"], got["metrics"]["pairs_without_ns"]) == (10, 2)
    assert got["seeds"]["104"]["curve"][-1]["ns"] == pytest.approx(0.75)


def test_the_input_shares_stand_beside_each_point(lab):
    campaign(lab, trains={100: {"change": lambda result, rows: rows[23].update(untrained_input_days=4, clip_input_days=3)}})
    curves = {k: s["curve"] for k, s in lab.do().result["seeds"].items()}
    assert (curves["100"][2]["untrained"], curves["100"][2]["clipped"]) == (0.04, 0.03)
    assert {(x["untrained"], x["clipped"]) for k, c in curves.items() for x in c if (k, x["checkpoint"]) != ("100", 3)} == {(0, 0)}


@pytest.mark.parametrize("drift, shown", [(0.0249, "0.0249"), (-0.0249, "-0.0249"), (0.025, "0.025"), (0.1, "0.100"), (0.0, "0.000"), (0.0002, "0.0002")])
def test_a_drift_is_printed_so_that_it_shows_its_reading(drift, shown):
    assert program().shown(drift) == shown


# ------------------------------------------------------------------ 5: the starts
def test_the_starts_of_each_seed(lab):
    def earlier(lab):
        lab.train(101, exit=1, files=None)
        lab.train(101, exit=None, files=None)
        lab.train(102, [200] * 15 + [280] * 5, kind="dev", campaign=None)
        lab.run("ppo-ref", TRAIN, campaign="train-v1", seed=104, files=None, exit=1)
        lab.run("ppo", [*PLAY, "103"], campaign="dev-v1", seed=103, files=None, exit=1)
    campaign(lab, before=earlier)
    got = lab.do(after=lambda lab: lab.train(105, exit=None, files=None))
    assert {int(r["training_seed"]): int(r["starts"]) for r in got.seeds} == dict.fromkeys(SEEDS, 1) | {101: 3, 102: 2}
    assert {int(r["training_seed"]): r["reading"] for r in got.seeds} == READINGS
    assert got.result["last_event"] == [lab.last["seq"], lab.last["hash"]]
    log = R.Log(lab.events[:lab.last["seq"]], {}, {"stale": {}}, {}, {}, {}, {}, ())
    theirs = R.report(R.Checked(records={}, missing={}, log=log))["training_runs_started"]  # the count that confirm.py's checks print
    assert {r["seed"]: r["n"] for r in theirs if r["arm"] == "ppo"} == {int(r["training_seed"]): int(r["starts"]) for r in got.seeds}


# ------------------------------------------------------------------ 6: where it stops
def altered(**changed):
    """A training run whose result has other values: files and config are changed key by key."""
    def change(result, rows):
        for k, v in changed.items():
            result[k] = result[k] | v if isinstance(v, dict) else v
    return {"change": change}


def moved(some):
    """A training run that played another version of a world on the episodes that `some` picks."""
    return {"change": lambda result, rows: [e.update(world_sha256="x") for e in rows if some(e)]}


@pytest.mark.parametrize("says, kw", [
    (["seed 103", "0 completed"], {"trains": {103: {"exit": 1}}}), (["seed 103", "0 completed"], {"trains": {103: {"exit": None}}}),
    (["seed 103", "0 completed"], {"trains": {103: {"kind": "dev"}}}), (["seed 103", "train-v2"], {"trains": {103: {"campaign": "train-v2"}}}),
    (["seed 103", "2 completed"], {"before": lambda lab: lab.train(103)}), (["seed 103", "2 completed"], {"before": lambda lab: lab.train(103, campaign="train-v2")}),
    ("same files", {"trains": {103: altered(files={"experiments/ppo/train.py": "a2"})}}), ("same files", {"trains": {103: altered(config={"side_by_side": 4})}}),
    ("same files", {"trains": {103: altered(files={"final.json": "c2"}) | {"config": "c2"}}}),
    ("the ledger has", {"trains": {103: {"config": "c2"}}}), ("the ledger has", {"trains": {103: altered(train_seed=104)}}),
    (["one version", "D2"], {"trains": {103: moved(lambda e: (e["checkpoint"], e["world_id"], e["eval_seed"]) == (4, "D2", 1003))}}),
    (["one version", "D2"], {"trains": {k: moved(lambda e: (e["world_id"], e["eval_seed"]) == ("D2", 1003)) for k in SEEDS}}),
    (["one version", "D2"], {"trains": {109: moved(lambda e: e["world_id"] == "D2")}}),
    ("another version of D1", {"anchors": {"naive": {("D1", 1002): {"world_sha256": "x"}}}}), ("another version of D1", {"anchors": {"oracle": {("D1", 1002): {"world_sha256": "x"}}}}),
    ("curve_worlds", {"trains": {k: altered(config={"curve_worlds": ["D1.json"]}) for k in SEEDS}}),
    ("1000 to 1004", {"trains": {k: altered(config={"curve_seeds": [1000, 1001, 1002, 1003, 1005]}) for k in SEEDS}}),
    ("episodes", {"trains": {103: {"change": lambda result, rows: rows.pop()}}}),
    ("holds moved", {"trains": {103: {"change": lambda result, rows: rows[5].update(held_input_days=1)}}}),
    (["seed 103", "D1", "1002"], {"repeats": {103: {("D1", 1002): 1000.0000000001}}}), (["seed 109", "D2", "1004"], {"repeats": {109: {("D2", 1004): None}}})],
    ids=["failed", "no_end", "of_kind_dev_alone", "another_campaign", "two_of_train_v1", "one_in_a_second_campaign", "other_code", "another_configuration", "another_configuration_file",
         "a_configuration_not_on_record", "another_seed_on_record", "a_world_in_two_versions_at_one_point", "a_world_in_two_versions_by_evaluation_seed", "a_world_in_two_versions_by_run",
         "naive_elsewhere", "oracle_elsewhere", "a_dev_world_less", "other_evaluation_seeds", "an_episode_less", "a_held_input_moved", "dev_v1_differs", "dev_v1_lacks_a_pair"])
def test_curves_that_are_not_the_ten_final_ones_are_refused(lab, says, kw):
    campaign(lab, **kw)
    refused(lab, says)


def test_every_completed_run_of_dev_v1_agrees(lab):
    """The stricter reading of event 3225: a second run of a seed there is compared too, and not the first alone."""
    lab.made["again"] = campaign(lab) and lab.repeat(103, 0, {("D1", 1002): 1000.5})
    refused(lab, ["seed 103", "D1", "1002"])


@pytest.mark.parametrize("says, named", [
    ("naive", lambda ids: f"Scored with {ids['oracle']}."), ("oracle", lambda ids: f"Scored with {ids['naive']}."),
    ("naive", lambda ids: f"Scored with {ids['naive']}, {ids['oracle']} and not {ids['other']}.")], ids=["no_naive", "no_oracle", "two_of_naive"])
def test_the_campaigns_decision_names_one_run_of_each_anchor(lab, says, named):
    other = lab.anchor("naive")
    campaign(lab, named=lambda ids: named(ids | {"other": other}))
    refused(lab, [lab.config["campaign_decision"], says])


def test_a_run_that_the_decision_names_twice_is_one_run(lab):
    campaign(lab, named=lambda ids: f"{ids['naive']} and {ids['oracle']}, that is {ids['naive']} with R-20990101-000000-000000 left out.")
    assert lab.do().result["metrics"]["flat"] == 5


@pytest.mark.parametrize("what, says", [("late", "after the first"), ("changed", "not the one that the ledger has"), ("not there", "not a decision in the ledger")])
def test_the_campaigns_decision_is_the_one_on_file_before_the_first_training(lab, what, says):
    ids = campaign(lab)
    if what == "late":
        lab.config["campaign_decision"] = lab.decision(f"Scored with {ids['naive']} and {ids['oracle']}.")
    elif what == "changed":  # it still names both runs, so that its hash alone can show it
        file = lab.root / f"{lab.config['campaign_decision']}.md"
        file.write_text(file.read_text() + " And more.")
    else:
        lab.config["campaign_decision"] = "D-0099"
    refused(lab, [lab.config["campaign_decision"], says])


def test_a_decision_after_a_failed_first_training_is_late(lab):
    """7.1 wants it before the campaign's first run, and a run that failed was one."""
    lab.train(100, exit=1, files=None)
    campaign(lab)
    refused(lab, [lab.config["campaign_decision"], "after the first"])


@pytest.mark.parametrize("left_out", [100, "naive", "oracle", "dev 104"])
def test_the_inputs_are_all_that_is_read(lab, left_out):
    ids = campaign(lab)
    refused(lab, ["inputs", ids[left_out]], *(v for k, v in ids.items() if k != left_out))


def test_the_inputs_hold_no_other_run(lab):
    more = lab.anchor("oracle")
    refused(lab, ["inputs", more], *campaign(lab).values(), more)


@pytest.mark.parametrize("how, says", [({"kind": "dev"}, "not official"), ({"exit": 1}, "did not end ok")])
def test_an_anchor_is_an_official_run_that_ended_ok(lab, how, says):
    own = lab.anchor("naive", **how)
    ids = campaign(lab, named=lambda ids: f"Scored with {own} and {ids['oracle']}.")
    refused(lab, [own, says], *(ids | {"naive": own}).values())


@pytest.mark.parametrize("who, file", [(100, "result.json"), (100, "episodes.jsonl"), (100, "arm_process.jsonl"), ("naive", "episodes.jsonl"), ("dev 104", "episodes.jsonl")])
def test_a_file_that_is_read_is_the_one_that_the_ledger_has(lab, who, file):
    path = lab.runs / campaign(lab)[who] / file
    path.write_text(path.read_text() + "\n")
    refused(lab, [file, lab.made[who]])


def test_official_records_are_read_only_by_a_run_of_kind_analysis(lab):
    campaign(lab)
    refused(lab, "kind analysis", kind="dev")


@pytest.mark.parametrize("marked, says", [(("config", "ledger", "runs"), "config.json is constructed"), (("ledger", "runs"), "the ledger is constructed"), (("runs",), "is constructed")],
                         ids=["the_configuration", "the_ledger", "a_run"])
def test_a_constructed_file_is_no_evidence(lab, marked, says):
    """D-0305. Each of the three places stops by itself: the mark is taken off those before it."""
    campaign(lab)
    if "config" not in marked:
        del lab.config["constructed"]

    def unmark(lab):
        for e in lab.events if "ledger" not in marked else ():
            del e["constructed"]
    refused(lab, [says, "R-" if marked == ("runs",) else ""], constructed=False, after=unmark)


def test_the_index_has_to_be_given(lab):
    campaign(lab)
    refused(lab, "", index=False)


# ------------------------------------------------------------------ 7: a training run beside the other analyses
def test_a_training_run_is_no_set_of_dev_records(lab):
    """prof-rl, event 4297, m1: 7.8's records stop loudly, and read_runs() sees the last checkpoint."""
    campaign(lab)
    ledger = lab.root / "events.jsonl"
    ledger.write_text("".join(json.dumps(e) + "\n" for e in lab.events))
    with pytest.raises(R.Refused, match="second look at 10 episodes"):
        R.dev_records(ledger, lab.runs, [lab.made[105]], constructed=True)
    log = R.Log(lab.events, {}, {"lost_remote": [], "stale": {}}, {}, {}, {}, {}, ())
    R.read_runs(log, lab.runs, True)
    assert {k[1:]: r["checkpoint"] for k, r in log.runs[lab.made[105]].records.items()} == {(*p, 105): 20 for p in PAIRS}

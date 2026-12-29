"""analysis/learning_curves.py: the ten final learning curves of ppo (T3.14a; protocol 4.3, 5.4, 7.1). The answers are in
docs/review_responses/T3.14a-expected.md, written before this file and before that code. Every run here is constructed, and nothing is a result."""
import csv
import datetime as dt
import hashlib
import json
import math
from types import SimpleNamespace

import pytest

import experiments.evaluate as ev
from analysis import confirm as A
from analysis import records as R

SEEDS = range(100, 110)
WORLDS = {"D1": 1400, "D2": 1200}  # what oracle earns there; naive earns 1000
PAIRS = [(w, s) for w in WORLDS for s in range(1000, 1005)]
C1, C2 = "c1" * 32, "c2" * 32  # two configurations by their hashes
FILES = {"experiments/ppo/train.py": "a1", "final.json": C1, "t1.json": "t1", "D1.json": "sha of D1", "D2.json": "sha of D2"}
CONFIG = {"arm": "ppo", "store_days": 200_000, "train_worlds": ["t1.json"], "curve_worlds": ["D1.json", "D2.json"], "curve_seeds": [1000, 1001, 1002, 1003, 1004],
          "side_by_side": 3, "timing": False}
INDEX = {"worlds": [{"family": f, "path": w, "sha256": h} for f, w, h in (("train", "t1.json", "t1"), ("dev", "D1.json", "sha of D1"), ("dev", "D2.json", "sha of D2"), ("test", "x.json", "x"))]}
TRAIN, PLAY = ["python", "-m", "experiments.ppo.run"], ["python", "-m", "experiments.evaluate", "--arm", "ppo", "--train-seed"]
FLAT = [200] * 20
CURVES = {100: [0] * 15 + [10] * 5, 101: [0] * 15 + [9] * 5, 102: [0] * 10 + [10] * 5 + [0] * 5, 103: [0] * 10 + [9] * 5 + [0] * 5, 104: FLAT,
          105: [200] * 15 + [240] * 5, 106: [200] * 10 + [240] * 5 + [200] * 5, 107: [3600] * 10 + [200] * 10,
          108: [200] * 10 + [100, 110, 120, 130, 140, 122, 124, 126, 128, 130], 109: [200] * 19 + [280]}  # section 2, in steps of 1/400 of NS
READINGS = dict(zip(SEEDS, ("rising", "flat", "falling", "flat", "flat", "rising", "falling", "flat", "flat", "rising"), strict=True))
DRIFTS = dict(zip(SEEDS, (0.025, 0.0225, -0.025, -0.0225, 0, 0.1, -0.1, 0, 0.015, 0.04), strict=True))
MEANS = (" A curve is called flat if the mean score of its last five checkpoints lies less than 0.025 from the mean score of the five before, rising if it lies 0.025 or more above it "
         "and falling if it lies 0.025 or more below it. This describes the curve and is no test.")
CONVERGED = ("On development worlds, PPO converged: the learning curves of all ten final training seeds were flat." + MEANS + " If the gap between the naive rule and the reference planner "
             "were larger by the same factor on every pair of world and evaluation seed, every difference in score would shrink by that factor, and a flat curve, and with it this statement, "
             "would be easier to reach. So neither a stronger reference planner nor a weaker naive rule is conservative everywhere.")
COUNTED = "On development worlds, the learning curves of PPO's ten final training seeds were rising for {}, flat for {} and falling for {}." + MEANS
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
        self.config, self.index, self.made = {"constructed": True, "stale": {}}, INDEX, {}
        self.runs.mkdir()

    def event(self, kind, data):
        self.now += dt.timedelta(minutes=1)
        n = len(self.events) + 1
        self.events.append({"constructed": True, "seq": n, "hash": f"hash {n}", "ts": f"{self.now:%Y-%m-%dT%H:%M:%SZ}", "actor": "constructed", "type": kind, "data": data})
        return self.events[-1]

    def run(self, arm, cmd=(), *, name=None, kind="official", campaign=None, seed=None, exit=0, config=C1, files=None, **start):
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

    def decision(self, text, supersedes=None):
        """The ledger keeps the first 400 characters of the choice."""
        name = f"D-{sum(e['type'] == 'decision' for e in self.events) + 1:04d}"
        self.event("decision", {"id": name, "title": "constructed", "choice": text[:400], "file": f"{name}.md", "sha": "", "supersedes": supersedes})
        return name

    def line(self, ids, mark="CURVES 4.3", **fields):
        """Section 4a's line for these runs. fields: what is another than it should be."""
        own = {"campaign": "train-v1", "config": C1, "index": hashlib.sha256(json.dumps(self.index).encode()).hexdigest()} | {k: v for k, v in ids.items() if k in ("naive", "oracle", "hindsight")}
        return " | ".join([mark, *(f"{k}={v}" for k, v in (own | fields).items())])

    def anchor(self, arm, change=None, times=1, **more):
        """A reference arm on the ten pairs. change: {pair: its fields, or None for no episode}. times: how much larger its gap is."""
        top = lambda w: 1000 + times * (WORLDS[w] - 1000)
        own = {"naive": lambda w: {"profit": 1000}, "oracle": lambda w: {"profit": top(w)},
               "hindsight": lambda w: {"profit": top(w) - 100, "hindsight_bound": top(w)}}[arm]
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

    def repeat(self, seed, last, change=None, **more):
        """The run of dev-v1 that plays this seed's last checkpoint, whose NS is last / 400. change: {pair: its profit, or None for no episode}."""
        change = change or {}
        rows = [played("ppo", p, change.get(p, earns(p[0], last)), train_seed=seed, **more) for p in PAIRS if change.get(p, 0) is not None]
        return self.run("ppo", [*PLAY, str(seed)], campaign="dev-v1", files={"result.json": {"constructed": True}, "episodes.jsonl": rows})


def campaign(lab, curves=CURVES, *, top="oracle", text=None, supersedes=None, anchors=None, trains=None, repeats=None, before=None):
    """Section 1's campaign: the anchors, the decision that names them, the ten trainings and dev-v1. trains, repeats and anchors: what to change, by seed or arm.
    text: the choice of the decision, from the runs. before: what happens between the decision and the first training."""
    ids = {arm: lab.anchor(arm, (anchors or {}).get(arm)) for arm in ("naive", top)}
    lab.decided = lab.decision(text(ids) if text else lab.line(ids) + "\nThe rest of the choice.", supersedes)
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

    def do(*inputs, kind="analysis", constructed=True, index=True, after=None, check=None):
        """The registered analysis of these runs, or of all that campaign() made. after: what the ledger gets while it goes on.
        check: the configuration of the trainings, for --check-line."""
        lab.event("run_start", {"run_id": ME, "arm": "analysis", "kind": kind, "campaign": None, "seed": None, "cmd": [], "config": None, "config_sha": None, "worlds": None,
                                "inputs": list(inputs), "freezes": {}})
        lab.last = lab.events[-1]
        if after:
            after(lab)
        (lab.root / "index.json").write_text(json.dumps(lab.index))
        (lab.root / "config.json").write_text(check or json.dumps(lab.config))
        lab.out = lab.runs / ME
        lab.out.mkdir()
        for k, v in {"RUN_KIND": kind, "RUN_DIR": lab.out, "RUN_ID": ME, "CONFIG": lab.root / "config.json", "INPUTS": ",".join(inputs or lab.made.values())}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        program().main(["--index", str(lab.root / "index.json")] if index else [], constructed=constructed) if not check else program().main(["--index", str(lab.root / "index.json"), "--check-line"], constructed=constructed)
        if check:
            return None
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
    assert {r["training_seed"]: r["highest_point"] for r in got.seeds} == {str(k): f"{max(c) / 400:.3f}" for k, c in CURVES.items()}
    assert len(got.points) == 200 and [(r["checkpoint"], r["store_days"], r["ns"]) for r in (own[0], own[-1])] == [("1", "10000", "0.500"), ("20", "200000", "0.600")]


@pytest.mark.parametrize("changed, text", [
    ({}, CONVERGED), ({109: [200] * 15 + [240] * 5}, COUNTED.format(1, 9, 0)), ({100: [200] * 10 + [240] * 5 + [200] * 5}, COUNTED.format(0, 9, 1)), (CURVES, COUNTED.format(3, 5, 2))],
    ids=["ten_flat", "nine_flat_and_one_rising", "nine_flat_and_one_falling", "section_2"])
def test_the_sentence_is_one_of_two_and_is_one_claim(lab, changed, text):
    campaign(lab, dict.fromkeys(SEEDS, FLAT) | changed)
    got = lab.do()
    assert got.claims == {KEY: text} and got.result["sentence"] == text
    assert ("converged" in text) == (not changed) and "development worlds" in text and not A.NOT_AS_TYPED.search(text)


def test_no_file_of_a_constructed_analysis_has_a_name_that_the_harness_reads_claims_from(lab):
    campaign(lab)
    lab.do()
    assert sorted(f.relative_to(lab.out).as_posix() for f in lab.out.rglob("*") if f.is_file()) == [
        "constructed_claims.json", "constructed_result.json", "tables/constructed_final_curve_points.csv", "tables/constructed_final_curves.csv"]


# ------------------------------------------------------------------ 3: the fallback of 5.4
def test_under_the_fallback_the_bound_ends_the_gap(lab):
    campaign(lab, top="hindsight")
    assert {int(r["training_seed"]): r["reading"] for r in lab.do().seeds} == READINGS


def test_the_words_beside_converged_under_the_fallback(lab):
    campaign(lab, FLAT, top="hindsight")
    assert lab.do().claims == {KEY: CONVERGED.replace("a stronger reference planner", "a looser hindsight bound").replace("reference planner", "hindsight bound")}


# ------------------------------------------------------------------ 4a: the line that carries every choice
TEN_RISE = [200] * 15 + [216] * 5


def test_only_the_line_says_which_anchors_are_read(lab):
    """prof-stats' probe: the bound lies twice as far away and would make ten rising curves flat. The decision names it, but not in its line."""
    bound, other = lab.anchor("hindsight", times=2), lab.anchor("naive")
    lab.decision(f"The colour of a figure, with {bound}.")
    campaign(lab, TEN_RISE, text=lambda ids: lab.line(ids) + f"\nNS_h is printed beside it, with {bound}; {other} is not used.")
    got = lab.do()
    assert got.claims == {KEY: COUNTED.format(10, 0, 0)} and got.result["fallback"] is False
    assert got.result["campaign_decision"] == lab.decided


def test_another_decision_cannot_bring_other_anchors(lab):
    """prof-rl's probe A: an older decision names an oracle with a larger gap. With no line it is not read, and with one there are two."""
    lab.decision(f"Scored with {lab.anchor('naive')} and {lab.anchor('oracle', times=5)}.")
    campaign(lab, TEN_RISE)
    assert lab.do().result["metrics"]["rising"] == 10


def test_two_decisions_with_the_line_stop_it(lab):
    older = lab.decision(lab.line({"naive": lab.anchor("naive"), "oracle": lab.anchor("oracle", times=5)}))
    campaign(lab, TEN_RISE)
    refused(lab, [older, lab.decided, "2 decisions", "D-0608"])


@pytest.mark.parametrize("fault", ["another_oracle", "a_typing_error", "the_bound"])
def test_a_line_can_be_corrected_before_the_first_training(lab, capsys, fault):
    """D-0608. The program says which decision replaced which, and what changed."""
    own, other = {}, lab.anchor("hindsight" if fault == "the_bound" else "oracle", times=5)

    def wrong(ids):
        own.update(ids)
        lab.first = {"another_oracle": lab.line(ids, oracle=other), "a_typing_error": lab.line(ids, config="c1"), "the_bound": lab.line({"naive": ids["naive"], "hindsight": other})}[fault]
        return lab.first

    def correct(lab):
        lab.older, lab.decided = lab.decided, lab.decision(lab.line(own), lab.decided)
    campaign(lab, TEN_RISE, text=wrong, before=correct)
    got, right = lab.do(), own["oracle"]
    changed = {"another_oracle": {"oracle": [other, right]}, "a_typing_error": {"line": [lab.first, lab.line(own)]}, "the_bound": {"hindsight": [other, None], "oracle": [None, right]}}[fault]
    assert got.result["metrics"]["rising"] == 10 and got.result["campaign_decision"] == lab.decided
    assert got.result["replaced_lines"] == [{"decision": lab.older, "replaced_by": lab.decided, "changed": changed}]
    out = capsys.readouterr().out
    assert f"{lab.decided} replaced the line of {lab.older} before the first training of a final seed: " in out and all(f"{k}: {a or 'nothing'} -> {b or 'nothing'}" in out for k, (a, b) in changed.items())


TRAININGS = pytest.mark.parametrize("kind, exit", [("dev", 0), ("smoke", 0), ("tune", 0), ("official", 1), ("dev", None)], ids=["dev", "smoke", "tune", "official_and_failed", "broken_off"])


def late(lab, start, corrected):
    """The one training is before a correction, or before the only line."""
    def correct(lab):
        start()
        lab.newer = lab.decision(lab.line({"naive": lab.anchor("naive"), "oracle": lab.anchor("oracle", times=5)}), lab.decided)
    if not corrected:
        start()
    campaign(lab, TEN_RISE, before=correct if corrected else None)
    refused(lab, [f": {lab.decided} superseded by {lab.newer}. " if corrected else f": {lab.decided}. ", "after the first", "D-0608"])


@TRAININGS
def test_any_training_of_a_final_seed_closes_the_time_for_a_correction(lab, kind, exit):
    """prof-rl's probe J and prof-stats' A1: the curve of such a run is that of the official one."""
    late(lab, lambda: lab.train(100, TEN_RISE, kind=kind, exit=exit, campaign=None), True)


@TRAININGS
def test_the_first_line_comes_before_any_training_of_a_final_seed(lab, kind, exit):
    """prof-rl's probe J0."""
    late(lab, lambda: lab.train(100, TEN_RISE, kind=kind, exit=exit, campaign=None), False)


LOOP = ["bash", "-c", "for s in 100 101; do HARNESS_SEED=$s python -m experiments.ppo.run; done"]


@pytest.mark.parametrize("corrected", [True, False], ids=["a_correction", "the_first_line"])
@pytest.mark.parametrize("arm, kind, seed, cmd", [
    ("smoke", "smoke", 100, TRAIN), ("ppo-ref", "dev", 100, TRAIN), ("smoke", "smoke", 100, ["python", "experiments/ppo/run.py"]), ("ppo", "dev", 0, ["env", "HARNESS_SEED=100", *TRAIN]),
    ("smoke", "smoke", None, LOOP), ("ppo", "dev", 100, ["python", "another_script.py"])],
    ids=["as_smoke", "as_ppo_ref", "by_its_file", "seed_in_the_command", "seeds_in_a_loop", "as_ppo_by_another_script"])
def test_a_training_closes_the_time_whatever_it_is_filed_as(lab, arm, kind, seed, cmd, corrected):
    """Round 3: prof-rl's probes R and V, and prof-stats' first finding."""
    late(lab, lambda: lab.run(arm, cmd, kind=kind, seed=seed, files=None), corrected)


def test_other_runs_close_nothing(lab, capsys):
    """The new line is the old one word for word, and the output says that no field changed."""
    def others(lab):
        lab.train(0, kind="dev", campaign=None)
        lab.run("ppo-ref", TRAIN, kind="dev", seed=200, files=None)
        lab.run("ppo", ["env", "HARNESS_SEED=1", *TRAIN], kind="dev", seed=0, files=None)
        lab.run("ppo", ["env", "FILE=final-100.json", *TRAIN], kind="dev", seed=0, files=None)
        lab.run("smoke", ["python", "another_script.py"], kind="smoke", seed=100, files=None)
        lab.run("ppo", [*PLAY, "100"], kind="dev", seed=100, files=None)
        lab.decided = lab.decision(lab.line(own), lab.decided)
    own = {"naive": lab.anchor("naive"), "oracle": lab.anchor("oracle")}
    campaign(lab, text=lambda ids: lab.line(own), before=others)
    lab.made |= own
    got = lab.do().result
    assert got["campaign_decision"] == lab.decided and got["replaced_lines"][0]["changed"] == {}
    assert "before the first training of a final seed: no field\n" in capsys.readouterr().out


def test_a_line_cannot_be_corrected_after_all_trainings(lab):
    ids = campaign(lab)
    refused(lab, [f": {lab.decided} superseded by {lab.decision(lab.line(ids), lab.decided)}. ", "after the first", "D-0608"])


def test_of_two_lines_none_can_be_taken_back_after_the_first_training(lab):
    older = lab.decision(lab.line({"naive": lab.anchor("naive"), "oracle": lab.anchor("oracle")}))
    campaign(lab)
    refused(lab, [older, "superseded by " + lab.decision("Another text.", older), "after the first"])


def test_a_line_that_was_only_taken_back_leaves_none(lab):
    campaign(lab, before=lambda lab: lab.decision("Another text.", lab.decided))
    refused(lab, ["0 decisions", "CURVES 4.3"])


def test_a_superseded_decision_stops_it(lab):
    """prof-rl's probe I."""
    campaign(lab)
    refused(lab, [lab.decided, "superseded by " + lab.decision("Another text.", lab.decided), "D-0608"])


def test_a_decision_after_the_analysis_began_is_not_read(lab):
    campaign(lab)
    assert lab.do(after=lambda lab: lab.decision("Another text.", lab.decided)).result["metrics"]["flat"] == 5


def test_without_the_line_it_stops(lab):
    campaign(lab, text=lambda ids: f"train-v1 is scored with {ids['naive']} and {ids['oracle']}.")
    refused(lab, ["0 decisions", "CURVES 4.3"])


RUN = "R-20990101-000000-000000"


@pytest.mark.parametrize("says, fields", [
    ("not of the form", {"config": "c1"}), ("not of the form", {"campaign": "train-v2"}), ("not of the form", {"naive": "naive"}), ("not of the form", {"hindsight": RUN}), ("not of the form", {"note": "x"}),
    ("configuration", {"config": C2}), ("index", {"index": C2}), ("no run of naive", {"naive": RUN}), ("no run of oracle", {"oracle": RUN})])
def test_the_line_is_whole_and_fits_the_runs(lab, says, fields):
    campaign(lab, text=lambda ids: lab.line(ids, **fields))
    refused(lab, [lab.decided, says])


def test_a_run_in_the_line_is_of_the_arm_that_it_stands_for(lab):
    campaign(lab, text=lambda ids: lab.line(ids, oracle=ids["naive"]))
    refused(lab, [lab.decided, "no run of oracle"])


@pytest.mark.parametrize("change", [lambda c: c.update(fallback="D-0001"), lambda c: c.update(campaign_decision="D-0001"), lambda c: c.pop("stale")], ids=["fallback", "a_decision", "without_stale"])
def test_the_configuration_names_stale_runs_and_nothing_else(lab, change):
    campaign(lab)
    change(lab.config)
    refused(lab, "`stale` and nothing else")


@pytest.mark.parametrize("who", [103, "naive", "oracle", "dev 104"])
def test_a_stale_run_stops_it(lab, who):
    lab.config["stale"] = {campaign(lab)[who]: "D-0077"}
    refused(lab, [lab.made[who], "stale by D-0077", "D-0608"])


def test_a_stale_run_that_is_not_read_does_not(lab):
    campaign(lab, before=lambda lab: lab.config.update(stale={lab.train(101, exit=1, files=None): "D-0077"}))
    assert lab.do().result["metrics"]["flat"] == 5


# ------------------------------------------------------------------ 4: the score of a checkpoint
def test_a_pair_without_ns_is_left_out_and_listed(lab):
    def two_levels(result, rows):
        for e in rows[-10:]:
            e["profit"] = earns(e["world_id"], 200 if e["world_id"] == "D1" else 360)
    campaign(lab, anchors={"oracle": {("D1", 1000): {"profit": 1000}, ("D1", 1001): None}}, trains={104: {"change": two_levels}},
             repeats={104: {p: earns(p[0], 360) for p in PAIRS if p[0] == "D2"}})
    tables = lab.do()
    got = tables.result
    assert {(r["pairs_with_ns"], r["pairs_without_ns"]) for r in tables.seeds} == {("8", "2")}
    assert got["pairs_without_ns"] == [["D1", 1000, "D <= 0"], ["D1", 1001, "no episode of oracle"]]
    assert (got["metrics"]["pairs"], got["metrics"]["pairs_without_ns"]) == (10, 2)
    assert got["seeds"]["104"]["curve"][-1]["ns"] == pytest.approx(0.75)


def test_the_spread_of_a_drift_over_the_pairs(lab):
    def on_one_world(result, rows):
        for i, e in enumerate(rows):
            if e["world_id"] == "D2":  # ten episodes a point: the first ten points, which do not count, and the last five
                e["profit"] = earns("D2", 280 if i < 100 else 208 if i >= 150 else 200)
    campaign(lab, trains={104: {"change": on_one_world}}, repeats={104: {p: earns(p[0], 208) for p in PAIRS if p[0] == "D2"}})
    got = lab.do()
    assert got.result["seeds"]["104"]["delta_flat"] == pytest.approx(0.01) and got.result["seeds"]["104"]["sd_over_pairs"] == pytest.approx(math.sqrt(10 * 0.0001 / 9))
    assert {r["training_seed"]: r["drift_sd_over_pairs"] for r in got.seeds} == {str(k): "0.011" if k == 104 else "0.000" for k in SEEDS}


def test_the_input_shares_stand_beside_each_point(lab):
    campaign(lab, trains={100: {"change": lambda result, rows: rows[23].update(untrained_input_days=4, clip_input_days=3)}})
    curves = {k: s["curve"] for k, s in lab.do().result["seeds"].items()}
    assert (curves["100"][2]["untrained"], curves["100"][2]["clipped"]) == (0.04, 0.03)
    assert {(x["untrained"], x["clipped"]) for k, c in curves.items() for x in c if (k, x["checkpoint"]) != ("100", 3)} == {(0, 0)}


@pytest.mark.parametrize("drift, shown", [(0.0249, "0.0249"), (-0.0249, "-0.0249"), (0.025, "0.025"), (0.1, "0.100"), (0.0, "0.000"), (0.0002, "0.0002")])
def test_a_drift_is_printed_so_that_it_shows_its_reading(drift, shown):
    assert program().shown(drift) == shown


# ------------------------------------------------------------------ 4a: the check before any training
def before_training(lab, change=None, how=None, top="oracle", study=None, **fields):
    """The two anchors and their line, and no training. change and how: of the second anchor's episodes and of its run. study: what the trainings' configuration has instead."""
    at = lambda *names: [str(lab.root / f"{n}.json") for n in names]
    study = {"arm": "ppo", "train_worlds": at("t1"), "curve_worlds": at("D1", "D2"), "curve_seeds": [1000, 1001, 1002, 1003, 1004]} | {k: at(*v) if "worlds" in k else v for k, v in (study or {}).items()}
    lab.training = json.dumps(study)  # the harness hashes this file
    lab.made = {"naive": lab.anchor("naive"), top: lab.anchor(top, change, **how or {})}
    lab.decided = lab.decision(lab.line(lab.made, **{"config": hashlib.sha256(lab.training.encode()).hexdigest()} | fields))
    return lab.made


@pytest.mark.parametrize("top", ["oracle", "hindsight"])
def test_the_check_says_that_the_line_holds(lab, capsys, top):
    ids = before_training(lab, top=top)
    lab.do(check=lab.training)
    out = capsys.readouterr().out
    assert f"the line holds: {lab.decided}" in out and ids["naive"] in out and ids[top] in out
    assert not list(lab.out.iterdir())


@pytest.mark.parametrize("says, kw", [
    ("not of the form", {"config": "c1"}), ("configuration", {"config": C2}), ("index", {"index": C2}), ("no run of oracle", {"oracle": RUN}),
    ("not official", {"how": {"kind": "dev"}}), ("did not end ok", {"how": {"exit": 1}}), ("did not end ok", {"how": {"exit": None}}),
    ("lacks 1 of the 10 dev pairs", {"change": {("D1", 1002): None}}), ("lacks 1 of the 10 dev pairs", {"change": {("D1", 1002): {"world_sha256": "x"}}})],
    ids=["form", "configuration", "index", "no_such_run", "not_official", "failed", "not_ended", "a_pair_less", "another_version"])
def test_the_check_says_what_is_wrong(lab, says, kw):
    before_training(lab, **kw)
    refused(lab, [says], check=lab.training)


@pytest.mark.parametrize("says, study", [
    ("train_worlds", {"train_worlds": []}), ("train_worlds", {"train_worlds": ["t1", "D1"]}), ("curve_worlds", {"curve_worlds": ["D1"]}), ("curve_worlds", {"curve_worlds": ["D1", "D1", "D2"]}),
    ("curve_worlds", {"curve_worlds": ["D1", "D3"]}), ("1000 to 1004", {"curve_seeds": [1000]}),
    ("lacks curve_worlds, train_worlds", None)],
    ids=["a_train_world_less", "a_dev_world_trained_on", "a_dev_world_less", "a_dev_world_twice", "a_world_of_no_index", "one_seed", "another_file"])
def test_the_check_wants_the_studys_worlds_and_seeds_in_the_configuration(lab, says, study):
    """prof-rl's probe Q: seen before ten trainings are paid for."""
    before_training(lab, study=study)
    if study is None:
        lab.training = '{"arm": "ppo", "curve_seeds": [1000, 1001, 1002, 1003, 1004]}'
        lab.decided = lab.decision(lab.line(lab.made, config=hashlib.sha256(lab.training.encode()).hexdigest()), lab.decided)
    refused(lab, ["config.json", says], check=lab.training)


def test_a_bound_that_is_not_there_stops_the_check(lab):
    """prof-rl's probe S (4.5)."""
    gone = {("D1", 1002): {"hindsight_bound": None}}
    run = before_training(lab, gone, top="hindsight")["hindsight"]
    refused(lab, [run, "no proven bound on D1/1002"], check=lab.training)


def test_a_bound_that_is_not_there_stops_the_analysis(lab):
    ids = campaign(lab, top="hindsight", anchors={"hindsight": {("D1", 1002): {"hindsight_bound": None}}})
    refused(lab, [ids["hindsight"], "no proven bound on D1/1002"])


def test_the_check_reads_the_files_that_the_ledger_has(lab):
    path = lab.runs / before_training(lab)["oracle"] / "episodes.jsonl"
    path.write_text(path.read_text() + "\n")
    refused(lab, ["episodes.jsonl", lab.made["oracle"]], check=lab.training)


def test_the_check_finds_the_line_in_force(lab, capsys):
    before_training(lab, config="c1")
    older = lab.decided
    refused(lab, "not of the form", check=lab.training)
    lab.out.rmdir(), lab.events.pop()  # that analysis is taken back, so that its run ID is free
    lab.decided = lab.decision(lab.line(lab.made, config=hashlib.sha256(lab.training.encode()).hexdigest()), older)
    lab.do(check=lab.training)
    assert f"the line holds: {lab.decided}" in (out := capsys.readouterr().out) and f"{lab.decided} replaced the line of {older}" in out


def test_the_check_is_an_analysis_run_of_the_two_anchors(lab):
    ids = before_training(lab)
    refused(lab, "kind analysis", kind="dev", check=lab.training)
    lab.out.rmdir(), lab.events.pop()  # that analysis is taken back, so that its run ID is free
    refused(lab, ["inputs", ids["oracle"]], ids["naive"], check=lab.training)


# ------------------------------------------------------------------ 5: the starts
def test_the_starts_of_each_seed(lab):
    def earlier(lab):
        lab.train(101, exit=1, files=None)
        lab.train(101, exit=None, files=None)
        lab.train(102, [200] * 15 + [280] * 5, kind="dev", campaign=None)
        lab.run("ppo-ref", TRAIN, campaign="train-v1", seed=104, files=None, exit=1)
        lab.run("ppo", [*PLAY, "103"], campaign="dev-v1", seed=103, files=None, exit=1)
        lab.run("smoke", ["bash", "-c", LOOP[2].replace("100 101", "105 106")], kind="smoke", files=None)
    campaign(lab, before=earlier)
    got = lab.do(after=lambda lab: lab.train(105, exit=None, files=None))
    assert {int(r["training_seed"]): int(r["starts"]) for r in got.seeds} == dict.fromkeys(SEEDS, 1) | {101: 3, 102: 2, 104: 2, 105: 2, 106: 2}
    assert {int(r["training_seed"]): r["reading"] for r in got.seeds} == READINGS
    assert got.result["last_event"] == [lab.last["seq"], lab.last["hash"]]
    log = R.Log(lab.events[:lab.last["seq"]], {}, {"stale": {}}, {}, {}, {}, {}, ())
    theirs = R.report(R.Checked(records={}, missing={}, log=log))["training_runs_started"]  # the count that confirm.py's checks print
    assert {r["seed"]: r["n"] for r in theirs if r["arm"] == "ppo"} == dict.fromkeys(SEEDS, 1) | {101: 3, 102: 2}  # by the arm that a run is filed as


@pytest.mark.parametrize("beside", [False, True], ids=["alone", "beside_the_right_one"])
def test_a_completed_official_training_filed_as_another_arm_stops_it(lab, beside):
    def second(lab):
        lab.other = lab.run("ppo-ref", TRAIN, seed=104, campaign="train-v1", files=None)
    campaign(lab, before=second if beside else None)
    if not beside:
        next(e for e in lab.events if e["data"].get("run_id") == lab.made[104])["data"]["arm"] = "ppo-ref"
    refused(lab, ["seed 104", f"{lab.other if beside else lab.made[104]} of train-v1, filed as ppo-ref"])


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
    ("same files", {"trains": {103: altered(files={"final.json": C2}) | {"config": C2}}}),
    ("the ledger has", {"trains": {103: {"config": C2}}}), ("the ledger has", {"trains": {103: altered(train_seed=104)}}),
    (["one version", "D2"], {"trains": {103: moved(lambda e: (e["checkpoint"], e["world_id"], e["eval_seed"]) == (4, "D2", 1003))}}),
    (["one version", "D2"], {"trains": {k: moved(lambda e: (e["world_id"], e["eval_seed"]) == ("D2", 1003)) for k in SEEDS}}),
    (["one version", "D2"], {"trains": {109: moved(lambda e: e["world_id"] == "D2")}}),
    ("another version of D1", {"anchors": {"naive": {("D1", 1002): {"world_sha256": "x"}}}}), ("another version of D1", {"anchors": {"oracle": {("D1", 1002): {"world_sha256": "x"}}}}),
    ("curve_worlds", {"trains": {k: altered(config={"curve_worlds": ["D1.json"]}) for k in SEEDS}}),
    ("1000 to 1004", {"trains": {k: altered(config={"curve_seeds": [1000, 1001, 1002, 1003, 1005]}) for k in SEEDS}}),
    ("episodes", {"trains": {103: {"change": lambda result, rows: rows.pop()}}}),
    ("holds moved", {"trains": {103: {"change": lambda result, rows: rows[5].update(held_input_days=1)}}}),
    ("1 to 20", {"trains": {103: {"change": lambda result, rows: result["checkpoints"].reverse()}}}),
    (["seed 103", "D1", "1002", "D-0608"], {"repeats": {103: {("D1", 1002): 1000.0000000001}}}), (["seed 109", "D2", "1004"], {"repeats": {109: {("D2", 1004): None}}})],
    ids=["failed", "no_end", "of_kind_dev_alone", "another_campaign", "two_of_train_v1", "one_in_a_second_campaign", "other_code", "another_configuration", "another_configuration_file",
         "a_configuration_not_on_record", "another_seed_on_record", "a_world_in_two_versions_at_one_point", "a_world_in_two_versions_by_evaluation_seed", "a_world_in_two_versions_by_run",
         "naive_elsewhere", "oracle_elsewhere", "a_dev_world_less", "other_evaluation_seeds", "an_episode_less", "a_held_input_moved", "checkpoints_in_another_order", "dev_v1_differs", "dev_v1_lacks_a_pair"])
def test_curves_that_are_not_the_ten_final_ones_are_refused(lab, says, kw):
    campaign(lab, **kw)
    refused(lab, says)


def test_every_completed_run_of_dev_v1_agrees(lab):
    """The stricter reading of event 3225: a second run of a seed there is compared too, and not the first alone."""
    lab.made["again"] = campaign(lab) and lab.repeat(103, 0, {("D1", 1002): 1000.5})
    refused(lab, ["seed 103", "D1", "1002"])


def differs(lab, train=103, dev="dev 103", **more):
    """7.1: a decision that names the cause of a mismatch between these two runs."""
    return lab.decision(f"DIFFERS 7.1 | train={lab.made[train]} | dev={lab.made[dev]} | cause=another version of a library\nThe rest.", **more)


def test_a_mismatch_with_a_cause_leaves_the_curves_in_use_and_is_printed(lab):
    campaign(lab, repeats={103: {("D1", 1002): 1000.5}})
    name = differs(lab)
    got = lab.do()
    assert {int(r["training_seed"]): r["reading"] for r in got.seeds} == READINGS and got.claims == {KEY: COUNTED.format(3, 5, 2)}
    assert {int(r["training_seed"]): r["dev_v1"] for r in got.seeds} == dict.fromkeys(SEEDS, "the same") | {103: f"differs on 1 pair ({name})"}
    assert got.result["differs_from_dev_v1"] == [{"training_seed": 103, "world_id": "D1", "eval_seed": 1002, "train_v1": 1000.0, "dev_v1": 1000.5, "decision": name, "cause": "another version of a library"}]


def test_a_cause_that_was_mistyped_can_be_corrected(lab):
    campaign(lab, repeats={103: {("D1", 1002): 1000.5}})
    name = differs(lab, supersedes=lab.decision("DIFFERS 7.1 | a line with a fault"))
    assert lab.do().result["differs_from_dev_v1"][0]["decision"] == name


@pytest.mark.parametrize("change, decide", [
    ({("D1", 1002): 1000.5}, lambda lab: differs(lab, dev="dev 104")), ({("D1", 1002): 1000.5}, lambda lab: differs(lab, train=104)),
    ({("D1", 1002): 1000.5}, lambda lab: lab.decision("Another text.", differs(lab))), ({("D1", 1002): None}, differs)], ids=["another_run_of_dev_v1", "another_training", "superseded", "a_pair_is_not_there"])
def test_a_mismatch_that_no_decision_explains_stops_it(lab, change, decide):
    campaign(lab, repeats={103: change})
    decide(lab)
    refused(lab, ["seed 103", "D1", "1002"])


def test_dev_v1_was_played_on_the_same_version_of_a_world(lab):
    """prof-rl's probe D: the same profits on another version. No decision lets that pass."""
    campaign(lab)
    lab.made["again"] = lab.repeat(103, 0, world_sha256="x")
    differs(lab, dev="again")
    refused(lab, ["seed 103", "another version"])


def test_a_line_after_all_trainings_is_late(lab):
    """7.1 wants the decision before the campaign's first run."""
    campaign(lab, text=lambda ids: "Nothing yet.")
    refused(lab, [lab.decision(lab.line(lab.made)), "after the first"])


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
    ids = campaign(lab, text=lambda ids: lab.line(ids, naive=own))
    refused(lab, [own, says], *(ids | {"naive": own}).values())


@pytest.mark.parametrize("who, file", [(100, "result.json"), (100, "episodes.jsonl"), (100, "arm_process.jsonl"), ("naive", "episodes.jsonl"), ("dev 104", "episodes.jsonl")])
def test_a_file_that_is_read_is_the_one_that_the_ledger_has(lab, who, file):
    path = lab.runs / campaign(lab)[who] / file
    path.write_text(path.read_text() + "\n")
    refused(lab, [file, lab.made[who]])


@pytest.mark.parametrize("who, file", [("oracle", "episodes.jsonl"), ("oracle", "result.json"), (100, "episodes.jsonl"), (100, "arm_process.jsonl"), ("dev 104", "episodes.jsonl")])
def test_a_file_without_a_hash_in_the_ledger_is_not_read(lab, who, file):
    """prof-rl's probe C."""
    run = campaign(lab)[who]
    del next(e for e in lab.events if e["type"] == "run_end" and e["data"]["run_id"] == run)["data"]["files"][file]
    refused(lab, [file, run])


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
    rows = R.dev_records(ledger, lab.runs, [lab.made[105]], constructed=True)
    with pytest.raises(R.Refused, match="was played twice in the runs given"):
        A.sensitivity_records(rows, ["H2"], {})
    log = R.Log(lab.events, {}, {"lost_remote": [], "stale": {}}, {}, {}, {}, {}, ())
    R.read_runs(log, lab.runs, True)
    assert {k[1:]: r["checkpoint"] for k, r in log.runs[lab.made[105]].records.items()} == {(*p, 105): 20 for p in PAIRS}

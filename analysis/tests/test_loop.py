"""The mode `loop` of analysis/pilot.py: protocol 4.2's verdict on each attempt of T3.6's loops (T3.6a). The answers are in
docs/review_responses/T3.6a-expected.md, worked out by hand before this file and before that code; "section n" is that page's. Every run here is
constructed, on the reference arms of test_pilot_runs.py. A test whose name begins with `test_reading_` holds a reading of section 10."""
import datetime as dt
import json
from types import SimpleNamespace

import constructed as C
import pytest
import test_pilot_runs as T
from test_pilot_runs import SEEDS, WORLDS, near, one, rows

from analysis import records as R

PTO, TRAIN, BASESTOCK = "experiments/arms/pto.py", "experiments/ppo/train.py", "experiments/arms/basestock.py"
SHARED = dict.fromkeys(("experiments/evaluate.py", "experiments/ppo/run.py", "experiments/arms/ppo.py", "src/storegym/env.py"), "c" * 64)  # what a training records besides
FILE = {"pto": "d" * 64, "ppo": "e" * 64}  # each arm's file at attempt 0
E = 10_000
SCORES = ((80, 160), (84, 168), (94, 188))  # the pilot's three seeds in section 3: 0.40, 0.42 and 0.47
CRASH = None, None


class Loop(T.Pilot):
    """The laboratory of the first pilot, with the runs of pto and ppo, neither of which writes by_sku.jsonl."""

    def __init__(self, root, monkeypatch):
        super().__init__(root, monkeypatch)
        self.file("T1", 1, folder="worlds/open/train")
        self.arms_file = root / "configs/arms.json"
        self.arms_file.parent.mkdir()
        self.arms_file.write_text("{}")

    def version(self, arm, a, b=None, *, before=20, kind="tune", at_0=False, seed=0, early=0, days=E, train=None, campaign=None, change=None, exit=1, ended=True, sim=None, words=(), **config):
        """One run that earns `a` above naive on the first four pairs and `b` on the others; a None: it crashed. before: how much less it has earned before the
        tail. exit, ended: how a crash ended. sim: the freeze it started under. For ppo, early: what checkpoints 1 to 19 earn above naive, or {checkpoint: that}, a pair as (a, b) or one number; days and config: what it was
        trained with. change(records, result, process): what it writes otherwise."""
        lab = self.lab
        lab.now += dt.timedelta(minutes=1)
        rid, ppo, file = f"R-{lab.now:%Y%m%d-%H%M%S}-{len(lab.events):06x}", arm == "ppo", train or (FILE[arm] if at_0 else "b" * 64)
        paths = [self.worlds[w].path for w in WORLDS]
        config = {"arm": "ppo", "store_days": days, "train_worlds": [self.worlds["T1"].path], "curve_worlds": paths, "curve_seeds": [*SEEDS], "side_by_side": 3,
                  "arms_file": "configs/arms.json", "timing": False} | config
        name = f"configs/ppo-{days}.json"
        files = {x: R.sha(self.root / x) for x in (*config["train_worlds"], *paths, config["arms_file"])} | SHARED | {TRAIN: file, name: C.sha(json.dumps(config).encode())}
        lab.event("run_start", "run-operator", {
            "run_id": rid, "arm": arm, "kind": kind, "worlds": "train" if ppo else "dev", "campaign": campaign, "inputs": [], "freezes": {"sim": sim} if sim else {}, "seed": seed if ppo else None,
            "config": name if ppo else None, "config_sha": files[name] if ppo else None,
            "cmd": ["env", *words, *(["python", "-m", "experiments.ppo.run"] if ppo else [*C.START, "--arm", arm, "--world", *paths, "--seeds", *map(str, SEEDS)])]})
        folder = lab.runs / rid
        folder.mkdir(parents=True)
        if a is not None:
            records, process = [], []
            for k in range(1, 21) if ppo else (None,):
                here = early.get(k, (a, b)) if isinstance(early, dict) else (a, b) if k in (None, 20) else early
                for w, s in ((w, s) for w in WORLDS for s in SEEDS):
                    first, last = here if isinstance(here, tuple) else (here, here)
                    profit = 30 + (first if self.worlds[w].first == 1 or last is None else last)
                    records.append(({"checkpoint": k} if ppo else {}) | lab.record(arm, w, s, seed if ppo else None, rid, campaign, "dev", "dev") | T.sums(None, 1) | {
                        "world_sha256": self.worlds[w].sha, "days_run": 3, "sku_days": 18, "profit": profit, "profit_before_tail": profit - before} | (
                            {"held_input_days": 0, "untrained_input_days": 0, "clip_input_days": 0, "clip_input_days_by_field": {"pipeline": {"clipped": 0, "input_days": 3}}} if ppo else {}))
                    process.append(({"checkpoint": k} if ppo else {}) | {"constructed": True, "world_id": w, "eval_seed": s, "files": (
                        {"checkpoint.pt": f"{rid}-{k}", TRAIN: file} if ppo else {PTO: file, BASESTOCK: "c" * 64})})
            result = {"constructed": True, "metrics": {"episodes": len(records)}} if not ppo else {
                "constructed": True, "metrics": {"store_days": days}, "arm": "ppo", "train_seed": seed, "config": config, "files": files,
                "checkpoints": [{"checkpoint": k, "sha256": f"{rid}-{k}", "store_days": k * days // 20, "never_varied": []} for k in range(1, 21)]}
            if change:
                change(records, result, process)
            for x, own in ("episodes", records), ("arm_process", process):
                (folder / f"{x}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in own))
            (folder / "result.json").write_text(json.dumps(result))
        if ended:
            self.end(rid, exit if a is None else 0)
        return rid

    def aside(self, arm, *runs, why="These are no attempts"):
        """{run: the decision that names the arm and these runs}."""
        return dict.fromkeys(runs, self.lab.decision(f"{why}, of {arm}: {', '.join(runs)}."))

    def files_of(self, rid):
        folder = self.lab.runs / rid
        return {f.relative_to(folder).as_posix(): {"sha": R.sha(f), "bytes": f.stat().st_size} for f in sorted(folder.rglob("*")) if f.is_file()}

    def end(self, rid, exit=0):
        self.lab.event("run_end", "run-operator", {"run_id": rid, "exit": exit, "seconds": 1.0, "metrics": None, "files": self.files_of(rid)})

    def loop_of(self, arm, *attempt_0, **more):
        """The configuration's entry of the arm, with these runs as attempt 0. The decision has to be filed before they start, so hashed() comes first."""
        self.config["attempts"] = {arm: {"attempt_0": [*attempt_0], "decision": self.hashed_by, "hash": FILE[arm], "stale": {}, "no_attempt": {}} | more}
        return self.config["attempts"][arm]

    def hashed(self, arm):
        self.hashed_by = self.lab.decision(f"Attempt 0 of {arm} is the file with the sha256 {FILE[arm]}.")

    def pto(self, *which, **more):
        """pto's loop: attempt 0 and the attempts, each (a, b), (a, b, what else) or CRASH. Every run, crashed or not."""
        self.hashed("pto")
        runs = [self.version("pto", *x[:2], **{"at_0": not i, "words": [f"ATTEMPT_0_SHA256={FILE['pto']}"] if not i else ()} | (x[2] if len(x) > 2 else {})) for i, x in enumerate(which)]
        self.loop_of("pto", runs[0], **more)
        return runs

    def trainings(self, scores=SCORES, early=None, **more):
        """The pilot's three trainings. Their curves are flat from checkpoint 11 on, so E is not doubled, unless `early` says otherwise."""
        return [self.version("ppo", *x, seed=k, early=dict.fromkeys(range(1, 11), 0) if early is None else early, **more) for k, x in enumerate(scores)]

    def reading(self, trained, anchors, mode="read"):
        """The run of experiments.ppo.pilot that read these trainings beside the runs of naive and oracle: its own functions on the constructed files. Its ID."""
        from experiments.ppo import pilot as PP
        self.env.setattr(PP, "DEV_SEEDS", [*SEEDS])
        ledger, given = {e["data"]["run_id"]: e["data"] for e in self.lab.events if e["type"] == "run_start"}, SimpleNamespace(id="R-E")

        def finished(rid):
            return SimpleNamespace(id=rid, folder=self.lab.runs / rid, result=json.loads((self.lab.runs / rid / "result.json").read_text()), filed={
                "seed": ledger[rid]["seed"], "config": ledger[rid].get("config"), "config_sha": ledger[rid]["config_sha"], "host": "constructed", "seconds": 1.0})
        runs = [finished(x) for x in (*trained, *anchors)]
        given.result = {"metrics": {"E": E, "hours": 8.0}, "train_py": runs[0].result["files"][TRAIN]}
        given.filed = {"files": {"pilot.json": {"sha": runs[0].filed["config_sha"]}}}
        index = {"worlds": [{"family": "dev" if w in WORLDS else "train", "sha256": x.sha} for w, x in self.worlds.items()]}
        self.lab.now += dt.timedelta(minutes=1)
        rid = f"R-{self.lab.now:%Y%m%d-%H%M%S}-{len(self.lab.events):06x}"
        begin = {"run_id": rid, "arm": "t3.5-pilot", "kind": "analysis", "worlds": None, "campaign": None, "inputs": [], "freezes": {}, "seed": None, "config_sha": None}
        self.lab.event("run_start", "run-operator", begin | {"cmd": ["python", "-m", "experiments.ppo.pilot", mode]})
        found = PP.read([given, *runs], index) if mode == "read" else {"metrics": {"E": E, "hours": 8.0}}
        (self.lab.runs / rid).mkdir()
        (self.lab.runs / rid / "result.json").write_text(json.dumps({"constructed": True} | found | {"inputs": ["R-E", *trained, *anchors]}))
        self.end(rid)
        return rid

    def ppo(self, *later, scores=SCORES, **more):
        """ppo's loop: the pilot, its reading, and the attempts after attempt 0. (The inputs, every run of the loop.)"""
        anchors = self.references()
        self.hashed("ppo")
        trained = self.trainings(scores, at_0=True)
        read = self.reading(trained, anchors[:2])
        runs = [trained[0], *(self.version("ppo", *x[:2], **(x[2] if len(x) > 2 else {})) for x in later)]
        own = self.loop_of("ppo", trained[0], pilot=read, **more)
        own["no_attempt"] |= self.aside("ppo", *trained[1:])
        return [*anchors, read, *(run for run, x in zip(runs, (scores[0], *later), strict=True) if x[0] is not None), *trained[1:]], runs

    def judged(self, arm, inputs, **more):
        return self.read("loop", inputs, more=("--arm", arm), **more)

    def stops(self, arm, inputs, words, **more):
        return self.refused("loop", inputs, words, more=("--arm", arm), **more)


@pytest.fixture
def lab(tmp_path, monkeypatch):
    return Loop(tmp_path, monkeypatch)


def verdicts(file):
    """{the version: (m, c, the mean of the e, its verdict, what refused it)}."""
    return {r["arm"]: (r["m"], r["c"], r["mean_e"], r["kept"], r["refused_by"]) for r in rows(file, "attempts")}


def loop(o):
    r = one(o, "loop")
    return int(r["attempts"]), int(r["left_of_30"]), r["kept_version"], r["stop"]


FIRST = ("", "", "", "yes", "")
LISTED = ("", "", "", "", "")
PTO_LOOP = ((80, 80), CRASH, (100, 100), (110, 100), (130, 130, {"before": 60}))
PPO_LOOP = ((90, 170, {"early": 250}), (110, 190), CRASH, (150, 230, {"before": 90}))


# ------------------------------------------------------------------------------------------------- 3. the loops
def test_the_heuristics_loop_goes_on_from_the_pilots(lab):
    """Attempts 0 to 5 have in both modes the same row."""
    lab.add = {("heuristic", n, u, 1): more for n, more in ((6, 50), (7, 40)) for u in range(1, 9)}
    inputs = lab.whole(*T.LOOP, 6, 7, None)
    del inputs[3]  # oracle-list, which this program does not read
    o, closed = lab.judged("heuristic", inputs)
    assert {k.split()[-1]: v for k, v in verdicts(o).items()}["6"] == ("0.112500", "0.028347", "0.112500", "yes", "")
    assert {k.split()[-1]: v for k, v in verdicts(o).items()}["7"] == ("-0.037500", "0.009449", "-0.037500", "no", "c, tail")
    assert rows(o, "attempts")[8]["ended"] == "other" and verdicts(o)["heuristic, attempt 8"] == LISTED
    assert loop(o) == (8, 22, "heuristic, attempt 6", "") and o["arm"] == "heuristic" and o["mode"] == "loop"
    assert set(o["tables"]) == {"attempts", "loop", "scores", "dev_held_to_the_bound", "products_held_to_the_bound"} and set(closed) == {"attempts", "loop", "products_held_to_the_bound"}


def test_versions_and_loop_give_one_verdict_on_the_pilots_attempts(lab):
    inputs = lab.whole(*T.LOOP)
    old, _ = lab.read("versions", inputs)
    new, _ = lab.judged("heuristic", inputs[:3] + inputs[4:])
    assert rows(new, "attempts") == rows(old, "attempts") and rows(new, "loop") == rows(old, "loop")


def test_ptos_loop(lab):
    """Attempt 3 stands for one that brings a random fit: with a training term it would be refused (acceptance 4)."""
    runs = lab.pto(*PTO_LOOP)
    o, _ = lab.judged("pto", [*lab.references(), runs[0], *runs[2:]])
    assert verdicts(o) == {
        "pto, attempt 0": FIRST, "pto, attempt 1": LISTED, "pto, attempt 2": ("0.075000", "0.018898", "0.075000", "yes", ""),
        "pto, attempt 3": ("0.025000", "0.018898", "0.025000", "yes", ""), "pto, attempt 4": ("0.087500", "0.009449", "-0.062500", "no", "tail")}
    assert [r["run"] for r in rows(o, "attempts")] == runs and loop(o) == (4, 26, "pto, attempt 3", "")
    assert {r["arm"]: r["mean"] for r in rows(o, "scores")} == {"naive": "0.000", "oracle": "1.000", "hindsight": "1.346", "pto, attempt 0": "0.300", "pto, attempt 2": "0.375",
                                                               "pto, attempt 3": "0.400", "pto, attempt 4": "0.487"}
    assert [r["arm"] for r in rows(o, "scores") if r["note"]] == ["pto, attempt 3"] and "4 versions" in one(o, "scores", arm="pto, attempt 3")["note"]
    assert "threshold" not in o["tables"] and "three_fits" not in o["tables"] and not any(r["note"] for r in rows(o, "attempts"))


def test_ppos_loop(lab):
    """Acceptance 2 and 3: the last checkpoint alone, and the three scores of the pilot behind c."""
    inputs, runs = lab.ppo(*PPO_LOOP)
    o, _ = lab.judged("ppo", inputs)
    assert verdicts(o) == {
        "ppo, attempt 0": FIRST, "ppo, attempt 1": ("0.037500", "0.102417", "0.037500", "no", "c"), "ppo, attempt 2": ("0.112500", "0.105847", "0.112500", "yes", ""),
        "ppo, attempt 3": LISTED, "ppo, attempt 4": ("0.150000", "0.108759", "-0.112500", "no", "tail")}
    assert [r["run"] for r in rows(o, "attempts")] == runs and loop(o) == (4, 26, "ppo, attempt 2", "")
    r = one(o, "threshold")
    assert r["pilot"] == inputs[3] and [float(r[f"dev_score_seed_{k}"]) for k in range(3)] == [near("0.40"), near("0.42"), near("0.47")]
    assert float(r["training_noise_term"]) == near("0.0026")
    assert {r["arm"]: (r["mean"], r["episodes"]) for r in rows(o, "scores")}["ppo, attempt 1"] == ("0.438", 8)


# ------------------------------------------------------------------------------------------------- 3. the last of the 20 checkpoints
def test_a_training_with_another_seed_is_no_attempt(lab):
    inputs, _ = lab.ppo((110, 190, {"seed": 1}))
    lab.stops("ppo", inputs, "train_seed")


def drop(records, result, process):
    records.pop(3), process.pop(3)


def double(records, result, process):
    records.append(records[-1]), process.append(process[-1])


def other_file(records, result, process):
    process[5]["files"]["checkpoint.pt"] = "another"


@pytest.mark.parametrize(("change", "words"), [(drop, "has not one of all the episodes"), (double, "has not one of all the episodes"),
                                               (other_file, "played another file than that of the checkpoint")])
def test_a_training_whose_checkpoints_were_not_all_played_once_from_their_own_file(lab, change, words):
    inputs, runs = lab.ppo((110, 190, {"change": change}))
    assert runs[1] in lab.stops("ppo", inputs, words)


# ------------------------------------------------------------------------------------------------- 3. the bound of 4.5
@pytest.mark.parametrize(("above", "stops"), [(291, True), (290, False)])
def test_an_episode_of_pto_is_held_to_the_bound_as_a_whole(lab, above, stops):
    """290 above naive is the bound itself on pair u = 1. Neither arm has a line by item. There d is 1, and on the other pairs 1/20 three times and 1/40 four times:
    m is 1.25/8, the variance 0.116384 and c 2 sqrt(0.116384/8). Before the tail nothing is changed, so the mean of the e is 3/80."""
    def change(records, *_):
        records[0]["profit"] = 30 + above
    runs = lab.pto((80, 80), (90, 90), (100, 100, {"change": change}))
    inputs = [*lab.references(), *runs]
    if stops:
        assert runs[2] in lab.stops("pto", inputs, "one episode is above the hindsight bound of its pair: pto/D1-1/1000/- of R-")
    else:
        o, _ = lab.judged("pto", inputs)
        assert verdicts(o)["pto, attempt 2"] == ("0.156250", "0.241230", "0.037500", "no", "c") and one(o, "dev_held_to_the_bound")["compared"] == 48
        assert one(o, "products_held_to_the_bound")["compared"] == 24


def at_checkpoint(k, above):
    def change(records, *_):
        next(r for r in records if (r["checkpoint"], r["world_id"], r["eval_seed"]) == (k, "D1-1", 1000))["profit"] = 30 + above
    return {"change": change}


def test_an_episode_of_ppos_last_checkpoint_above_the_bound(lab):
    inputs, runs = lab.ppo((110, 190, at_checkpoint(20, 291)))
    assert runs[1] in lab.stops("ppo", inputs, "one episode is above the hindsight bound of its pair: ppo/D1-1/1000/0 of R-")


def test_reading_Q1_an_earlier_checkpoint_above_the_bound(lab):
    """The stricter of two ways to read 4.2's third case: any checkpoint, and not the scored one alone."""
    inputs, runs = lab.ppo((110, 190, at_checkpoint(7, 291)))
    text = lab.stops("ppo", inputs, "one episode is above the hindsight bound of its pair: ppo/D1-1/1000/0 at checkpoint 7 of R-")
    assert runs[1] in text and "291" not in text and "321" not in text


def test_every_checkpoint_is_counted_as_held(lab):
    inputs, _ = lab.ppo((110, 190, at_checkpoint(7, 290)))
    held = {r["on"]: (r["compared"], r["without_a_bound"], r["above"]) for r in rows(lab.judged("ppo", inputs)[0], "dev_held_to_the_bound")}
    assert [*held.values()] == [(40, 0, 0), (2 * 19 * 8 + 2 * 20 * 8, 0, 0)] and "no verdict reads" in [*held][1]


def test_an_earlier_checkpoint_on_another_world_file(lab):
    def change(records, *_):
        records[0]["world_sha256"] = "0" * 64
    inputs, runs = lab.ppo((110, 190, {"change": change}))
    assert runs[1] in lab.stops("ppo", inputs, "sha256")


def test_the_heuristic_still_needs_its_lines_by_item(lab):
    inputs = lab.whole()
    del inputs[3]
    file = lab.lab.runs / inputs[3] / "by_sku.jsonl"
    file.unlink()
    lab.lab.events[-1]["data"]["files"].pop("by_sku.jsonl")
    lab.stops("heuristic", inputs, "no line in by_sku.jsonl")


# ------------------------------------------------------------------------------------------------- 4. ppo's threshold
def doubled(lab, *later, first=(90, 180), first_file=None, **more):
    """The pilot's curves rise, so attempt 0 is a new training at twice E. (The inputs, the pilot's training with seed 0, attempt 0.)"""
    anchors = lab.references()
    lab.hashed("ppo")
    trained = lab.trainings(early=0, at_0=True)
    read = lab.reading(trained, anchors[:2])
    runs = [lab.version("ppo", *first, days=2 * E, at_0=True, train=first_file), *(lab.version("ppo", *x, days=2 * E) for x in later)]
    own = lab.loop_of("ppo", runs[0], pilot=read, **more)
    own["no_attempt"] |= lab.aside("ppo", *trained)
    return [*anchors, read, *trained, *(run for run, x in zip(runs, (first, *later), strict=True) if x[0] is not None)], trained, runs


def test_where_e_was_doubled_the_three_scores_are_still_the_pilots(lab):
    inputs, _, runs = doubled(lab, (120, 210))
    o, _ = lab.judged("ppo", inputs)
    assert verdicts(o) == {"ppo, attempt 0": FIRST, "ppo, attempt 1": ("0.112500", "0.105847", "0.112500", "yes", "")}
    assert [r["run"] for r in rows(o, "attempts")] == runs and one(o, "scores", arm="ppo, attempt 0")["mean"] == "0.450"
    assert [float(one(o, "threshold")[f"dev_score_seed_{k}"]) for k in range(3)] == [near("0.40"), near("0.42"), near("0.47")]


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_the_pilots_trainings_are_inputs_where_e_was_doubled(lab, seed):
    inputs, trained, _ = doubled(lab, (120, 210))
    inputs.remove(trained[seed])
    lab.stops("ppo", inputs, f"{trained[seed]}.*seed {seed}.*no input")


@pytest.mark.parametrize("seed", [1, 2])
def test_and_where_it_was_not(lab, seed):
    inputs, _ = lab.ppo((110, 190))
    gone = inputs.pop(seed - 3)
    lab.stops("ppo", inputs, f"{gone}.*seed {seed}.*no input")


def test_which_run_attempt_0_is(lab):
    inputs, trained, runs = doubled(lab)
    own = lab.config["attempts"]["ppo"]
    own["attempt_0"], own["no_attempt"] = [trained[0]], lab.aside("ppo", *trained[1:], runs[0])
    lab.stops("ppo", inputs[:-1], f"{trained[0]}.*4.3")


def test_which_run_attempt_0_is_where_e_was_not_doubled(lab):
    inputs, runs = lab.ppo((110, 190, {"at_0": True}))
    own = lab.config["attempts"]["ppo"]
    own["attempt_0"] = [runs[1]]
    own["no_attempt"] |= lab.aside("ppo", runs[0])
    lab.stops("ppo", inputs, f"{runs[1]}.*4.3")


def test_the_new_attempt_0_trained_the_pilots_file(lab):
    """Its record shows the hash of the decision, but its training used another train.py than the pilot's."""
    inputs, _, runs = doubled(lab, first_file="f" * 64)
    file = lab.lab.runs / runs[0] / "arm_process.jsonl"
    file.write_text(file.read_text().replace("f" * 64, FILE["ppo"]))
    (end,) = (e["data"] for e in lab.lab.events if e["type"] == "run_end" and e["data"]["run_id"] == runs[0])
    end["files"] = lab.files_of(runs[0])
    lab.stops("ppo", inputs, f"{runs[0]}.*train.py.*4.3")


@pytest.mark.parametrize(("more", "words"), [
    ({"days": 2 * E}, "trained for 20000 store-days.*10000"), ({"days": E // 2}, "trained for 5000 store-days.*10000"), ({"timing": True}, "timing"), ({"train_worlds": ["worlds/open/dev/D1-1.json"]}, "train_worlds"),
    ({"curve_seeds": [*reversed(SEEDS)]}, "curve_seeds")])
def test_an_attempt_that_was_trained_otherwise_than_the_pilot(lab, more, words):
    inputs, runs = lab.ppo((110, 190, more))
    assert runs[1] in lab.stops("ppo", inputs, words)


def test_a_file_of_the_configuration_with_another_content(lab):
    def change(records, result, process):
        result["files"]["configs/arms.json"] = "0" * 64
    inputs, runs = lab.ppo((110, 190, {"change": change}))
    assert runs[1] in lab.stops("ppo", inputs, "configs/arms.json")


def test_how_many_episodes_were_played_side_by_side_does_not_matter(lab):
    inputs, _ = lab.ppo((110, 190, {"side_by_side": 1}))
    assert loop(lab.judged("ppo", inputs)[0])[2] == "ppo, attempt 1"


def test_the_run_that_read_the_pilot(lab):
    inputs, runs = lab.ppo((110, 190))
    own, read = lab.config["attempts"]["ppo"], inputs[3]
    lab.stops("ppo", [x for x in inputs if x != read], f"{read}.*no input")
    del own["pilot"]
    lab.stops("ppo", [x for x in inputs if x != read], "`pilot`.*4.3")
    own["pilot"] = lab.reading([runs[0]], inputs[:2], mode="budget")
    lab.stops("ppo", [own["pilot"], *(x for x in inputs if x != read)], f"{own['pilot']}.*read")
    own["pilot"] = runs[1]
    lab.stops("ppo", [x for x in inputs if x != read], f"{runs[1]}.*analysis")
    own["pilot"] = read
    lab.stops("ppo", inputs, f"{read}.*stale", stale={read: lab.lab.decision("The reading is stale.")})
    lab.stops("ppo", inputs, f"{runs[1]}.*stale", stale={runs[1]: lab.lab.decision("The attempt is stale.")})


def test_a_reading_beside_other_runs_of_the_reference_arms(lab):
    inputs, _ = lab.ppo((110, 190))
    again = lab.run("oracle")
    lab.stops("ppo", [inputs[0], again, *inputs[2:]], f"{again}.*{inputs[3]}")


def test_a_pilot_that_was_official(lab):
    """Its 20 checkpoints on one pair are no second looks at an episode (7.1)."""
    anchors = [lab.run(arm, kind="official", campaign="pilot-v1") for arm in T.REFERENCES]
    lab.hashed("ppo")
    trained = lab.trainings(kind="official", campaign="pilot-v1", at_0=True)
    read = lab.reading(trained, anchors[:2])
    lab.loop_of("ppo", trained[0], pilot=read)
    o, _ = lab.judged("ppo", [*anchors, read, *trained, lab.version("ppo", 110, 190)])
    assert verdicts(o)["ppo, attempt 1"] == ("0.112500", "0.105847", "0.112500", "yes", "")


def test_a_smoke_run_is_no_attempt_0(lab):
    anchors = lab.references()
    lab.hashed("ppo")
    trained = lab.trainings(kind="smoke", at_0=True)
    read = lab.reading(trained, anchors[:2])
    lab.loop_of("ppo", trained[0], pilot=read)
    lab.stops("ppo", [*anchors, read, *trained], f"{min(trained)}.*smoke")


# ------------------------------------------------------------------------------------------------- 5. a random fit
def frozen(lab, *fits, before=1, after=0):
    """pto's loop and the fits, with so many freezes of the arm before and after these. (The inputs, the fits.)"""
    anchors, runs = lab.references(), lab.pto(*PTO_LOOP[:1], *PTO_LOOP[2:])

    def freeze(n):
        for _ in range(n):
            lab.lab.event("freeze", "lead", {"name": "arm:pto", "paths": [PTO], "tree": "t", "files": 1, "version": 1})
    freeze(before)
    more = [lab.version("pto", *x, kind="dev") for x in fits]
    freeze(after)
    return [*anchors, *runs], more


def test_the_three_fits_of_the_frozen_version_decide_nothing(lab):
    inputs, more = frozen(lab, (90, 90), (120, 120))
    before, _ = lab.judged("pto", inputs)
    lab.config["attempts"]["pto"]["fits"] = {"1": more[0], "2": more[1]}
    o, _ = lab.judged("pto", [*inputs, *more])
    got = rows(o, "three_fits")
    assert [(r["fitting_seed"], r["arm"], r["mean"]) for r in got] == [(0, "pto, attempt 2", "0.400"), (1, "pto, fitting seed 1", "0.338"), (2, "pto, fitting seed 2", "0.450")]
    assert [r["run"] for r in got] == [inputs[5], *more] and all("decide nothing" in r["note"] for r in got) and [r["file"] for r in got] == ["b" * 64] * 3
    held = {"dev_held_to_the_bound", "three_fits", "runs_left_out"}
    assert {k: v for k, v in o["tables"].items() if k not in held} == {k: v for k, v in before["tables"].items() if k not in held}
    assert [one(x, "dev_held_to_the_bound")["compared"] for x in (before, o)] == [56, 72]


def test_which_two_fits_may_stand_there(lab):
    inputs, more = frozen(lab, (90, 90), (120, 120))
    own = lab.config["attempts"]["pto"]
    for fits, there, words in (({"1": more[0]}, more[:1], "`fits`"), ({"0": inputs[3], "1": more[0], "2": more[1]}, more, "`fits`"), ({"1": more[0], "2": more[0]}, more[:1], "`fits`"),
                               ({"1": more[0], "2": more[1]}, more[:1], f"{more[1]}.*no input"), ({"1": more[0], "2": inputs[4]}, more[:1], f"{inputs[4]}.*kind tune"),
                               ({"1": more[0], "2": inputs[0]}, more[:1], f"{inputs[0]}.*a run of naive")):
        own["fits"] = fits
        lab.stops("pto", [*inputs, *there], words)


@pytest.mark.parametrize(("before", "after"), [(0, 1), (0, 0), (1, 1)])
def test_the_fits_are_made_after_the_freeze(lab, before, after):
    """After the last one, if the arm was frozen again."""
    inputs, more = frozen(lab, (90, 90), (120, 120), before=before, after=after)
    lab.config["attempts"]["pto"]["fits"] = {"1": more[0], "2": more[1]}
    lab.stops("pto", [*inputs, *more], f"{more[0]}.*frozen")


def test_ppo_has_no_further_fits(lab):
    inputs, _ = lab.ppo((110, 190), fits={"1": "R-1", "2": "R-2"})
    lab.stops("ppo", inputs, "`attempts.ppo` has fits")


# ------------------------------------------------------------------------------------------------- 6. length, crashes and stops
def test_the_loop_ends_with_30_attempts(lab):
    runs = lab.pto((80, 80), *[(70, 70)] * 30)
    anchors = lab.references()
    assert loop(lab.judged("pto", [*anchors, *runs])[0]) == (30, 0, "pto, attempt 0", "")


def test_reading_Q2_a_31st_attempt_is_refused(lab):
    """The stricter of two ways to read a run beyond the budget: it is not passed over."""
    runs = lab.pto((80, 80), *[(70, 70)] * 30, CRASH)
    assert runs[31] in lab.stops("pto", [*lab.references(), *runs[:-1]], "30")


@pytest.mark.parametrize(("which", "stop"), [(((80, 80), CRASH, CRASH, CRASH), True), (((80, 80), CRASH, CRASH), False), (((80, 80), CRASH, (90, 90), CRASH, CRASH), False),
                                             ((CRASH, CRASH, CRASH), True), ((CRASH, CRASH), False), ((CRASH,), False)])
def test_three_crashes_in_a_row(lab, which, stop):
    """Sections 6 and 7: attempt 0 is one of them if it crashed."""
    runs = lab.pto(*which)
    o, _ = lab.judged("pto", [*lab.references(), *(run for run, x in zip(runs, which, strict=True) if x != CRASH)])
    assert ("for the same reason" in loop(o)[3]) == bool(loop(o)[3]) == stop


def test_an_audit_is_asked_for(lab):
    runs = lab.pto((80, 80), (250, 250))
    o, _ = lab.judged("pto", [*lab.references(), *runs])
    assert verdicts(o)["pto, attempt 1"][0] == "0.637500" and "gain above 0.25" in one(o, "attempts", arm="pto, attempt 1")["audit"]
    assert "audit of pto, attempt 1," in loop(o)[3]


def test_every_attempt_that_ended_is_read(lab):
    runs = lab.pto((80, 80), (90, 90), (100, 100))
    inputs = [*lab.references(), *runs]
    for gone in inputs[3:]:
        lab.stops("pto", [x for x in inputs if x != gone], f"{gone}.*no input")


# ------------------------------------------------------------------------------------------------- 7. attempt 0 is a crash
def test_the_first_version_that_is_scored_takes_the_place_of_an_attempt_0_that_crashed(lab):
    runs = lab.pto(CRASH, CRASH, (-20, -20), (-10, -10))
    o, _ = lab.judged("pto", [*lab.references(), *runs[2:]])
    assert verdicts(o) == {"pto, attempt 0": LISTED, "pto, attempt 1": LISTED, "pto, attempt 2": FIRST, "pto, attempt 3": ("0.037500", "0.009449", "0.037500", "yes", "")}
    assert loop(o) == (3, 27, "pto, attempt 3", "") and [r["arm"] for r in rows(o, "attempts") if "takes its place" in r["note"]] == ["pto, attempt 2"]


@pytest.mark.parametrize("arm", ["pto", "ppo"])
def test_attempt_0_crashed_and_nothing_else_has_run(lab, arm):
    """No version is scored, so ppo needs no threshold yet."""
    lab.hashed(arm)
    lab.loop_of(arm, lab.version(arm, *CRASH, at_0=True, words=[f"ATTEMPT_0_SHA256={FILE[arm]}"]))
    o, _ = lab.judged(arm, lab.references())
    assert verdicts(o) == {f"{arm}, attempt 0": LISTED} and loop(o)[:2] == (0, 30) and loop(o)[2] in ("", None) and not loop(o)[3]
    assert "threshold" not in o["tables"]


def replaced(lab, *later):
    """Attempt 0's three trainings, of which the one with seed 1 crashed; then the pilot once more with attempt 1, and the later attempts."""
    anchors = lab.references()
    lab.hashed("ppo")
    first = [lab.version("ppo", *(CRASH if k == 1 else SCORES[k]), seed=k, at_0=True, exit=137, words=[f"ATTEMPT_0_SHA256={FILE['ppo']}"]) for k in range(3)]
    trained = lab.trainings(((60, 120), (76, 152), (68, 136)))
    read = lab.reading(trained, anchors[:2])
    runs = [trained[0], *(lab.version("ppo", *x) for x in later)]
    own = lab.loop_of("ppo", *first, pilot=read, crashes=lab.aside("ppo", first[1], why="Its own file ended it"))
    own["no_attempt"] |= lab.aside("ppo", *trained[1:])
    return [*anchors, read, *runs, *trained[1:]], first, runs


def test_a_ppo_whose_attempt_0_crashed_for_one_of_its_seeds(lab):
    """4.3: the pilot was made once more with attempt 1, and the three scores of that version stand behind c."""
    inputs, first, runs = replaced(lab, (90, 150))
    o, _ = lab.judged("ppo", inputs)
    assert verdicts(o) == {"ppo, attempt 0": LISTED, "ppo, attempt 1": FIRST, "ppo, attempt 2": ("0.112500", "0.116634", "0.112500", "no", "c")}
    assert [r["run"] for r in rows(o, "attempts")] == [", ".join(first), *runs] and rows(o, "attempts")[0]["ended"] == "a signal (9)"
    assert loop(o) == (2, 28, "ppo, attempt 1", "") and float(one(o, "threshold")["training_noise_term"]) == near("0.0032")


# ------------------------------------------------------------------------------------------------- 7. an attempt that is run again late
def late(lab):
    """pto's attempt 2 was ended by a fault of the lab's own, which was found after attempt 3. (The references, the four runs without the new one.)"""
    runs = lab.pto((80, 80), (90, 90), CRASH, (110, 110))
    lab.config["attempts"]["pto"]["no_attempt"] = lab.aside("pto", runs[2], why="A fault of the lab's own ended this run (4.2)")
    return lab.references(), runs


def test_an_attempt_that_is_run_again_late_keeps_its_number(lab):
    anchors, runs = late(lab)
    again = lab.version("pto", 100, 100)
    lab.config["attempts"]["pto"]["numbers"] = {runs[2]: 2, again: 2}
    o, _ = lab.judged("pto", [*anchors, *runs[:2], runs[3], again])
    assert [(r["arm"], r["run"]) for r in rows(o, "attempts")] == [("pto, attempt 0", runs[0]), ("pto, attempt 1", runs[1]), ("pto, attempt 3", runs[3]), ("pto, attempt 2", again)]
    assert [*verdicts(o).values()] == [FIRST, ("0.037500", "0.009449", "0.037500", "yes", ""), ("0.075000", "0.018898", "0.075000", "yes", ""),
                                       ("-0.037500", "0.009449", "-0.037500", "no", "c, tail")]
    assert loop(o) == (3, 27, "pto, attempt 3", "")


def test_a_number_waits_for_the_run_that_is_made_again(lab):
    anchors, runs = late(lab)
    inputs = [*anchors, *runs[:2], runs[3]]
    assert [*verdicts(lab.judged("pto", inputs)[0])] == ["pto, attempt 0", "pto, attempt 1", "pto, attempt 2"]
    lab.config["attempts"]["pto"]["numbers"] = {runs[2]: 2}
    assert [*verdicts(lab.judged("pto", inputs)[0])] == ["pto, attempt 0", "pto, attempt 1", "pto, attempt 3"]


def test_the_numbers_that_may_be_given(lab):
    anchors, runs = late(lab)
    inputs, own = [*anchors, *runs[:2], runs[3]], lab.config["attempts"]["pto"]
    for numbers, words in (({runs[1]: 2, runs[3]: 2}, "are both pto, attempt 2"), ({runs[0]: 1}, f"{runs[0]}"), ({runs[1]: 0}, f"{runs[1]}"), ({"R-none": 1}, "R-none"), ({runs[3]: 0}, f"{runs[3]}"), ({runs[3]: "2"}, f"{runs[3]}"),
                           ({runs[3]: True}, f"{runs[3]}"), ({runs[3]: 2.0}, f"{runs[3]}"), ({runs[3]: 31}, "30")):
        own["numbers"] = numbers
        lab.stops("pto", inputs, words)


# ------------------------------------------------------------------------------------------------- 12. attempt 0 is run again late
def late_0(lab):
    """pto's attempt 0 was ended by a fault of the lab's own, which was found after attempt 2. (The references, the four runs; the last is attempt 0 again.)"""
    runs = lab.pto(CRASH, (60, 100), (90, 100), (80, 130, {"at_0": True}))
    own = lab.config["attempts"]["pto"]
    own["attempt_0"], own["no_attempt"], own["numbers"] = [runs[3]], lab.aside("pto", runs[0], why="A fault of the lab's own"), {runs[0]: 0}
    return lab.references(), runs


def test_attempt_0_run_again_late_is_judged_against_the_version_kept_by_then(lab):
    anchors, runs = late_0(lab)
    o, _ = lab.judged("pto", [*anchors, *runs[1:]])
    assert [(r["arm"], r["run"]) for r in rows(o, "attempts")] == [("pto, attempt 1", runs[1]), ("pto, attempt 2", runs[2]), ("pto, attempt 0", runs[3])]
    assert [*verdicts(o).values()] == [FIRST, ("0.075000", "0.056695", "0.075000", "yes", ""), ("0.012500", "0.047246", "0.012500", "no", "c")]
    assert loop(o) == (2, 28, "pto, attempt 2", "")
    notes = [r["note"] for r in rows(o, "attempts")]
    assert "no version had a score before it" in notes[0] and "crashed" not in notes[0] and notes[1:] == ["", ""]


def test_the_verdicts_on_file_before_it_stay(lab):
    anchors, runs = late_0(lab)
    after, _ = lab.judged("pto", [*anchors, *runs[1:]])
    lab.loop_of("pto", runs[0], no_attempt=lab.aside("pto", runs[3]))
    before, _ = lab.judged("pto", [*anchors, *runs[1:3]])
    assert [{k: v for k, v in r.items() if k != "note"} for r in rows(before, "attempts")[1:]] == [{k: v for k, v in r.items() if k != "note"} for r in rows(after, "attempts")[:2]]
    assert "attempt 0 crashed" in rows(before, "attempts")[1]["note"] and loop(before) == loop(after)


@pytest.mark.parametrize("numbers", [None, "later"])
def test_an_attempt_0_that_started_late_and_is_no_repeat(lab, numbers):
    """Without a run that had its number, or with one that itself started after attempt 1."""
    anchors, runs = late_0(lab)
    own = lab.config["attempts"]["pto"]
    if numbers:
        other = lab.version("pto", *CRASH)
        own["no_attempt"] |= lab.aside("pto", other)
        own["numbers"] = {other: 0}
    else:
        del own["numbers"]
    lab.stops("pto", [*anchors, *runs[1:]], f"{runs[3]} is attempt 0.*no repeat")


def test_reading_Q4_attempt_0s_runs_on_both_sides_of_a_later_attempt(lab):
    runs = lab.pto((80, 80), (90, 90), (80, 80, {"at_0": True}))
    lab.config["attempts"]["pto"]["attempt_0"] = [runs[2], runs[0]]
    assert runs[1] in lab.stops("pto", [*lab.references(), *runs], "between two runs of attempt 0")


def test_reading_Q5_ppos_attempt_0_run_again_late(lab):
    inputs, first, _ = replaced(lab, (90, 150))
    again = lab.version("ppo", 80, 160, at_0=True)
    own = lab.config["attempts"]["ppo"]
    own["attempt_0"], own["numbers"] = [again], dict.fromkeys(first, 0)
    own["no_attempt"] |= lab.aside("ppo", *first)
    del own["crashes"]
    lab.stops("ppo", [*inputs, again], f"{again}.*three scores")


# ------------------------------------------------------------------------------------------------- 12. numbers
def test_numbers_that_no_repeat_explains(lab):
    runs = lab.pto((80, 80), (90, 90), (100, 100))
    inputs, own = [*lab.references(), *runs], lab.config["attempts"]["pto"]
    for numbers, words in (({runs[1]: 2, runs[2]: 1}, f"{runs[2]} is attempt 1.*no repeat"), ({runs[2]: 29}, "no attempt 2"), ({runs[1]: 2, runs[2]: 3}, "no attempt 1")):
        own["numbers"] = numbers
        lab.stops("pto", inputs, words)


def test_a_run_that_had_another_number_explains_no_repeat(lab):
    runs = lab.pto((80, 80), CRASH, (90, 90), (100, 100))
    own = lab.config["attempts"]["pto"]
    own["no_attempt"], own["numbers"] = lab.aside("pto", runs[1]), {runs[1]: 3, runs[2]: 2, runs[3]: 1}
    lab.stops("pto", [*lab.references(), runs[0], *runs[2:]], f"{runs[3]} is attempt 1.*no repeat")


def test_a_run_that_was_imported_stands_where_it_started(lab):
    """Its start enters the ledger after that of a later attempt; the time in its ID is that of its start (7.1)."""
    runs = lab.pto((80, 80), (90, 90), (100, 100))
    own = [e for e in lab.lab.events if e["data"].get("run_id") == runs[1]]
    own[0]["data"]["imported"] = True
    lab.lab.events = [e for e in lab.lab.events if e not in own] + own
    for n, e in enumerate(lab.lab.events, 1):
        e["seq"] = n
    o, _ = lab.judged("pto", [*lab.references(), *runs])
    assert [r["run"] for r in rows(o, "attempts")] == runs


def test_a_stale_attempt_keeps_its_number_until_its_repeat(lab):
    runs = lab.pto((80, 80), (90, 90), (100, 100))
    own = lab.config["attempts"]["pto"]
    own["stale"], own["numbers"] = lab.aside("pto", runs[1], why="Stale"), {runs[1]: 1}
    o, _ = lab.judged("pto", [*lab.references(), runs[0], runs[2]])
    assert [*verdicts(o)] == ["pto, attempt 0", "pto, attempt 2"] and "attempt 1 " in loop(o)[3] and "run again" in loop(o)[3]


# ------------------------------------------------------------------------------------------------- 12. broken off
NO_END, KILLED = (*CRASH, {"ended": False}), (*CRASH, {"exit": 137})


@pytest.mark.parametrize(("which", "ended"), [(NO_END, "no end on record"), (KILLED, "a signal (9)")])
def test_a_run_that_was_broken_off_waits(lab, which, ended):
    runs = lab.pto((80, 80), which)
    o, _ = lab.judged("pto", [*lab.references(), runs[0]])
    assert rows(o, "attempts")[1]["ended"] == ended and verdicts(o)["pto, attempt 1"] == LISTED
    n, left, kept, stop = loop(o)
    assert (n, left, kept) == (1, 29, "pto, attempt 0") and runs[1] in stop and "pto, attempt 1" in stop and "waits" in stop


def test_reading_Q6_one_that_was_broken_off_is_no_third_crash(lab):
    runs = lab.pto((80, 80), CRASH, CRASH, KILLED)
    inputs = [*lab.references(), runs[0]]
    stop = loop(lab.judged("pto", inputs)[0])[3]
    assert "three attempts" not in stop and runs[3] in stop
    lab.config["attempts"]["pto"]["crashes"] = lab.aside("pto", runs[3], why="The attempt is itself the cause")
    stop = loop(lab.judged("pto", inputs)[0])[3]
    assert "their files show it differently" in stop and "waits until" not in stop


def test_one_between_crashes_ends_the_row(lab):
    runs = lab.pto((80, 80), CRASH, NO_END, CRASH, CRASH)
    stop = loop(lab.judged("pto", [*lab.references(), runs[0]])[0])[3]
    assert "three attempts" not in stop and runs[2] in stop


def test_an_attempt_0_that_was_broken_off_is_not_said_to_have_crashed(lab):
    lab.hashed("pto")
    runs = [lab.version("pto", *CRASH, at_0=True, ended=False, words=[f"ATTEMPT_0_SHA256={FILE['pto']}"]), lab.version("pto", 90, 90)]
    lab.loop_of("pto", runs[0])
    o, _ = lab.judged("pto", [*lab.references(), runs[1]])
    row = rows(o, "attempts")[1]
    assert row["kept"] == "yes" and "no version had a score before it" in row["note"] and "crashed" not in row["note"] and runs[0] in loop(o)[3]


def test_what_may_stand_under_crashes(lab):
    runs = lab.pto((80, 80), CRASH, KILLED)
    inputs, own = [*lab.references(), runs[0]], lab.config["attempts"]["pto"]
    for run in (*runs[:2], "R-none"):
        own["crashes"] = lab.aside("pto", run)
        lab.stops("pto", inputs, f"`crashes` names {run}")
    own["crashes"] = {runs[2]: lab.lab.decision("Something else.")}
    lab.stops("pto", inputs, f"D-.*does not name {runs[2]}")


# ------------------------------------------------------------------------------------------------- 12. the pilot's trainings
def beaten(*checkpoints):
    """291 above naive, 1 above the bound, on the first pair at these checkpoints."""
    def change(records, *_):
        for r in records:
            if r["checkpoint"] in checkpoints and (r["world_id"], r["eval_seed"]) == ("D1-1", 1000):
                r["profit"] = 30 + 291
    return change


def piloted(lab, seed, change):
    """ppo's loop with one more attempt, where the pilot's training with this seed wrote something else. (The inputs, the pilot's trainings.)"""
    given = [(*x, {"change": change} if k == seed else {}) for k, x in enumerate(SCORES)]
    lab.trainings = lambda scores, at_0=False: [
        lab.version("ppo", *x[:2], seed=k, at_0=at_0, early=dict.fromkeys(range(1, 11), 0), **x[2]) for k, x in enumerate(given)]
    inputs, runs = lab.ppo((110, 190))
    return inputs, [runs[0], *inputs[-2:]]


@pytest.mark.parametrize("seed", [1, 2])
@pytest.mark.parametrize("at", [range(11, 21), (3,)])
def test_the_pilots_trainings_are_held_to_the_bound(lab, seed, at):
    inputs, trained = piloted(lab, seed, beaten(*at))
    text = lab.stops("ppo", inputs, f"above the hindsight bound.*ppo/D1-1/1000/{seed} at checkpoint {at[0]} of {trained[seed]}")
    assert "291" not in text and "321" not in text


def test_the_one_with_seed_0_too_where_e_was_doubled(lab):
    made = lab.trainings
    lab.trainings = lambda **more: [lab.version("ppo", *SCORES[0], early=0, at_0=True, change=beaten(20)), *made(**more)[1:]]
    inputs, trained, _ = doubled(lab, (120, 210))
    used = [e["data"]["run_id"] for e in lab.lab.events if e["type"] == "run_start" and e["data"]["arm"] == "ppo"]
    lab.config["attempts"]["ppo"]["no_attempt"] |= lab.aside("ppo", used[1])  # made() makes one with seed 0 as well
    lab.stops("ppo", inputs, f"above the hindsight bound.*ppo/D1-1/1000/0 at checkpoint 20 of {trained[0]}")


def test_all_of_them_are_counted_where_e_was_doubled(lab):
    inputs, _, _ = doubled(lab, (120, 210))
    assert [r["compared"] for r in rows(lab.judged("ppo", inputs)[0], "dev_held_to_the_bound")] == [40, 2 * 19 * 8 + 3 * 20 * 8]


def test_the_pilot_is_read_and_held_before_a_version_is_scored(lab):
    """E was doubled and the new attempt 0 crashed: nothing is scored, and the reading is an input all the same."""
    inputs, _, runs = doubled(lab, first=CRASH)
    lab.lab.events[[e["data"].get("run_id") for e in lab.lab.events].index(runs[0])]["data"]["cmd"].insert(1, f"ATTEMPT_0_SHA256={FILE['ppo']}")
    o, _ = lab.judged("ppo", inputs)
    assert verdicts(o) == {"ppo, attempt 0": LISTED} and one(o, "threshold")["pilot"] == inputs[3]
    assert [r["compared"] for r in rows(o, "dev_held_to_the_bound")] == [24, 480]


@pytest.mark.parametrize("seed", [1, 2])
@pytest.mark.parametrize("where", ["arm", "whole"])
def test_a_stale_training_of_the_pilot_feeds_no_threshold(lab, seed, where):
    inputs, _ = lab.ppo((110, 190))
    gone, own = inputs[seed - 3], lab.config["attempts"]["ppo"]
    if where == "arm":
        own["stale"] = lab.aside("ppo", gone, why="Stale")
        del own["no_attempt"][gone]
        lab.stops("ppo", inputs, f"{gone}.*stale")
    else:
        lab.stops("ppo", inputs, f"{gone}.*stale", stale=lab.aside("ppo", gone, why="Stale"))


# ------------------------------------------------------------------------------------------------- 12. other code
def with_other(name):
    def change(records, result, process):
        result["files"][name] = "9" * 64
    return change


@pytest.mark.parametrize("name", [*SHARED])
def test_a_version_of_ppo_with_other_code(lab, name):
    inputs, runs = lab.ppo((110, 190, {"change": with_other(name)}))
    assert runs[1] in lab.stops("ppo", inputs, f"{name}.*{'9' * 64}")
    lab.config["attempts"]["ppo"]["same_scores"] = {"9" * 64: lab.lab.decision(f"The file {'9' * 64} touches no score.")}
    assert loop(lab.judged("ppo", inputs)[0])[2] == "ppo, attempt 1"
    lab.config["attempts"]["ppo"]["same_scores"] = {"9" * 64: lab.lab.decision("Some file touches no score.")}
    lab.stops("ppo", inputs, f"D-.*does not hold {'9' * 64}")


def test_a_training_of_the_pilot_with_other_code(lab):
    """The reading asks for this itself, so its own check is passed by here."""
    inputs, _ = lab.ppo((110, 190))
    file = lab.lab.runs / inputs[-1] / "result.json"
    told = json.loads(file.read_text())
    told["files"]["experiments/evaluate.py"] = "9" * 64
    file.write_text(json.dumps(told))
    (end,) = (e["data"] for e in lab.lab.events if e["type"] == "run_end" and e["data"]["run_id"] == inputs[-1])
    end["files"] = lab.files_of(inputs[-1])
    lab.stops("ppo", inputs, f"{inputs[-1]}.*experiments/evaluate.py")


def test_a_version_of_pto_with_other_code_in_one_episode(lab):
    def change(records, result, process):
        process[5]["files"][BASESTOCK] = "9" * 64
    runs = lab.pto((80, 80), (90, 90, {"change": change}), (100, 100))
    assert runs[1] in lab.stops("pto", [*lab.references(), *runs], f"{BASESTOCK}.*{'9' * 64}")


@pytest.mark.parametrize(("which", "sim"), [(1, "9" * 64), (0, "9" * 64)])
def test_a_run_under_another_freeze_of_the_simulator(lab, which, sim):
    runs = lab.pto(*((80, 80, {"sim": sim}) if k == which else (80 + 10 * k, 80) for k in range(2)))
    assert "the freeze sim" in lab.stops("pto", [*lab.references(), *runs], runs[1])


def test_a_reference_arm_under_another_freeze_of_the_simulator(lab):
    anchors, runs = lab.references(), lab.pto((80, 80), (90, 90))
    next(e["data"] for e in lab.lab.events if e["data"].get("run_id") == anchors[2])["freezes"] = {"sim": "9" * 64}
    assert "the freeze sim" in lab.stops("pto", [*anchors, *runs], anchors[2])


def test_each_later_training_is_held_against_the_pilots_configuration(lab):
    """The first of two, and not the last one alone."""
    inputs, runs = lab.ppo((110, 190, {"timing": True}), (120, 200))
    assert runs[1] in lab.stops("ppo", inputs, "timing")


def test_a_training_that_used_more_than_e(lab):
    def more(records, result, process):
        result["metrics"]["store_days"] = E + 1
    inputs, runs = lab.ppo((110, 190, {"change": more}))
    assert runs[1] in lab.stops("ppo", inputs, f"{E + 1} store-days")


def test_a_reading_beside_another_run_of_naive(lab):
    inputs, _ = lab.ppo((110, 190))
    again = lab.run("naive")
    lab.stops("ppo", [again, *inputs[1:]], f"{again}.*{inputs[3]}")


def test_a_fit_after_the_freeze_of_another_arm_alone(lab):
    inputs, _ = frozen(lab, before=0)
    lab.lab.event("freeze", "lead", {"name": "arm:heuristic", "paths": ["x"], "tree": "t", "files": 1, "version": 1})
    more = [lab.version("pto", *x, kind="dev") for x in ((90, 90), (120, 120))]
    lab.config["attempts"]["pto"]["fits"] = {"1": more[0], "2": more[1]}
    lab.stops("pto", [*inputs, *more], f"{more[0]}.*frozen")


# ------------------------------------------------------------------------------------------------- 12. the runs left out
def test_every_run_of_the_arm_that_is_no_attempt_is_listed(lab):
    runs = lab.pto((80, 80), CRASH, (70, 70), (90, 90))
    lab.lab.event("freeze", "lead", {"name": "arm:pto", "paths": [PTO], "tree": "t", "files": 1, "version": 1})
    fits, dev, smoke = [lab.version("pto", 90, 90, kind="dev") for _ in range(2)], lab.version("pto", 200, 200, kind="dev"), lab.version("pto", *CRASH, kind="smoke")
    own = lab.config["attempts"]["pto"]
    own["no_attempt"], own["stale"] = lab.aside("pto", runs[1]), lab.aside("pto", runs[2], why="Stale")
    own["fits"] = {"1": fits[0], "2": fits[1]}
    o, _ = lab.judged("pto", [*lab.references(), runs[0], runs[3], *fits])
    got = {r["run"]: r for r in rows(o, "runs_left_out")}
    assert [*got] == [runs[1], runs[2], *fits, dev, smoke] and [r["run"] for r in rows(o, "attempts")] == [runs[0], runs[3]]
    assert [r["decision"] for r in got.values()] == [own["no_attempt"][runs[1]], own["stale"][runs[2]], "", "", "", ""]
    assert [r["kind"] for r in got.values()] == ["tune", "tune", "dev", "dev", "dev", "smoke"] and [r["ended"] for r in got.values()] == ["failed", "ok", "ok", "ok", "ok", "failed"]
    for run, words in ((runs[1], "no attempt"), (runs[2], "stale"), (fits[0], "fitting seed 1"), (fits[1], "fitting seed 2"), (dev, "kind dev"), (smoke, "kind smoke")):
        assert words in got[run]["reason"]


def test_the_pilots_other_trainings_are_listed_as_what_they_are(lab):
    inputs, _ = lab.ppo((110, 190))
    got = rows(lab.judged("ppo", inputs)[0], "runs_left_out")
    assert [r["run"] for r in got] == inputs[-2:] and all(f"the pilot's training with seed {k}" in r["reason"] and r["decision"].startswith("D-") for k, r in enumerate(got, 1))


def test_a_decision_names_the_run_and_the_arm(lab):
    runs = lab.pto((80, 80), (90, 90))
    inputs, own = [*lab.references(), runs[0]], lab.config["attempts"]["pto"]
    for key in ("no_attempt", "stale"):
        own["no_attempt"], own["stale"] = {}, {}
        own[key] = {runs[1]: lab.lab.decision("The paper has two columns.")}
        lab.stops("pto", inputs, f"D-.*does not name {runs[1]}")
        own[key] = {runs[1]: lab.lab.decision(f"{runs[1]} is nothing.")}
        lab.stops("pto", inputs, "D-.*neither pto nor")
        own[key] = {runs[1]: lab.lab.decision("Nothing.", title=f"{runs[1]} of pto")}
        lab.judged("pto", inputs)
    own[key] = {runs[1]: lab.lab.decision(f"{runs[1]} is nothing.")}
    lab.lab.events[-1]["data"]["task"] = "T3.6"
    lab.stops("pto", inputs, "neither pto nor")
    next(e["data"] for e in lab.lab.events if e["data"].get("run_id") == runs[1])["task"] = "T3.6"
    lab.judged("pto", inputs)


# ------------------------------------------------------------------------------------------------- 12. the end of a stop, and the freeze
def test_the_loop_waits_for_an_audit_until_a_decision_has_closed_it(lab):
    early = lab.lab.decision("Written before pto's run.")
    runs = lab.pto((80, 80), (250, 250), (240, 240))
    inputs, own = [*lab.references(), *runs], lab.config["attempts"]["pto"]
    assert "audit of pto, attempt 1," in loop(lab.judged("pto", inputs)[0])[3]
    own["closed"] = lab.aside("pto", runs[1], why="The audit is closed")
    o, _ = lab.judged("pto", inputs)
    assert loop(o)[3] == "" and one(o, "attempts", arm="pto, attempt 1")["audit"] and own["closed"][runs[1]] in one(o, "attempts", arm="pto, attempt 1")["note"]
    own["closed"] = {runs[1]: early}
    lab.stops("pto", inputs, f"{early}.*does not name {runs[1]}")


def test_a_decision_before_the_run_ended_closes_nothing(lab):
    """A run's ID is known once it has started, and its scores are not on file before it has ended."""
    runs = lab.pto((80, 80), (250, 250))
    own = lab.config["attempts"]["pto"]
    own["closed"] = lab.aside("pto", runs[1])
    at = [e["data"].get("run_id") for e in lab.lab.events]
    end = len(at) - 1 - at[::-1].index(runs[1])
    a, b = lab.lab.events[end], lab.lab.events[-1]
    a["data"], b["data"], a["type"], b["type"] = b["data"], a["data"], b["type"], a["type"]
    lab.stops("pto", [*lab.references(), *runs], f"{runs[1]}.*before that run had ended")


def test_three_crashes_stop_the_loop_until_a_decision_has_closed_them(lab):
    runs = lab.pto((80, 80), CRASH, CRASH, CRASH, (90, 90))
    inputs, own = [*lab.references(), runs[0], runs[4]], lab.config["attempts"]["pto"]
    stop = loop(lab.judged("pto", inputs)[0])[3]
    assert "for the same reason" in stop and runs[3] in stop
    own["closed"] = lab.aside("pto", runs[3], why="Three errors and not one")
    assert loop(lab.judged("pto", inputs)[0])[3] == ""
    own["closed"] |= lab.aside("pto", runs[4])
    lab.stops("pto", inputs, f"`closed` names {runs[4]}")


def test_the_pilots_own_mode_stays_as_it_was(lab):
    """There a later attempt that is scored takes the crashes off the line, and a signal counts as one (T3.3e's page)."""
    inputs = lab.whole(None, None, None, 5)
    o, _ = lab.read("versions", inputs)
    assert loop(o)[0] == 4 and loop(o)[3] == ""
    lab.config["attempts"]["heuristic"]["closed"] = {}
    new, _ = lab.judged("heuristic", inputs[:3] + inputs[4:])
    assert "for the same reason" in loop(new)[3]


def test_no_attempt_starts_while_the_arm_is_frozen(lab):
    inputs, _ = frozen(lab)
    late = lab.version("pto", 120, 120)
    lab.stops("pto", [*inputs, late], f"{late}.*frozen")
    lab.lab.event("freeze_lift", "lead", {"name": "arm:pto", "decision": lab.lab.decision("Lifted.")})
    again = lab.version("pto", 130, 130)
    lab.config["attempts"]["pto"]["no_attempt"] = lab.aside("pto", late)
    assert loop(lab.judged("pto", [*inputs, again])[0])[2] == "pto, attempt 4"


# ------------------------------------------------------------------------------------------------- 1. the program
def test_the_configuration_of_a_loop(lab):
    runs = lab.pto((80, 80), (90, 90))
    inputs, own = [*lab.references(), *runs], lab.config["attempts"]["pto"]
    own["pilot"] = "R-1"
    lab.stops("pto", inputs, "`attempts.pto` has pilot")
    del own["pilot"]
    own["number"] = {}
    lab.stops("pto", inputs, "`attempts.pto` has number")
    del own["number"]
    lab.stops("ppo", inputs, "attempt 0")
    lab.stops("pto", [*inputs, lab.run("oracle-list")], "oracle-list")


def test_the_arm_is_named_for_a_loop_and_for_nothing_else(lab):
    inputs = lab.whole()
    for mode, more in (("loop", ()), ("versions", ("--arm", "heuristic")), ("loop", ("--arm", "pac-A"))):
        with pytest.raises(SystemExit):
            lab.read(mode, inputs, more=more)
    lab.stops("heuristic", inputs[:3] + inputs[4:], "loop is a run of kind analysis", kind="dev")


def test_a_constructed_loop_is_no_evidence(lab, monkeypatch):
    """Each file that the loop of ppo reads is asked whether it is constructed."""
    inputs, _ = lab.ppo((110, 190))
    lab.judged("ppo", inputs)
    asked, program = set(), T.pilot()
    monkeypatch.setattr(R, "evidence", lambda rows, file, constructed: asked.add(("/".join(str(file).split("/")[-2:]), constructed)) or rows)
    monkeypatch.setenv("HARNESS_RUN_DIR", str(lab.folder()))
    program.main(["loop", "--arm", "ppo", "--ledger", str(lab.lab.ledger), "--runs", str(lab.lab.runs)])
    want = {f"{run}/result.json" for run in inputs[3:]} | {f"{run}/episodes.jsonl" for run in (*inputs[:3], *inputs[4:])}
    assert {(name, False) for name in want} <= asked

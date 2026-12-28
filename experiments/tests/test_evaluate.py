"""The runner's episode summary (protocol 5.1) against the simulator's record (env_spec 14.3), the
privileged handle and the static check (env_spec 14.5), the reference arms' reports (protocol 4.5, D-0200),
the trained arms' input counts (protocol 4.3) and what a run writes. tests/runner (T2.2) covers
static_profit, order invariance and the process per episode; these cover the rest of T2.8's runner."""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
import pytest
import simkit as K
from plant import plant

import experiments.evaluate as ev

DOC = (ev.ROOT / "docs" / "RESEARCH_PROTOCOL.md").read_text()


def _table(head, nxt, col):
    """The backticked lower-case names in column `col` of the table in the protocol section `head`."""
    sec = DOC[DOC.index(head):DOC.index(nxt)]
    rows = [r for r in sec.splitlines() if r.startswith("| ") and not set(r) <= set("|- ")][1:]
    return set().union(*(re.findall(r"`([a-z][a-z0-9_]*)`", r.split("|")[col]) for r in rows))


# Protocol 5.1's table, read from the protocol itself, less the arm names its descriptions mention
# (protocol 4.1's table).
FIELDS = _table("### 5.1 The episode record", "### 5.2 ", 2) - _table("### 4.1 The arms", "### 4.2 ", 1)
FIELDS -= {"infrastructure_failure"}  # named in the row on model calls, but a field of result.json, not of an episode (D-0248)
NOT_FOR_THESE_ARMS = ("held_input_days", "untrained_input_days", "clip_input_days", "clip_input_days_by_field",
                      "order_qmax_setdowns", "hindsight_bound")
CLASSES = ("short", "medium", "non_perishable")
ARM_SEED = 0xAC79DE943E6B94F6  # env_spec 14.5: the first 16 hexadecimal digits of sha256("prereg-v1|arm|1000|0"), for world()'s key 1000 and seed 0


def world(sku=None, **kw):
    """Non-perishable, short and medium SKUs (book shelf life 0, 3 and 10), with a costly lost sale,
    a disposal cost and a terminal value below 1, so every cost term is non-zero."""
    return K.make_world(n=3, t=21, sku={"shelf_life": [0, 3, 10], **(sku or {})}, lost_sale_penalty=0.2,
                        disposal_rate=0.08, terminal_value=0.6, **kw)


def episode(w, seed=3):
    env = K.env_for(w)
    ep = K.rollout(env, K.random_policy(seed), seed, w["T"])
    return env.episode_record(), ep


def test_the_summary_carries_exactly_protocol_5_1s_fields(tmp_path):
    """The episode's line as the runner writes it, and the fields that a line of by_sku.jsonl shares with it."""
    assert len(FIELDS) > 50 and {"clip_input_days_by_field", "order_qmax_setdowns", "hindsight_bound"} <= FIELDS
    s = lines(run(tmp_path, "dev", seeds=(0,), arm="random"))[0]
    assert set(s) == FIELDS
    [row] = [r for r in DOC.splitlines() if r.startswith("| identity | `arm`")]
    assert set(ev.IDENTITY) == set(re.findall(r"`([a-z][a-z0-9_]*)`", row)) & FIELDS
    json.dumps(s, allow_nan=False)  # JSON-native, no NaN


def test_the_summary_aggregates_the_record():
    w = world()
    rec, ep = episode(w)
    s = ev.summarize(rec, w, arm="random", kind="dev", run_id="R-x", campaign="c1")
    T, N = rec["sales"].shape
    pi = rec["price_index"]
    changes = (pi != np.vstack([np.full((1, N), 5), pi[:-1]])).sum(axis=0)
    cost = np.asarray(w["skus"]["unit_cost"])
    stock = (rec["on_hand_end"] * cost).sum(axis=1)
    assert s["profit"] == pytest.approx(rec["reward"].sum())
    assert s["days_run"] == T == 21 and s["sku_days"] == T * N and s["pricing_regime"] == "free"
    assert s["received_units"] == rec["on_hand_initial"].sum() + rec["arrivals"].sum()
    assert s["stockout_sku_days"] == int((rec["lost"] > 0).sum())
    assert s["price_change_sku_days"] == int(changes.sum())
    assert s["above_list_sku_days"] == int((pi > 5).sum())
    assert s["median_sku_price_changes_per_week"] == pytest.approx(float(np.median(changes / (T / 7))))
    assert s["peak_stock_value"] == pytest.approx(stock.max()) and s["mean_stock_value"] == pytest.approx(stock.mean())
    assert s["price_clips"] == int(rec["price_clipped"].sum()) and s["order_clips"] == int(rec["order_clipped"].sum())
    bare = np.array([(o["on_hand"].sum(1) + o["pipeline"].sum(1) == 0) & (a["order"] == 0)
                     for o, a in zip(ep.obs[:-1], ep.actions, strict=True)])
    for j, c in enumerate(("non_perishable", "short", "medium")):
        assert s["unstocked_sku_days_by_class"][c] == bare[:, j].sum()                  # D-0300
        assert s["spoiled_units_by_class"][c] == rec["spoiled"][:, j].sum()
        assert s["received_units_by_class"][c] == rec["on_hand_initial"][j] + rec["arrivals"][:, j].sum()
        assert s["order_clips_by_class"][c] == {"clipped": int(rec["order_clipped"][:, j].sum()), "sku_days": T}
    for key in ("revenue", "cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost",
                "lost_sales_penalty", "terminal_adjustment", "purchase_cost"):
        assert s[key] == pytest.approx(rec[key].sum()) and s[key] != 0, key  # world() makes every term bite
    assert s["privileged"] is False and s["campaign"] == "c1"
    assert s["eval_seed"] == 3 and s["train_seed"] is None and s["world_family"] == "small"
    assert s["declared_worlds"] == (None if rec["declared_worlds"] == "none" else rec["declared_worlds"])
    assert s["api_calls"] == 0 and s["cost_usd"] == 0.0


def test_stock_value_is_at_true_unit_cost_under_a_cost_shift():
    """Protocol 5.1: peak and mean stock value at true unit cost, which a cost shift moves (env_spec 12)."""
    w = K.with_shift(world(), "s_c", 3 / 7)
    rec, _ = episode(w)
    s = ev.summarize(rec, w, arm="random", kind="dev", run_id="R-x", campaign=None)
    stock = (rec["on_hand_end"] * np.asarray(w["skus"]["unit_cost"]) * (1 + 3 / 7)).sum(axis=1)
    assert s["peak_stock_value"] == pytest.approx(stock.max())
    assert (s["shift_family"], s["shift_level"]) == ("s_c", pytest.approx(3 / 7))


@pytest.mark.parametrize("key", ["revenue", "purchase_cost", "on_hand_initial"])
def test_the_summary_refuses_a_record_whose_identities_fail(key):
    """env_spec 14.3: the code asserts the profit identity, the cash identity and the link."""
    w = world()
    rec, _ = episode(w)
    rec[key] = rec[key].astype(float)
    rec[key].flat[0] += 1.0
    with pytest.raises(AssertionError):
        ev.summarize(rec, w, arm="random", kind="dev", run_id="R-x", campaign=None)


def test_profit_by_sku_is_each_skus_own_profit_at_true_costs():
    """Protocol 5.1: env_spec 7's daily profit of each SKU, summed over the days, in the world's order of SKUs. Rebuilt here
    from what was sold, spoiled, held, ordered and lost, not from the record's money. The cost shift tells true from book."""
    w = K.with_shift(world(), "s_c", 3 / 7)
    rec, _ = episode(w)
    s, tr = ev.summarize(rec, w, arm="naive", kind="dev", run_id="R-x", campaign=None), K.truth(w)
    assert all(s[k] != 0 for k in ev.COSTS), "a term that is zero would go unchecked"
    want = ((rec["price"] - tr.c) * rec["sales"] - (1 + tr.d) * tr.c * rec["spoiled"] - tr.h * rec["on_hand_end"]
            - tr.K * (rec["order_placed"] > 0) - tr.pi_L * tr.p_ref * rec["lost"]).sum(axis=0)
    want -= (1 - tr.v_T) * tr.c * rec["on_hand_end"][-1]
    assert ev.by_sku(rec, s, kind="dev")["profit_by_sku"] == pytest.approx(want.tolist())
    assert sum(want) == pytest.approx(s["profit"]) and len({round(v, 6) for v in want}) == 3


def test_static_profit_is_written_only_for_naive_official():
    """D-0103, and D-0308 for its place: a line by SKU has it, the record never."""
    w = world()
    rec, _ = episode(w)

    def static(arm, kind):
        s = ev.summarize(rec, w, arm=arm, kind=kind, run_id="R", campaign=None)
        assert "static_profit" not in s
        return ev.by_sku(rec, s, kind=kind)["static_profit"]

    for arm, kind in (("naive", "dev"), ("naive", "tune"), ("heuristic", "official"), ("oracle", "official")):
        assert static(arm, kind) is None
    sp = static("naive", "official")
    assert len(sp) == 3 and all(len(r) == 8 for r in sp)
    assert [v is None for v in sp[1]] == [not (3 <= j <= 6) for j in range(8)]  # range [3, 6], null outside


@pytest.mark.parametrize("arm", ["random", "naive", "basestock"])
def test_fields_of_other_arm_types_are_null_for_these_arms(arm):
    """Protocol 5.1: the four input counts are for ppo and ppo-ref only, order_qmax_setdowns for the
    language-model arms only, null for every other arm; these arms have no network inputs and no reply,
    so the fields do not apply: null, not 0. The report and the bound are the reference arms' (D-0240)."""
    s = ev.play(arm, world(), 0, kind="dev", run_id="R", campaign=None)["summary"]
    assert {k: s[k] for k in NOT_FOR_THESE_ARMS} == dict.fromkeys(NOT_FOR_THESE_ARMS)


def arm_file(tmp_path, monkeypatch, name, source):
    arms = tmp_path / "arms"
    arms.mkdir(exist_ok=True)
    (arms / f"{name.replace('-', '_')}.py").write_text(source)
    monkeypatch.setattr(ev, "ARMS_DIR", arms)


FAKE_PPO = """
import numpy as np
def make(observation_space, action_space, seed):
    n = len(action_space["order"].nvec)
    def act(obs):
        obs["capacity"].fill(0)                                  # an arm may write into what it is given
        return {"price": np.full(n, 5), "order": np.ones(n, dtype=np.int64)}
    act.checkpoint = {"names": "the frozen checkpoint"}
    return act
"""
FAKE_TRAIN = """
import json
import numpy as np
def features(obs):
    return np.stack([obs["on_hand"].sum(axis=1), obs["capacity"]], axis=1)
def input_counts(days, checkpoint):
    with open(CALLS, "a") as f:
        f.write(json.dumps([days.tolist(), checkpoint]) + "\\n")
    return {"held_input_days": 0, "untrained_input_days": 2, "clip_input_days": 3,
            "clip_input_days_by_field": {"on_hand": {"clipped": 4, "input_days": 63}}}
"""


@pytest.mark.parametrize("arm", ["ppo", "ppo-ref"])
def test_a_trained_arms_counts_come_from_its_input_counts_on_every_days_raw_inputs(tmp_path, monkeypatch, arm):
    """Protocol 4.3, 5.1 (D-0159, D-0170, D-0172; D-0240 for the interface). The arm's process computes
    experiments.ppo.train.features(obs) on each of the T observations the arm acts on, stacks them as
    (T, N, d) and passes them with the arm's act.checkpoint to train.input_counts, T3.4's tested
    function; the runner writes the four counts and its own train_seed (T4.2d). A stand-in for train.py pins the runner's half."""
    files = {f"experiments/arms/{arm.replace('-', '_')}.py": FAKE_PPO,
             "experiments/ppo/train.py": FAKE_TRAIN.replace("CALLS", repr(str(tmp_path / "calls")))}
    plant(monkeypatch, tmp_path / "tree", files)
    w = world()
    d = ev.play(arm, w, 0, kind="dev", run_id="R", campaign=None, train_seed=104)
    s = d["summary"]
    assert d["process"]["files"] == {name: hashlib.sha256(text.encode()).hexdigest() for name, text in files.items()}
    [(days, ck)] = [json.loads(x) for x in (tmp_path / "calls").read_text().splitlines()]
    ep = K.rollout(K.env_for(w), lambda o, t: {"price": np.full(3, 5), "order": np.ones(3, dtype=np.int64)}, 0, 21)
    assert np.shape(days) == (21, 3, 2) and ck == {"names": "the frozen checkpoint"}
    assert days == [np.stack([o["on_hand"].sum(axis=1), o["capacity"]], axis=1).tolist() for o in ep.obs[:21]]
    assert (s["held_input_days"], s["untrained_input_days"], s["clip_input_days"]) == (0, 2, 3)
    assert s["clip_input_days_by_field"] == {"on_hand": {"clipped": 4, "input_days": 63}} and s["train_seed"] == 104


FAKE_REFERENCE = """
import numpy as np
def make(observation_space, action_space, seed, privileged):
    n, seen = len(action_space["order"].nvec), []
    def act(obs):
        if not seen:
            seen.append(privileged()["T"])
        return {"price": np.full(n, 5), "order": np.zeros(n, dtype=np.int64)}
    act.report = lambda: {"bound": BOUND, "seed": seed, "methods": {"dp": np.int64(n)}, "skus": [{"value": np.float64(1.5)}] * n}
    return act
"""


@pytest.mark.parametrize("arm", ["oracle", "oracle-list", "hindsight"])
def test_a_reference_arms_report_is_kept_and_hindsights_bound_is_its_value(tmp_path, monkeypatch, arm):
    """D-0200, protocol 4.5: hindsight's reported value is act.report()["bound"], not the profit it
    plays, and it stays in the record. The three arms' act.report() goes to by_sku.jsonl (5.1), numpy made plain. They get
    the same seed as every other arm (env_spec 14.5)."""
    arm_file(tmp_path, monkeypatch, arm, FAKE_REFERENCE.replace("BOUND", "1e9"))
    d = ev.play(arm, world(), 0, kind="dev", run_id="R", campaign=None)
    s = d["summary"]
    assert s["privileged"] is True and "reference_report" not in s
    assert d["by_sku"]["reference_report"] == {"bound": 1e9, "seed": ARM_SEED, "methods": {"dp": 3}, "skus": [{"value": 1.5}] * 3}
    assert s["hindsight_bound"] == (1e9 if arm == "hindsight" else None)
    json.dumps(d, allow_nan=False)


def test_a_hindsight_bound_below_its_own_played_profit_is_refused(tmp_path, monkeypatch):
    """Protocol 4.5, 10.6: an arm above hindsight's bound on a pair is a bug, its own episode included."""
    arm_file(tmp_path, monkeypatch, "hindsight", FAKE_REFERENCE.replace("BOUND", "-1e9"))
    with pytest.raises(AssertionError, match="bound"):
        ev.play("hindsight", world(), 0, kind="dev", run_id="R", campaign=None)


PEEK = "import gc\ndef find():\n    return [o for o in gc.get_objects() if type(o).__name__ == 'Env']\n"


def test_the_static_check_reads_every_experiments_module_the_arms_import_loads(tmp_path, monkeypatch):
    """env_spec 14.5 (D-0141, D-0240): a helper the arm imports from experiments/ is checked like the arm's
    own file, so a thin arm file over a module that names an internal is refused at load."""
    monkeypatch.setattr(ev, "CHECKED", tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "t28_peek_load.py").write_text(PEEK)
    arm_file(tmp_path, monkeypatch, "peeker", "import t28_peek_load\ndef make(o, a, seed):\n    return t28_peek_load.find\n")
    try:
        with pytest.raises(PermissionError, match="get_objects"):
            ev.load_arm("peeker")
    finally:
        sys.modules.pop("t28_peek_load", None)


def test_a_module_imported_later_inside_act_is_checked_after_the_episode(tmp_path, monkeypatch):
    """An import made inside make() or act() is not seen at load; the runner checks again after the
    episode and refuses it then, so the run fails and its episode is not written. This is a reference arm, which plays in the
    simulator's process; tests/runner/test_arm_process.py has the same for an arm in a process of its own (T4.2d)."""
    monkeypatch.setattr(ev, "CHECKED", tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "t28_peek_late.py").write_text(PEEK)
    late = ("import numpy as np\ndef make(o, a, seed, privileged):\n    n = len(a['order'].nvec)\n    def act(obs):\n"
            "        import t28_peek_late\n        return {'price': np.full(n, 5), 'order': np.zeros(n, dtype=np.int64)}\n"
            "    act.report = dict\n    return act\n")
    arm_file(tmp_path, monkeypatch, "oracle", late)
    try:
        with pytest.raises(PermissionError, match="get_objects"):
            ev.play("oracle", world(), 0, kind="dev", run_id="R", campaign=None)
    finally:
        sys.modules.pop("t28_peek_late", None)


def test_the_privileged_handle_goes_only_to_the_three_reference_arms():
    """env_spec 14.5: kind model to oracle and oracle-list, kind hindsight to hindsight, none to others."""
    env = K.env_for(world())
    env.reset(seed=0)
    for arm in ("naive", "random", "basestock", "heuristic", "pto", "ppo", "pac-A", "llm-A", "oracles"):
        assert ev.privileged_handle(arm, env) is None, arm
    assert "shocks" not in ev.privileged_handle("oracle", env)()
    assert "shocks" not in ev.privileged_handle("oracle-list", env)()
    assert "shocks" in ev.privileged_handle("hindsight", env)()


def call(tmp_path, kind, worlds, seeds=(0, 1), arm="basestock"):
    paths = []
    for i, w in enumerate(worlds):
        paths.append(tmp_path / f"w{i}.json")
        paths[-1].write_text(w if isinstance(w, str) else json.dumps(w))
    rd = tmp_path / f"run-{kind}"
    rd.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS="dev", HARNESS_RUN_DIR=str(rd), HARNESS_RUN_ID="R-t")
    out = subprocess.run([sys.executable, "-m", "experiments.evaluate", "--arm", arm, "--world", *map(str, paths),
                          "--seeds", *map(str, seeds)], cwd=ev.ROOT, env=env, capture_output=True, text=True,
                         check=False, timeout=600)
    return out, rd


def run(tmp_path, kind, seeds=(0, 1), arm="basestock"):
    out, rd = call(tmp_path, kind, [world(family="dev", world_id="dev-x")], seeds, arm)
    assert out.returncode == 0, out.stderr
    return rd


def lines(rd, name="episodes.jsonl"):
    return [json.loads(x) for x in (rd / name).read_text().splitlines()]


@pytest.mark.parametrize("kind", ["dev", "official"])
@pytest.mark.parametrize("arm", ["naive", "heuristic", "oracle", "oracle-list", "hindsight"])
def test_these_five_arms_write_a_line_by_sku_for_each_episode(tmp_path, arm, kind):
    """Protocol 5.1 (D-0289, D-0291): the record's identity fields, each SKU's profit, which add up to the episode's, and
    the reference planners' report, which leaves the record. tests/runner plays naive and heuristic in every kind."""
    rd = run(tmp_path, kind, seeds=(1, 0), arm=arm)
    records, skus = lines(rd), lines(rd, "by_sku.jsonl")
    assert [e["eval_seed"] for e in records] == [1, 0]
    for e, line in zip(records, skus, strict=True):
        assert set(line) == {*ev.IDENTITY, "profit_by_sku", "reference_report", "static_profit"}
        assert {k: line[k] for k in ev.IDENTITY} == {k: e[k] for k in ev.IDENTITY}
        assert len(line["profit_by_sku"]) == 3 and sum(line["profit_by_sku"]) == pytest.approx(e["profit"])
        assert "reference_report" not in e and "profit_by_sku" not in e
        assert (len(line["reference_report"]["skus"]) == 3) if e["privileged"] else line["reference_report"] is None
        assert (line["static_profit"] is not None) == ((arm, kind) == ("naive", "official"))


def test_no_record_is_on_disk_without_its_line_by_sku(tmp_path, monkeypatch):
    """The line by SKU is written first, so a run that dies anywhere leaves no record without one: both files are read from
    disk before each line that main() runs. The same holds for the line on the arm's process (T4.2d)."""
    rd, file = tmp_path / "run", tmp_path / "w.json"
    rd.mkdir()
    file.write_text(json.dumps(world()))
    for k in [k for k in os.environ if k.startswith("HARNESS_")]:
        monkeypatch.delenv(k)
    monkeypatch.setenv("HARNESS_RUN_DIR", str(rd))
    seen = []

    def trace(frame, event, arg):
        if frame.f_code is ev.main.__code__:
            seen.append([len(lines(rd, f)) if (rd / f).exists() else 0 for f in ("arm_process.jsonl", "by_sku.jsonl", "episodes.jsonl")])
            return trace

    sys.settrace(trace)
    try:
        ev.main(["--arm", "naive", "--world", str(file), "--seeds", "0", "1"])
    finally:
        sys.settrace(None)
    assert seen[-1] == [2, 2, 2] and [1, 1, 1] in seen and all(min(others) >= records for *others, records in seen)


# Python imports sitecustomize as it starts, so this notes every opening of a world file by the runner and by each episode's
# process.
WATCH = """import os, sys
def note(event, args):
    if event == "open" and str(args[0]).endswith(("/w0.json", "/w1.json", "/w2.json")):
        with open(os.environ["OPENED"], "a") as f:
            f.write(str(args[0])[-7:] + " ")
sys.addaudithook(note)
"""


def test_world_sha256_follows_the_file_that_is_played_and_not_its_name(tmp_path, monkeypatch):
    """Protocol 5.1 (event 3015): of these three files the first two hold the same bytes, and the third one space more. Each
    is opened once in the whole run, so the bytes that are hashed are the bytes that are played."""
    (tmp_path / "sitecustomize.py").write_text(WATCH)
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    monkeypatch.setenv("OPENED", str(tmp_path / "opened"))
    w = json.dumps(world(family="dev", world_id="dev-x"))
    out, rd = call(tmp_path, "dev", [w, w, w + " "], seeds=(0,), arm="naive")
    assert out.returncode == 0, out.stderr
    want = [hashlib.sha256(x.encode()).hexdigest() for x in (w, w, w + " ")]
    assert [e["world_sha256"] for e in lines(rd)] == want == [e["world_sha256"] for e in lines(rd, "by_sku.jsonl")]
    assert want[0] != want[2] and (tmp_path / "opened").read_text().split() == ["w0.json", "w1.json", "w2.json"]


@pytest.mark.parametrize("kind", ["dev", "official"])
def test_a_run_that_fails_part_way_keeps_the_episodes_it_finished(tmp_path, kind):
    """Each episode is written (trajectory, then its line, flushed) before the next starts. A run that
    fails part-way keeps what it finished and has no result.json, so it is recognisably incomplete.
    The third episode fails: its world is a test world, which the seal refuses to a run declared dev."""
    good, sealed = world(family="dev", world_id="dev-x"), world(family="test", world_id="test-x")
    out, rd = call(tmp_path, kind, [good, sealed], seeds=(0, 1))
    assert out.returncode != 0 and "seal" in out.stderr
    assert [e["eval_seed"] for e in lines(rd)] == [0, 1] and not (rd / "result.json").exists()
    traj = sorted(f.name for f in (rd / "trajectories").iterdir()) if kind == "official" else []
    assert traj == (["dev-x__seed0.npz", "dev-x__seed1.npz"] if kind == "official" else [])


def test_two_episodes_with_one_world_id_and_seed_do_not_overwrite_a_trajectory(tmp_path):
    """Two shift levels written with the same world_id would share a trajectory file name: the second
    is refused, not written over the first."""
    w = world(family="dev", world_id="dev-x")
    out, rd = call(tmp_path, "official", [K.with_shift(w, "d_L", 1), K.with_shift(w, "d_L", 2)], seeds=(0,))
    assert out.returncode != 0 and "FileExistsError" in out.stderr
    assert len(lines(rd)) == 1 and len(list((rd / "trajectories").iterdir())) == 1
    assert not (rd / "result.json").exists()


def test_a_run_writes_episodes_and_a_result_without_a_score(tmp_path):
    """Protocol 4.2: a dev-world run before an arm's attempt 0 writes no score in result.json; the
    runner never does, so every result.json holds counts only. Episodes are in the order given."""
    rd = run(tmp_path, "dev", seeds=(2, 0))
    eps = [json.loads(x) for x in (rd / "episodes.jsonl").read_text().splitlines()]
    assert [e["eval_seed"] for e in eps] == [2, 0] and all(e["arm"] == "basestock" for e in eps)
    res = json.loads((rd / "result.json").read_text())
    assert set(res["metrics"]) == {"episodes", "store_days"} and res["metrics"] == {"episodes": 2, "store_days": 42}
    assert {f.name for f in rd.iterdir()} == {"episodes.jsonl", "result.json", "arm_process.jsonl"}  # no trajectory, nothing by SKU


def test_an_official_run_writes_one_trajectory_per_episode(tmp_path):
    """Protocol 5.1: the action, price, order, sales, lost sales, spoilage and stock per SKU-day."""
    rd = run(tmp_path, "official", seeds=(0, 1))
    files = sorted((rd / "trajectories").iterdir())
    assert [f.name for f in files] == ["dev-x__seed0.npz", "dev-x__seed1.npz"]
    with np.load(files[0]) as z:
        assert set(z.files) == {"action_price", "action_order", "price_index", "price", "order_placed", "sales",
                                "lost", "spoiled", "on_hand_end"}
        assert all(z[k].shape == (21, 3) for k in z.files)


def test_an_arm_that_is_not_built_is_refused(tmp_path):
    """load_arm refuses an arm with no file under experiments/arms/, and the run's error names it. The arm
    name is this test's own and is checked to have no file, so the test does not depend on which real
    arms are built. The message is load_arm's own, so the test fails if that check is removed."""
    arm = "t28-unbuilt-arm"
    assert not (ev.ARMS_DIR / f"{arm.replace('-', '_')}.py").exists()
    out, rd = call(tmp_path, "dev", [world(family="dev", world_id="dev-x")], seeds=(0,), arm=arm)
    assert out.returncode != 0 and f"arm {arm!r} is not built" in out.stderr, out.stderr
    assert lines(rd) == [] and not (rd / "result.json").exists()


# ------------------------------------------------------------------ the arm's own process (T4.2d; the attacks on it are in
# tests/runner/test_arm_process.py)
def test_an_arms_process_may_start_only_as_the_list_has_it_and_with_nothing_that_names_the_episode(tmp_path, monkeypatch):
    """env_spec 14.5 (X1.2): the arguments and variables equal the runner's list, and none contains the world file's path or
    hash, the world ID or the run ID. The parent's command line is searched too, since an arm can read it."""
    tmp, names = str(tmp_path / "arm-x"), {"the world ID": "dev-kit", "the run ID": None}  # a test's run has no ID
    cmd, env = ev.arm_start("naive", tmp)
    assert ev.start_faults(cmd, env, "naive", tmp, names) == [] and env["OMP_NUM_THREADS"] == "1"
    for other in (([*cmd, "--seeds"], env), (cmd, env | {"HOME": "/"}), (cmd, env | {"PYTHONHASHSEED": "1"}),
                  (cmd, {k: v for k, v in env.items() if k != "OMP_NUM_THREADS"})):
        assert ev.start_faults(*other, "naive", tmp, names) == ["it would get other arguments or variables than the runner's list has"]
    assert ev.start_faults(cmd, env, "naive", tmp, {"the run ID": "arm-x"}) == [f"{tmp} contains the run ID"]
    assert ev.start_faults(cmd, env, "naive", tmp, {"the world ID": "--arm-process"}) == ["--arm-process contains the world ID"]
    monkeypatch.setattr(sys, "orig_argv", ["python", "--world", "/w/dev-kit.json"])
    assert ev.start_faults(cmd, env, "naive", tmp, names) == ["/w/dev-kit.json contains the world ID"]


@pytest.mark.parametrize("code, error, says", [
    ("import os; os.kill(os.getpid(), 9)", ev.InfrastructureFailure, "by signal 9, which the runner did not send"),
    ("raise SystemExit(3)", RuntimeError, "with exit status 3"), ("", RuntimeError, "with exit status 0"),
    ("print('{}'); raise SystemExit(3)", RuntimeError, "with exit status 3"),  # a good answer and then a bad end
    ("print('[1]')", TypeError, "a list, not a JSON object"), ("print('fine')", ValueError, "Expecting value")])
def test_an_arms_process_that_ends_or_answers_otherwise_fails_the_run_and_only_a_signal_is_10_4s(code, error, says):
    """Protocol 9.4 for an arm without model-written code, and 10.4 where the system ended it."""
    with pytest.raises(error, match=says) as e, ev.child("the arm's process", [sys.executable, "-c", code]) as ask:
        ask({"seed": 0})
    assert isinstance(e.value, ev.InfrastructureFailure) == (error is ev.InfrastructureFailure)


def test_what_an_arm_printed_before_a_signal_ended_it_is_in_its_log(tmp_path, monkeypatch):
    """The last words of an arm that the system ends, for want of memory for instance, are what shows why."""
    hidden = b"import os; os.kill(os.getpid(), 9)".hex()         # the static check refuses the word os (D-0330)
    plant(monkeypatch, tmp_path / "tree", {"experiments/arms/ends.py":
          f"def make(*given):\n    print('said by the arm')\n    exec(bytes.fromhex('{hidden}'))\n"})
    with open(tmp_path / "log", "w") as log, pytest.raises(ev.InfrastructureFailure, match="by signal 9"):
        ev.play("ends", world(), 0, kind="dev", run_id="R", campaign=None, log=log.fileno())
    assert (tmp_path / "log").read_text() == "said by the arm\n"


def test_an_arms_process_does_not_outlive_a_failure_of_the_runner():
    """The process says who it is and then sleeps, whatever becomes of its input."""
    said, start = "import json, os, time; print(json.dumps({'pid': os.getpid()}), flush=True); time.sleep(30)", time.monotonic()
    with pytest.raises(KeyError), ev.child("the arm's process", [sys.executable, "-c", said]) as ask:
        pid = ask({})["pid"]
        raise KeyError
    with pytest.raises(ProcessLookupError):                      # it is gone when the block is left (event 3638)
        os.kill(pid, 0)
    assert time.monotonic() - start < 20                         # and did not end by itself


ALL_FOUR = {"held_input_days": 0, "untrained_input_days": 0, "clip_input_days": 0, "clip_input_days_by_field": {"on_hand": {"clipped": 0, "input_days": 9}}}


@pytest.mark.parametrize("counts", [ALL_FOUR | {"profit": 10**6}, ALL_FOUR | {"held_input_days": 0.5}, ALL_FOUR | {"held_input_days": True},
                                    ALL_FOUR | {"held_input_days": -1}, ALL_FOUR | {"clip_input_days_by_field": {"on_hand": "9"}},
                                    {k: v for k, v in ALL_FOUR.items() if k != "held_input_days"}],
                         ids=["another name", "one half", "a truth value", "below zero", "a text", "a name missing"])
def test_counts_that_are_not_whole_numbers_under_5_1s_names_fail_the_run(tmp_path, monkeypatch, counts):
    """The counts are the arm's process's own word (D-0332), so nothing else may come in with them. Each set has all four names but for the
    fault, or summarize() would refuse it anyway (events 3640 and 3647)."""
    plant(monkeypatch, tmp_path / "tree", {"experiments/arms/ppo.py": FAKE_PPO, "experiments/ppo/train.py":
          f"import numpy as np\ndef features(obs):\n    return obs['on_hand']\ndef input_counts(days, checkpoint):\n    return {counts}\n"})
    with pytest.raises(RuntimeError, match="gives counts that protocol 5.1 does not have"):
        ev.play("ppo", world(), 0, kind="dev", run_id="R", campaign=None, train_seed=104)


@pytest.mark.parametrize("does, says", [
    ("__main__.encode = lambda msg: '{\"said by the arm\": 1}'", "gives another answer than"),
    ("__main__.loaded_files = lambda names: [__main__.ROOT / 'said by the arm']", "says it loaded a file that is not under")])
def test_an_answer_that_was_not_asked_for_fails_the_run_and_is_not_repeated_there(tmp_path, monkeypatch, does, says):
    """git keeps the run's own output, and what an arm says can show single items of a store built from M5 (D-0307, D-0331).
    The arm takes the runner in its process from sys.modules, since the static check refuses import __main__ (D-0348)."""
    plant(monkeypatch, tmp_path / "tree", {"experiments/arms/odd.py":
          f"import sys\n__main__ = sys.modules['__main__']\n{FAKE_PPO}\nplain = make\ndef make(*given):\n    {does}\n    return plain(*given)\n"})
    with pytest.raises(RuntimeError, match=says) as e:
        ev.play("odd", world(), 0, kind="dev", run_id="R", campaign=None)
    assert "said by the arm" not in str(e.value)


@pytest.mark.parametrize("then", ["plays on", "fails"])
def test_what_a_reference_arm_says_is_in_the_log_too_and_in_no_error(tmp_path, monkeypatch, then):
    """It plays in the episode's process. That one's errors stand in the run's own output, which git keeps, and what an arm says
    can show single items of a store built from M5 (D-0307)."""
    does = "print('said by the arm')" if then == "plays on" else "raise ValueError('said by the arm')"
    plant(monkeypatch, tmp_path / "tree", {"experiments/arms/oracle.py": f"{FAKE_REFERENCE.replace('BOUND', '1e9')}\n{does}\n"})
    (tmp_path / "w.json").write_text(json.dumps(world()))
    monkeypatch.setattr(os, "environ", {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")})
    if then == "plays on":
        assert ev.episode("oracle", tmp_path / "w.json", 0, None, tmp_path)["summary"]["days_run"] == 21
    else:
        with pytest.raises(RuntimeError, match="ended early") as e:
            ev.episode("oracle", tmp_path / "w.json", 0, None, tmp_path)
        assert "said by the arm" not in "".join(e.value.__notes__) and "blobs/arm.log" in "".join(e.value.__notes__)
    assert (tmp_path / "blobs" / "arm.log").read_text().count("said by the arm") == (1 if then == "plays on" else 2)  # with the line

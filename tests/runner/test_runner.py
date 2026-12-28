"""The episode runner, experiments/evaluate.py (T2.8, baseline-engineer), tested first as D-0103 and
protocol 4.7 and 10.10 bind T2.2 to do. These tests gate T2.8, T3.6, T3.7 and T4.7, not T2.3.

Contract (pinned by T2.2's decision record; the protocol names the file and its output, not its CLI):
  python -m experiments.evaluate --arm ARM --world WORLD.json --seeds S [S ...]
run from the repository root, with HARNESS_RUN_KIND, HARNESS_WORLDS and HARNESS_RUN_DIR set as
./h run exec sets them. It writes $HARNESS_RUN_DIR/episodes.jsonl, one object per episode with
protocol 5.1's fields, in the order the seeds were given.

llm-A (T4.2; protocol 9.3, 9.4) also needs --cap-usd and HARNESS_CONFIG (D-0246). Its model is the scripted double
of experiments/llm_smoke.py in a mock run (HARNESS_MOCK=1, which refuses the live sender): no network, no key. A kind
of "official" is only an environment variable of a process these tests start, never a registered run."""
import ast
import itertools
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import simkit as K

ROOT = Path(__file__).resolve().parents[2]
ARMS = ["naive", "random", "heuristic", "pto", "llm-A"]  # add each new arm here when it lands
KINDS = ["smoke", "dev", "tune", "analysis", "official"]
# The runner's main() with the double. argv[2] says how many days of each episode, in run order, lose both attempts to
# transport errors: every second day from its second. On any other day a hash of the user message picks the event of
# 9.4 ("drop" there is one failed attempt, whose retry brings a reply) and opens the notes. The hash is there because
# the double's own notes, a count of mornings, can be the same at the end of two episodes, and notes passed on would
# then go unseen (a breakage showed it). argv[1] gets the messages of every attempt in the order sent, with a null
# wherever the runner started a process.
WITH_DOUBLE = """
import itertools, json, sys, zlib
from pathlib import Path
from experiments import evaluate
from experiments.llm_smoke import Double

PLAN = ["ok", "ok", "ok", "long notes", "fields", "above Q_max", "drop", "late", "refusal", "prose"]
sent, lost = [], json.loads(sys.argv[2])

class ByMessage(Double):
    def __call__(self, body, timeout_s):
        sent.append(body["messages"])
        episodes = [list(g) for started, g in itertools.groupby(sent, lambda m: m is None) if not started]
        attempts = [len(list(g)) for _, g in itertools.groupby(episodes[-1])]  # of each day so far
        seen = zlib.crc32(body["messages"][1]["content"].encode())
        event = PLAN[seen % len(PLAN)]
        if len(attempts) % 2 == 0 and len(attempts) <= 2 * lost[len(episodes) - 1]:
            event = "drop"
        elif event == "drop" and attempts[-1] == 2:
            event = "ok"
        self.plan = iter([event])
        back = super().__call__(body, timeout_s)
        reply = back["choices"][0]["message"]
        reply["content"] = reply["content"] and reply["content"].replace('"notes": "', f'"notes": "{seen} ')
        return back

sys.addaudithook(lambda event, args: sent.append(None) if event == "subprocess.Popen" else None)
evaluate.main(sys.argv[3:], send=ByMessage([]), sleep=lambda s: None)
Path(sys.argv[1]).write_text(json.dumps(sent))
"""


def _start(tmp_path, arm, kind, seeds, declared="dev", tag="a", days=10, lost=None, world=None):
    """The finished process of one run and its folder. By default each llm-A episode loses 1 day of 10 to transport
    errors, the most that is not an outage (protocol 10.4, D-0248), so a second, passed on, would end the run."""
    path = tmp_path / "world.json"
    path.write_text(json.dumps(world or K.make_world(n=3, t=days, family="dev", world_id="dev-runner-1")))
    run_dir = tmp_path / f"run-{arm}-{kind}-{tag}"
    run_dir.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS=declared, HARNESS_RUN_DIR=str(run_dir),
               HARNESS_RUN_ID=f"R-test-{tag}")
    how, cap = ["-m", "experiments.evaluate"], []
    if arm == "llm-A":
        config = json.loads((ROOT / "configs" / "llm" / "scripted.json").read_text())
        config["event_names"] = ["Event one", "Event two"]  # a dev world needs its events' names (D-0246)
        (tmp_path / "llm.json").write_text(json.dumps(config))
        env.update(HARNESS_MOCK="1", HARNESS_CONFIG=str(tmp_path / "llm.json"))
        how = ["-c", WITH_DOUBLE, str(tmp_path / f"sent-{tag}.json"), json.dumps(lost or [1] * len(seeds))]
        cap = ["--cap-usd", "1000"]  # out of reach, so no run here ends in a budget stop
    out = subprocess.run([sys.executable, *how, "--arm", arm, "--world", str(path), *cap,
                          "--seeds", *map(str, seeds)], cwd=ROOT, env=env, capture_output=True, text=True, check=False,
                         timeout=600)
    return out, run_dir


def _run(*args, **kw):
    out, run_dir = _start(*args, **kw)
    assert out.returncode == 0, out.stderr
    lines = (run_dir / "episodes.jsonl").read_text().splitlines()
    return [json.loads(x) for x in lines]


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("kind", KINDS)
def test_static_profit_is_written_only_in_naives_official_episodes(tmp_path, arm, kind):
    """D-0103, protocol 5.1: static_profit is non-null only when the arm is naive and the run kind is
    official; null in every other run, so no tuning author sees a true-parameter quantity."""
    eps = _run(tmp_path, arm, kind, [0, 1])
    assert len(eps) == 2 and not any("static_profit" in e for e in eps)
    file = tmp_path / f"run-{arm}-{kind}-a" / "by_sku.jsonl"  # its place since D-0308; of ARMS only these two write it
    skus = [json.loads(x) for x in file.read_text().splitlines()] if file.exists() else []
    assert len(skus) == (2 if arm in ("naive", "heuristic") else 0)
    for e in skus:
        if arm == "naive" and kind == "official":
            sp = e["static_profit"]
            assert isinstance(sp, list) and len(sp) == 3 and all(len(row) == 8 for row in sp)
            assert any(v is not None for row in sp for v in row)
        else:
            assert e["static_profit"] is None, (arm, kind)


@pytest.mark.parametrize("arm", ARMS)
def test_unstocked_sku_days_are_counted_by_class_for_every_arm(tmp_path, arm):
    """Protocol 5.1 as amendment 1 words it (B1.6, D-0268): for each shelf-life class, the SKU-days that begin with
    nothing on hand and nothing on order and on which the arm orders nothing, the same for every arm. The simulator
    replays the actions the run recorded, and each morning is read as the arm saw it, after the delivery. Reading both
    quantities before the delivery gives the same counts, because a delivery only moves units from on order to on hand.
    Last night's shelf with this morning's pipeline does not: the delivery is then in neither."""
    classes = np.array(["short", "medium", "non_perishable", "short", "medium"])  # P35 to P37: 3 to 7 days, 8 to 21, none
    # Cases of 1 and at most one case a day leave random's first three shelves empty often. The fourth SKU opens with an
    # empty shelf and two cases on their way. The fifth opens with nothing, and its demand is about one unit in 50 days.
    world = K.make_world(n=5, t=30, family="dev", world_id="dev-runner-2", q_max=1, sku={
        "shelf_life": [3, 10, 0, 5, 9], "case_pack": [1, 1, 1, 12, 12], "lead_time": [2, 2, 2, 8, 1],
        "log_base": [[math.log(m) for m in (3, 3, 3, 0.3, 0.02)]] * (8 + 30)})
    [e] = _run(tmp_path, arm, "official", [100], world=world)  # only this kind writes its actions
    [path] = tmp_path.glob("run-*/trajectories/*.npz")
    with np.load(path) as f:
        played = dict(f)
    ep = K.rollout(K.env_for(world), lambda obs, t: {k: played[f"action_{k}"][t] for k in ("price", "order")}, 100, 30)
    assert np.array_equal(ep.record["on_hand_end"], played["on_hand_end"]), "the replay is not the episode that was run"
    empty, none_due = (np.array([obs[k].sum(axis=1) for obs in ep.obs[:-1]]) == 0 for k in ("on_hand", "pipeline"))
    no_order = played["action_order"] == 0

    def by_class(sku_days):
        return {c: int(sku_days[:, classes == c].sum()) for c in ("short", "medium", "non_perishable")}

    want = by_class(empty & none_due & no_order)
    # random's orders depend only on its seed, so it can show that this world tells wrong counts apart. It does with the
    # evaluation seed 100 itself, which the arm got when this was written, and with the seed that T4.2d gives it for 100.
    if arm == "random":
        assert min(want.values()) > 0 and len(set(want.values())) == 3, want
        last_night = np.vstack([ep.record["on_hand_initial"], ep.record["on_hand_end"][:-1]]) == 0
        for wrong in (empty & no_order, empty & none_due, last_night & none_due & no_order):
            assert by_class(wrong) != want
    assert e["unstocked_sku_days_by_class"] == want


@pytest.mark.parametrize("arm", ARMS)
def test_episodes_do_not_depend_on_their_order(tmp_path, arm):
    """Protocol 4.7: one dev world's episodes in two orders give the same record for each episode,
    field by field (run_id aside)."""
    first = _run(tmp_path, arm, "dev", [0, 1, 2], tag="a")
    second = _run(tmp_path, arm, "dev", [2, 0, 1], tag="b")
    key = {e["eval_seed"]: {k: v for k, v in e.items() if k != "run_id"} for e in first}
    assert [e["eval_seed"] for e in first] == [0, 1, 2]
    for e in second:
        assert {k: v for k, v in e.items() if k != "run_id"} == key[e["eval_seed"]], e["eval_seed"]


def test_llm_a_episodes_are_isolated_from_the_ones_before_them(tmp_path):
    """Protocol 4.7, 9.3: each llm-A episode has a process of its own, and the messages it sends, retries included,
    and its record are the same whether it is played first, last or alone: no notes, conversation or count of an
    earlier episode reaches it."""
    def played(tag, *seeds):
        eps = _run(tmp_path, "llm-A", "dev", seeds, tag=tag)
        sent = json.loads((tmp_path / f"sent-{tag}.json").read_text())
        processes = [list(g) for started, g in itertools.groupby(sent, lambda m: m is None) if not started]
        assert len(processes) == len(seeds), "one process per episode"
        return {s: ({k: v for k, v in e.items() if k != "run_id"}, m)
                for s, e, m in zip(seeds, eps, processes, strict=True)}

    first = played("a", 0, 1, 2)
    assert all(e["fallback_days_transport"] == 1 for e, _ in first.values()), "each episode is to be at 10.4's limit"
    assert len({m[-1][-1]["content"].splitlines()[-1] for _, m in first.values()}) == 3, "the notes must differ"
    for again in (played("b", 2, 1, 0), played("c", 1)):
        for seed, (record, messages) in again.items():
            assert messages == first[seed][1], seed
            assert record == first[seed][0], seed


def test_an_llm_a_episode_past_the_outage_limit_fails_the_run_and_is_not_recorded(tmp_path):
    """Protocol 10.4: transport fallbacks on more than 18 of 180 days are an infrastructure failure. An episode with 18
    is played and recorded, whatever else went wrong in it: timeouts, refusals and unreadable replies never count, and
    neither does a failed attempt whose retry brought a reply (9.4). The next episode has 19: the run fails, result.json
    says infrastructure_failure, and that episode has no line."""
    out, run_dir = _start(tmp_path, "llm-A", "dev", [0, 1], days=180, lost=[18, 19])
    eps = [json.loads(x) for x in (run_dir / "episodes.jsonl").read_text().splitlines()]
    assert [(e["eval_seed"], e["days_run"], e["fallback_days_transport"]) for e in eps] == [(0, 180, 18)], out.stderr
    e = eps[0]
    assert min(e[f"fallback_days_{k}"] for k in ("timeout", "refusal", "parse")) > 0 and e["api_calls"] > 180 + 18
    assert out.returncode != 0
    assert json.loads((run_dir / "result.json").read_text())["infrastructure_failure"]


def test_runner_starts_a_new_process_for_each_episode():
    """Protocol 4.7: a static check that the runner starts a new operating-system process per
    episode. It looks for a process-creating call in experiments/evaluate.py. This is a weak check;
    the order-invariance test above is the strong one."""
    src = (ROOT / "experiments" / "evaluate.py").read_text()
    names = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Attribute):
            names.add(node.attr)
        elif isinstance(node, ast.Name):
            names.add(node.id)
    spawners = {"Popen", "run", "check_call", "check_output", "Process", "ProcessPoolExecutor"}
    assert ("subprocess" in names or "multiprocessing" in names) and names & spawners

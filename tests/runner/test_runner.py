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
import os
import subprocess
import sys
from pathlib import Path

import pytest
import simkit as K

ROOT = Path(__file__).resolve().parents[2]
ARMS = ["naive", "random", "llm-A"]  # add each new arm here when it lands
KINDS = ["smoke", "dev", "tune", "analysis", "official"]
EVENTS = ["fallback_days_parse", "fallback_days_refusal", "fallback_days_timeout", "fallback_days_transport",
          "fallback_sku_fields", "notes_truncations", "order_qmax_setdowns"]  # protocol 9.4
# The runner's main() with the double, whose answer depends on the request alone: a hash of the user message picks the
# day's event of 9.4 and opens the notes. The hash is there because the double's own notes, a count of mornings, can
# be the same at the end of two episodes, and notes passed on would then go unseen (a breakage showed it). argv[1]
# gets the messages of every attempt in the order sent, with a null wherever the runner started a process.
WITH_DOUBLE = """
import json, sys, zlib
from pathlib import Path
from experiments import evaluate
from experiments.llm_smoke import Double

PLAN = ["ok", "ok", "ok", "long notes", "fields", "above Q_max", "drop", "late", "refusal", "prose"]
sent = []

class ByMessage(Double):
    def __call__(self, body, timeout_s):
        sent.append(body["messages"])
        seen = zlib.crc32(body["messages"][1]["content"].encode())
        self.plan = iter([PLAN[seen % len(PLAN)]])
        back = super().__call__(body, timeout_s)
        reply = back["choices"][0]["message"]
        reply["content"] = reply["content"] and reply["content"].replace('"notes": "', f'"notes": "{seen} ')
        return back

sys.addaudithook(lambda event, args: sent.append(None) if event == "subprocess.Popen" else None)
evaluate.main(sys.argv[2:], send=ByMessage([]), sleep=lambda s: None)
Path(sys.argv[1]).write_text(json.dumps(sent))
"""


def _run(tmp_path, arm, kind, seeds, declared="dev", tag="a"):
    world = tmp_path / "world.json"
    world.write_text(json.dumps(K.make_world(n=3, t=6, family="dev", world_id="dev-runner-1")))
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
        how, cap = ["-c", WITH_DOUBLE, str(tmp_path / f"sent-{tag}.json")], ["--cap-usd", "50"]
    out = subprocess.run([sys.executable, *how, "--arm", arm, "--world", str(world), *cap,
                          "--seeds", *map(str, seeds)], cwd=ROOT, env=env, capture_output=True, text=True, check=False,
                         timeout=600)
    assert out.returncode == 0, out.stderr
    lines = (run_dir / "episodes.jsonl").read_text().splitlines()
    return [json.loads(x) for x in lines]


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("kind", KINDS)
def test_static_profit_is_written_only_in_naives_official_episodes(tmp_path, arm, kind):
    """D-0103, protocol 5.1: static_profit is non-null only when the arm is naive and the run kind is
    official; null in every other run, so no tuning author sees a true-parameter quantity."""
    eps = _run(tmp_path, arm, kind, [0, 1])
    assert len(eps) == 2
    for e in eps:
        assert "static_profit" in e
        if arm == "naive" and kind == "official":
            sp = e["static_profit"]
            assert isinstance(sp, list) and len(sp) == 3 and all(len(row) == 8 for row in sp)
            assert any(v is not None for row in sp for v in row)
        else:
            assert e["static_profit"] is None, (arm, kind)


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
    assert any(e[k] for e, _ in first.values() for k in EVENTS), "no event of 9.4 happened, so no count could pass on"
    assert len({m[-1][-1]["content"].splitlines()[-1] for _, m in first.values()}) == 3, "the notes must differ"
    for again in (played("b", 2, 1, 0), played("c", 1)):
        for seed, (record, messages) in again.items():
            assert messages == first[seed][1], seed
            assert record == first[seed][0], seed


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

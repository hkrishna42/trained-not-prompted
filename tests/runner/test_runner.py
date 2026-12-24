"""The episode runner, experiments/evaluate.py (T2.8, baseline-engineer), tested first as D-0103 and
protocol 4.7 and 10.10 bind T2.2 to do. These tests gate T2.8, T3.6, T3.7 and T4.7, not T2.3.

Contract (pinned by T2.2's decision record; the protocol names the file and its output, not its CLI):
  python -m experiments.evaluate --arm ARM --world WORLD.json --seeds S [S ...]
run from the repository root, with HARNESS_RUN_KIND, HARNESS_WORLDS and HARNESS_RUN_DIR set as
./h run exec sets them. It writes $HARNESS_RUN_DIR/episodes.jsonl, one object per episode with
protocol 5.1's fields, in the order the seeds were given."""
import ast
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import simkit as K

ROOT = Path(__file__).resolve().parents[2]
ARMS = ["naive", "random"]  # T2.8's arms without model calls; add each new arm here when it lands
KINDS = ["smoke", "dev", "tune", "analysis", "official"]


def _run(tmp_path, arm, kind, seeds, declared="dev", tag="a"):
    world = tmp_path / "world.json"
    world.write_text(json.dumps(K.make_world(n=3, t=6, family="dev", world_id="dev-runner-1")))
    run_dir = tmp_path / f"run-{arm}-{kind}-{tag}"
    run_dir.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS=declared, HARNESS_RUN_DIR=str(run_dir),
               HARNESS_RUN_ID=f"R-test-{tag}")
    out = subprocess.run([sys.executable, "-m", "experiments.evaluate", "--arm", arm, "--world", str(world),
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

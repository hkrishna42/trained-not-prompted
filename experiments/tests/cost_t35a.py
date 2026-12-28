"""T3.5a: the CPU time of one episode of a trained arm through the runner, beside the same policy played by crosscheck.evaluate()
(prof-rl's first question on T4.2d). A scratch figure for planning T3.5, never for the paper. Not a test module. Run from the
repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/cost_t35a.py

The store is simulated and of full size, 50 SKUs and 180 days. The policy has attempt 0's network after a moment of training, so it has
learned nothing, but it costs what any checkpoint of that size costs. Its file lies in a temporary folder (D-0205). An episode
through the runner is charged with the two processes that it starts, their imports too. evaluate() plays on in this process, so it has no
such start. Both must give the same profit and the same four counts, or the script fails. It writes no profit.

check_cpu_s is what the check of compiled files takes of an episode through the runner (D-0377): the runner's own files once, and the arm's
two three times: before the arm starts, in its own process and after the episode. It is timed where no compiled file lies, so that each
source is compiled twice, which is the dearest case. The script fails if the check takes more than a twentieth of the episode's CPU time
(D-0400, point 5; event 3751)."""
import json
import os
import resource
import sys
import tempfile
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim")]
import simkit as K
import torch
from plant import plant
from test_ppo import ARM

import experiments.evaluate as ev
from experiments.ppo import crosscheck as X
from experiments.ppo import train as P

SEEDS = range(10)
CURVE = 20 * 30  # episodes: protocol 4.3's 20 checkpoints on 6 dev worlds and 5 evaluation seeds
PLAYED = ("profit", *ev.INPUT_COUNTS)


def cpu(who):
    r = resource.getrusage(who)
    return r.ru_utime + r.ru_stime


def main():
    w = K.make_world(n=50, t=180, w=28, h=28, f=14, params_seed=50, sku={"lead_time": [1] * 50}, world_id="t35a-cost")
    hp = P.HP | {"n_stores": 1, "n_steps": 60, "n_minibatches": 1, "n_epochs": 1}
    [ck] = P.train(X.train_views(w, 1), [w], fixed=X.fixed_of(w), seed=0, rollouts=1, hp=hp, checkpoints=1)
    X.evaluate(ck, w, [0])                                       # so that no first call is timed
    rows, load = [], os.getloadavg()
    with tempfile.TemporaryDirectory() as tmp, pytest.MonkeyPatch.context() as patch:
        tmp = Path(tmp).resolve()
        plant(patch, tmp / "tree", {"experiments/arms/ppo.py": ARM.replace("CKPT", repr(ev.CHECKPOINT))})
        torch.save(ck, tmp / "0.pt")
        (tmp / "w.json").write_text(json.dumps(w))
        raw = ev.read_checkpoint(tmp / "0.pt", 0)
        for s in SEEDS:                                          # by turns, so that both meet the same load
            a, wall = cpu(resource.RUSAGE_CHILDREN), time.perf_counter()
            e = ev.episode("ppo", tmp / "w.json", s, None, tmp, train_seed=0, checkpoint=raw)["summary"]
            b, wall, c = cpu(resource.RUSAGE_CHILDREN), time.perf_counter() - wall, cpu(resource.RUSAGE_SELF)
            [o] = X.evaluate(ck, w, [s])
            rows.append({"runner_cpu_s": b - a, "runner_wall_s": wall, "evaluate_cpu_s": cpu(resource.RUSAGE_SELF) - c,
                         "same": {k: e[k] for k in PLAYED} == {k: o[k] for k in PLAYED}})
        patch.setattr(sys, "pycache_prefix", str(tmp / "none"))
        its, a = [ev.ARMS_DIR / "ppo.py", ROOT / "experiments/ppo/train.py"], cpu(resource.RUSAGE_SELF)
        for _ in rows:
            assert not ev.compiled_faults("ppo") + ev.other_code(3 * its, sys.pycache_prefix)
        check = (cpu(resource.RUSAGE_SELF) - a) / len(rows)
    mean = {k: sum(r[k] for r in rows) / len(rows) for k in ("runner_cpu_s", "runner_wall_s", "evaluate_cpu_s")}
    more = mean["runner_cpu_s"] - mean["evaluate_cpu_s"]
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"episodes": len(rows), "same": sum(r["same"] for r in rows), **mean, "more_cpu_s": more, "check_cpu_s": check,
                    "curve_episodes": CURVE, "curve_runner_cpu_h": CURVE * mean["runner_cpu_s"] / 3600, "curve_more_cpu_h": CURVE * more / 3600},
        "rows": rows, "checkpoint_bytes": len(raw), "load_average": load, "cpus": os.cpu_count(), "torch": torch.__version__,
        "note": "a simulated store and a policy that has learned nothing; for planning only, never for the paper"}, indent=1) + "\n")
    sys.exit(not all(r["same"] for r in rows) or check > mean["runner_cpu_s"] / 20)


if __name__ == "__main__":
    main()

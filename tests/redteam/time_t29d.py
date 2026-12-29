"""How long the simulator attack takes (T2.9d). Not a test module. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python -m tests.redteam.time_t29d

The stores are the red team's made-up ones at the study's size: 50 SKUs, 180 days and Q_max 64. It plays the whole program of the probe on
6 dev and 6 train pairs of the study's 30 and 30, with a made-up D; the other attacks on one dev pair; and one oracle episode, since D needs
one for each pair. The rest is multiplication. It also starts one new interpreter that loads the programs, which is what each episode would
cost more if "loaded afresh" (4.7) meant that. It writes times and counts only. What the programs say of such stores means nothing and is
thrown away.
"""
import contextlib
import io
import json
import os
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from experiments import evaluate
from tests.redteam import attack, endgame

HERE, SEED, SOME = Path(__file__).resolve().parent, 1000, 6
apart, spent = endgame.apart, []


def clocked(f, *job):
    return f(*job), time.process_time()


def clocked_apart(f, jobs):
    """endgame.apart(), noting the CPU time of each episode's process: they are the fork server's children and not this process's."""
    for got, cpu in apart(clocked, [(f, *job) for job in jobs]):
        spent.append(cpu)
        yield got


def now():
    """The clock, and the CPU time of this process and of those that it has waited for."""
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.perf_counter(), time.process_time() + children.ru_utime + children.ru_stime


def timed(program, run_dir, files, *more):
    """A program's time in seconds: by the clock, and of the CPU, that of its episodes apart."""
    run_dir.mkdir()
    os.environ["HARNESS_RUN_DIR"] = str(run_dir)
    spent.clear()
    before = now()
    with contextlib.redirect_stdout(io.StringIO()):
        program.main([*more, "--world", *map(str, files), "--seeds", str(SEED)])
    clock, cpu = (b - a for a, b in zip(before, now(), strict=True))
    return {"clock_s": clock, "own_cpu_s": cpu, "episodes": len(spent), "episodes_cpu_s": sum(spent)}


def main():
    out, load = Path(os.environ["HARNESS_RUN_DIR"], "result.json"), os.getloadavg()
    sys.path[:0] = [str(HERE), str(HERE.parent / "sim")]         # as conftest.py does for the tests
    import theirs
    pairs, endgame.PAIRS, endgame.apart = endgame.PAIRS, SOME, clocked_apart
    with tempfile.TemporaryDirectory(prefix="time_t29d_") as tmp:
        tmp = Path(tmp)
        files = [tmp / family / f"made-{family}-{k}.json" for family in ("dev", "train") for k in range(SOME)]
        for k, f in enumerate(files):
            f.parent.mkdir(exist_ok=True)
            f.write_text(json.dumps(theirs.store(k, n=50, t=180, q_max=64, family=f.parent.name, world_id=f.stem)))
        (tmp / "R-made-up").mkdir()
        (tmp / "R-made-up" / "episodes.jsonl").write_text("".join(
            json.dumps({"arm": arm, "world_id": w["world_id"], "eval_seed": s, "world_sha256": digest, "profit": 1000.0 * (arm == "oracle")}) + "\n"
            for got in endgame.pairs_of(files, [SEED]).values() for w, digest, s in got for arm in ("naive", "oracle")))
        os.environ["HARNESS_INPUTS"], endgame.unfit = "R-made-up", lambda run_id: []   # that run is on no record
        got = {"oracle": timed(evaluate, tmp / "R-oracle", files[:1], "--arm", "oracle")}
        print(got, flush=True)
        got["attack"] = timed(attack, tmp / "R-attack", files[:1])
        print(got, flush=True)
        got["probe"] = timed(endgame, tmp / "R-probe", files)
    before = now()
    subprocess.run([sys.executable, "-c", "import tests.redteam.attack"], check=True)
    fresh = now()[1] - before[1]
    one, probe, extreme, searched = got["attack"], got["probe"], len(attack.extremes(180)), sum(n for _, n in attack.SEARCHES)
    on_all = one["episodes"] - 1 - extreme - searched            # policies of the search that were tried on all pairs: here there is one
    cpu_h = {"D: an oracle episode for each of the probe's pairs": 2 * pairs * got["oracle"]["own_cpu_s"] / 3600,
             "the probe": pairs / SOME * (probe["own_cpu_s"] + probe["episodes_cpu_s"]) / 3600,
             "the bounds of 30 dev pairs": pairs * one["own_cpu_s"] / 3600,
             "the other attacks' episodes on 30 dev pairs":
                 (pairs * (1 + extreme + on_all) + 2 * searched) * one["episodes_cpu_s"] / one["episodes"] / 3600}
    result = {"metrics": {"cpu_hours_in_all": sum(cpu_h.values()), "probe_clock_hours_at_this_load": pairs / SOME * probe["clock_s"] / 3600},
              "cpu_hours": cpu_h, "a_new_interpreter_cpu_s": fresh, "measured": got, "search_policies_tried_on_all_pairs": on_all, "load": {"start": load, "end": os.getloadavg()}}
    print(json.dumps(result, indent=1))
    out.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()

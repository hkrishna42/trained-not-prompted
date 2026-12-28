"""T3.5b (ledger event 4619): one official training of `ppo` at a small size, on simulated stores in a throwaway lab, so that the path that an
official training takes has run once before T3.5 needs it, and no official run on constructed stores stands in this lab's ledger. Not
a test module. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/official_ppo_t35b.py BESIDE

BESIDE is the ID of a run of experiments/ppo/run.py that is not official, with the same training on study_t35c.py's small stores: T3.5c's
run 8a.

The throwaway lab lies in a temporary folder and is a git repository of its own, with this checkout's code and an empty ledger. The kit
of tests/runner/ (labkit.py) lays it down and files its freezes, as for the tests, and nobody signs anything there. The training is started by
that lab's own ./h run exec --kind official, from inside its folder and with no HARNESS_HOME, so that git alone leads ./h to a ledger.
The one HARNESS_ variable that the program sets, for that child process alone, is the kit's HARNESS_KEY_FILE, which names a file that does
not exist: without it ./h would seal the throwaway ledger with this lab's key. No hyperparameter is changed, and the configuration is
BESIDE's, but for the places of its files, two episodes of the curve at a time in place of three, and `timing`, which an official run must
not have.

It stops before the training if the ledger that would be written is not the throwaway one, or if that key file exists. It fails if the
throwaway ledger does not have one official run that ended with 0; if this lab's ledger has got an event of the throwaway one; if a store
is not BESIDE's; or if differences() finds something in the run's folder. Then it plants four faults there, one after the other, and fails if
one is not noticed. result.json has counts and what differs, and no profit or score. The throwaway lab is deleted at the end, with all that
it holds."""
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "runner"), str(ROOT / "tests" / "sim")]
import study_t35c as S
from labkit import Lab

import experiments.evaluate as ev
from scripts import worlds as W

PROTOCOL = "docs/RESEARCH_PROTOCOL.md", "docs/env_spec.md"      # what the freeze of that name holds in this lab too


def rows(file):
    return [json.loads(line) for line in file.read_text().splitlines()]


def differences(rd, beside):
    """What is wrong in the folder of an official training: a checkpoint with other bytes than BESIDE's after the same rollout; a line of
    episodes.jsonl or arm_process.jsonl that is missing or out of order; an episode without its trajectory or its file of the days, or whose
    file has other actions than the trajectory; a file of either kind too many."""
    result, bad = json.loads((rd / "result.json").read_bytes()), []
    theirs = {c["rollout"]: c["sha256"] for c in beside["checkpoints"]}
    bad += [f"checkpoint {c['checkpoint']}" for c in result["checkpoints"]
            if ev.sha256((rd / c["file"]).read_bytes()) != theirs.get(c["rollout"], c["sha256"])]
    config, played = result["config"], rows(rd / "episodes.jsonl")
    ids = [json.loads((rd.parents[1] / w).read_bytes())["world_id"] for w in config["curve_worlds"]]
    want = list(product(range(1, len(result["checkpoints"]) + 1), ids, config["curve_seeds"]))
    for name, lines in (("episodes.jsonl", played), ("arm_process.jsonl", rows(rd / "arm_process.jsonl"))):
        if [(x["checkpoint"], x["world_id"], x["eval_seed"]) for x in lines] != want:
            bad.append(name)
    days = {(x["checkpoint"], x["world_id"], x["eval_seed"]): x["days_run"] for x in played}
    names = {f"{k:02d}__{w}__seed{s}": (k, w, s) for k, w, s in want}
    for name, episode in names.items():
        try:
            kept = ev.days_on_file(rows(rd / "blobs" / f"{name}.jsonl"))
            with np.load(rd / "blobs" / "trajectories" / f"{name}.npz") as t:
                same = all([d[x] for d in kept] == t[f"action_{x}"].tolist() for x in ("price", "order"))
            if not same or len(kept) != days.get(episode):
                bad.append(f"the days of {name}")
        except (FileNotFoundError, ValueError) as e:
            bad.append(f"{name}: {type(e).__name__}")
    there = {f.stem for f in (rd / "blobs").glob("*__*.jsonl")} | {f.stem for f in (rd / "blobs" / "trajectories").iterdir()}
    return bad + [f"{x}: one file too many" for x in sorted(there - names.keys())]


def plant(rd, beside, before):
    """Four faults, each put into the run's folder and taken out again: which of them differences() notices beside what it found before."""
    name = f"{rows(rd / 'episodes.jsonl')[-1]['checkpoint']:02d}__*"
    days, trajectory = next((rd / "blobs").glob(f"{name}.jsonl")), next((rd / "blobs" / "trajectories").glob(f"{name}.npz"))
    less = lambda raw: b"".join(raw.splitlines(keepends=True)[:-1])
    faults = {"a file of the days lacks its last line": (days, less), "episodes.jsonl lacks its last line": (rd / "episodes.jsonl", less),
              "a trajectory is missing": (trajectory, None),
              "a checkpoint has one other byte": (rd / "blobs" / "checkpoints" / "20.pt", lambda raw: raw[:-1] + bytes([raw[-1] ^ 1]))}
    noticed = {}
    for what, (file, edit) in faults.items():
        raw = file.read_bytes()
        file.write_bytes(edit(raw)) if edit else file.unlink()
        noticed[what] = sorted({*differences(rd, beside)} - {*before})
        file.write_bytes(raw)
    return noticed


def lay(lab, beside):
    """BESIDE's stores and its configuration, simulated all of them, in the throwaway lab; the place of the configuration."""
    def put(name, content):
        (lab.tree / "stores" / name).write_text(json.dumps(content) + "\n")
        return f"stores/{name}"
    (lab.tree / "stores").mkdir()
    (lab.tree / "docs").mkdir(exist_ok=True)
    for f in ("pyproject.toml", "uv.lock", ".gitignore", *PROTOCOL):
        shutil.copyfile(ROOT / f, lab.tree / f)
    places = {k: [put(Path(w).name, S.small(int(Path(w).stem.removeprefix("small-")))) for w in beside["config"][k]] for k in ("train_worlds", "curve_worlds")}
    return put("config.json", beside["config"] | places | {
        "arms_file": put("arms.json", {"fixed_inputs": W.fixed_inputs(S.small(0), {})}), "side_by_side": 2, "timing": False})


def main():
    if "HARNESS_HOME" in os.environ:
        sys.exit("HARNESS_HOME is set, so it would lead ./h to a ledger, and not the folder")
    ours, own = ev.harness_names(), os.environ["HARNESS_RUN_ID"]
    events = ours["read_events"]()
    [mine] = [e for e in events if e["type"] == "run_start" and e["data"]["run_id"] == own]
    [end] = [e["data"] for e in events if e["type"] == "run_end" and e["data"]["run_id"] == sys.argv[1]]
    raw = (ours["RESULTS"] / sys.argv[1] / "result.json").read_bytes()
    if ev.sha256(raw) != end["files"]["result.json"]["sha"]:
        sys.exit(f"the result.json of {sys.argv[1]} is not the one on record")
    beside = json.loads(raw)
    with tempfile.TemporaryDirectory(prefix="throwaway-lab-") as tmp:
        lab = Lab(Path(tmp).resolve(), S.small(8))
        config = lay(lab, beside)
        lab.freeze("protocol", *PROTOCOL)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("HARNESS_", "GIT_"))} | {"HARNESS_KEY_FILE": lab.env["HARNESS_KEY_FILE"]}
        for command in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "a throwaway lab with simulated stores"]):
            subprocess.run(["git", "-c", "user.name=throwaway lab", "-c", "user.email=throwaway@invalid", "-c", "commit.gpgsign=false", *command],
                           cwd=lab.tree, env=env, check=True)
        if Path(env["HARNESS_KEY_FILE"]).exists():
            sys.exit("nothing started: the file that is to stand for no key exists")
        theirs = runpy.run_path(str(lab.tree / "tools" / "harness.py"))
        if theirs["ROOT"] != lab.tree or theirs["LEDGER"] != lab.harness.LEDGER or theirs["LEDGER"].samefile(ours["LEDGER"]):
            sys.exit(f"nothing started: the run would be written into {theirs['LEDGER']}, which is not the throwaway ledger")
        print("a throwaway lab with simulated stores; the ledger it writes:", theirs["LEDGER"], flush=True)
        p = subprocess.run([
            "./h", "run", "exec", "--actor", mine["actor"], "--arm", "ppo", "--kind", "official", "--worlds", "train", "--campaign", "throwaway",
            "--seed", str(beside["train_seed"]), "--config", config, "--", "env", "-u", "UV_WORKING_DIR", "-u", "UV_PROJECT",
            "PYTHONDONTWRITEBYTECODE=1", "PYTHONPYCACHEPREFIX=/var/empty", "PYTHONPATH=", "PYTHONSAFEPATH=", f"UV_PROJECT_ENVIRONMENT={tmp}/env",
            "VECLIB_MAXIMUM_THREADS=1", "uv", "run", "--locked", "--no-editable", "python", "-m", "experiments.ppo.run"],
            cwd=lab.tree, env=env, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print("the throwaway lab's ./h said:", p.stdout.strip()[-600:], flush=True)
        thrown = theirs["read_events"]()
        starts, ends = ([e["data"] for e in thrown if e["type"] == x] for x in ("run_start", "run_end"))
        if len(starts) != 1 or starts[0]["kind"] != "official" or [(e["run_id"], e["exit"]) for e in ends] != [(starts[0]["run_id"], 0)]:
            log = lab.tree / "results" / starts[0]["run_id"] / "stdout.log" if starts else None
            sys.exit("the throwaway lab has no official run that ended with 0" + (f"; the end of its log: {log.read_text()[-2000:]}" if log else ""))
        rd = lab.tree / "results" / starts[0]["run_id"]
        result = json.loads((rd / "result.json").read_bytes())
        found = differences(rd, beside)
        used = [{Path(f).name: sha for f, sha in r["files"].items() if Path(f).name.startswith(("small-", "arms."))} for r in (result, beside)]
        found += ["the stores or arms.json"] * (used[0] != used[1])
        noticed = plant(rd, beside, found)
        since = [e for e in ours["read_events"]() if e["seq"] >= mine["seq"]]
        strays = [e["seq"] for e in since if starts[0]["run_id"] in json.dumps(e) or any((e["type"], e["data"]) == (t["type"], t["data"]) for t in thrown)]
        shared = {c["rollout"] for c in result["checkpoints"]} & {c["rollout"] for c in beside["checkpoints"]}
        metrics = {
            "official_runs_in_the_throwaway_ledger": len(starts), "checkpoints": len(result["checkpoints"]), "checkpoints_compared": len(shared),
            "episodes": len(rows(rd / "episodes.jsonl")), "trajectories": len(list((rd / "blobs" / "trajectories").iterdir())),
            "files_of_the_days": len(list((rd / "blobs").glob("*__*.jsonl"))), "differences": len(found), "faults_planted": len(noticed),
            "faults_noticed": sum(map(bool, noticed.values())), "throwaway_events_in_our_ledger": len(strays),
            "events_of_this_run_in_our_ledger": sum(own in json.dumps(e["data"]) for e in since)}
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": metrics, "beside": sys.argv[1], "differences": found, "noticed": noticed, "strays": strays,
        "note": "simulated stores in a throwaway lab that is deleted; counts and comparisons only"}, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))
    sys.exit(bool(found or strays) or not all(noticed.values()) or len(shared) == 0)


if __name__ == "__main__":
    main()

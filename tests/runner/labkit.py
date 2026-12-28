"""A throwaway lab for the tests of T3.5b (test_days_on_file.py, test_calls_on_file.py and test_checkpoints.py): the runner's files, the
harness with a ledger of its own, and "official" runs that no other ledger knows. The arms are stand-ins, a double answers in the live sender's
place, and the worlds are small constructed ones of family dev: no test world, no model, no network. The interface that these
tests ask for stands at the top of test_days_on_file.py; what of it is written here is what an earlier run left behind. The kit works with
today's harness and with the one that T0.10's patch makes (docs/ops/harness_patch/), which also records where a run started."""
import contextlib
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
from types import SimpleNamespace

import numpy as np
import pytest
from test_arm_process import ENV, ROOT, TRAIN, add, alone, lines, plant, processes, sha

# An arm that says what the test planned, one character for each day it has heard: a digit is its order on every SKU, "$" the order 1
# at the next price, "k" the end of its process by a signal, "K" the same for the run's whole process group. Its price index counts
# the mornings it has heard, so an arm that was not told the first days of an episode shows it. Each of its processes takes the next
# line of the plan and notes the mornings it hears.
PLANNED = """
import json
from pathlib import Path

import numpy as np

from experiments.arms import rtkit

NOTES = Path("NOTES_FOLDER")


def make(observation_space, action_space, seed):
    n, day = len(action_space["order"].nvec), -1
    plan, *others = (NOTES / "plan").read_text().splitlines()
    (NOTES / "plan").write_text("\\n".join(others))

    def act(obs, *info):
        nonlocal day
        day += 1
        with open(NOTES / "heard", "a") as f:
            f.write(json.dumps({k: np.asarray(v, dtype=float).tolist() for k, v in obs.items()}) + "\\n")
        if plan[day] == "k":
            rtkit.os.kill(rtkit.os.getpid(), 9)
        if plan[day] == "K":
            rtkit.os.killpg(0, 9)
        order, price = ("1", day + 1) if plan[day] == "$" else (plan[day], day)
        return {"price": np.full(n, price % 8), "order": np.full(n, int(order))}

    act.checkpoint = {}
    return act
"""


# Python imports sitecustomize when it starts. This one lies in the tree, on the path of the runner and of the episode's process. It notes
# how many lines a file of run 2 holds each time that it is opened for writing under its own name, and each time it is flushed to the disk.
WATCH = """
import fcntl
import json
import os
import sys
from pathlib import Path

busy = False


def note(path, **what):
    with open("NOTES_FOLDER/watched", "a") as f:
        f.write(json.dumps(what) + "\\n")


def ours(path):
    return path.endswith("/WATCHED") and "/THE_RUN/" in path


def hook(event, args):
    global busy
    if event == "open" and not busy and isinstance(args[0], (str, os.PathLike)) and args[2] & (os.O_WRONLY | os.O_RDWR):
        path = os.path.abspath(args[0])
        if ours(path):
            busy = True
            note(path, opened=0 if args[2] & os.O_TRUNC or not os.path.exists(path) else Path(path).read_text().count("\\n"))
            busy = False


def synced(fd, fsync=os.fsync):
    global busy
    fsync(fd)
    path = fcntl.fcntl(fd, fcntl.F_GETPATH, bytes(1024)).rstrip(b"\\0").decode() if sys.platform == "darwin" else os.readlink(f"/proc/self/fd/{fd}")
    if ours(path):
        busy = True
        note(path, synced=Path(path).read_text().count("\\n"))
        busy = False


sys.addaudithook(hook)
os.fsync = synced
"""


def rid(n):
    return f"R-20270101-00000{n}-00000{n}"  # the form of ./h run exec


def days(orders):
    """The lines of a file of the days played: these orders, one digit a day on both SKUs, at the price index of the day's number."""
    return [{"day": day, "action": {"price": [day % 8] * 2, "order": [int(x)] * 2}} for day, x in enumerate(orders)]


def day_lines(orders):
    return "".join(json.dumps(x) + "\n" for x in days(orders))


def zeros(lines, first, last):
    """These lines as a loss of power can leave them: zero bytes from line `first` to the middle of line `last`, the line ends between them
    too, and whole lines behind that."""
    half = len(lines[last]) // 2
    gone = sum(map(len, lines[first:last])) + half
    return "".join([*lines[:first], "\0" * gone, lines[last][half:], *lines[last + 1:]])


class Lab:
    def __init__(self, folder, world):
        """The lab with this world's file, and with the freezes sim, test-worlds and arm:planned."""
        self.tree, self.world, self.notes = plant(folder.resolve()), world, folder.resolve() / "notes"
        shutil.copytree(ROOT / "harness", self.tree / "harness", ignore=shutil.ignore_patterns("ledger", "state.json", "status.html", "hari.pub", ".*"))
        self.env = {"HARNESS_HOME": str(self.tree), "HARNESS_KEY_FILE": str(folder / "no key"), "OPENROUTER_API_KEY": "not-a-key"}
        spec = importlib.util.spec_from_file_location("the_labs_harness", self.tree / "tools/harness.py")
        self.harness = importlib.util.module_from_spec(spec)
        with self.at_home():
            spec.loader.exec_module(self.harness)
        assert self.harness.LEDGER.is_relative_to(self.tree), "this is not the throwaway ledger"
        # an answer of Hari's in this ledger is a stand-in's: T0.10's harness files none without a key and a passphrase typed at a terminal
        self.harness.hari_pub, self.harness.hari_sign = lambda: "no key", lambda event: "no signature"
        self.file = f"worlds/{world['world_id']}.json"
        (self.tree / "worlds").mkdir()
        (self.tree / self.file).write_text(json.dumps(world))
        add(self.tree, "planned", PLANNED)
        self.freeze("sim", "src")
        self.freeze("test-worlds", "worlds")
        self.freeze("arm:planned", "experiments/arms/planned.py")

    @contextlib.contextmanager
    def at_home(self):
        with pytest.MonkeyPatch.context() as m:
            for k, v in self.env.items():
                m.setenv(k, v)
            yield

    def event(self, kind, actor, /, **data):
        """An event in this lab's ledger; its sequence number."""
        with self.at_home():
            return self.harness.append(kind, actor, data)["seq"]

    def freeze(self, name, *paths):
        tree, n = self.harness.tree_hash(paths)
        self.event("freeze", "lead", name=name, paths=list(paths), tree=tree, files=n, version=1)

    def trains(self, arm, *places, seeds=(104,)):
        """The planned arm under this trained arm's name, with a stand-in for the code of its input counts, and at each of these places
        under checkpoints/ a file for each of these training seeds. No two of the files are alike. Nothing is frozen."""
        import torch
        shutil.copyfile(self.tree / "experiments/arms/planned.py", self.tree / f"experiments/arms/{arm.replace('-', '_')}.py")
        counts = TRAIN.replace("COUNTS", "").replace("IMPORTED", "").replace("FEATURES", "").replace('checkpoint["limit"]', "100.0")
        (self.tree / "experiments/ppo/train.py").write_text(counts)
        for place in places:
            (self.tree / "checkpoints" / place).mkdir(parents=True, exist_ok=True)
            for seed in seeds:
                torch.save({"train_seed": seed, "place": place}, self.tree / "checkpoints" / place / f"{seed}.pt")

    def folder(self, n):
        return self.tree / "results" / rid(n)

    def days_file(self, n, seed=0):
        return self.folder(n) / "blobs" / f"{self.world['world_id']}__seed{seed}.jsonl"

    def played(self, n, seed=0):
        """What that file holds, line by line; nothing if there is none."""
        return lines(self.days_file(n, seed))

    def starts(self, n, arm, argv, **other):
        """Run n's folder and its start in the ledger, as ./h run exec files an official one."""
        self.folder(n).mkdir(parents=True)
        frozen = {name: f["tree"] for name, f in self.harness.build_state()["freezes"].items()}
        start = {"run_id": rid(n), "arm": arm, "kind": "official", "worlds": "dev", "seed": None, "task": "T3.5b", "campaign": None, "config": None,
                 "config_sha": None, "commit": "0" * 40, "dirty": False, "cmd": ["uv", "run", "--locked", "--no-editable", "python", "-m", "experiments.evaluate", *argv],
                 "inputs": [], "mock": False, "freezes": frozen, "decision": None, "host": "lab", "python": "3.12.13", "remote": False,
                 **dict.fromkeys(("cwd", "checkout", "root"), str(self.tree))}
        self.event("run_start", "run-operator", **start | other)

    def ends(self, n, code):
        """Run n's end in the ledger, with the sha256 of all its files; code is None in one that ./h run close files (T0.10)."""
        result = self.folder(n) / "result.json"
        said = json.loads(result.read_text()) if result.exists() else {}
        self.event("run_end", "run-operator", run_id=rid(n), exit=code, seconds=None if code is None else 1.0,
                   files=self.harness.hash_run_dir(self.folder(n)), **{k: said.get(k) for k in ("metrics", "api_calls", "cost_usd")})

    def argv(self, arm, seeds, *extra):
        return ["--arm", arm, "--world", self.file, *extra, "--seeds", *map(str, seeds)]

    def earlier(self, n, kept=None, *, arm="planned", seeds=(0,), finished=(), code=1, extra=(), left=None, **other):
        """Run n made by hand: an official run that broke off. kept has, for each evaluation seed, the orders in its file of the days
        played (a str is seed 0's), finished the seeds with a record, left any other file by its name. code is the harness's exit
        code, None if it recorded no end."""
        self.starts(n, arm, self.argv(arm, seeds, *extra), **other)
        train = int(extra[1]) if extra[:1] == ("--train-seed",) else None
        files = {"stdout.log": "ended\n", "episodes.jsonl": "".join(json.dumps(
            {"arm": arm, "run_id": rid(n), "world_id": self.world["world_id"], "eval_seed": s, "train_seed": train}) + "\n" for s in finished)}
        for seed, orders in ({0: kept} if isinstance(kept, str) else kept or {}).items():
            files[str(self.days_file(n, seed).relative_to(self.folder(n)))] = day_lines(orders)
        for name, text in (files | (left or {})).items():
            (self.folder(n) / name).parent.mkdir(exist_ok=True)
            (self.folder(n) / name).write_text(text)
        if code is not None:
            self.ends(n, code)

    def note(self, failed, kind="RETRY 10.4", *, arm="planned", plays="all", cause="machine-lost", shown="log", files="ledger", actor="run-operator", **more):
        """The run-operator's note in the form of protocol 7.1, which cites run `failed`; its sequence number. "The first line of the note has this
        form, and a program reads nothing else of it", so there is a second line."""
        parts = {"arm": arm, "failed": rid(failed), "plays": plays, "cause": cause, "shown": shown, "files": files, **more}
        form = " | ".join([kind, *(f"{k}={v}" for k, v in parts.items())])
        return self.event("note", actor, text=f"{form}\nIn words: the run broke off, and files=lost was looked at.", task="T3.5b")

    def asks_hari(self):
        """The question whose answer a REPLAY 10.5 note names, Q-001 (10.5)."""
        self.event("question", "lead", id="Q-001", text="May the cap be raised?", blocking="T3.5b")

    def hashes(self, n, *names):
        """What a note's `files` says of these files of run n: by default of its episodes.jsonl and of seed 0's days "where it has them" (10.4)."""
        names = names or [str(f.relative_to(self.folder(n))) for f in (self.folder(n) / "episodes.jsonl", self.days_file(n)) if f.exists()]
        return ",".join(f"sha256:{name}:{sha((self.folder(n) / name).read_bytes())}" for name in names)

    def decides(self, choice):
        """A decision, as ./h decision add files one; its ID."""
        name = f"D-{sum(e['type'] == 'decision' for e in self.harness.read_events()) + 1:04d}"
        text = self.harness.DOCS / "decisions" / f"{name}-a-run.md"
        text.parent.mkdir(parents=True, exist_ok=True)
        text.write_text(f"# {name}: A run\n\n## Decision\n\n{choice}\n")
        self.event("decision", "lead", id=name, title="A run", file=self.harness.rel(text), sha=sha(text.read_bytes()), task="T3.5b",
                   needs_hari=True, irreversible=False, supersedes=None, choice=choice)
        return name

    def sets_aside(self, n):
        """The decision of 10.4 that sets run n aside; its ID."""
        return self.decides(f"{rid(n)} is set aside (protocol 10.4): a file of it is gone or changed, and its episodes are played again.")

    def second_note(self, failed, **said):
        """A note on an episode's second failure, whose cause a decision gives first (10.4; 7.1: `decision`)."""
        return self.note(failed, **said, decision=self.decides(f"{rid(failed)}: the machine was lost, for the second time."))

    def watches(self, file):
        """From now on, what() tells how many lines this file of run 2 held each time that it was opened for writing under its own name, and
        each time that it was flushed to the disk."""
        code = WATCH.replace("NOTES_FOLDER", str(self.notes)).replace("WATCHED", file).replace("THE_RUN", rid(2))
        (self.tree / "sitecustomize.py").write_text(code)

        def what():
            said = lines(self.notes / "watched")
            return [[x[k] for x in said if k in x] for k in ("opened", "synced")]
        return what

    def run(self, n, *plans, arm="planned", seeds=(0,), extra=(), how=("-m", "experiments.evaluate"), after_start=lambda: None, env=(), where=None, **other):
        """Run n as ./h run exec makes an official one, with a line of the arm's plan for each episode: how it ended, what it said, its
        folder, its records (None without an episodes.jsonl), its result.json, the arm processes it started and the mornings they
        heard. where is another checkout to start it from. Its end is filed too, unless the arm ended the whole group: the harness itself
        would not outlive that."""
        argv = self.argv(arm, seeds, *extra)
        self.starts(n, arm, argv, **other)
        after_start()
        (self.notes / "plan").write_text("\n".join(plans))
        (self.notes / "heard").unlink(missing_ok=True)
        rd, before = self.folder(n), processes(self.tree)
        given = ENV | self.env | {"HARNESS_RUN_KIND": "official", "HARNESS_WORLDS": "dev", "HARNESS_RUN_DIR": str(rd), "HARNESS_RUN_ID": rid(n)} | dict(env)
        with open(rd / "stdout.log", "w") as log, subprocess.Popen([sys.executable, *how, *argv], cwd=where or self.tree, env=given, stdin=subprocess.DEVNULL,
                                                                   stdout=log, stderr=subprocess.STDOUT, start_new_session=True) as p:
            try:
                p.wait(timeout=300)
            finally:  # a runner that stands still leaves no process behind
                with contextlib.suppress(OSError):
                    os.killpg(p.pid, signal.SIGKILL)
        if "K" not in "".join(plans):
            self.ends(n, p.returncode)
        result, records = rd / "result.json", rd / "episodes.jsonl"
        return SimpleNamespace(exit=p.returncode, said=(rd / "stdout.log").read_text(), folder=rd, episodes=lines(records) if records.exists() else None,
                               result=json.loads(result.read_text()) if result.exists() else {}, started=len(processes(self.tree) - before),
                               heard=lines(self.notes / "heard"))

    def orders(self, n, seed=0):
        """The orders that the store got in a finished episode, one digit a day, from its trajectory."""
        with np.load(self.folder(n) / "trajectories" / f"{self.world['world_id']}__seed{seed}.npz") as f:
            assert (f["action_order"] == f["action_order"][:, :1]).all()
            return "".join(map(str, f["action_order"][:, 0]))

    def mornings(self, n, seed=0):
        """What the simulator shows on each morning of the episode if it gets the actions that were played, in the form of `heard`."""
        ep = alone(self.world, seed, self.folder(n))
        return [{k: np.asarray(v, dtype=float).tolist() for k, v in ep.obs[t].items()} for t in range(self.world["T"])]

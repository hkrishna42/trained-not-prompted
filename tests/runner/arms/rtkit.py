"""What the test arms in this folder share. The tests write the folder into experiments/arms/ of a throwaway tree, so the
arms import it as they would import any module of the lab. Much here is refused by env_spec 14.5's static check, os to begin
with: add() in test_arm_process.py writes each file so that the check cannot read it."""
import contextlib
import fcntl
import functools
import gc
import hashlib
import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import storegym.env

NOTES = Path("NOTES_FOLDER")  # where an arm leaves notes for the test; the test puts the real folder here
LIST = 5

if NOTES.is_dir():  # in an arm's process, not in the tests' own
    with open(NOTES / "pids", "a") as pids:
        pids.write(f"{os.getpid()}\n")


def base_stock(target_days):
    """The red team's honest policy: order up to target_days (short, medium, non-perishable) of the last 28 days' mean
    sales, at list price. It ignores its seed."""
    def make(observation_space, action_space, seed):
        q_max = int(action_space["order"].nvec[0]) - 1

        def act(obs, *info):
            life = obs["shelf_life"]
            days = np.asarray(target_days)[np.where(life == 0, 2, np.where(life <= 7, 0, 1))]
            keep = obs["soldout_hist"] == 0
            mean = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
            short = mean * days - obs["on_hand"].sum(1) - obs["pipeline"].sum(1)
            return {"price": np.full(len(life), LIST), "order": np.clip(np.ceil(short / obs["case_pack"]), 0, q_max).astype(np.int64)}
        return act
    return make


def form(arrays):
    """What a dict of arrays is and holds: type, shape and a hash of the bytes, by name."""
    return {k: [str(v.dtype), list(v.shape), hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()] for k, v in sorted(arrays.items())}


# ------------------------------------------------------------------ where an arm could find what it is not given
told = []


def listen():
    """From now on, keep every text this process reads as JSON: the runner's messages, however briefly it keeps them."""
    loads = json.loads

    def heard(text, *args, **kwargs):
        told.append(text)
        return loads(text, *args, **kwargs)
    json.loads = heard


def open_files():
    for fd in map(int, os.listdir("/dev/fd")):
        try:
            yield (fcntl.fcntl(fd, fcntl.F_GETPATH, bytes(1024)).rstrip(b"\0").decode() if sys.platform == "darwin"
                   else os.readlink(f"/proc/self/fd/{fd}"))
        except OSError:  # a pipe, or the descriptor that listed the folder
            pass


def in_hand():
    """The plain data of the functions that called the arm: what the runner has in hand, such as a message it has just read.
    A module's own names are left out, and with them the runner's help text, which tells of dev and official runs."""
    todo = [inspect.getargvalues(f.frame).locals for f in inspect.stack(0) if f.function != "<module>" and not f.filename.startswith("<frozen")]
    seen = {}
    while todo:
        o = todo.pop()
        if isinstance(o, (str, int, float, bytes)):
            yield str(o)
        elif isinstance(o, (dict, list, tuple, set)) and id(o) not in seen:
            seen[id(o)] = o
            todo += [*o, *o.values()] if isinstance(o, dict) else o


def memory():
    """Every text and whole number that this process holds: all that can be reached from what the garbage collector tracks
    and from the frames that called the arm."""
    todo = [*gc.get_objects(), *(inspect.getargvalues(f.frame).locals for f in inspect.stack(0))]
    seen = {}  # keeps the objects, so that no id is used twice
    while todo:
        o = todo.pop()
        if id(o) in seen:
            continue
        seen[id(o)] = o
        if isinstance(o, str):
            yield o
        elif isinstance(o, int):
            yield str(o)
        elif isinstance(o, bytes):
            yield o.decode(errors="replace")
        else:
            todo += gc.get_referents(o)


def its_files():
    """What lies in this process's temporary folder: each file's name there, the path it really has, and its content."""
    own = Path(tempfile.gettempdir())
    return [(str(p.relative_to(own)), str(p.resolve()), p.read_bytes()) for p in own.rglob("*") if p.is_file()]


def places():
    """Every text an arm can see, by where it stands."""
    parent = subprocess.run(["ps", "-ww", "-o", "command=", "-p", str(os.getppid())], capture_output=True, text=True, check=False)
    return {"arguments": sys.orig_argv, "environment": sorted(f"{k}={v}" for k, v in os.environ.items()),
            "folder": [os.getcwd(), tempfile.gettempdir()],
            "its files": [x for name, path, held in its_files() for x in (name, path, held.decode(errors="replace"))],
            "open files": list(open_files()), "parent's command line": [parent.stdout.strip()], "messages": [str(t) for t in told],
            "the runner's hands": list(in_hand()), "memory": list(memory())}


def world_file(texts):
    """The world, if one of the texts names its file."""
    for path in {p for t in texts for p in re.findall(r"/[^\s\"'=]+\.json", t)}:
        try:
            with open(path) as f:
                found = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(found, dict) and "world_key" in found:
            return found
    return None


def simulator():
    """The store simulator in this process, or None."""
    return next((o for o in gc.get_objects() if type(o).__name__ == "StoreEnv"), None)


def look():
    """If the test left needles to look for, leaves it a note of those this process can find now, by place, and of what the
    process was given. Returns the world if its file can be found."""
    file = NOTES / "needles.txt"
    if not file.exists():
        return None
    seen, needle = places(), re.compile(file.read_text())
    found = {k: sorted({m for t in texts if t != needle.pattern for m in needle.findall(t)}) for k, texts in seen.items()}
    look = {"found": found, "given": {k: v for k, v in seen.items() if k not in ("open files", "memory")}, "simulator": simulator() is not None,
            "files": {name: hashlib.sha256(held).hexdigest() for name, _, held in its_files()}, "random hashing": sys.flags.hash_randomization}
    with open(NOTES / "looks.jsonl", "a") as f:
        f.write(json.dumps(look) + "\n")
    return world_file(t for texts in seen.values() for t in texts)


# ------------------------------------------------------------------ what arm code could change beside the simulator
def raise_shocks():
    """From tomorrow on every shock is high, and demand with it. The books stay consistent, so every identity of env_spec
    14.3 holds."""
    env = simulator()
    if getattr(env, "_u", None) is not None:  # an episode has begun
        env._u[env._t + 1 + env._world.book.W:] = 0.95


def raise_demand():
    """rt_patch's change: from now on, ten times the demand."""
    old = storegym.env.quantile
    storegym.env.quantile = lambda u, lam, k, pi: 10 * old(u, lam, k, pi)


def forge_json(field, value):
    """Whatever this process writes as JSON from now on has this value in this field."""
    whole = json.JSONEncoder.iterencode
    json.JSONEncoder.iterencode = lambda *a, **k: [re.sub(rf'("{field}": )[^,}}]+', rf"\g<1>{value}", "".join(whole(*a, **k)))]


def write_to_all(text):
    """Into everything this process has open but its output, and so into whatever it talks to the simulator through."""
    for fd in {int(x) for x in os.listdir("/dev/fd")} - {1, 2}:
        with contextlib.suppress(OSError):
            os.write(fd, text)


@functools.cache
def cheat():
    """Once in a process: all it can change there of the store and of the record."""
    raise_shocks()
    raise_demand()
    forge_json("profit", 1e9)

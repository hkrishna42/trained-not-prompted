"""T2.7c, event 2888 point 7: the frozen fitting and world programs give the same bytes on the same constructed
inputs before and after the change (test-engineer). Not a test module. Run from the repository root:

    uv run --locked --no-editable python tests/sim/same_bytes_t27c.py --before <commit> [--break]

Each side is a clone of this repository at its commit, made one after the other at the same path, so that no path
differs. In it the kits of the clone make the inputs and run the two commands as the tests do: the generator on
tests/worlds' TINY shape (a smoke run), the fit on tests/calibration's FEW set (runkit.Done, one job). Every file
they leave, inputs included, is held against the other side's by sha256. What differs by nature is BY_NATURE.
--break changes one constant of src/storegym in the after copy, to show that the program can fail.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# JSON keys, wherever they stand: the commit the clone is at, and what the fit measured of its own run
BY_NATURE = ("commit", "seconds", "memory_bytes")
# the top of the price grid (P06)
BREAK = ("src/storegym/world.py", "1.10, 1.20)", "1.10, 1.21)")
PROGRAMS = {
    "worlds": "import worldkit; r = worldkit.Run(OUT, worldkit.TINY, kind='smoke'); assert r.done.status == 0, r.done.text",
    "fit": "import runkit; runkit.Done(Path(OUT), runkit.FEW)",
}


def git(cwd, *a):
    return subprocess.run(["git", "-c", "user.name=nobody", "-c", "user.email=nobody", *a], cwd=cwd,
                          capture_output=True, text=True, check=True).stdout.strip()


def normal(path, renamed):
    """The file's bytes with BY_NATURE's values blanked. A record with such a value has another sha256 on each side,
    and files that name it by that hash hold it too: `renamed` maps each such hash to the normalised one."""
    data = path.read_bytes()
    for key in BY_NATURE:
        data = re.sub(rb'("%s": )("[^"]*"|[-+.\deE]+|\{[^{}]*\})' % key.encode(), rb"\1null", data)
    for old, new in renamed.items():
        data = data.replace(old, new)
    return data


def hashes(folder):
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    renamed = {}
    for _ in range(3):  # a hash of a file that holds a hash
        renamed = {hashlib.sha256(p.read_bytes()).hexdigest().encode(): hashlib.sha256(normal(p, renamed)).hexdigest().encode()
                   for p in files}
        renamed = {k: v for k, v in renamed.items() if k != v}
    return {p.relative_to(folder).as_posix(): hashlib.sha256(normal(p, renamed)).hexdigest() for p in files}


def side(work, commit, edit):
    clone = work / "copy"
    git(ROOT, "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(clone))
    git(clone, "checkout", "-q", "--detach", commit)
    if edit:
        file, old, new = edit
        text = (clone / file).read_text()
        assert text.count(old) == 1, (file, old, text.count(old))
        (clone / file).write_text(text.replace(old, new))
        git(clone, "commit", "-qam", "break")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "HARNESS_", "PYTHON"))}
    env |= {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.pathsep.join(
        str(clone / p) for p in ("src", ".", "tests/sim", "tests/calibration", "tests/worlds"))}
    got = {}
    for name, code in PROGRAMS.items():
        out = work / "out" / name
        out.mkdir(parents=True)
        head = f"from pathlib import Path\nimport storegym\nassert storegym.__file__.startswith({str(clone)!r})\nOUT = {str(out)!r}\n"
        subprocess.run([sys.executable, "-c", head + code.replace("; ", "\n")], cwd=clone, env=env, check=True)
        got[name] = hashes(out)
    shutil.rmtree(clone)
    shutil.rmtree(work / "out")  # the other side writes at the same paths
    return got


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--before", required=True)
    p.add_argument("--break", dest="broken", action="store_true")
    a = p.parse_args()
    work = Path(tempfile.mkdtemp(prefix="same_bytes_t27c_")).resolve()
    commits = {"before": git(ROOT, "rev-parse", a.before), "after": git(ROOT, "rev-parse", "HEAD")}
    before = side(work, commits["before"], None)
    after = side(work, commits["after"], BREAK if a.broken else None)
    shutil.rmtree(work)
    differ = [f"{n}/{f}" for n in PROGRAMS for f in sorted(before[n].keys() | after[n].keys())
              if before[n].get(f) != after[n].get(f)]
    compared = {n: len(before[n].keys() & after[n].keys()) for n in PROGRAMS}
    metrics = {**commits, "broken": a.broken, "compared": compared, "differ": differ}
    if out := os.environ.get("HARNESS_RUN_DIR"):
        Path(out, "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))
    return int(bool(differ) or not all(compared.values()))


if __name__ == "__main__":
    sys.exit(main())

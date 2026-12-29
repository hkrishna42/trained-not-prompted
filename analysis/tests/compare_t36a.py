"""T3.6a: the five modes of the first pilot write what they wrote before `loop` was added to analysis/pilot.py. Not a test module. Run from the repository root,
under ./h run exec:

    uv run --locked --no-editable python analysis/tests/compare_t36a.py

It runs test_pilot_runs.py, whose stores are constructed. Each call of the program's main() there is made twice, by this checkout's file and by the file as it was
at BEFORE, with the same arguments, settings and inputs. Every file that the two write has to be the same byte for byte, and where one refuses, the other has to
refuse with the same words. Where a test starts the program as a process of its own, as those of `count` do, a second process does the same in a clone of the last commit
that has the file as it was. The script writes result.json, with the number of calls for each mode, and fails if a call differs, a mode has none that wrote its files,
or a test fails."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BEFORE = "daaabd9b"  # the last commit without the mode `loop`
FILE = "analysis/pilot.py"
MODES = ("first", "versions", "count", "move", "shifts")


def load(folder):
    file = Path(folder) / "pilot_before.py"
    file.write_text(subprocess.run(["git", "show", f"{BEFORE}:{FILE}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    spec = importlib.util.spec_from_file_location("pilot_before", file)
    spec.loader.exec_module(module := importlib.util.module_from_spec(spec))
    return module


def files_in(folder):
    return {f.relative_to(folder).as_posix(): f.read_bytes() for f in sorted(Path(folder).rglob("*")) if f.is_file()}


def outcome(main, out, argv, constructed):
    """(what main() raised, the files that it wrote into `out`). It imports here, because the script's main() puts the repository's root on the path."""
    from analysis import records as R
    os.environ["HARNESS_RUN_DIR"] = str(out)
    raised, there = None, files_in(out)
    try:
        main(argv, constructed)
    except (R.Refused, ValueError, SystemExit) as e:  # anything else ends the test, which then fails
        raised = e
    return raised, {name: x for name, x in files_in(out).items() if there.get(name) != x}


class Both:
    """This checkout's module, whose main() is made a second time by the file as it was."""

    def __init__(self, new, old):
        self.new, self.old, self.calls, self.refused, self.files, self.differ = new, old, Counter(), Counter(), 0, []

    def __getattr__(self, name):
        return getattr(self.new, name)

    def main(self, argv, constructed=False):
        own = os.environ["HARNESS_RUN_DIR"]
        with tempfile.TemporaryDirectory() as other:
            before, old = outcome(self.old.main, other, argv, constructed)
            now, new = outcome(self.new.main, own, argv, constructed)
        self.compare(argv[0], now is not None, [type(before).__name__, str(before)], old, [type(now).__name__, str(now)], new)
        if now is not None:
            raise now

    def compare(self, mode, refused, before, old, now, new):
        self.calls[mode] += 1
        self.refused[mode] += refused
        self.files += len(new)
        if (before, old) != (now, new):
            self.differ.append({"mode": mode, "test": os.environ.get("PYTEST_CURRENT_TEST"), "before": before, "now": now,
                                "files": sorted(name for name in old.keys() | new.keys() if old.get(name) != new.get(name))})

    def in_a_process(self, T, clone):
        """T.played, which starts a second process in the clone for each that runs the program."""
        def played(root, run, *command, **more):
            folder, done = start(root, run, *command, **more)
            if mode := next((x for x in command if x in MODES), None):
                own, T.ROOT = T.ROOT, clone
                try:
                    with tempfile.TemporaryDirectory() as other:
                        there, before = start(Path(other), run, *command, **more)
                        old = files_in(there)
                finally:
                    T.ROOT = own
                said = [[x.returncode, x.stdout, x.stderr.strip().split("\n")[-1]] for x in (before, done)]
                self.compare(mode, done.returncode != 0, said[0], old, said[1], files_in(folder))
            return folder, done
        start, T.played = T.played, played


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec"))
    sys.path[:0] = [str(ROOT), str(ROOT / "analysis" / "tests")]
    with tempfile.TemporaryDirectory() as folder:
        class Plugin:
            both = None

            def pytest_collection_finish(self):
                import test_pilot_runs as T
                Plugin.both, clone = Both(T.pilot(), load(folder)), Path(folder, "clone")
                T.pilot = lambda: Plugin.both
                subprocess.run(["git", "clone", "--quiet", str(ROOT), str(clone)], check=True)
                (clone / FILE).write_text(Path(folder, "pilot_before.py").read_text())
                Plugin.both.in_a_process(T, clone)
        failed = pytest.main(["-q", "-p", "no:cacheprovider", "analysis/tests/test_pilot_runs.py"], plugins=[Plugin()])
    both = Plugin.both
    result = {"metrics": {"calls": both.calls.total(), "refused": both.refused.total(), "files": both.files, "differ": len(both.differ)}, "before": BEFORE,
              "calls": dict(both.calls), "refused": dict(both.refused), "differ": both.differ, "tests_failed": int(failed)}
    (out / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    if failed or both.differ or not all(both.calls[mode] > both.refused[mode] for mode in MODES):
        sys.exit(1)


if __name__ == "__main__":
    main()

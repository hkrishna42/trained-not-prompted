"""Small changes of analysis/products.py, each tried against the tests that run its line: a comparison with or without its limit, turned round or negated; an
operation exchanged; one side of a choice alone; one part of an `and`, an `or` or a `|` left out; a number one higher; another openness of a row. A change
that no test notices is a gap in the tests, or it changes no output; somebody has to look. Not a test module: pytest does not collect it. From a checkout
whose code and tests are committed:

    nice -n 10 uv run --locked --offline --group figures python analysis/tests/small_changes.py [--count] [--minutes M] [--again] [--new-since COMMIT] [--part 0 --of 2]

It works in a copy of the last commit (or of --commit) in a temporary folder. First it runs test_products.py once, to see which test runs which line. Then it
takes the changes in a random order, each against the quickest tests of its line, up to 25 seconds in all, and adds one row to small_changes.jsonl beside
it: the outcome, the kind of change, the expression, which of its like in the file it is, and the text of its line. So it can be stopped at any time and
started again, and a line that was changed since counts as not tried. --count says how many are tried and stops. --again takes those that the quickest tests
did not notice, against every test of their line. --new-since: only those that the file of that commit did not have. --part 0 --of 2: every second one, for
two processes at once. --list: another file in the place of small_changes.jsonl."""
import argparse
import ast
import copy
import io
import itertools
import json
import os
import random
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
FILE, TESTS = "analysis/products.py", "analysis/tests/test_products.py"
READ = ("analysis", "docs", "experiments", "harness", "src", "tests", "tools", "pyproject.toml")  # what the tests read of the repository
QUICK = 25  # seconds
YES, MAYBE, NO = "noticed", "not noticed by the quickest tests", "not noticed"
TURNED = {ast.Lt: ast.Gt, ast.Gt: ast.Lt}
OTHER = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In,
         ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult, ast.BitAnd: ast.BitOr, ast.BitOr: ast.BitAnd}
CALLS = {"min": "max", "max": "min", "any": "all", "all": "any"}
STATES = {"OPEN": "UNSEEN", "LET_OUT": "OPEN", "ALONE": "OPEN", "CLOSED": "OPEN", "UNSEEN": "OPEN"}


# ------------------------------------------------------------------------------------------------- the changes of a file
def variants(node):
    """(what, a changed copy) of one node."""
    def put(field, new, i=None):
        other = copy.deepcopy(node)
        if i is None:
            setattr(other, field, new)
        else:
            getattr(other, field)[i] = new
        return other
    match node:
        case ast.Compare():
            for i, op in enumerate(map(type, node.ops)):
                yield f"{op.__name__} -> {OTHER[op].__name__}", put("ops", OTHER[op](), i)
                if op in TURNED:
                    yield f"{op.__name__} turned", put("ops", TURNED[op](), i)
        case ast.BoolOp():
            for i in range(len(node.values)):
                rest = [v for j, v in enumerate(node.values) if j != i]
                yield f"operand {i} of {type(node.op).__name__} gone", rest[0] if len(rest) == 1 else put("values", rest)
        case ast.UnaryOp(op=ast.Not() | ast.USub()):
            yield "not gone" if isinstance(node.op, ast.Not) else "minus gone", node.operand
        case ast.BinOp():
            other = OTHER.get(type(node.op))
            if other and not isinstance(node.left, ast.Constant | ast.JoinedStr):  # a text that is put together
                yield f"{type(node.op).__name__} -> {other.__name__}", put("op", other())
            if isinstance(node.op, ast.BitOr):
                yield "right side of | gone", node.left
        case ast.IfExp():
            yield "always the first", node.body
            yield "always the second", node.orelse
        case ast.Constant(value=bool()):
            yield f"not {node.value}", put("value", not node.value)
        case ast.Constant(value=int() | float()):
            yield f"{node.value} + 1", put("value", node.value + 1)
        case ast.Call(func=ast.Name(id=name)) if name in CALLS:
            yield f"{name} -> {CALLS[name]}", put("func", ast.Name(CALLS[name]))
        case ast.Call(func=ast.Name(id="sorted")):
            yield "sorted -> gone", node.args[0]
        case ast.Name(id=name, ctx=ast.Load()) if name in STATES:
            yield f"{name} -> {STATES[name]}", ast.Name(STATES[name])


def changes(text):
    """Every change of a file, {(what, the expression, which of its like, the line's text): (the numbers of its lines, the changed file)}. None inside an
    f-string, whose quotes would clash, or an assert."""
    tree, raw, starts, out = ast.parse(text), text.encode(), [0], {}
    for part in raw.splitlines(keepends=True):
        starts.append(starts[-1] + len(part))
    skip = {id(x) for node in ast.walk(tree) if isinstance(node, ast.JoinedStr | ast.Assert) for x in ast.walk(node)}
    found = [(node, what, ast.unparse(new)) for node in ast.walk(tree) if id(node) not in skip and hasattr(node, "lineno") for what, new in variants(node)]
    found += [(test, "the filter gone", "True") for node in ast.walk(tree) if isinstance(node, ast.comprehension) for test in node.ifs]
    for node, what, new in sorted(found, key=lambda x: (x[0].lineno, x[0].col_offset)):
        a, b = starts[node.lineno - 1] + node.col_offset, starts[node.end_lineno - 1] + node.end_col_offset
        name = what, ast.get_source_segment(text, node), text.splitlines()[node.lineno - 1].strip()
        n = next(i for i in itertools.count() if (name[0], name[1], i, name[2]) not in out)
        out[name[0], name[1], n, name[2]] = {*range(node.lineno, node.end_lineno + 1)}, (raw[:a] + f"({new})".encode() + raw[b:]).decode()
    return out


# ------------------------------------------------------------------- as a plugin of pytest: which test runs which line, and how long it takes
seen, of_fixture, of_test, took = set(), {}, {}, {}


def pytest_configure():
    def line(code, number):
        if code.co_filename.endswith(FILE):
            seen.add(number)
        return sys.monitoring.DISABLE
    sys.monitoring.use_tool_id(3, "small_changes")
    sys.monitoring.register_callback(3, sys.monitoring.events.LINE, line)
    sys.monitoring.set_events(3, sys.monitoring.events.LINE)


@pytest.hookimpl(wrapper=True)
def pytest_fixture_setup(fixturedef):
    """The lines that a fixture of several tests runs belong to each of them."""
    if fixturedef.scope == "function":
        return (yield)
    before = {*seen}
    seen.clear()
    sys.monitoring.restart_events()
    try:
        return (yield)
    finally:
        of_fixture[fixturedef.argname] = {*seen}
        seen.update(before)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    seen.clear()
    sys.monitoring.restart_events()
    start = time.monotonic()
    try:
        return (yield)
    finally:
        of_test[item.nodeid] = sorted(seen.union(*(of_fixture.get(f, ()) for f in item.fixturenames)))
        took[item.nodeid] = time.monotonic() - start


def pytest_sessionfinish():
    Path(os.environ["LINES"]).write_text(json.dumps([of_test, took]))


# ------------------------------------------------------------------------------------------------------- the program
def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, kind, default in ("--minutes", float, float("inf")), ("--part", int, 0), ("--of", int, 1), ("--commit", str, "HEAD"), ("--new-since", str, ""):
        ask.add_argument(name, type=kind, default=default)
    ask.add_argument("--list", type=Path, default=HERE / "small_changes.jsonl")
    for name in "--count", "--again":
        ask.add_argument(name, action="store_true")
    ask, start = ask.parse_args(), time.monotonic()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("stopped"))  # subprocess.run then ends its child first

    def git(*what):
        return subprocess.run(["git", *what], cwd=HERE.parents[1], stdout=subprocess.PIPE, check=True).stdout
    before = changes(git("show", f"{ask.new_since}:{FILE}").decode()) if ask.new_since else ()
    with tempfile.TemporaryDirectory() as tree, tarfile.open(fileobj=io.BytesIO(git("archive", ask.commit, *READ))) as packed:
        packed.extractall(tree, filter="data")
        file = Path(tree, FILE)
        known = changes(file.read_text())
        tried = {tuple(row[1:]): row[0] for row in map(json.loads, ask.list.read_text().splitlines())}  # the last row for a change counts
        every = [k for k in known if k not in before]
        random.Random(0).shuffle(every)  # before the tried ones go, so that two parts have nothing in common whatever the list has by then
        left = [k for k in every[ask.part::ask.of] if (tried.get(k) == MAYBE if ask.again else k not in tried)]
        print(f"{len(known)} changes, {sum(k in tried for k in known)} tried, {sum(tried.get(k) in (MAYBE, NO) for k in known)} of them not noticed; {len(left)} to try", flush=True)
        if ask.count or not left:
            return

        def tests(which, limit, *more, **env):
            try:
                return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *more, *which], cwd=tree, capture_output=True, text=True, check=False,
                                      env=os.environ | env, timeout=limit)
            except subprocess.TimeoutExpired:
                return None
        lines = Path(tree, "lines.json")
        whole = tests([TESTS], 3600, "-p", "small_changes", PYTHONPATH=str(HERE), LINES=str(lines))
        if whole is None or whole.returncode:
            sys.exit("the tests do not pass as they are" + (f":\n{whole.stdout[-2000:]}" if whole else " within an hour"))
        of, seconds = json.loads(lines.read_text())
        for k in left:
            if time.monotonic() - start > 60 * ask.minutes:
                break
            its, changed = known[k]
            compile(changed, FILE, "exec")  # else the tests would fail at the import, and the change would count as noticed
            which = sorted((t for t, own in of.items() if its & {*own}), key=seconds.get) or [TESTS]  # a line that runs when the file is read belongs to all
            if not ask.again and which != [TESTS]:
                which = [t for t, s in zip(which, itertools.accumulate(seconds[t] for t in which), strict=True) if s <= QUICK] or which[:1]
            file.write_text(changed)
            ran = tests(which, 120 + 10 * sum(seconds.get(t, 60) for t in which), "-x")
            says = f"{YES}, out of time" if ran is None else (NO if ask.again or which == [TESTS] else MAYBE) if ran.returncode == 0 else YES
            with ask.list.open("a") as out:
                out.write(json.dumps([says, *k]) + "\n")
            print(says, *k[:2], sep=" | ", flush=True)


if __name__ == "__main__":
    main()

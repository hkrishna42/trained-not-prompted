"""Lead's pre-push check for D-0307: no outgoing commit may hold a file that shows single items of a store built from M5.

Reads every new object between origin/main and main, so a file that a later commit removed is found too. Writes nothing.
`--staged` as the first argument looks at the staged files instead: run it before each commit, since no commit can be undone here.
docs/ops/looked_at_runs.txt lists the run IDs (and run folder names) that the lead has looked at and that played
made-up stores only; their logs may go out. Arguments add to the list. A missing list excuses nothing.
`--test` runs the self-check.
"""
import io
import re
import subprocess
import sys
from pathlib import Path

PATH = re.compile(r"(^|/)(trajectories|blobs)/|/(by_sku|llm_calls)\.jsonl$|(^|/)(test_store_)?parameters\.json$|^configs/worlds/[^/]+/")
KEYS = re.compile(rb'"(list_price|list_price_cents|log_base|item_stores|profit_by_sku|static_profit|beta_tilde|b_hat|draw_r|mu_bar|unit_cost)"')
REAL = re.compile(rb"public-real|fitted-M5")  # the harness's mark for raw files, and fit.py's for what is made from them
ITEM = re.compile(rb"\b(FOODS|HOBBIES|HOUSEHOLD)_\d_\d{3}\b")
LOOKED = Path(__file__).resolve().parents[2] / "docs/ops/looked_at_runs.txt"
DATA = (".json", ".jsonl", ".csv", ".txt", ".log", ".md", ".tex")


def why(path, blob, allowed=()):
    seen = any(f"/{r}/" in path for r in allowed)
    if PATH.search(path) and not seen:
        return "a file of a kind that shows single items"
    # the ledger's notes name these fields in prose. shortcut: a number typed into a note is not seen here
    if path.endswith(DATA) and not path.startswith("harness/") and REAL.search(blob) and KEYS.search(blob):
        return "values by item, marked as real data"
    # the made-up sets count their items in M5's style (simulate.py), so a run the lead has looked at may hold such names
    if path.endswith(DATA) and path.startswith(("results/", "data/", "configs/")) and ITEM.search(blob) and not seen:
        return "names an M5 item"
    return None


def git(*a, stdin=None):
    return subprocess.run(["git", *a], input=stdin, capture_output=True, check=True).stdout


def main(args):
    staged = args[:1] == ["--staged"]
    allowed = args[staged:] + (LOOKED.read_text().split() if LOOKED.exists() else [])
    bad, n = [], 0
    if staged:
        rows = [(f":{p}", p) for p in git("diff", "--cached", "--name-only", "--no-renames", "--diff-filter=AMT", "-z").decode().split("\0") if p]
    else:
        rows = [r.partition(" ")[::2] for r in git("rev-list", "--objects", "origin/main..main").decode().splitlines()]
    rows = [(sha, path) for sha, path in rows if path]
    out = io.BytesIO(git("cat-file", "--batch", stdin="".join(f"{sha}\n" for sha, _ in rows).encode()))
    for _, path in rows:
        _, kind, size = out.readline().split()  # an object git cannot find has no size: stop loudly
        blob = out.read(int(size) + 1)[:-1]
        if kind == b"blob":
            n += 1
            reason = why(path, blob, allowed)
            if reason:
                bad.append(f"  BLOCK {path}: {reason}")
    print(f"items (D-0307): {n} {'staged' if staged else 'outgoing'} files, {len(bad)} that show single items")
    print("\n".join(bad), end="\n" if bad else "")
    return 1 if bad else 0


def test():
    r = "results/R-1/"
    stopped = [(r + "blobs/a.json", b""), (r + "trajectories/w__seed1.npz", b""), (r + "by_sku.jsonl", b""), (r + "llm_calls.jsonl", b""),
               (r + "parameters.json", b""), (r + "test_store_parameters.json", b""), ("configs/worlds/open/train/w.json", b""),
               (r + "world.json", b'{"data_origin": "public-real", "log_base": [[1]]}'), (r + "w.json", b'{"data_origin": "fitted-M5", "list_price": [1]}'), ("docs/x.md", b'public-real: "b_hat" by item'),
               (r + "stdout.log", b"fitted FOODS_3_090")]
    passed = [(r + "result.json", b'{"data_origin": "public-real", "median_s": 1}'), (r + "world.json", b'{"log_base": [[1]]}'),
              ("configs/worlds/index.json", b'{"data_origin": "public-real", "sha256": "x"}'), ("configs/worlds/.gitignore", b"*"),
              (r + "episodes.jsonl", b'{"profit": 1}'), ("docs/x.md", b"the item FOODS_3_090 is an example"),
              ("analysis/calibration/fit.py", b'"public-real" "b_hat"'), ("harness/x.jsonl", b'"public-real" "b_hat"')]
    for p, b in stopped:
        assert why(p, b), f"not stopped: {p} {b}"
    for p, b in passed:
        assert why(p, b) is None, f"stopped: {p} {b}"
    assert why(r + "llm_calls.jsonl", b"", ["R-1"]) is None and why(r + "llm_calls.jsonl", b"", ["R-2"])
    assert why(r + "stdout.log", b"FOODS_3_090", ["R-1"]) is None and why(r + "stdout.log", b"FOODS_3_090", ["R-2"])
    assert why(r + "parameters.json", b'{"data_origin": "public-real", "b_hat": 1}', ["R-1"]), "real values pass in a named run"
    print(f"self-check: {len(stopped)} stopped, {len(passed)} let through, as expected")


if __name__ == "__main__":
    sys.exit(test() if sys.argv[1:] == ["--test"] else main(sys.argv[1:]))

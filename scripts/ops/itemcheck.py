"""Lead's pre-push check for D-0307: no outgoing commit may hold a file that shows single items of a store built from M5.

Reads every path that each commit between origin/main and main adds or changes, so a file that a later commit removed is
found too. Writes nothing.
`--staged` as the first argument looks at the staged files instead: run it before each commit, since no commit can be undone here.
docs/ops/looked_at_runs.txt lists the run IDs (and run folder names) that the lead has looked at and that played
simulated stores only; their logs may go out. Arguments add to the list. A missing list excuses nothing.
docs/ops/kept_out_runs.txt lists the run IDs whose folder never goes out, looked at or not (event 4470). If it is missing or empty, the check stops.
`--test` runs the self-check.
It is a net with holes, not a proof: it does not judge prose (beyond the rules below), commit messages, harness/, code and its
configuration, other branches, values without a real-data mark that name no item, or packed files outside results/, data/, configs/, worlds/.
"""
import io
import json
import re
import subprocess
import sys
from pathlib import Path

PATH = re.compile(r"(^|/)(trajectories|blobs)/|/(by_sku|llm_calls)\.jsonl$|(^|/)(test_store_)?parameters\.json$|^(configs/)?worlds/[^/]+/")  # D-0333; configs/ in case one lands there
NAMES = rb"(list_price|list_price_cents|log_base|item_stores|profit_by_sku|static_profit|beta_tilde|b_hat|draw_r|mu_bar|unit_cost)"
KEYS = re.compile(rb"""["']""" + NAMES + rb"""\\*["']""")  # either quote (a printed dict), also \"b_hat\" inside a string
WORD = re.compile(rb"\b" + NAMES + rb"\b")  # a .csv, header or rows
BARE = re.compile(rb"\b" + NAMES + rb"'?\s*:")  # a .yaml key, which needs no quotes
REAL = re.compile(rb"public-real|fitted-M5")  # the harness's mark for raw files, and fit.py's for what is made from them
ITEM = re.compile(rb"\b(FOODS|HOBBIES|HOUSEHOLD)_\d_\d{3}(?![A-Za-z0-9])")  # "_" may follow: FOODS_3_090_CA_3_evaluation
SUMMARY = {"items", "says", "mean", "p10", "p25", "median", "p75", "p90", "wrong_sign"}  # worldcheck.summary, and fit.published
LOOKED = Path(__file__).resolve().parents[2] / "docs/ops/looked_at_runs.txt"
KEPT_OUT = LOOKED.with_name("kept_out_runs.txt")
CODE = (".py", ".sh", ".toml", ".lock", ".mk")  # code and its configuration: not read
PACKED = (".npz", ".npy", ".parquet", ".pkl", ".gz", ".zip", ".pdf")  # cannot be read as text: stopped by type
STORES = ("results/", "data/", "configs/", "worlds/")
RAW = re.compile(rb":\d+ \d+ [0-9a-f]+ ([0-9a-f]+) [AMT]\x00([^\x00]+)\x00")  # one changed path in git's --raw -z


def pooled(v):
    """A group's summary under its own count of items (nothing but the count below five, D-0329), or a table of such groups."""
    if not isinstance(v, dict) or not v:
        return False
    if "items" not in v:
        return all(map(pooled, v.values()))
    n = v["items"]
    return (type(n) is int and v.keys() <= SUMMARY and not any(isinstance(x, (dict, list)) for x in v.values())
            and (n >= 5 or v.keys() <= {"items", "says"} or n == 0 and v.keys() <= {"items", "wrong_sign"}))


def without_open_records(x):
    """The two things D-0307 lets in under a listed name: fit.py's count of item-stores and worldcheck.py's pooled beta_tilde."""
    if isinstance(x, list):
        return [without_open_records(v) for v in x]
    if not isinstance(x, dict):
        return x
    return {k: without_open_records(v) for k, v in x.items()
            if not (k == "item_stores" and type(v) is int or k == "beta_tilde" and pooled(v))}


def keys_in(path, blob):
    if path.endswith(".json"):
        try:
            blob = json.dumps(without_open_records(json.loads(blob))).encode()
        except ValueError:  # not JSON after all: read as it stands
            pass
    return KEYS.search(blob)


def documents(blob):
    """The JSON in a file: the whole of it, or else each line that is an object (.jsonl, a log)."""
    try:
        yield json.loads(blob)
    except ValueError:
        for line in blob.splitlines():
            if line.startswith(b"{"):
                try:
                    yield json.loads(line)
                except ValueError:
                    pass


def has_number(x):
    if isinstance(x, (dict, list)):
        return any(map(has_number, x.values() if isinstance(x, dict) else x))
    return type(x) in (int, float)


def small_group(x):
    """D-0329: an object whose "items" is 1 to 4 holds no other number, whatever the names, at any depth."""
    if isinstance(x, dict):
        if x.get("items") in range(1, 5) and has_number([v for k, v in x.items() if k != "items"]):
            return True
        x = list(x.values())
    return isinstance(x, list) and any(map(small_group, x))


def why(path, blob, allowed=(), kept_out=()):
    if not set(kept_out).isdisjoint(path.split("/")):
        return "in the folder of a run that is kept out"
    seen = any(f"/{r}/" in path for r in allowed)
    if PATH.search(path) and not seen:
        return "a file of a kind that shows single items"
    if path.lower().endswith(PACKED):
        return "a packed file, which cannot be read" if path.startswith(STORES) and not seen else None
    if path.endswith(CODE):
        return None
    values = (keys_in(path, blob) or path.endswith(".csv") and WORD.search(blob)
              or path.endswith((".yaml", ".yml")) and BARE.search(blob))
    # the ledger's notes name these fields in prose. shortcut: a number typed into a note is not seen here
    if not path.startswith("harness/") and REAL.search(blob):
        if values:
            return "values by item, marked as real data"
        if any(map(small_group, documents(blob))):
            return "numbers of a group of fewer than five items, marked as real data"
    # the simulated sets count their items in M5's style (simulate.py), so a run the lead has looked at may hold such names
    if path.startswith(STORES) and ITEM.search(blob) and not seen:
        return "names an M5 item"
    return None


def git(*a, stdin=None):
    return subprocess.run(["git", *a], input=stdin, capture_output=True, check=True).stdout


def main(args):
    staged = args[:1] == ["--staged"]
    allowed = args[staged:] + (LOOKED.read_text().split() if LOOKED.exists() else [])
    kept_out = KEPT_OUT.read_text().split() or sys.exit(f"{KEPT_OUT} is empty")  # a missing list stops loudly here too
    bad, n = [], 0
    # per commit, not rev-list --objects, which names each content once; a merge is compared with every parent
    source = ["diff", "--cached"] if staged else ["log", "--diff-merges=separate", "--format=", "origin/main..main"]
    raw = git(*source, "--raw", "--no-abbrev", "--no-renames", "--diff-filter=AMT", "-z")
    rows = list(dict.fromkeys((sha.decode(), path.decode()) for sha, path in RAW.findall(raw)))
    out = io.BytesIO(git("cat-file", "--batch", stdin="".join(f"{sha}\n" for sha, _ in rows).encode()))
    for _, path in rows:
        _, kind, size = out.readline().split()  # an object git cannot find has no size: stop loudly
        blob = out.read(int(size) + 1)[:-1]
        if kind == b"blob":
            n += 1
            reason = why(path, blob, allowed, kept_out)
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
               (r + "stdout.log", b"fitted FOODS_3_090"), ("worlds/open/train/w.json", b""), ("worlds/sealed/w.json", b""),
               ("configs/x.yaml", b"data_origin: fitted-M5\nb_hat: 1\n"), ("docs/x.yml", b"{o: public-real, 'unit_cost' : 2}"),
               (r + "s.json", b'{"data_origin": "fitted-M5", "a": {"items": 4, "by": [{"x": 1.5}]}}'), ("docs/x.log", b"fitted-M5 {'b_hat': 1.5}")]
    passed = [(r + "s.json", b'{"data_origin": "fitted-M5", "a": {"items": 4, "says": "few"}, "b": {"items": 5, "x": 1.5}}'),
              ("worlds/index.json", b'{"data_origin": "fitted-M5", "sha256": "x"}'), ("worlds/.gitignore", b"*"),
              ("docs/x.yaml", b"b_hat: 1"), ("docs/y.yaml", b"data_origin: fitted-M5\nmean_unit_cost: 1\n"),
(r + "result.json", b'{"data_origin": "public-real", "median_s": 1}'), (r + "world.json", b'{"log_base": [[1]]}'),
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
    assert why(r + "result.json", b"{}", ["R-1"], ["R-1"]) and why(r + "result.json", b"{}", [], ["R-10"]) is None
    print(f"self-check: {len(stopped)} stopped, {len(passed)} let through, as expected")


if __name__ == "__main__":
    sys.exit(test() if sys.argv[1:] == ["--test"] else main(sys.argv[1:]))

"""The whole chain on simulated sales (2.9): T2.4a's program fits them, its two files go into the generator, and the
generator's worlds into worldcheck.py, env_spec 5.2's check before G2. So the writer, the generator and the check fit
together. No fitted value is held to its digits here: every comparison is with the files of the same run.

And what the generator's source may do: imports go one way (2.1), and it opens the files it is given and no other."""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import worldkit as K

import storegym


@pytest.fixture(scope="module")
def fitted_sales(tmp_path_factory) -> tuple[Path, Path]:
    """(the simulated sales files, what fit.py wrote for them)."""
    import calkit

    from analysis.calibration import fit, simulate
    folder = tmp_path_factory.mktemp("chain")
    files, fitted = folder / "files", folder / "fit"
    simulate.generate("small, with changes", {**simulate.load_set("small"), **calkit.CHANGES, "items": {"FOODS_1": 24, "FOODS_2": 22, "OTHER_1": 1}}, files)
    fit.run(files, K.STUDY, fitted, simulated=True, jobs=1)
    return files, fitted


def places(x, at="") -> set[str]:
    """Where the keys of a file stand: ".fitted.skus.item". The members of a list are taken together, and a map by store or
    by event column counts as one value."""
    if isinstance(x, list):
        return set().union(*(places(v, at) for v in x))
    if not isinstance(x, dict) or at.endswith((".stores", ".events")):
        return set()
    return set().union(*({f"{at}.{k}"} | places(v, f"{at}.{k}") for k, v in x.items()))


@pytest.mark.parametrize("name, blob", [("params", "parameters.json"), ("test_params", "test_store_parameters.json")])
def test_the_kits_files_have_the_form_of_the_fits_own(fitted_sales, tmp_path, name, blob):
    """So no test of the generator rests on a file that fit.py would not write. Two things are short in the kit: what a row of
    the operating file only tells a reader, and the report on the test stores' fit, which the generator does not read."""
    theirs = json.loads((fitted_sales[1] / "blobs" / blob).read_text())
    ours = json.loads((K.write_inputs(tmp_path) / K.NAMES[name]).read_text())
    for table in (theirs, ours):
        table.pop("report", None)
    told = {p for p in places(json.loads(K.STUDY.read_text())) if p.startswith(".parameters.")}
    assert list(ours) == list(theirs)
    assert places(ours) <= places(theirs) and places(theirs) - places(ours) <= told
    reads = [{(r["purpose"], r["table"]): set(r) for r in table.get("fitted", table)["inputs"]} for table in (theirs, ours)]
    assert reads[0] == reads[1]


def test_from_simulated_sales_to_the_check_before_g2(fitted_sales, tmp_path):
    K.gen()
    import runkit

    from analysis.calibration import m5, worldcheck
    (files, fitted), inputs, out = fitted_sales, tmp_path / "inputs", tmp_path / "out"
    inputs.mkdir()
    for name, source in (("params", fitted / "blobs" / "parameters.json"), ("test_params", fitted / "blobs" / "test_store_parameters.json"), ("operating", K.STUDY), ("calendar", files / m5.CALENDAR)):
        shutil.copy(source, inputs / K.NAMES[name])
    (inputs / K.NAMES["secret"]).write_text(K.SECRET)
    done = K.command(*K.argv(inputs, out, "--simulated"))
    assert done.status == 0, done.text

    index = json.loads((out / "index.json").read_text())
    table = json.loads((inputs / K.NAMES["params"]).read_text())["fitted"]
    split = m5.split_stores(table["stores"])
    base = [e for e in index["worlds"] if e["base_world_id"] is None]
    windows = {s: [w["first_day"] for w in index["windows"] if w["split"] == s] for s in ("train", "dev", "test")}
    want = {(s, d, 1) for s in split["train_dev"] for d in windows["train"] + windows["dev"]} | {(s, d, w) for s in split["test"] for d in windows["test"] for w in (1, 2)}
    assert {(e["store"], e["first_day"], e["draw"]) for e in base} == want and len(base) == len(want)

    # each train and dev world has the log mean of T2.4a's own formula, moved by one draw per SKU
    run = type("Fit", (), {"files": m5.Files(files, simulated=True), "skus": table["skus"], "items": [x["item"] for x in table["skus"]]})()
    draws = json.loads((out / "open" / "record.json").read_text())["draws"]
    ours = [json.loads((out / e["path"]).read_text()) for e in base if e["path"].startswith("open/")]
    for e, w in zip([e for e in base if e["path"].startswith("open/")], ours, strict=True):
        at = [x["first_day"] for x in table["windows"]].index(e["first_day"])
        rows = {r["item"]: r for r in table["item_stores"] if r["store"] == e["store"]}
        mean = np.column_stack([runkit.world_log_mean(run, table, rows[i], at, range(e["first_day"] - 28, e["first_day"] + 180)) for i in run.items])
        assert np.abs(np.array(w["skus"]["log_base"]) - mean - draws[w["world_id"]]["log_level_ratio"]).max() < 1e-9
        assert w["skus"]["elasticity"] == pytest.approx([-x["b_hat"] * r for x, r in zip(table["skus"], w["skus"]["draw_r"], strict=True)], rel=1e-12)

    report = worldcheck.check(fitted, [out / "open" / "train", out / "open" / "dev"])
    assert report["metrics"]["worlds"] == len(ours) and report["data_origin"] == "simulated"
    assert report["corners"].keys() == {x["source"] for x in table["skus"]} and all(0 <= x["share"] <= 1 for x in report["corners"].values())

    # and one of them plays to its last day
    env = storegym.StoreEnv(world=ours[-1])
    env.reset(seed=0)
    n, over = ours[-1]["N"], False
    while not over:
        *_, over, _ = env.step({"price": np.full(n, 5), "order": np.ones(n, dtype=int)})
    assert env.episode_record()["sales"].sum() > 0


# ---------------------------------------------------------------- the source
def imported(path) -> set[str]:
    """The top names of every import in a file, also of those inside functions."""
    out = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            out |= {a.name.partition(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            out.add((node.module or "").partition(".")[0])
    return out


def test_the_simulator_imports_neither_the_calibration_nor_the_generator():
    """2.1. This holds today and has to stay so: storegym is published on its own."""
    files = sorted((K.ROOT / "src").rglob("*.py"))
    assert len(files) > 5 and not {f.name for f in files if imported(f) & {"analysis", "scripts", "experiments", "tests"}}


TAKEN = {"shared_columns", "log_ratio", "unit_cost_cents", "LIMITS", "truncated_mass", "read_calendar", "prereg_hash"}  # each puts something into a world or a record
SHARED = TAKEN | {"hash_order", "split_stores", "shelf_classes", "band_of", "source_of"}


def test_the_generator_has_no_second_copy_of_what_the_fit_uses():
    """2.1: the worlds are built with the very code that T2.4 ran, and rules.LIMITS is the one copy of the draw limits."""
    text = Path(K.gen().__file__).read_text()
    nodes = list(ast.walk(ast.parse(text)))
    defined = {n.name for n in nodes if isinstance(n, ast.FunctionDef)} | set(re.findall(r"^(\w+)\b[^=\n(]*=", text, re.MULTILINE))
    used = {n.attr for n in nodes if isinstance(n, ast.Attribute)} | {a.name for n in nodes if isinstance(n, ast.ImportFrom) for a in n.names}
    assert not defined & SHARED and used >= TAKEN, (defined & SHARED, TAKEN - used)


@pytest.mark.parametrize("script", ["gen", "drawing"])
def test_the_source_names_no_raw_data_and_no_real_store(script):
    """D-0151 and V6: no folder called raw, and no store ID in M5's form (two letters, an underscore and a digit)."""
    text = Path(getattr(K, script)().__file__).read_text()
    assert not re.search(r"[/'\"]raw\b", text) and not re.search(r"(?<![A-Z])[A-Z]{2}_\d", text)


AUDIT = """
import json, os, sys
opened, written = [], []
def hear(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        (written if args[2] & (os.O_WRONLY | os.O_RDWR) else opened).append(os.path.realpath(os.fsdecode(args[0])))
sys.addaudithook(hear)
from scripts.worlds import main
status = main(sys.argv[2:])
found = [status, sorted(set(opened)), sorted(set(written))]
with open(sys.argv[1], "w") as f:
    json.dump(found, f)
"""


def test_it_opens_the_files_it_is_given_and_no_other_data(tmp_path):
    """2.2: no input has a default. In a smoke run it also reads its own code, for the hashes in result.json. And what it
    writes stays in DIR and the run's folder alone, so no copy of a sealed world lies anywhere else."""
    K.gen()
    inputs = K.write(tmp_path / "in", K.tables(K.TINY))
    (tmp_path / "R-simulated").mkdir()
    env = {**os.environ, **K.run_variables("smoke", tmp_path / "R-simulated"), "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, "-c", AUDIT, str(tmp_path / "opened.json"), *K.argv(inputs, tmp_path / "out", "--simulated")], cwd=K.ROOT, env=env, capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    status, opened, wrote = json.loads((tmp_path / "opened.json").read_text())
    assert status == 0 and {os.path.realpath(inputs / name) for name in K.NAMES.values()} <= set(opened)
    root = os.path.realpath(K.ROOT)
    inside = {os.path.relpath(p, root) for p in opened if p.startswith(root + os.sep)}
    assert inside and not [p for p in inside if p != "uv.lock" and p.split(os.sep)[0] not in ("src", "analysis", "scripts", ".git", ".venv")], inside
    places = [os.path.realpath(tmp_path / name) + os.sep for name in ("out", "R-simulated")]
    assert wrote and not [p for p in wrote if not p.startswith(tuple(places)) and os.path.exists(p)]

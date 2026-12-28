"""analysis/erratic_short_life.py, D-0287's count, on constructed worlds. The expected values are worked out by hand in
docs/review_responses/T2.4-expected.md, section 2."""
import json
from types import SimpleNamespace

import numpy as np
import pytest
from runkit import world

from analysis import erratic_short_life as program
from analysis.calibration import fit

SHARES = ("share_of_skus", "share_of_expected_sales_value_at_list")


def constructed(k, life, price, pi=0.0, mean=1.0):
    """Four days at the given mean demand, after two days of prehistory at 1000 a day, which must not count."""
    n = len(k)
    log_mean = np.log(np.vstack([np.full((2, n), 1000.0), np.full((4, n), mean)]))
    return SimpleNamespace(book=SimpleNamespace(W=2, shelf=np.array(life), p_ref=np.array(price)), true=SimpleNamespace(k=np.array(k), pi=np.broadcast_to(pi, n), log_mean=log_mean))


def input_b():
    k, life, price = [0.5, 0.5, 0.51, 2, 0.1] + [2] * 5, [5, 6, 3, 1, 0] + [10] * 5, [2.0] + [1.0] * 9
    return [constructed(k, life, price, pi=[0, 0, 0, 0.5] + [0] * 6), constructed(k, life, price, mean=2.0)]


def few_in(n, price, others=1.0):
    """One SKU of n is in the class, at this list price."""
    return [constructed([0.5] + [2] * (n - 1), [3] * n, [price] + [others] * (n - 1))]


def test_the_class_and_the_value_of_each_sku():
    first, second = input_b()
    assert program.in_class(first).tolist() == [True, False, False, True] + [False] * 6
    assert program.in_class(second).tolist() == [True] + [False] * 9
    assert program.value(first) == pytest.approx([8, 4, 4, 2, 4] + [4] * 5) and program.value(second) == pytest.approx([16] + [8] * 9)


def test_the_two_shares_are_means_over_the_worlds():
    x = program.count(input_b())["erratic_and_short_lived"]
    assert [x[s] for s in SHARES] == pytest.approx([0.15, (10 / 42 + 16 / 88) / 2]) and x["by_kind"] == {"in_the_class": {"items": 2}, "outside_it": {"items": 9}}


def test_with_one_to_four_skus_the_shares_are_closed_and_the_answer_is_not():
    whole = program.count(input_b())
    closed = lambda n: {"items": n, "says": fit.TOO_FEW}
    assert fit.published(whole) == {"erratic_and_short_lived": {"items": 10, "by_kind": {"in_the_class": closed(2), "outside_it": closed(9)}},
                                    "more_than": dict(zip(SHARES, (0.05, 0.02), strict=True)), "trigger_fires": True, "what_it_does_not_show": program.NOT_SHOWN_BY_IT}


@pytest.mark.parametrize("n_in,is_open", [(0, True), (4, False), (5, True), (6, False), (10, True)])
def test_from_five_skus_on_each_side_the_shares_are_open(n_in, is_open):
    """Of ten. With six in the class four are outside it, whose share is the rest."""
    whole = program.count([constructed([0.3] * n_in + [2] * (10 - n_in), [3] * 10, [1.0] * 10)])
    x = whole["erratic_and_short_lived"]
    assert [x[s] for s in SHARES] == pytest.approx([n_in / 10] * 2) and (fit.published(whole) == whole) == is_open
    assert whole["trigger_fires"] == (n_in > 0)


@pytest.mark.parametrize("worlds,shares,fires", [
    (few_in(20, 0.01), (0.05, 0.01 / 19.01), False), (few_in(19, 0.01), (1 / 19, 0.01 / 18.01), True),
    (few_in(50, 1.0), (0.02, 0.02), False), (few_in(50, 1.01), (0.02, 1.01 / 50.01), True)], ids=["exactly 5% of SKUs", "above it", "exactly 2% of value", "above it"])
def test_the_trigger_needs_more_than_its_limits(worlds, shares, fires):
    for many in (worlds, worlds * 42):  # as many worlds as the study has must not move a share over its limit by rounding
        whole = program.count(many)
        assert [whole["erratic_and_short_lived"][s] for s in SHARES] == pytest.approx(shares) and whole["trigger_fires"] == fires


@pytest.fixture
def files(done, tmp_path):
    """The nominal worlds of the test run's fit. Every SKU that keeps for one to five days is made erratic, at one store only."""
    folder = tmp_path / "worlds"
    folder.mkdir()
    for w in (0, 1):
        for store in done.split["train_dev"]:
            x = world(done, store, w)
            if store == done.split["train_dev"][0]:
                x["skus"]["dispersion"] = [0.3 if 1 <= life <= 5 else 2.0 for life in x["skus"]["shelf_life"]]
            (folder / f"{store}-{w}.json").write_text(json.dumps(x))
    return folder


@pytest.mark.parametrize("n_in", [0, 2, 10])
def test_the_record_says_what_the_count_does_not_show(n_in):
    """Whatever the count is, word for word as the page has it, and open like the trigger's answer."""
    whole = program.count([constructed([0.3] * n_in + [2] * (10 - n_in), [3] * 10, [1.0] * 10)])
    page = (fit.ROOT / "docs" / "review_responses" / "T2.4-expected.md").read_text()
    assert f'"{whole["what_it_does_not_show"]}"' in page and fit.published(whole)["what_it_does_not_show"] == whole["what_it_does_not_show"]


def run(done, files, out, patch):
    out.mkdir()
    patch.setenv("HARNESS_RUN_DIR", str(out))
    program.main([str(done.out), str(files)])
    return json.loads((out / "result.json").read_text()), json.loads((out / "blobs" / fit.WHOLE).read_text())


def test_the_count_on_world_files(done, files, tmp_path, monkeypatch):
    report, whole = run(done, files, tmp_path / "out", monkeypatch)
    shares = []
    for f in sorted(files.glob("*.json")):
        x = json.loads(f.read_text())["skus"]
        value = np.array(x["list_price"]) * (1 - np.array(x["zero_share"])) * np.exp(np.array(x["log_base"])[28:]).sum(axis=0)
        pi, k = np.array(x["zero_share"]), np.array(x["dispersion"])
        mine = ((1 - pi) / (1 / k + pi) <= 0.5) & np.isin(x["shelf_life"], range(1, 6))
        shares.append((mine.mean(), value[mine].sum() / value.sum()))
    assert [whole["erratic_and_short_lived"][s] for s in SHARES] == pytest.approx(np.mean(shares, axis=0)) and np.std(shares, axis=0).min() > 0
    assert report == fit.published(whole) and set(report) == {"metrics", "data_origin", "code", "fit", "worlds", "erratic_and_short_lived", "more_than", "trigger_fires", "what_it_does_not_show"}
    assert report["metrics"] == {"worlds": 4} and report["data_origin"] == "simulated" and set(report["worlds"].values()) == {fit.sha256(f) for f in files.glob("*.json")}


def test_only_the_whole_nominal_set_is_counted(done, files, tmp_path, monkeypatch):
    next(files.glob("*.json")).unlink()
    with pytest.raises(ValueError, match="3 worlds"):
        run(done, files, tmp_path / "out", monkeypatch)
    assert not (tmp_path / "out" / "result.json").exists()


def test_an_old_copy_of_storegym_stops_it_on_recorded_sales(done, files, tmp_path, monkeypatch):
    monkeypatch.setattr(fit, "stale_files", lambda: ["world.py"])
    monkeypatch.setitem(fit.ORIGIN, True, "another word")  # so that the test run's files do not count as simulated
    with pytest.raises(RuntimeError, match=r"world\.py"):
        run(done, files, tmp_path / "out", monkeypatch)

"""analysis/second_count.py, D-0287's count again with the sizes of the fit that keeps suspect days, on constructed worlds. The expected
values are worked out by hand in docs/review_responses/T2.4-expected.md, section 7."""
import json
from itertools import product

import numpy as np
import pytest
from runkit import world
from test_rep_erratic import SHARES, constructed, input_b

from analysis import second_count as program
from analysis.calibration import fit

FIRST, SECOND = "as_the_worlds_are", "suspect_days_kept"


def test_only_the_sizes_are_replaced():
    kept = [0.5, 0.5, 0.3, 0.4, 0.1] + [2.0] * 5
    whole = program.twice(input_b(), [program.with_sizes(w, np.array(kept)) for w in input_b()])
    assert [whole[FIRST][s] for s in SHARES] == pytest.approx([0.15, (10 / 42 + 16 / 88) / 2])
    assert [whole[SECOND][s] for s in SHARES] == pytest.approx([0.3, (14 / 42 + 32 / 88) / 2])
    shown = fit.published(whole)
    assert [shown[count]["by_kind"]["in_the_class"] for count in (FIRST, SECOND)] == [{"items": n, "says": fit.TOO_FEW} for n in (2, 3)] and not any(set(SHARES) & set(shown[count]) for count in (FIRST, SECOND))


@pytest.mark.parametrize("n,first,second,bracket", [
    (40, 0, 5, " (12.5% of SKUs and 12.5% of expected sales value, against 0.0% and 0.0%)"), (40, 0, 4, ""), (100, 1, 6, ""), (40, 3, 10, None), (40, 3, 0, None), (40, 0, 0, None)],
    ids=["five more", "the second is closed", "the first is closed", "both above", "only the first above", "none"])
def test_the_sentence_for_s14(n, first, second, bracket):
    sizes = lambda few: np.array([0.3] * few + [2.0] * (n - few))
    w = constructed(sizes(first), [3] * n, [1.0] * n)
    whole = program.twice([w], [program.with_sizes(w, sizes(second))])
    page = (fit.ROOT / "docs" / "review_responses" / "T2.4-expected.md").read_text()
    said = page.split('| none, 5 | "')[1].split('" |')[0]
    assert whole["sentence_for_S14"] == (None if bracket is None else said.replace(" (12.5% of SKUs and 12.5% of expected sales value, against 0.0% and 0.0%)", bracket))
    assert whole["above_a_limit"] == {FIRST: first in (3,), SECOND: second in (4, 5, 6, 10)}


@pytest.fixture
def fit_and_worlds(done, tmp_path):
    """The run's fit, with every second SKU made erratic at one store in the fit that keeps suspect days; and its nominal worlds, named as T2.6 names them."""
    stores, (blobs, folder) = done.split["train_dev"], (tmp_path / "fit" / "blobs", tmp_path / "worlds")
    blobs.mkdir(parents=True)
    folder.mkdir()
    est = json.loads((done.out / "blobs" / "estimates.json").read_text())
    erratic = {(i, stores[1]) for i in done.items[::2]}
    for x in (x for d in est["keeps_suspect_days"].values() for x in d["item_stores"]):
        if (x["item"], x["store"]) in erratic:
            x["log_k"][0] = float(np.log(0.2))
    (blobs / "parameters.json").write_text((done.out / "blobs" / "parameters.json").read_text())
    (blobs / "estimates.json").write_text(json.dumps(est))
    for w, store in product((0, 1), stores):
        name = f"{store}-{done.fitted['windows'][w]['first_day']}-0"
        (folder / f"{name}.json").write_text(json.dumps(world(done, store, w) | {"world_id": name}))
    return tmp_path / "fit", folder, est


def test_the_second_count_on_world_files(done, fit_and_worlds, tmp_path, monkeypatch, capsys):
    fitted, folder, est = fit_and_worlds
    (tmp_path / "out").mkdir()
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / "out"))
    program.main([str(fitted), str(folder)])
    report, whole, shown = (json.loads((tmp_path / "out" / name).read_text()) for name in ("result.json", f"blobs/{fit.WHOLE}", "blobs/second_count.json"))
    size = {}
    for x in (x for d in est["keeps_suspect_days"].values() for x in d["item_stores"]):
        k, pi = np.clip(np.exp(x["log_k"][0]), fit.K_MIN, fit.K_MAX), 1 / (1 + np.exp(-x["logit_pi"][0])) if "logit_pi" in x else 0.0
        size[x["item"], x["store"]] = (1 - pi) / (1 / k + pi)
    shares = []
    for f in sorted(folder.glob("*.json")):
        x, store = json.loads(f.read_text()), f.name.split("-")[0]
        s = x["skus"]
        value = np.array(s["list_price"]) * (1 - np.array(s["zero_share"])) * np.exp(np.array(s["log_base"])[28:]).sum(axis=0)
        mine = (np.array([size[i, store] for i in done.items]) <= 0.5) & np.isin(s["shelf_life"], range(1, 6))
        shares.append((mine.mean(), value[mine].sum() / value.sum()))
    assert [whole[SECOND][s] for s in SHARES] == pytest.approx(np.mean(shares, axis=0)) and np.std(shares, axis=0).min() > 0 and whole[FIRST] != whole[SECOND]
    assert report["metrics"] == {"worlds": 4} and report["data_origin"] == "simulated" and set(report["worlds"].values()) == {fit.sha256(f) for f in folder.glob("*.json")}
    assert report["estimates_sha256"] == fit.sha256(fitted / "blobs" / "estimates.json") and "what_it_does_not_show" not in json.dumps(whole)
    assert report.keys() == {"metrics", "data_origin", "code", "fit", "worlds", "estimates_sha256", "who_may_read_it"} and shown == fit.published(whole)  # no figure, answer or sentence outside blobs/
    assert capsys.readouterr() == ("", "")


def test_the_record_says_who_may_read_it():
    whole = program.twice(input_b(), input_b())
    assert "not for the author of pto before that arm is frozen" in whole["who_may_read_it"] and "D-0278 stays closed whatever the second count is" in whole["who_may_read_it"]
    assert next(iter(whole)) == "who_may_read_it" and fit.published(whole)["who_may_read_it"] == whole["who_may_read_it"]

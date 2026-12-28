"""What a line of by_sku.jsonl says (protocol 5.1), held against the simulator, the world and the protocol's own words (T3.3b,
review round 1, M1 and m1). Its shape and the order of writing are tested in test_evaluate.py."""
import hashlib
import re

import numpy as np
import pytest
import simkit as K
import test_evaluate as T
from test_llm_arm import play  # noqa: F401 (a fixture)

import experiments.evaluate as ev

ARMS = ("naive", "heuristic", "oracle", "oracle-list", "hindsight")  # typed here: the runner's own list is what is tested
KINDS = ("smoke", "dev", "tune", "official", "analysis")  # ./h run exec --kind
VARIANT = {"param": "P32", "value": 0.5}
WORLDS = [T.world(family="dev", world_id="dev-1", base_world_id="dev-0", shift={"factor": "s_c", "value": 3 / 7}),
          T.world(family="dev", world_id="dev-2", variants=[VARIANT])]


@pytest.fixture(scope="module")
def written(tmp_path_factory):
    """{arm: [(record, line by SKU) of each world]}, as the runner writes them. Of these runs only naive's is official, and the
    reference arms' is of a kind that is neither dev nor official."""
    out = {}
    for arm in ARMS:
        done, rd = T.call(tmp_path_factory.mktemp(arm), "official" if arm == "naive" else "smoke", WORLDS, (0,), arm)
        assert done.returncode == 0, done.stderr
        out[arm] = list(zip(T.lines(rd), T.lines(rd, "by_sku.jsonl"), strict=True))
    return out


def test_the_arms_that_write_the_file_are_the_five_that_5_1_names():
    [named] = re.findall(r"Every run of ([^.]*), of any kind, also writes this file", " ".join(T.DOC.split()))
    assert set(re.findall(r"`([a-z-]+)`", named)) == set(ARMS) == set(ev.BY_SKU)


def test_a_line_has_the_fields_of_5_1s_identity_row_and_three_more(written):
    [row] = [r for r in T.DOC.splitlines() if r.startswith("| identity | `arm`")]
    identity = set(re.findall(r"`([a-z][a-z0-9_]*)`", row)) & T.FIELDS
    for arm in ARMS:
        for record, line in written[arm]:
            assert set(line) == identity | {"profit_by_sku", "reference_report", "static_profit"}
            assert {k: line[k] for k in identity} == {k: record[k] for k in identity}


def test_a_line_names_the_shift_or_the_variant_of_its_world(written):
    for arm in ARMS:
        got = [[line[k] for k in ("base_world_id", "shift_family", "shift_level", "variant")] for _, line in written[arm]]
        assert got == [["dev-0", "s_c", 3 / 7, None], [None, None, None, VARIANT]]


def test_static_profit_is_the_simulators_for_each_sku(written):
    """env_spec 14.3: it depends on the world alone, so the record of any other policy has the same. S13 reads it by SKU."""
    for w, (_, line) in zip(WORLDS, written["naive"], strict=True):
        want = [[None if np.isnan(v) else v for v in row] for row in T.episode(w)[0]["static_profit"].tolist()]
        assert line["static_profit"] == want != want[::-1]


def test_no_sku_earns_more_than_hindsights_bound_for_it(written):
    """Protocol 4.5: SKUs are independent, so the proven bound holds for each SKU alone, whatever the arm. This ties every arm's
    profits by SKU and hindsight's report to the same SKUs: were one of them in reverse order, SKUs would be above."""
    above = {1: 0, -1: 0}
    for i in range(len(WORLDS)):
        skus = written["hindsight"][i][1]["reference_report"]["skus"]
        for arm in ARMS:
            for order in above:
                above[order] += sum(p > s["bound"] for p, s in zip(written[arm][i][1]["profit_by_sku"], skus[::order], strict=True))
    assert above[1] == 0 < above[-1]


@pytest.mark.parametrize("arm", ["oracle", "oracle-list"])
def test_the_oracles_report_has_each_skus_value_with_its_error(written, arm):
    """5.1, for 5.4's and 8.4's tables. The capacity beside a value tells which SKU it is of."""
    for w, (_, line) in zip(WORLDS, written[arm], strict=True):
        report, capacity = line["reference_report"], K.env_for(w).reset(seed=0)[0]["capacity"].tolist()
        assert [s["cap"] for s in report["skus"]] == capacity != capacity[::-1]
        assert all(s["method"] for s in report["skus"]) and report["replans"] >= 0
        assert report["expected_profit"] == pytest.approx(sum(s["value"] for s in report["skus"]))
        assert report["expected_profit_se"] == pytest.approx(sum(s["se"] ** 2 for s in report["skus"]) ** 0.5)


def test_hindsights_report_has_each_skus_bound_with_the_solvers_status(written):
    """5.1. 10.4 reads the status: 1 is a solver that stopped at its time limit, which none does on worlds this small."""
    for record, line in written["hindsight"]:
        skus = line["reference_report"]["skus"]
        assert record["hindsight_bound"] == pytest.approx(sum(s["bound"] for s in skus))
        assert all(s["incumbent"] <= s["bound"] and s["method"] and s["status"] == 0 for s in skus)


@pytest.mark.parametrize("arm", ["oracle", "oracle-list", "hindsight"])
def test_a_reference_arm_writes_its_line_in_a_run_of_any_kind(tmp_path, monkeypatch, arm):
    """With a stand-in for the planner, which is slow. tests/runner plays naive and heuristic in every kind."""
    T.arm_file(tmp_path, monkeypatch, arm, T.FAKE_REFERENCE.replace("BOUND", "1e9"))
    for kind in KINDS:
        assert ev.play(arm, T.world(), 0, kind=kind, run_id="R", campaign=None)["by_sku"]["reference_report"]["bound"] == 1e9


def test_profits_by_sku_that_do_not_add_up_to_the_episodes_are_refused():
    w = T.world()
    rec, _ = T.episode(w)
    s = ev.summarize(rec, w, arm="naive", kind="dev", run_id="R-x", campaign=None)
    with pytest.raises(AssertionError, match="do not add up"):
        ev.by_sku(rec, s | {"profit": s["profit"] + 1}, kind="dev")


def test_a_language_model_arms_record_names_its_world_file_too(play):  # noqa: F811
    _, rd = play(["ok"] * 21)
    [e] = T.lines(rd)
    assert e["world_sha256"] == hashlib.sha256((rd.parent / "w.json").read_bytes()).hexdigest()

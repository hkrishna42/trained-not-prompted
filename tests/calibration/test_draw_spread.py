"""D-0581's calculation on constructed input, with the answers by hand of docs/review_responses/T2.6e-round1.md."""
import hashlib
import json
import math

import pytest

from analysis import draw_spread as d
from analysis.calibration import rules

A = rules.LIMITS["elasticity"]


def skus(n, s, loading, dept="FOODS_3"):
    return [{"dept": dept, "source": "data", "s": s, "loading": loading} for _ in range(n)]


def test_with_one_shared_score_the_figure_is_s_and_the_range_that_of_a_normal():
    figure, low, high = d.expected(skus(8, 0.01, 1.0), sets=4000)
    assert figure == pytest.approx(0.01, rel=0.01)
    assert (low / 0.01, high / 0.01) == pytest.approx((math.sqrt(20.569 / 35), math.sqrt(53.203 / 35)), rel=0.02)


def test_independent_uniform_draws_at_the_limit():
    assert d.expected(skus(12, 1e4, 0.0), sets=4000)[0] == pytest.approx(A / 6, rel=0.01)


def test_loadings_between_0_and_1():
    """Invented: 8 SKUs, s = 0.05 far inside the limit, loadings 0.6. The mean is s (0.6 z + 0.8 mean of e), so the
    figure is s sqrt(0.36 + 0.64 / 8) = 0.05 sqrt(0.44) = 0.033166."""
    assert d.expected(skus(8, 0.05, 0.6), sets=4000)[0] == pytest.approx(0.033166, rel=0.01)


def test_only_the_drawn_skus_of_the_one_department_count():
    others = skus(9, 0.3, 1.0, "FOODS_1") + [{"dept": "FOODS_3", "source": "edge_inelastic", "s": 0.3, "loading": 1.0}] * 9
    assert d.expected(skus(8, 0.01, 1.0) + others, sets=200) == d.expected(skus(8, 0.01, 1.0), sets=200)


def test_fewer_than_five_stops_and_says_no_number():
    with pytest.raises(ValueError) as told:
        d.expected(skus(4, 0.1, 0.5), sets=10)
    assert str(told.value) == "too few drawn SKUs: nothing is worked out (D-0329)"


def test_yes_gives_the_figure_to_three_decimals_and_no_gives_the_answer_alone():
    assert d.answer(0.05, (0.04567, 0.03, 0.06)) == {"dept": "FOODS_3", "within": True, "expected": 0.046}
    for found in (0.029, 0.061):
        assert d.answer(found, (0.04567, 0.03, 0.06)) == {"dept": "FOODS_3", "within": False}
    assert d.answer(0.03, (0.04567, 0.03, 0.06))["within"] and d.answer(0.06, (0.04567, 0.03, 0.06))["within"]


def test_without_a_registered_run_it_refuses(monkeypatch, tmp_path):
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    with pytest.raises(SystemExit):
        d.main([str(tmp_path), str(tmp_path)])


@pytest.mark.parametrize("spread_of_the_worlds,within", [(0.01, True), (0.02, False)])
def test_the_whole_run_on_a_constructed_lab(monkeypatch, tmp_path, spread_of_the_worlds, within):
    """A ledger and two run folders of its own, with all loadings 1 and s = 0.01, so that step 4 gives 0.01."""
    fitted, check, out = (tmp_path / "results" / name for name in ("R-fit", "R-check", "R-out"))
    for folder in (fitted / "blobs", check, out):
        folder.mkdir(parents=True)
    (fitted / "blobs" / "parameters.json").write_text(json.dumps({"fitted": {"skus": skus(8, 0.01, 1.0)}}))
    (fitted / "result.json").write_text(json.dumps({"data_origin": "simulated"}))
    (check / "result.json").write_text(json.dumps({"fit": "results/R-fit", "departments": [{"dept": "FOODS_3", "drawn": {"sd_of_mean_log_r": spread_of_the_worlds}}]}))
    sha = lambda f: {"sha": hashlib.sha256(f.read_bytes()).hexdigest()}
    events = []
    for run, program, files in ((fitted, "analysis.calibration.fit", ["result.json", "blobs/parameters.json"]), (check, "analysis.open_check", ["result.json"])):
        events += [{"type": "run_start", "data": {"run_id": run.name, "cmd": ["python", "-m", program]}},
                   {"type": "run_end", "ts": "", "data": {"run_id": run.name, "exit": 0, "files": {f: sha(run / f) for f in files}}}]
    (tmp_path / "harness" / "ledger").mkdir(parents=True)
    (tmp_path / "harness" / "ledger" / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
    monkeypatch.setattr(d, "SETS", 400)
    d.main([str(fitted), str(check)])
    record = json.loads((out / "result.json").read_text())
    assert record["within"] is within and record.get("expected") == (0.01 if within else None) and record["metrics"] == {"worlds": 36}
    assert not {"low", "high", "items"} & record.keys() and (out / "blobs").exists() is not within


def test_a_failure_inside_the_calculation_says_nothing_of_the_inputs(monkeypatch, tmp_path):
    def fails(*_):
        raise ValueError("operands could not be broadcast together with shapes (36000,1) (8,)")
    monkeypatch.setattr(d, "expected", fails)
    with pytest.raises(SystemExit) as told:
        d.quietly([])
    assert str(told.value) == "the calculation stopped; nothing of the closed file is printed" and told.value.__context__ is not None and told.value.__suppress_context__

"""T4.3b, the cost rule of protocol 9.6 (experiments/llm_cost_rule.py). The counts and the hand cases are those of
docs/review_responses/T4.3b-expected.md, written before the code. Every cost here is constructed, for sums that can be
checked by hand. No test calls a model, reaches the network or reads a key."""
import json
from decimal import Decimal as D

import pytest

from experiments import llm_cost_rule as R


def costs(day, iteration, reserve="0.4"):
    return {"usd_per_day": D(day), "usd_per_iteration": D(iteration), "usd_reserve": D(reserve)}


A, B, C = costs("0.09", "0.45"), costs("0.036", "0.18"), costs("0.018", "1.00")  # C writes no policy: its 1.00 enters nothing
ATTEMPTS, GUARD, TEST, TRANSFER, CODE = "prompt attempts 0 to 8", "prompt guard", "test episodes", "transfer set", "policy-as-code"
FULL = {  # (part, arm): (episodes, calls), the table of section 1
    (ATTEMPTS, "llm-A"): (18, 3240), (GUARD, "llm-A"): (4, 720), (TEST, "llm-A"): (24, 4320), (TRANSFER, "llm-A"): (24, 4320),
    ("practice", "llm-A-practice"): (6, 1080), ("reflection", "llm-A-practice"): (0, 6),
    (TEST, "llm-A-practice"): (24, 4320), (TRANSFER, "llm-A-practice"): (24, 4320), (CODE, "pac-A"): (0, 31),
    (ATTEMPTS, "llm-B"): (18, 3240), (GUARD, "llm-B"): (4, 720), (TEST, "llm-B"): (24, 4320), (CODE, "pac-B"): (0, 31),
    (ATTEMPTS, "llm-C"): (18, 3240), (GUARD, "llm-C"): (4, 720), (TEST, "llm-C"): (24, 4320)}
CUTS = {  # what each cut changes against the step before it; None: the part is gone
    1: {(TRANSFER, "llm-A"): None, (TRANSFER, "llm-A-practice"): None},
    2: {(CODE, "pac-B"): None},
    3: {(TEST, a): (12, 2160) for a in ("llm-A", "llm-A-practice", "llm-B", "llm-C")},
    4: {(p, "llm-C"): None for p in (ATTEMPTS, GUARD, TEST)},
    5: {(ATTEMPTS, a): (9, 1620) for a in ("llm-A", "llm-B")},
    6: {(TEST, a): (6, 1080) for a in ("llm-A", "llm-A-practice", "llm-B")}}


def counted(models, step):
    rows = R.parts(models, step)
    assert len({(r["part"], r["arm"]) for r in rows}) == len(rows), "a part is counted twice"
    return {(r["part"], r["arm"]): (r["episodes"], r["calls"]) for r in rows}


# ------------------------------------------------------------------ the parts (section 1)
def test_the_full_plan_counts_every_part_of_9_6s_list_as_9_5_to_9_8_and_8_10_have_it():
    assert counted([A, B, C], 0) == FULL


@pytest.mark.parametrize("cut", CUTS)
def test_each_cut_changes_what_9_6_names_and_nothing_else(cut):
    assert counted([A, B, C], cut) == {k: v for k, v in (counted([A, B, C], cut - 1) | CUTS[cut]).items() if v}


def test_each_part_is_priced_at_its_own_models_cost_of_a_day_or_of_an_iteration():
    price = {"llm-A": "0.09", "llm-A-practice": "0.09", "pac-A": "0.45", "llm-B": "0.036", "pac-B": "0.18", "llm-C": "0.018"}
    for r in R.parts([A, B, C], 0):
        assert r["usd"] == r["calls"] * D(price[r["arm"]]), r


# ------------------------------------------------------------------ the rule (section 2)
TOTALS = {3: ["2475.99", "1698.39", "1692.81", "1187.37", "1077.21", "873.09", "639.81"],
          2: ["2326.95", "1549.35", "1543.77", "1077.21", "1077.21", "873.09", "639.81"],
          1: ["2023.29", "1245.69", "1245.69", "856.89", "856.89", "711.09", "516.69"]}


@pytest.mark.parametrize("n", TOTALS)
def test_the_total_at_every_step(n):
    p = R.project(D(600), [A, B, C][:n])
    assert p["totals_usd"] == [D(t) for t in TOTALS[n]]
    assert p["limit_usd"] == D(540)


def test_the_money_that_must_be_unspent_for_each_step_is_the_hand_cases_limit_amount():
    """What Hari needs when he weighs a higher cap (step 7): section 2's column "Unspent at which the total is the limit"."""
    needed = R.project(D(600), [A, B, C])["unspent_needed_usd"]
    assert needed == [D(x) for x in ("2751.10", "1887.10", "1880.90", "1319.30", "1196.90", "970.10", "710.90")]
    assert [R.project(x, [A, B, C])["step"] for x in needed] == list(range(7))


@pytest.mark.parametrize("n, unspent, step", [
    (3, "2751.10", 0), (3, "2751.09", 1), (3, "1887.10", 1), (3, "1887.09", 2), (3, "1880.90", 2), (3, "1880.89", 3),
    (3, "1319.30", 3), (3, "1319.29", 4), (3, "1196.90", 4), (3, "1196.89", 5), (3, "970.10", 5), (3, "970.09", 6),
    (3, "710.90", 6), (3, "710.89", 7),
    (2, "1196.90", 3), (2, "1196.89", 5), (2, "710.89", 7),  # no llm-C: cut 4 has nothing to drop
    (1, "2248.10", 0), (1, "1384.10", 1), (1, "1384.09", 3), (1, "952.10", 3), (1, "952.09", 5)])  # no pac-B either
def test_the_step_reached_at_the_limit_itself_and_one_cent_beside_it(n, unspent, step):
    p = R.project(D(unspent), [A, B, C][:n])
    assert p["step"] == step and p["cut"] == R.CUTS[step]
    kept = min(step, 6)  # a stop shows the parts of cut 6, the least that the rule can ask for
    assert p["total_usd"] == D(TOTALS[n][kept]) == sum(r["usd"] for r in p["parts"])
    assert (p["total_usd"] <= p["limit_usd"]) == (step < 7)


# ------------------------------------------------------------------ the fee on credits (section 9)
@pytest.mark.parametrize("unspent, fee, step, limit", [("633.00", "0.055", 7, "540"), ("1212.625", "0.25", 5, "873.09"), ("1212.624", "0.25", 6, None)])
def test_the_fee_on_buying_credits_comes_out_of_the_unspent_money(unspent, fee, step, limit):
    p = R.project(D(unspent), [A, B, C], D(fee))
    assert p["step"] == step and (limit is None or p["limit_usd"] == D(limit))


def test_the_money_needed_and_the_free_tenth_count_the_fee():
    p = R.project(D(1250), [costs("0.09", "0.45"), B, C], D("0.25"))  # 1,000.00 of credits: section 3's first hand case
    assert p["unspent_needed_usd"][5] == D("1212.625") and p["outages_in_the_free_tenth"][0] == 5


@pytest.mark.parametrize("bad", [D("-0.01"), D(1), D("5.5"), D("NaN"), 0.055, True, None, "0.055"])
def test_a_fee_that_is_no_share_of_at_least_0_and_below_1_is_refused(bad):
    with pytest.raises(ValueError, match="fee"):
        R.project(D(600), [A, B], bad)


# ------------------------------------------------------------------ outages (section 3)
@pytest.mark.parametrize("unspent, reserve, outages", [("1000.00", "0.40", 5), ("999.99", "0.40", 4), ("1000.00", "0.41", 4),
                                                       ("1000.00", "2.01", 0)])
def test_the_free_tenth_carries_whole_outages_of_fifty_reserves_each(unspent, reserve, outages):
    assert R.project(D(unspent), [costs("0.09", "0.45", reserve), B])["outages_in_the_free_tenth"] == [outages, int(D(unspent) // 200)]


# ------------------------------------------------------------------ refusals (section 5)
@pytest.mark.parametrize("bad", [D("-0.01"), D("NaN"), D("Infinity"), float("nan"), 0.09, True, "0.09", None])
@pytest.mark.parametrize("key", ["usd_per_day", "usd_per_iteration", "usd_reserve", "unspent"])
def test_an_amount_that_is_no_exact_finite_number_of_at_least_0_is_refused(key, bad):
    with pytest.raises(ValueError, match=key):
        R.project(bad, [A, B]) if key == "unspent" else R.project(D(600), [A, B | {key: bad}])


@pytest.mark.parametrize("unspent, models", [(D(0), [A, B]), (D(600), [A, costs("0.09", "0.45", "0")]), (D(600), []),
                                             (D(600), [A, B, C, A])])
def test_nothing_to_spend_a_reserve_of_0_and_no_or_more_than_three_models_are_refused(unspent, models):
    with pytest.raises(ValueError):
        R.project(unspent, models)


# ------------------------------------------------------------------ the run
MEASURED = {"unspent_usd": 1319.3, "fee": 0, "choices": [["m/a", "m/b", "m/c"], ["m/a", "m/b"]],
            "models": {f"m/{k}": {x: float(v) for x, v in m.items()} for k, m in zip("abc", (A, B, C), strict=True)}}
PLANNED = {"unspent_usd": 600, "fee": 0, "choices": [["m/a", "m/b"]], "prompt_bytes": 40000, "max_tokens": 16000,
           "prices": {"m/a": {"prompt": "0.000002", "completion": "0.00001"}, "m/b": {"prompt": "0.000001", "completion": "0.000005"}},
           "tokens": {"answer and notes": {"day": [25000, 3000], "iteration": [10000, 5000]}}}


@pytest.fixture
def run(tmp_path, monkeypatch):
    """main() as ./h run exec starts it, on the given input file; result.json."""
    (tmp_path / "run").mkdir()

    def go(config, mock=False):
        (tmp_path / "in.json").write_text(json.dumps(config))
        monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / "run"))
        monkeypatch.setenv("HARNESS_CONFIG", str(tmp_path / "in.json"))
        monkeypatch.setenv("HARNESS_MOCK", "1") if mock else monkeypatch.delenv("HARNESS_MOCK", raising=False)
        R.main()
        return json.loads((tmp_path / "run" / "result.json").read_text())

    go.dir = tmp_path / "run"
    return go


def test_measured_costs_give_the_step_of_each_choice_and_no_model_client_starts(run):
    out = run(MEASURED)
    assert [(p["choice"], p["step"], D(p["total_usd"])) for p in out["projections"]] == [
        (["m/a", "m/b", "m/c"], 3, D("1187.37")), (["m/a", "m/b"], 3, D("1077.21"))]
    assert set(out["metrics"].values()) == {3} and out["planning_estimate"] is False
    assert "llm" not in out and not (run.dir / "llm_calls.jsonl").exists()


def test_a_planning_estimate_is_priced_by_the_clients_own_table_cost_and_reserve_and_says_what_it_is(run):
    out = run(PLANNED, mock=True)
    [p] = out["projections"]
    assert [[float(m[k]) for k in ("usd_per_day", "usd_per_iteration", "usd_reserve")] for m in p["models"]] == [
        pytest.approx([0.08, 0.07, 0.24]), pytest.approx([0.04, 0.035, 0.12])]
    assert p["case"] == "answer and notes" and p["outages_in_the_free_tenth"] == [5, 10]
    assert out["planning_estimate"] is True and out["llm"]["mock"] is True and out["cost_usd"] == 0
    lines = [json.loads(x) for x in (run.dir / "llm_calls.jsonl").read_text().splitlines()]
    assert {(x["mock"], x["cost_source"], x["event"]) for x in lines} == {(True, "table", "ok")}
    assert {x["served_model"] for x in lines} == {x["model"] for x in lines} == {"planning/m/a", "planning/m/b"}  # no line names a model as served


def test_the_printed_money_is_rounded_up_so_that_it_is_never_too_little(run, capsys):
    run(MEASURED)
    row = next(x for x in capsys.readouterr().out.splitlines() if x.startswith("| measured | m/a + m/b + m/c | 3,"))
    assert row == "| measured | m/a + m/b + m/c | 3, P_LLM at 12 pairs | 711 | 971 | 1,320 | 2,752 | 6, 6, 6 |"  # 710.90, 970.10, 1,319.30, 2,751.10


def day_out(tokens, **more):
    return PLANNED | {"tokens": {"x": {"day": [25000, tokens], "iteration": [10000, 5000]}}} | more


@pytest.mark.parametrize("tokens, step", [(380, 5), (381, 6), (2371, 6), (2372, 7)])
def test_a_planning_estimate_gives_the_output_a_day_up_to_which_12_and_6_pairs_hold(run, capsys, tokens, step):
    [p] = run(day_out(tokens), mock=True)["projections"]
    assert p["output_tokens_a_day_up_to"] == {"12 pairs": 380, "6 pairs": 2371} and p["step"] == step
    assert capsys.readouterr().out.splitlines()[-1].endswith(" | 380 | 2,371 |")


@pytest.mark.parametrize("unspent, twelve, printed, six", [(500, None, "none", 1138), (557.75, 0, "0", 1850)])
def test_where_no_output_fits_the_program_says_none_and_where_only_silence_fits_0(run, capsys, unspent, twelve, printed, six):
    [p] = run(day_out(3000, unspent_usd=unspent), mock=True)["projections"]
    assert p["output_tokens_a_day_up_to"] == {"12 pairs": twelve, "6 pairs": six}
    assert capsys.readouterr().out.splitlines()[-1].endswith(f" | {printed} | {six:,} |")


def test_the_fee_reaches_the_projection_and_the_output_limits(run):
    [p] = run(day_out(380, unspent_usd=633, fee=0.055), mock=True)["projections"]
    assert D(p["limit_usd"]) == 540 and p["output_tokens_a_day_up_to"] == {"12 pairs": 380, "6 pairs": 2371}


@pytest.mark.parametrize("twice", [["m/a", "m/a"], ["m/a @ host/one", "m/a @ host/two"], ["m/a @ host/one", "m/b", "m/a"]])
def test_the_same_model_twice_in_one_choice_is_refused(run, twice):
    models = dict.fromkeys(twice, MEASURED["models"]["m/a"])
    with pytest.raises(ValueError, match="twice"):
        run(MEASURED | {"choices": [["m/b", "m/c"], twice], "models": MEASURED["models"] | models})


def test_a_dearer_reasoning_price_and_a_price_per_request_are_the_clients_to_apply(run):
    out = run(PLANNED | {"prices": {"m/a": {"prompt": "0.000002", "completion": "0.00001", "request": "0.01", "internal_reasoning": "0.00002"}},
                         "choices": [["m/a"]]}, mock=True)
    assert float(out["projections"][0]["models"][0]["usd_per_day"]) == pytest.approx(0.01 + 0.05 + 0.06)  # D-0226
    assert float(out["projections"][0]["models"][0]["usd_reserve"]) == pytest.approx(0.01 + 0.08 + 0.32)  # D-0227


@pytest.mark.parametrize("config, mock", [
    (MEASURED | {"mean_ns": 0.4}, False), (MEASURED | {"models": MEASURED["models"] | {"m/a": MEASURED["models"]["m/a"] | {"score": 0.4}}}, False),
    ({k: v for k, v in MEASURED.items() if k != "unspent_usd"}, False), ({k: v for k, v in PLANNED.items() if k != "fee"}, True), (PLANNED | {"score": 1}, True), (PLANNED | {"choices": [["m/x"]]}, True),
    (PLANNED | {"tokens": {"x": PLANNED["tokens"]["answer and notes"] | {"score": 1}}}, True),
    (MEASURED | {"choices": []}, False)])
def test_the_rule_reads_costs_only_and_refuses_what_it_does_not_know(run, config, mock):
    with pytest.raises((ValueError, KeyError)):
        run(config, mock)
    assert not (run.dir / "result.json").exists() or "projections" not in json.loads((run.dir / "result.json").read_text())


def test_a_planning_estimate_outside_a_mock_run_is_refused(run):
    with pytest.raises(RuntimeError, match="mock"):
        run(PLANNED)


@pytest.mark.parametrize("missing", ["HARNESS_RUN_DIR", "HARNESS_CONFIG"])
def test_it_starts_only_under_the_run_wrapper_with_an_input_file(monkeypatch, tmp_path, missing):
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    monkeypatch.setenv("HARNESS_CONFIG", str(tmp_path / "in.json"))
    monkeypatch.delenv(missing)
    with pytest.raises(SystemExit, match=missing):
        R.main()

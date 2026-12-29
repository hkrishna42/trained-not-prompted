"""T4.3b, the cost rule of protocol 9.6 (experiments/llm_cost_rule.py). The counts and the hand cases are those of
docs/review_responses/T4.3b-expected.md, written before the code. Every cost here is constructed, for sums that can be
checked by hand. No test calls a model, reaches the network or reads a key.

From "the second use" on: T4.4a, with the hand cases of docs/review_responses/T4.4a-expected.md, written before that code
too. Its call logs are constructed as well."""
import hashlib
import json
from decimal import Decimal as D
from fractions import Fraction as F

import pytest

from experiments import llm_client as L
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


# ================================================================== the second use (T4.4a)
@pytest.mark.parametrize("config, mock, result, printed", [
    (MEASURED, False, "5e8381ab29e31f0ff064bef42d3b1cc83290c9b7c6d4ac01ae9030e2e0dbf872", "aed14aca98ec77053023a6a66fc71606519978e11cbc570364e19487eae95411"),
    (PLANNED, True, "757427d3d2c539a0e67c59ef00f13080e339ef24c1830c2ba87f808807f9a967", "b0d3d965c6caef201437503c07b0d6ffd739d87dd49262b5150582b48ac68245"),
    (day_out(380, unspent_usd=633, fee=0.055), True, "ff2df02a04a2723628002570ad0e0cc98a85be318eb6acb9cc97e83ffbb4abc6",
     "2026506153b0cd5c216fa273305bf34297c94e31d32843f175ec33d3f6179aef")])
def test_the_first_mode_writes_and_prints_the_same_bytes_as_before_t4_4a(run, capsys, config, mock, result, printed):
    """Section 5: the hashes are those of the reviewed program, commit daaabd9b."""
    run(config, mock)
    assert hashlib.sha256((run.dir / "result.json").read_bytes()).hexdigest() == result
    assert hashlib.sha256(capsys.readouterr().out.encode()).hexdigest() == printed


# ------------------------------------------------------------------ the sums (section 3)
DAY = {"llm-A": D("0.09"), "llm-A-practice": D("0.12"), "llm-B": D("0.036"), "llm-C": D("0.018")}
FOUR, NO_C = list(DAY), ["llm-A", "llm-A-practice", "llm-B"]
PAC = {"pac-A": {"iterations": 31, "usd_per_iteration": D("0.45")}, "pac-B": {"iterations": 31, "usd_per_iteration": D("0.18")}}
OVER = {"llm-B": {"runs": ["R-2"], "passed_over": True}}
ENDED = OVER | {"pac-A": PAC["pac-A"]}  # step 3 has no pac-B


def stated(given, models=None):
    """The input with what it has to state since round 1: the models, T4.3's decision, and a reason for each arm that is open and not in it."""
    step, arms = given["step"], given["arms"]
    models = models or [f"constructed/{x}" for x in ("abc" if "llm-C" in arms else "ab")]
    opened = ["llm-A", "llm-A-practice", "pac-A", "llm-B", *(["pac-B"] if step < 2 else []), *(["llm-C"] if len(models) == 3 and step < 4 else [])]
    return {"models": models, "t4_3": "D-0600", "absent": {a: "constructed: it has no work left" for a in opened if a not in arms}} | given


def decision(unspent, step, arms=FOUR, fee=0, more=None):
    return R.again(stated({"before": "llm-v1", "unspent_usd": D(unspent), "fee": fee, "step": step,
                           "arms": {a: {"runs": [f"R-{a}"]} for a in arms} | (more or {})}), DAY)


def warning(before, unspent, step, last_step=None, more=None, **entries):
    """Models A and B. llm-A-practice has played nothing, so it stands at llm-A's cost."""
    arms = {"llm-A": {"runs": ["R-1"]}, "llm-B": {"runs": ["R-2"]}, "llm-A-practice": {}} | (more or {})
    given = {"before": before, "unspent_usd": D(unspent), "fee": 0, "step": step, "last_step": step if last_step is None else last_step, "arms": arms}
    return R.again(stated(given | entries), {"llm-A": D("0.09"), "llm-B": D("0.036"), "llm-A-practice": D("0.09")})


@pytest.mark.parametrize("start, arms, unspent, step, total", [
    (0, FOUR, "2275.20", 0, "2047.68"), (0, FOUR, "2275.19", 1, "1140.48"), (0, FOUR, "1267.20", 1, "1140.48"), (0, FOUR, "1267.19", 3, "570.24"),
    (0, FOUR, "633.60", 3, "570.24"), (0, FOUR, "633.59", 6, "285.12"), (0, FOUR, "316.80", 6, "285.12"), (0, FOUR, "316.79", 7, None),
    (1, FOUR, "1267.20", 1, "1140.48"), (1, FOUR, "1267.19", 3, "570.24"),
    (2, FOUR, "1267.20", 2, "1140.48"), (2, FOUR, "1267.19", 3, "570.24"),
    (3, FOUR, "633.60", 3, "570.24"), (3, FOUR, "633.59", 6, "285.12"),
    (4, NO_C, "590.40", 4, "531.36"), (4, NO_C, "590.39", 6, "265.68"),
    (5, NO_C, "590.40", 5, "531.36"), (5, NO_C, "590.39", 6, "265.68"),
    (6, NO_C, "295.20", 6, "265.68"), (6, NO_C, "295.19", 7, None)])
def test_the_second_decision_at_each_limit_and_one_cent_beside_it(start, arms, unspent, step, total):
    p = decision(unspent, start, arms)
    assert p["step"] == step and p["cut"] == R.CUTS[step] and p["go_on"] == (step < 7)
    assert p["pairs"] == {0: 24, 1: 24, 2: 24, 3: 12, 4: 12, 5: 12, 6: 6, 7: None}[step]
    if total:
        assert p["totals_usd"][step] == D(total) == sum(r["usd"] for r in p["parts"])
        assert sum(r["episodes"] for r in p["parts"] if r["part"] == TEST) == p["pairs"] * len(arms)


@pytest.mark.parametrize("start, reachable", [(0, [0, 1, 3, 6]), (1, [1, 3, 6]), (2, [2, 3, 6]), (3, [3, 6]), (4, [4, 6]), (5, [5, 6]), (6, [6])])
def test_only_cuts_1_3_and_6_are_open_and_no_step_leads_back(start, reachable):
    arms = NO_C if start >= 4 else FOUR
    p = decision("5000", start, arms)
    assert list(p["totals_usd"]) == reachable and p["step"] == start
    assert decision("0", start, arms)["step"] == 7


def test_the_transfer_set_is_in_the_sum_only_from_step_0_and_only_for_model_as_two_arms():
    def transfer(step):
        return [(r["arm"], r["episodes"], r["calls"]) for r in decision("5000", step)["parts"] if r["part"] == TRANSFER]
    assert transfer(0) == [("llm-A", 24, 4320), ("llm-A-practice", 24, 4320)] and transfer(1) == transfer(3) == []


def test_an_iteration_still_to_come_counts_at_t4_3s_cost_and_an_arm_that_is_not_run_counts_nothing():
    four = {"pac-A": {"iterations": 4, "usd_per_iteration": D("0.45")}}
    assert decision("1269.20", 1, more=four)["step"] == 1 and decision("1269.19", 1, more=four)["step"] == 3
    # without practice a pair is 25.92 and the transfer set 388.80
    without = ["llm-A", "llm-B", "llm-C"]
    assert decision("1123.20", 0, without)["step"] == 0 and decision("1123.19", 0, without)["step"] == 1


def test_the_fee_lowers_the_limit_and_raises_the_money_needed():
    p = decision("1584.00", 0, fee=D("0.25"))
    assert p["step"] == 1 and p["limit_usd"] == D("1140.48") and p["unspent_needed_usd"][1] == 1584
    assert decision("1583.99", 0, fee=D("0.25"))["step"] == 3


@pytest.mark.parametrize("unspent", ["0", "-100.00"])
def test_a_cap_that_is_used_up_or_overdrawn_gives_cut_7(unspent):
    assert decision(unspent, 3)["step"] == 7


@pytest.mark.parametrize("unspent, step, total", [
    ("2535.10", 0, "2281.59"), ("2535.09", 1, "1503.99"), ("1671.10", 1, "1503.99"), ("1671.09", 3, "1037.43"), ("1152.70", 3, "1037.43"),
    ("1152.69", 6, "804.15"), ("893.50", 6, "804.15"), ("893.49", 7, None)])
def test_before_round_1_at_each_limit_and_one_cent_beside_it(unspent, step, total):
    p = warning(1, unspent, 0, more=PAC)
    assert p["step"] == step and p["tell_hari"] == (step != 0) and p["go_on"] == (step < 7) and p["attempts"] == (8 if step < 7 else 7)
    assert total is None or p["totals_usd"][step] == D(total) == sum(r["usd"] for r in p["parts"])


def test_before_round_1_every_part_of_the_work_still_to_do_is_there_once():
    rows = warning(1, "5000", 0, more=PAC)["parts"]
    assert len(rows) == 13 and {(r["part"], r["arm"]): (r["episodes"], r["calls"]) for r in rows} == {
        ("prompt attempts", "llm-A"): (16, 2880), (GUARD, "llm-A"): (4, 720), (TEST, "llm-A"): (24, 4320), (TRANSFER, "llm-A"): (24, 4320),
        ("prompt attempts", "llm-B"): (16, 2880), (GUARD, "llm-B"): (4, 720), (TEST, "llm-B"): (24, 4320),
        ("practice", "llm-A-practice"): (6, 1080), ("reflection", "llm-A-practice"): (0, 6),
        (TEST, "llm-A-practice"): (24, 4320), (TRANSFER, "llm-A-practice"): (24, 4320), (CODE, "pac-A"): (0, 31), (CODE, "pac-B"): (0, 31)}


@pytest.mark.parametrize("unspent, attempts", [
    ("893.49", 7), ("843.10", 7), ("843.09", 6), ("792.70", 6), ("792.69", 5), ("742.30", 5), ("742.29", 4), ("691.90", 4), ("691.89", 3),
    ("641.50", 3), ("641.49", 2), ("591.10", 2), ("591.09", 1), ("540.70", 1), ("540.69", 0), ("490.30", 0), ("490.29", 0), ("0", 0)])
def test_at_cut_7_the_largest_number_of_attempts_that_fits_with_6_pairs(unspent, attempts):
    p = warning(1, unspent, 0, more=PAC)
    assert (p["step"], p["attempts"], p["go_on"]) == (7, attempts, False)


@pytest.mark.parametrize("unspent, last_step, declined_at, step, attempts, tell, go_on", [
    ("959.30", 3, None, 3, 8, False, True), ("959.29", 3, None, 6, 8, True, True), ("700.10", 3, None, 6, 8, True, True),
    ("700.09", 3, None, 7, 7, True, False), ("664.10", 3, None, 7, 7, True, False), ("664.09", 3, None, 7, 6, True, False),
    ("592.10", 3, None, 7, 5, True, False), ("556.10", 3, None, 7, 4, True, False), ("520.10", 3, None, 7, 3, True, False),
    ("520.09", 3, None, 7, 2, True, False), ("0", 3, None, 7, 2, True, False),
    ("592.10", 7, 5, 7, 5, False, True), ("592.10", 7, 4, 7, 5, False, True), ("592.10", 7, 6, 7, 5, True, False),
    ("592.10", 7, None, 7, 5, True, False),                      # he has not decided yet, so the stop stands
    ("520.09", 7, 2, 7, 2, False, False), ("520.10", 7, 3, 7, 3, False, True),
    ("700.10", 7, 5, 6, 8, True, True), ("959.30", 6, None, 3, 8, True, True)])
def test_before_round_3_the_warning_says_when_the_step_changes_and_when_to_stop(unspent, last_step, declined_at, step, attempts, tell, go_on):
    """B's loop has ended. READING S5: a change against the calculation before this one, in either direction."""
    p = warning(3, unspent, 3, last_step, more=ENDED, **({} if declined_at is None else {"declined_at": declined_at}))
    assert (p["step"], p["attempts"], p["tell_hari"], p["go_on"]) == (step, attempts, tell, go_on)


def test_a_model_whose_loop_has_ended_keeps_its_guard_in_the_sum():
    """READING S4."""
    rows = {(r["part"], r["arm"]): r["episodes"] for r in warning(3, "959.30", 3, more=ENDED)["parts"]}
    assert ("prompt attempts", "llm-B") not in rows and rows[GUARD, "llm-B"] == 4 and rows["prompt attempts", "llm-A"] == 12


@pytest.mark.parametrize("before, unspent, step", [("guards", "727.80", 3), ("guards", "727.79", 6), ("guards", "468.60", 6), ("guards", "468.59", 7),
                                                   ("practice", "627.00", 3), ("practice", "626.99", 6), ("practice", "367.80", 6), ("practice", "367.79", 7)])
def test_before_the_guards_and_before_practice_at_each_limit(before, unspent, step):
    p = warning(before, unspent, 3)
    assert (p["step"], p["tell_hari"], p["go_on"], p["attempts"]) == (step, step != 3, step < 7, None)


def test_a_model_without_a_kept_attempt_has_no_guard_to_come():
    assert warning("guards", "699.00", 3, more=OVER)["step"] == 3 and warning("guards", "698.99", 3, more=OVER)["step"] == 6


@pytest.mark.parametrize("unspent, step", [("944.90", 5), ("944.89", 6), ("685.70", 6), ("685.69", 7)])
def test_an_attempt_has_the_episodes_that_t4_3s_step_left_it_whatever_step_is_reached(unspent, step):
    """READING S6: one from step 5 on, else two, also where cut 6 is reached."""
    p = warning(1, unspent, 5, more={"pac-A": PAC["pac-A"]})
    assert p["step"] == step and {r["episodes"] for r in p["parts"] if r["part"] == "prompt attempts"} == {8}
    assert {r["episodes"] for r in warning(1, "887.30", 3, more={"pac-A": PAC["pac-A"]})["parts"] if r["part"] == "prompt attempts"} == {16}


def test_a_mean_that_no_decimal_holds_does_not_tip_the_limit():
    given = stated({"before": "llm-v1", "fee": 0, "step": 1, "arms": {"llm-A": {"runs": ["R-1"]}}})
    assert R.again(given | {"unspent_usd": D("80.00")}, {"llm-A": F(1, 60)})["step"] == 1
    assert R.again(given | {"unspent_usd": D("79.99")}, {"llm-A": F(1, 60)})["step"] == 3


@pytest.mark.parametrize("wrong, says", [
    ({"unspent_usd": D("NaN")}, "unspent"), ({"unspent_usd": D("Infinity")}, "unspent"), ({"unspent_usd": True}, "unspent"), ({"unspent_usd": "600"}, "unspent"),
    ({"fee": D("5.5")}, "fee"), ({"fee": D("-0.01")}, "fee"), ({"step": 7}, "step"), ({"step": -1}, "step"), ({"step": True}, "step"), ({"step": D("3.0")}, "step"),
    ({"before": 0}, "before"), ({"before": 9}, "before"), ({"before": True}, "before"), ({"before": "round 3"}, "before"),
    ({"last_step": 1}, "last_step"), ({"last_step": 4}, "last_step"), ({"last_step": 8}, "last_step"), ({"last_step": D("3.0")}, "last_step"),
    ({"declined_at": 8, "last_step": 7}, "declined_at"), ({"declined_at": -1, "last_step": 7}, "declined_at"), ({"declined_at": True, "last_step": 7}, "declined_at"),
    ({"declined_at": 5}, "declined_at"),                         # he can decline only what a calculation at cut 7 asked of him
    ({"before": "guards", "declined_at": 5, "last_step": 7}, "exactly"), ({"before": "llm-v1"}, "exactly"), ({"score": D("0.4")}, "exactly"), ({"arms": {}}, "no arm")])
def test_an_entry_that_the_second_use_does_not_know_or_that_cannot_be_is_refused(wrong, says):
    given = stated({"before": 3, "unspent_usd": D(600), "fee": 0, "step": 3, "last_step": 3, "arms": {"llm-A": {"runs": ["R-1"]}}})
    assert R.again(given, DAY)["step"] in (3, 6, 7)
    with pytest.raises(ValueError, match=says):
        R.again(given | wrong, DAY)


@pytest.mark.parametrize("before, step, arms, says", [
    ("llm-v1", 4, {"llm-C": {"runs": ["R-3"]}}, "llm-C"), ("llm-v1", 2, {"pac-B": PAC["pac-B"]}, "pac-B"), (1, 6, {"pac-B": PAC["pac-B"]}, "pac-B"),
    (1, 3, {"ppo": {"runs": ["R-3"]}}, "ppo"), (1, 3, {"llm-A": {}}, "exactly"), (1, 3, {"llm-A": {"runs": []}}, "names no run"),
    (1, 3, {"llm-A": {"runs": ["R-1"], "score": 1}}, "exactly"), (1, 3, {"llm-A-practice": {"runs": ["R-3"]}}, "exactly"),
    ("llm-v1", 3, {"llm-A-practice": {}}, "exactly"), ("llm-v1", 3, {"llm-A": {"runs": ["R-1"], "passed_over": True}}, "exactly"),
    ("practice", 3, {"llm-A": {"runs": ["R-1"], "passed_over": True}}, "exactly"), (1, 3, {"llm-A": {"runs": ["R-1"], "passed_over": 1}}, "passed_over"),
    (1, 3, {"pac-A": {"iterations": 32, "usd_per_iteration": D(1)}}, "iterations"), (1, 3, {"pac-A": {"iterations": True, "usd_per_iteration": D(1)}}, "iterations"),
    (1, 3, {"pac-A": {"iterations": 4, "usd_per_iteration": D(-1)}}, "usd_per_iteration"),
    (1, 3, {"pac-A": {"iterations": 4, "usd_per_iteration": D("NaN")}}, "usd_per_iteration"), (1, 3, {"pac-A": {"iterations": 4}}, "exactly")])
def test_an_arm_that_the_step_has_cut_or_that_states_something_else_is_refused(before, step, arms, says):
    given = {"before": before, "unspent_usd": D(600), "fee": 0, "step": step, "arms": {"llm-A": {"runs": ["R-1"]}} | arms}
    with pytest.raises(ValueError, match=says):
        R.again(stated(given | ({} if before == "llm-v1" else {"last_step": step})), DAY)


# ------------------------------------------------------------------ the cost of a day, from call logs (section 4)
SET = {"model": "constructed/a", "max_tokens": 16000}


def line(run, call, day, usd, *, world="w1", seed=1030, days=180, attempt=1, model="constructed/a", **more):
    """One line of a constructed call log, with the client's keys."""
    asked = f"{world}/{seed}/{day}"
    return dict.fromkeys(L.KEYS) | {
        "run_id": run, "mock": False, "call": call, "attempt": attempt, "context": {"purpose": "daily", "world_id": world, "seed": seed, "day": day, "days": days},
        "model": model, "request": SET | {"model": model}, "reserve_usd": 0.36, "prompt_sha256": f"prompt {asked}", "reply_sha256": f"reply {asked}", "event": "ok", "counted_as": "ok", "served_mismatch": False,
        "charged_usd": usd, "cost_usd": usd} | more


def booked(day):
    return 0.06 if day % 2 == 0 else 0.12                        # 0.09 in the mean


def played(run, first=1, days=range(180), usd=booked, **more):
    return [line(run, first + i, day, usd(day), **more) for i, day in enumerate(days)]


def mean(found):
    return {k: found[k] for k in ("usd_per_day", "from", "episodes", "days")}


def from_file(lines):
    return [x | {"charged_usd": 0.0, "cost_usd": 0.0, "run_charged_usd": 0.0} for x in lines]


def write(folder, logs):
    for run, lines in logs.items():
        (folder / run).mkdir(exist_ok=True)
        (folder / run / "llm_calls.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))


@pytest.fixture
def cost(tmp_path):
    """The cost of a day from these logs, {run: lines}, written beside each other. inputs: the runs that --inputs names."""
    def go(logs, runs, inputs=None, **more):
        write(tmp_path, logs)
        return R.day_cost(runs, R.logs(tmp_path, list(logs) if inputs is None else inputs), **more)
    return go


GUARD_RUN = played("R-1") + played("R-1", 181, world="w2")
FAILED = [line("R-1", 281 + i, 100 + i, 0.36, world="w2", attempt=k, event="transport", counted_as="transport" if k == 2 else None)
          for i in range(19) for k in (1, 2)]                    # days 100 to 118 of the second episode: an outage (10.4)
BROKEN = GUARD_RUN[:280] + FAILED
FURTHER = from_file(GUARD_RUN[:280]) + played("R-2", 300, range(100, 180), world="w2")


def test_the_mean_is_what_was_booked_over_the_number_of_days(cost):
    assert mean(cost({"R-1": GUARD_RUN}, ["R-1"])) == {"usd_per_day": D("0.09"), "from": "guard", "episodes": 2, "days": 360}


def test_a_day_with_a_second_try_is_one_day_and_both_tries_count(cost):
    tries = [line("R-1", 6, 5, 0.36, event="transport", counted_as=None), GUARD_RUN[5] | {"attempt": 2}]
    assert mean(cost({"R-1": GUARD_RUN[:5] + tries + GUARD_RUN[6:]}, ["R-1"])) == {"usd_per_day": D("0.091"), "from": "guard", "episodes": 2, "days": 360}


def test_a_day_from_file_costs_what_the_run_that_asked_booked_for_it(cost):
    """Section 4, cases 3 and 4. READING S1 (D-0551): the 13.68 for the 19 days that were asked again is not in the mean (5.5)."""
    assert mean(cost({"R-1": BROKEN, "R-2": FURTHER}, ["R-2"])) == {"usd_per_day": D("0.09"), "from": "guard", "episodes": 2, "days": 360}


def test_days_from_the_files_of_two_runs_are_priced_where_each_was_booked(cost):
    second_run = from_file(GUARD_RUN[:50]) + played("R-2", 51, range(50, 100))
    third_run = from_file(second_run) + played("R-3", 101, range(100, 180)) + played("R-3", 181, world="w2")
    assert cost({"R-1": GUARD_RUN[:50], "R-2": second_run, "R-3": third_run}, ["R-3"])["usd_per_day"] == D("0.09")


def test_a_paid_call_that_stands_in_two_named_logs_counts_once(cost):
    stop = line("R-1", 281, 100, 0.0, world="w2", event="budget_stop", counted_as=None)
    assert mean(cost({"R-1": GUARD_RUN[:280] + [stop], "R-2": FURTHER}, ["R-1", "R-2"])) == {"usd_per_day": D("0.09"), "from": "guard", "episodes": 2, "days": 360}


def test_two_calls_for_one_day_are_refused(cost):
    with pytest.raises(ValueError, match="day 100 of w2/1030"):
        cost({"R-1": BROKEN, "R-2": FURTHER}, ["R-1", "R-2"])


def test_two_versions_on_the_same_worlds_are_refused(cost):
    with pytest.raises(ValueError, match="day 0 of w1/1030"):
        cost({"R-1": GUARD_RUN, "R-9": played("R-9")}, ["R-1", "R-9"])


def practice(run):
    lines = []
    for e in range(6):
        lines += played(run, len(lines) + 1, usd=lambda day: 0.12, world=f"p{e}", seed=1020)
        at = {"purpose": "reflection", "world_id": f"p{e}", "seed": 1020, "day": 180, "days": 180}  # only its purpose tells it from a day
        lines.append(line(run, len(lines) + 1, 0, 1.00, context=at, request=SET | {"max_tokens": 4000}))
    return lines


def test_a_reflection_is_no_day_of_the_practice_arm(cost):
    assert mean(cost({"R-1": practice("R-1")}, ["R-1"])) == {"usd_per_day": D("0.12"), "from": "practice", "episodes": 6, "days": 1080}


def test_t4_3s_episode_of_30_days_gives_the_cost_of_a_model_without_a_version(cost):
    lines = [line("R-1", d + 1, d, booked(d), seed=7, days=30) for d in range(30)]
    assert mean(cost({"R-1": lines}, ["R-1"])) == {"usd_per_day": D("0.09"), "from": "30-day episode", "episodes": 1, "days": 30}


def test_the_evaluators_episodes_are_told_from_the_guards_by_their_seed(cost):
    assert cost({"R-1": played("R-1", seed=1000)}, ["R-1"])["from"] == "evaluator"


OUT = [{"episode": "w2/1030", "decision": "D-0601"}]


@pytest.mark.parametrize("days, usd, gone", [(40, 5.0, 200), (180, 0.27, D("48.60"))])
def test_an_episode_that_10_4_leaves_out_is_out_of_the_mean_and_named_with_its_cost(cost, days, usd, gone):
    """Round 1, case 4: broken off, and whole."""
    found = cost({"R-1": played("R-1") + played("R-1", 181, range(days), usd=lambda day: usd, world="w2")}, ["R-1"], left_out=OUT)
    assert mean(found) == {"usd_per_day": D("0.09"), "from": "guard", "episodes": 1, "days": 180}
    assert found["left_out"] == [OUT[0] | {"days": days, "usd": gone}] and found["asked_again_usd"] == 0


def test_the_largest_reserve_of_the_arms_calls_is_the_one_that_counts(cost):
    assert cost({"R-1": GUARD_RUN[:5] + [GUARD_RUN[5] | {"reserve_usd": 0.5}] + GUARD_RUN[6:]}, ["R-1"])["reserve_usd"] == D("0.5")


@pytest.mark.parametrize("wrong, says", [({"served_mismatch": True}, "another name"), ({"request": SET | {"max_tokens": 1}}, "two settings"), ({"call": 999}, "two calls")])
def test_an_episode_that_is_left_out_is_checked_like_the_others(cost, wrong, says):
    lines = GUARD_RUN + ([line("R-1", 999, 0, 0.06, world="w2")] if "call" in wrong else [])
    lines[200] = lines[200] | {k: v for k, v in wrong.items() if k != "call"}
    with pytest.raises(ValueError, match=says):
        cost({"R-1": lines}, ["R-1"], left_out=OUT)


def test_a_dear_whole_episode_counts_unless_the_input_names_it(cost):
    assert cost({"R-1": played("R-1") + played("R-1", 181, usd=lambda day: 0.27, world="w2")}, ["R-1"])["usd_per_day"] == D("0.18")


def test_a_left_out_episode_with_days_from_file_costs_what_was_booked_for_them(cost):
    further = from_file(GUARD_RUN[:280]) + played("R-2", 300, range(100, 180), world="w2")
    assert cost({"R-1": GUARD_RUN[:280], "R-2": further}, ["R-2"], left_out=OUT)["left_out"] == [OUT[0] | {"days": 180, "usd": D("16.20")}]


@pytest.mark.parametrize("left_out, says", [
    ("w2/1030", "left_out"), (["w2/1030"], "left_out"), ([], "left_out"), ({"episode": "w2/1030", "decision": "D-0601"}, "left_out"),
    ([{"episode": "w2/1030"}], "left_out"), ([OUT[0] | {"decision": "10.4 says so"}], "left_out"), ([OUT[0] | {"decision": 601}], "left_out"),
    ([OUT[0] | {"decision": "D-0601 or so"}], "left_out"), ([OUT[0] | {"decision": "D-"}], "left_out"),
    ([OUT[0] | {"why": "dear"}], "left_out"), ([OUT[0] | {"episode": ["w2/1030"]}], "left_out"), (OUT * 2, "left_out"),
    ([OUT[0] | {"episode": "w3/1030"}], "w3/1030 is in no log"), ([OUT[0] | {"episode": "w2/103"}], "w2/103 is in no log")])
def test_what_left_out_cannot_say_is_refused(lab, left_out, says):
    with pytest.raises(ValueError, match=says):
        lab(second(arms={"llm-A": {"runs": ["R-1"], "left_out": left_out}}))
    assert not (lab.dir / "result.json").exists()


@pytest.mark.parametrize("seed, days", [(1000, 180), (7, 30), (1030, 30)])
def test_only_a_pair_of_the_guard_or_a_practice_episode_can_be_left_out(cost, seed, days):
    """10.4: an attempt at a prompt whose request is itself the cause is a crash, and stays in the mean."""
    more = [line("R-1", 181 + day, day, 0.09, world="w2", seed=seed, days=days) for day in range(days)]
    with pytest.raises(ValueError, match="10.4 leaves out"):
        cost({"R-1": played("R-1", seed=seed) + more}, ["R-1"], left_out=[OUT[0] | {"episode": f"w2/{seed}"}])


def test_a_practice_episode_can_be_left_out(cost):
    found = cost({"R-1": practice("R-1")}, ["R-1"], left_out=[OUT[0] | {"episode": "p0/1020"}])
    assert found["episodes"] == 5 and found["left_out"][0]["usd"] == D("21.60")


def test_what_was_booked_for_calls_that_were_asked_again_stands_beside_the_mean(cost):
    """Round 1, case 2: 38 tries at 0.36, and in a chain of three runs those of the first and of the second."""
    assert cost({"R-1": BROKEN, "R-2": FURTHER}, ["R-2"])["asked_again_usd"] == D("13.68")
    assert cost({"R-1": GUARD_RUN}, ["R-1"])["asked_again_usd"] == 0 == cost({"R-1": practice("R-1")}, ["R-1"])["asked_again_usd"]
    first = GUARD_RUN[:50] + [line("R-1", 51, 50, 0.36, event="transport", counted_as=None)]
    second_run = from_file(GUARD_RUN[:50]) + played("R-2", 51, range(50, 100)) + [line("R-2", 101, 100, 0.72, event="transport", counted_as=None)]
    third_run = from_file(second_run[:100]) + played("R-3", 101, range(100, 180))
    found = cost({"R-1": first, "R-2": second_run, "R-3": third_run}, ["R-3"])
    assert found["usd_per_day"] == D("0.09") and found["asked_again_usd"] == D("1.08")


@pytest.mark.parametrize("lines, says", [
    (GUARD_RUN[:359], "w2/1030 lacks a day"), (GUARD_RUN[1:], "w1/1030 lacks a day"), ([], "no day"),
    (GUARD_RUN[:359] + [GUARD_RUN[359] | {"counted_as": None}], "w2/1030 lacks a day"),
    (GUARD_RUN[:359] + [GUARD_RUN[359] | {"served_mismatch": True}], "another name"),
    (GUARD_RUN[:359] + [GUARD_RUN[359] | {"request": SET | {"max_tokens": 32000}}], "two settings"),
    (GUARD_RUN[:359] + [GUARD_RUN[359] | {"model": "constructed/b"}], "two models"),
    (GUARD_RUN[:180] + played("R-1", 181, world="w2", seed=1000), "evaluator.*guard"),
    (played("R-1", seed=0), "seed 0"), ([line("R-1", d + 1, d, 0.09, days=60) for d in range(60)], "60 days"),
    ([x | {"mock": True} for x in GUARD_RUN], "mock"), ([x | {"charged_usd": None} for x in GUARD_RUN], "booked"),
    ([x | {"charged_usd": -0.01} for x in GUARD_RUN], "booked"), ([x | {"charged_usd": float("nan")} for x in GUARD_RUN], "booked")])
def test_a_log_that_does_not_give_the_cost_of_whole_episodes_of_one_version_is_refused(cost, monkeypatch, lines, says):
    monkeypatch.delenv("HARNESS_MOCK", raising=False)
    with pytest.raises(ValueError, match=says):
        cost({"R-1": lines}, ["R-1"])


@pytest.mark.parametrize("asker, says", [
    (None, "R-1 is not among"), (BROKEN[1:], "R-1 has no such call"), ([BROKEN[0] | {"reply_sha256": "another"}, *BROKEN[1:]], "R-1 has no such call"),
    ([BROKEN[0] | {"prompt_sha256": "another"}, *BROKEN[1:]], "R-1 has no such call")])
def test_a_line_from_file_that_the_run_it_names_does_not_have_is_refused(cost, asker, says):
    with pytest.raises(ValueError, match=says):
        cost({"R-2": FURTHER} | ({"R-1": asker} if asker else {}), ["R-2"])


def test_a_run_that_is_not_among_the_inputs_is_refused(cost):
    with pytest.raises(ValueError, match="R-1 is not among"):
        cost({"R-1": GUARD_RUN}, ["R-1"], inputs=["R-2"])


def test_the_clients_own_logs_of_an_outage_and_of_the_further_run_give_the_cost(tmp_path, monkeypatch):
    """Lines as the client writes them and as on_file() hands them on (10.4), none of this file's making. The model is the double."""
    monkeypatch.setenv("HARNESS_MOCK", "1")

    def play(run, script, kept, days):
        monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / run))
        monkeypatch.setenv("HARNESS_RUN_ID", run)
        write(tmp_path, {run: [x for call in kept for x in call]})
        c = L.Client("constructed/a", provider="none", prices={"prompt": 0, "completion": 0, "request": 0.36}, cap_usd=1000, max_tokens=10,
                     send=L.Scripted(script), sleep=lambda s: None)
        c.resume(kept)
        for day in range(days):
            c.call([{"role": "user", "content": f"day {day}"}], context={"purpose": "daily", "world_id": "w1", "seed": 7, "day": day, "days": 30})
        return [json.loads(x) for x in (tmp_path / run / "llm_calls.jsonl").read_text().splitlines()]

    def replies(days):
        return [L.response("{}", model="constructed/a", provider="none", cost=booked(day)) for day in days]

    broken = play("R-1", replies(range(20)) + [L.TransportError("constructed outage", sent=True)] * 4, [], 22)
    play("R-2", replies(range(20, 30)), L.on_file(iter(broken)), 30)
    assert mean(R.day_cost(["R-2"], R.logs(tmp_path, ["R-1", "R-2"]))) == {"usd_per_day": D("0.09"), "from": "30-day episode", "episodes": 1, "days": 30}


# ------------------------------------------------------------------ the run
def second(before="llm-v1", unspent=590.4, step=4, arms=None, **more):
    all_arms = {"llm-A": {"runs": ["R-1"]}, "llm-B": {"runs": ["R-2"]}, "llm-A-practice": {"runs": ["R-3"]}}
    return stated({"before": before, "unspent_usd": unspent, "fee": 0, "step": step, "arms": all_arms | (arms or {})} | more)


@pytest.fixture
def lab(run, monkeypatch):
    """The three arms' logs beside the run's folder, and other files of those runs, which nobody may open."""
    monkeypatch.setenv("HARNESS_INPUTS", "R-1,R-2,R-3")
    write(run.dir.parent, {"R-1": GUARD_RUN, "R-2": played("R-2", usd=lambda day: 0.036, seed=1000, model="constructed/b"), "R-3": practice("R-3")})
    for name in ("R-1", "R-2", "R-3"):
        for closed in ("result.json", "episodes.jsonl", "stdout.log"):
            (run.dir.parent / name / closed).write_text("a score stands here")
            (run.dir.parent / name / closed).chmod(0)
    return run


@pytest.mark.parametrize("unspent, step, pairs", [(590.4, 4, 12), (590.39, 6, 6), (295.2, 6, 6), (295.19, 7, None)])
def test_the_second_decision_from_the_logs_to_the_step(lab, capsys, unspent, step, pairs):
    out = lab(second(unspent=unspent))
    assert out["metrics"] == {"step": step, "pairs": pairs} and out["second_use"]["go_on"] == (step < 7)
    assert {a: (D(c["usd_per_day"]), c["from"], c["episodes"]) for a, c in out["second_use"]["costs"].items()} == {
        "llm-A": (D("0.09"), "guard", 2), "llm-B": (D("0.036"), "evaluator", 1), "llm-A-practice": (D("0.12"), "practice", 6)}
    said = capsys.readouterr().out
    assert "| llm-B | constructed/b | R-2 | 0.036000 | evaluator | 1 of 2 | 180 | 0 days, 0.00 | 0.00 |" in said and R.CUTS[step] in said
    assert ("Nothing more is spent" in said) == (step == 7)


def test_it_opens_no_file_of_a_run_but_the_call_log(lab):
    with pytest.raises(PermissionError):                         # so this test would notice
        (lab.dir.parent / "R-1" / "result.json").read_text()
    assert lab(second())["metrics"]["step"] == 4


def test_the_warning_prices_practice_at_its_models_cost_and_says_what_changed(lab, capsys):
    """READING S7."""
    out = lab(second("guards", 727.79, 3, {"llm-A-practice": {}}, last_step=3))
    assert out["metrics"] == {"step": 6} and out["second_use"]["tell_hari"] is True and out["second_use"]["go_on"] is True
    assert D(out["second_use"]["costs"]["llm-A-practice"]["usd_per_day"]) == D("0.09")
    assert "Tell Hari before this work starts: the step that would be reached is 6, and was 3." in capsys.readouterr().out


def test_practice_needs_its_model_in_the_input_before_it_has_played(lab):
    given = second(1, 600, 3, last_step=3)
    given = stated({k: v for k, v in given.items() if k != "absent"} | {"arms": {"llm-B": {"runs": ["R-2"]}, "llm-A-practice": {}}})
    with pytest.raises(ValueError, match="llm-A-practice"):
        lab(given)


def test_before_a_round_the_number_of_attempts_is_among_the_metrics_and_printed(lab, capsys):
    pac = {a: {"iterations": 31, "usd_per_iteration": float(PAC[a]["usd_per_iteration"])} for a in PAC}
    out = lab(second(1, 742.3, 0, {"llm-A-practice": {}} | pac, last_step=0))
    assert out["metrics"] == {"step": 7, "attempts": 5} and out["second_use"]["go_on"] is False
    said = capsys.readouterr().out
    assert "Nothing more is spent" in said and "5 attempts" in said


@pytest.mark.parametrize("arm, lines, says", [
    ("llm-A", practice("R-4"), "practice"), ("llm-A-practice", played("R-4"), "guard"), ("llm-A-practice", played("R-4", seed=1000), "evaluator")])
def test_at_the_second_decision_a_cost_from_another_source_than_9_6_names_is_refused(lab, monkeypatch, arm, lines, says):
    monkeypatch.setenv("HARNESS_INPUTS", "R-1,R-2,R-3,R-4")
    write(lab.dir.parent, {"R-4": lines})
    with pytest.raises(ValueError, match=f"{arm}'s cost cannot come from {says}"):
        lab(second(arms={arm: {"runs": ["R-4"]}}))


def test_the_input_names_the_episode_that_10_4_leaves_out(lab):
    write(lab.dir.parent, {"R-1": played("R-1") + played("R-1", 181, range(40), usd=lambda day: 5.0, world="w2")})
    with pytest.raises(ValueError, match="w2/1030 lacks a day"):
        lab(second())
    out = lab(second(arms={"llm-A": {"runs": ["R-1"], "left_out": OUT}}))
    assert out["metrics"]["step"] == 4 and out["second_use"]["costs"]["llm-A"]["episodes"] == 1


def test_t4_3s_cost_is_open_to_the_warning_and_closed_to_the_second_decision(lab):
    write(lab.dir.parent, {"R-2": [line("R-2", d + 1, d, 0.036, seed=7, days=30, model="constructed/b") for d in range(30)]})
    assert lab(second("guards", 727.8, 3, {"llm-A-practice": {}}, last_step=3))["metrics"]["step"] == 3
    with pytest.raises(ValueError, match="llm-B's cost"):
        lab(second())


@pytest.mark.parametrize("more", [{"score": 0.4}, {"prices": {}}, {"choices": []}, {"last_step": 4}])
def test_the_second_use_refuses_what_it_does_not_know_and_writes_nothing(lab, more):
    with pytest.raises(ValueError, match="exactly"):
        lab(second() | more)
    assert not (lab.dir / "result.json").exists()


# ------------------------------------------------------------------ what the input states is seen or refused (round 1, section 9)
def test_an_arm_that_is_open_and_not_in_the_input_needs_a_reason(lab, capsys):
    """Case 1: a forgotten llm-B moves step 3 to step 1."""
    whole = second(unspent=1008, step=1)
    assert lab(whole)["metrics"] == {"step": 3, "pairs": 12}
    arms = {a: x for a, x in whole["arms"].items() if a != "llm-B"}
    (lab.dir / "result.json").unlink()
    with pytest.raises(ValueError, match="llm-B is open"):
        lab(whole | {"arms": arms})
    assert not (lab.dir / "result.json").exists()
    capsys.readouterr()
    out = lab(whole | {"arms": arms, "absent": whole["absent"] | {"llm-B": "D-0602: not run"}})
    assert out["metrics"] == {"step": 1, "pairs": 24} and out["second_use"]["input"]["absent"]["llm-B"] == "D-0602: not run"
    assert "llm-B is not in the sum: D-0602: not run" in capsys.readouterr().out


@pytest.mark.parametrize("step, models, opened", [
    (0, 3, "llm-A llm-A-practice llm-B llm-C pac-A pac-B"), (1, 3, "llm-A llm-A-practice llm-B llm-C pac-A pac-B"), (2, 3, "llm-A llm-A-practice llm-B llm-C pac-A"),
    (3, 3, "llm-A llm-A-practice llm-B llm-C pac-A"), (4, 3, "llm-A llm-A-practice llm-B pac-A"), (0, 2, "llm-A llm-A-practice llm-B pac-A pac-B"),
    (0, 1, "llm-A llm-A-practice pac-A"), (6, 2, "llm-A llm-A-practice llm-B pac-A")])
def test_the_arms_that_need_a_reason_are_those_open_at_t4_3s_step(step, models, opened):
    opened = opened.split()
    given = {"before": "llm-v1", "unspent_usd": D(600), "fee": 0, "step": step, "models": [f"constructed/{x}" for x in "abc"[:models]], "t4_3": "D-0600",
             "arms": {"llm-A": {"runs": ["R-1"]}}, "absent": {a: "constructed" for a in opened if a != "llm-A"}}
    R.check(given)
    for arm in opened[1:]:
        with pytest.raises(ValueError, match=f"{arm} is open"):
            R.check(given | {"absent": {a: x for a, x in given["absent"].items() if a != arm}})
    for arm in {"llm-B", "llm-C", "pac-B", "ppo"} - set(opened):
        with pytest.raises(ValueError, match=arm):
            R.check(given | {"absent": given["absent"] | {arm: "constructed"}})
        with pytest.raises(ValueError, match=f"{arm} is no arm"):
            R.check(given | {"arms": given["arms"] | {arm: {"runs": ["R-9"]}}})


@pytest.mark.parametrize("wrong, says", [
    ({"models": {}}, "models"), ({"models": []}, "models"), ({"models": "constructed/a"}, "models"), ({"models": ["constructed/a", "constructed/a"]}, "models"),
    ({"models": ["constructed/a", ""]}, "models"), ({"models": ["constructed/a", 2]}, "models"), ({"models": [f"constructed/{x}" for x in "abcd"]}, "models"),
    ({"t4_3": "T4.3"}, "t4_3"), ({"t4_3": None}, "t4_3"), ({"t4_3": "D-0600 or so"}, "t4_3"), ({"t4_3": "see D-0600"}, "t4_3"), ({"absent": ["pac-A"]}, "absent"), ({"absent": {"pac-A": " "}}, "absent"), ({"absent": {"pac-A": True}}, "absent"),
    ({"absent": {"pac-A": "constructed", "llm-B": "constructed"}}, "llm-B")])
def test_a_statement_that_cannot_be_one_is_refused(lab, wrong, says):
    with pytest.raises(ValueError, match=says):
        lab(second() | wrong)
    assert not (lab.dir / "result.json").exists()


@pytest.mark.parametrize("missing", ["models", "t4_3", "absent"])
def test_what_the_input_has_to_state_cannot_be_left_away(lab, missing):
    with pytest.raises(ValueError, match="exactly"):
        lab({k: v for k, v in second().items() if k != missing})


@pytest.mark.parametrize("arms, says", [
    ({"llm-B": {"runs": ["R-1"]}}, "R-1 is named twice"), ({"llm-A-practice": {"runs": ["R-1"]}}, "R-1 is named twice"),
    ({"llm-A": {"runs": ["R-1", "R-1"]}}, "R-1 is named twice"), ({"llm-A": {"runs": "R-1"}}, "list"), ({"llm-A": {"runs": [1]}}, "list")])
def test_a_run_gives_the_cost_of_one_arm_and_once(lab, arms, says):
    with pytest.raises(ValueError, match=says):
        lab(second(arms=arms))


@pytest.mark.parametrize("arm, name, lines", [
    ("llm-A", "R-1", played("R-1", model="constructed/b")), ("llm-B", "R-2", played("R-2")),
    ("llm-A-practice", "R-3", [x | {"model": "constructed/b"} for x in practice("R-3")])])
def test_a_log_of_another_model_than_the_arms_is_refused(lab, arm, name, lines):
    write(lab.dir.parent, {name: lines})
    with pytest.raises(ValueError, match=f"{arm}'s model is .*{name}"):
        lab(second())
    assert not (lab.dir / "result.json").exists()


def test_everything_that_the_input_states_is_printed_and_in_the_result(lab, capsys, monkeypatch):
    monkeypatch.setenv("HARNESS_INPUTS", "R-1,R-2,R-4,R-5")
    write(lab.dir.parent, {"R-1": played("R-1") + played("R-1", 181, usd=lambda day: 0.27, world="w2"),
                           "R-4": played("R-4", usd=lambda day: 0.05, model="constructed/b")})
    (lab.dir.parent / "R-5").mkdir()                             # a run that called no model
    given = second(3, 1959.3, 3, {"llm-A": {"runs": ["R-1"], "left_out": OUT}, "llm-B": {"runs": ["R-2"], "passed_over": True}, "llm-A-practice": {},
                                  "pac-A": {"iterations": 12, "usd_per_iteration": 0.45}}, last_step=7, declined_at=5, fee=0.055,
                   models=["constructed/a", "constructed/b", "constructed/c"], absent={"llm-C": "D-0603: not run"})
    out = lab(given)["second_use"]
    assert json.loads(json.dumps(out["input"]), parse_float=str) == json.loads(json.dumps(given), parse_float=str)
    assert out["inputs_not_in_the_sum"] == {"R-4": {"models": ["constructed/b"], "from": ["guard"], "booked_usd": "9"}, "R-5": None}
    assert out["costs"]["llm-A"]["runs"] == ["R-1"] and out["costs"]["llm-B"]["model"] == "constructed/b"
    said = capsys.readouterr().out
    for words in ("before round 3", "T4.3's step 3 (D-0600)", "1,959.30 USD unspent", "fee 0.055", "models, A first: constructed/a, constructed/b, constructed/c", "step 7 in the calculation before", "declined at 5 attempts",
                  "| llm-A | constructed/a | R-1 | 0.090000 | guard | 1 of 2 | 180 | 0 days, 0.00 | 0.00 |",
                  "| llm-B | constructed/b | R-2 | 0.036000 | evaluator | 1 of 2 | 180 | 0 days, 0.00 | 0.00 |",
                  "| llm-A-practice | constructed/a | at llm-A's cost |", "llm-B is passed over", "pac-A: 12 iterations at 0.45 USD each",
                  "llm-A leaves out w2/1030: 180 days, 48.60 USD, D-0601", "llm-C is not in the sum: D-0603: not run",
                  "R-4 gave nothing to the sum: constructed/b, guard, 9.00 USD", "R-5 gave nothing to the sum: no call log"):
        assert words in said, words
    assert len(said.splitlines()) < 60


def test_an_outage_is_seen_beside_the_mean_with_the_number_that_the_free_tenth_holds(lab, capsys, monkeypatch):
    """Cases 2 and 3: 13.68 booked, and 59.04 / 18.00."""
    write(lab.dir.parent, {"R-0": [x | {"run_id": "R-0"} for x in BROKEN], "R-1": [x | {"run_id": "R-0"} for x in FURTHER[:280]] + [
        x | {"run_id": "R-1"} for x in FURTHER[280:]]})
    monkeypatch.setenv("HARNESS_INPUTS", "R-0,R-1,R-2,R-3")
    out = lab(second())["second_use"]
    assert D(out["costs"]["llm-A"]["asked_again_usd"]) == D("13.68") and out["costs"]["llm-A"]["outages_in_the_free_tenth"] == 3
    assert "| llm-A | constructed/a | R-1 | 0.090000 | guard | 2 of 2 | 360 | 0 days, 0.00 | 13.68 | 3 |" in (said := capsys.readouterr().out)
    assert "complete only if every run of each arm is among the inputs. Runs named: llm-A 2, llm-B 1, llm-A-practice 1." in said
    assert out["inputs_not_in_the_sum"] == {}                    # R-0 gave the price of 280 days


@pytest.mark.parametrize("start, unspent, step, tell", [
    (1, 1180.8, 1, False), (1, 1180.79, 3, True), (4, 590.4, 4, False), (4, 590.39, 6, True), (4, 295.19, 7, True)])
def test_at_the_second_decision_hari_is_told_when_the_step_falls(lab, capsys, start, unspent, step, tell):
    """Case 6: he may raise the cap in place of the cut (9.6)."""
    out = lab(second(unspent=unspent, step=start))
    assert out["metrics"]["step"] == step and out["second_use"]["tell_hari"] is tell
    assert (f"Tell Hari: the step was {start} at T4.3's decision and is {step} now" in (said := capsys.readouterr().out)) is tell
    assert ("He may raise the cap in place of the cut" in said) is tell


def test_a_fall_to_step_1_cuts_no_pair_and_hari_is_told():
    p = decision("2275.19", 0)
    assert (p["step"], p["pairs"], p["tell_hari"]) == (1, 24, True) and decision("2275.20", 0)["tell_hari"] is False


# ------------------------------------------------------------------ round 2 (section 10)
STANDING = GUARD_RUN[:280] + FAILED[:36] + played("R-1", 299, range(118, 180), world="w2")


def test_fallback_days_that_stand_are_in_the_mean_and_shown_beside_it(cost):
    """The hand case, in the run that asked and from its file; a left-out episode has none."""
    for found in (cost({"R-1": STANDING}, ["R-1"]), cost({"R-1": STANDING, "R-2": from_file(STANDING)}, ["R-2"])):
        assert (found["usd_per_day"], found["fallback_days"], found["fallback_usd"], found["asked_again_usd"]) == (D("0.1215"), 18, D("12.96"), 0)
    assert cost({"R-1": BROKEN, "R-2": FURTHER}, ["R-2"])["fallback_days"] == 0
    assert cost({"R-1": STANDING}, ["R-1"], left_out=OUT)["fallback_days"] == 0 == cost({"R-1": STANDING}, ["R-1"], left_out=OUT)["fallback_usd"]


def test_the_fallback_days_are_printed(lab, capsys):
    write(lab.dir.parent, {"R-1": STANDING})
    lab(second())
    assert "| llm-A | constructed/a | R-1 | 0.121500 | guard | 2 of 2 | 360 | 18 days, 12.96 | 0.00 |" in capsys.readouterr().out


@pytest.mark.parametrize("step, expected", [(4, 2), (5, 1), (6, 1)])
def test_the_episodes_behind_a_mean_stand_beside_the_number_expected_and_fewer_stops_nothing(lab, capsys, step, expected):
    write(lab.dir.parent, {"R-1": played("R-1"), "R-3": practice("R-3")[:181 * 4]})
    out = lab(second(step=step, unspent=5000))
    assert out["metrics"]["step"] == step
    assert {a: (c["episodes"], c["expected_episodes"]) for a, c in out["second_use"]["costs"].items()} == {
        "llm-A": (1, 2), "llm-B": (1, expected), "llm-A-practice": (4, 6)}
    said = capsys.readouterr().out
    assert "| guard | 1 of 2 |" in said and f"| evaluator | 1 of {expected} |" in said and "| practice | 4 of 6 |" in said


def test_an_arm_at_the_evaluators_cost_is_said_to_have_played_no_guard(lab, capsys):
    lab(second())
    said = capsys.readouterr().out
    assert "llm-B stands at the evaluator's cost: by the input no guard was played" in said and said.count("no guard was played") == 1


def test_the_call_parameters_of_the_log_are_shown(lab, capsys):
    asked = {"model": "constructed/b", "max_tokens": 9000, "temperature": 0.2, "provider": {"order": ["constructed host"]}}
    write(lab.dir.parent, {"R-2": played("R-2", usd=lambda day: 0.036, seed=1000, model="constructed/b", request=asked)})
    out = lab(second())["second_use"]["costs"]
    assert json.loads(json.dumps(out["llm-B"]["request"]).replace('"0.2"', "0.2")) == asked
    assert "llm-B was called with max_tokens 9000, temperature 0.2\n" in capsys.readouterr().out

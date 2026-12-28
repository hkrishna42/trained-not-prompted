"""Deliberate breaks for the realism report of T2.10a. Not a test module: pytest does not collect it. Run it under ./h run exec,
from a checkout whose code and tests are committed:

    uv run --locked --no-editable --group figures python analysis/tests/breaks_t210a.py [--jobs N]

Each break takes one point of docs/review_responses/T2.10a-definitions.md out of analysis/realism, in a clone of the last commit,
and names the tests that must turn red. The runner is T2.4a's (tests/calibration/breaks_t24a.py): a break is caught when all of
its tests pass on the unchanged clone and fail on the break. $HARNESS_RUN_DIR/result.json lists every break.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "tests" / "calibration"))
import breaks_t24a as runner

C, S, P, N, G = "compare.py", "sides.py", "report.py", "rates.py", "figure.py"
ROWS = "test_every_row_by_the_second_implementation"
LOOKS = "test_the_verdict_on_zero_days_has_two_looks"
VALUES = "test_the_held_out_side_has_the_simulators_values"
WORLDS = "test_other_worlds_are_refused"
TOGETHER = "test_input_that_does_not_belong_together"
COUNT = "test_a_count_of_other_code_is_refused"
EACH = "test_each_difference_has_the_margin_of_its_own_distances"
FARTHEST = "test_the_largest_of_several_differences_and_the_one_that_reaches_farthest"

BREAKS = [  # (section, point, file, old, new, tests that must turn red)
    ("1.1", "the zero share thins every count", C, "(1 - self.pi[mine]) * on\n", "1.0 * on\n", ["test_the_count_curve_is_the_negative_binomials"]),
    ("1.2", "the elasticity is b_hat, not beta_tilde", S, 'x["b_hat"] for x in items], n)', '-x["beta_tilde"] for x in items], n)', [VALUES]),
    ("1.2", "the swap turns about the reference price", S, "eta - f.elasticity[s.data.item][:, None] * s.data.q", "eta", [VALUES]),
    ("1.2", "k is held between the bounds", S, "np.clip(k_hat, fit.K_MIN, fit.K_MAX)[:, None]", "k_hat[:, None]", ["test_k_is_held_between_the_bounds"]),
    ("1.2", "both codes hold env_spec's bounds", S, "not check or all(x == BOUNDS", "not check or any(x == BOUNDS", ["test_the_bounds_on_k"]),
    ("1.2", "the zero share goes into the side", S, "pi[mine] = expit(logit_pi)", "pi[mine] = 0.0", ["test_a_zero_share_goes_into_the_side"]),
    ("1.2", "the selection fit ends where the window begins", S, "dept, spec, sales.last_fit)", "dept, spec, sales.last_fit - 7)", ["test_the_held_out_side_is_t24s_selection_fit"]),
    ("1.2", "it has T2.4's score", P, 'abs(held.score - theirs["selected"]["score"]) <= SAME_SCORE', "True", [TOGETHER]),
    ("1.2", "the lift ends at the cap", C, "np.minimum(math.log(self.cap), -self.b * self.q)", "-self.b * self.q", [ROWS]),
    ("1.2", "in-sample a row is never like the data", P, '"unlike" if b["verdict"] == "unlike" else NO_FLAG', 'b["verdict"]', ["test_every_comparison_set_beforehand_is_in_the_closed_files"]),
    ("1.4", "a price that cannot be charged counts on neither side", C, "r.listed[:, window] & s.inside[:, window]", "r.listed[:, window]", ["test_days_at_a_price_that_the_simulator_cannot_charge_count_on_neither_side"]),
    ("1.4", "in-sample that is asked around the list price", S, "rules.chargeable(cents, list_cents))", "np.ones(cents.shape, dtype=bool))", ["test_a_world_with_draws_and_another_list_price"]),
    ("1.4", "each side loses its own long runs", C, "in_long_runs(zero * r.listed[:, -zero.shape[1]:], r.run)[:, window]", "r.suspect[:, window].astype(float)", [ROWS, "test_expected_counts_against_the_simulators_own_draws"]),
    ("1.4", "the runs that hold a day are apart", C, "whole * (1 - before[j, :days - n + 1])", "whole", ["test_the_chance_of_a_long_run_by_enumeration"]),
    ("1.4", "a run is suspect from seven days on", C, "np.maximum(7, np.ceil", "np.maximum(6, np.ceil", ["test_sure_days_give_the_suspect_days_of_the_fit"]),
    ("1.4", "an unlisted day ends a run", C, "zero * r.listed[:, -zero.shape[1]:]", "zero", [ROWS]),
    ("1.4", "the run length comes from the fitted days", S, "listed & (np.arange(days) < sales.last_fit)", "listed", ["test_the_scored_days_are_those_of_t24s_holdout"]),
    ("1.5", "protocol 7.3's seed", C, "20_000, 20261223", "20_000, 20261224", ["test_the_resamples_are_protocol_7_3s"]),
    ("1.5", "a distance lies between two curves", C, "np.abs(difference(w @ sums) - estimate)", "np.abs(np.abs(difference(w @ sums)) - np.abs(estimate))", ["test_the_margin_is_the_distance_between_two_curves"]),
    ("1.5", "the interval's margin covers all differences at once", C, "far.max(axis=1))", "far[:, 0])", [EACH, ROWS]),
    ("1.5", "and those of every block", C, "np.maximum(largest_distance, far.max(axis=1))", "far.max(axis=1)", [EACH, "test_daily_sales_do_not_depend_on_how_many_counts_are_worked_out_at_a_time"]),
    ("1.5", "95% of the distances", C, "-(-19 * len(distances) // 20) - 1", "-(-9 * len(distances) // 10) - 1", ["test_the_margin"]),
    ("1.5", "95% of the price factors", C, "len(drawn) // 20", "len(drawn) // 10", ["test_the_margin_needs_no_fit_of_each_resample"]),
    ("1.5", "the factor for few units", C, "point * math.sqrt(n / (n - 1)) * student.ppf(0.975, n - 1) / norm.ppf(0.975)", "point", ["test_the_margin"]),
    ("1.5", "a resample that gives nothing is infinitely far", C, "np.where(np.isnan(far), math.inf, far)", "np.nan_to_num(far)", ["test_a_resample_that_gives_nothing_is_infinitely_far"]),
    ("1.5", "for prices the larger of two margins", C, "f, max(by_week, by_item), PRICE_LIMITS, none=1.0)\n        return {**interval(f, max(by_week, by_item))", "f, by_week, PRICE_LIMITS, none=1.0)\n        return {**interval(f, by_week)", ["test_one_lasting_move_of_one_item_counts_once"]),
    ("1.6", "unlike goes by the estimate, not by the whole interval", C, "if there and not limits[0] <= estimate <= limits[1]:", "if low > limits[1] or high < limits[0]:", ["test_the_three_verdicts"]),
    ("1.6", "unlike leaves out no difference", C, "if there and not limits[0]", "if not limits[0]", ["test_the_three_verdicts", "test_the_verdict_on_a_price_factor"]),
    ("1.6", "within the limit goes by the whole interval", C, "limits[0] < low and high < limits[1]", "limits[0] < estimate < limits[1]", ["test_the_three_verdicts"]),
    ("1.6", "each difference has a margin of its own", C, "own.append(margin(far, n))", "own.append(np.full(len(gap), margin(far.max(axis=1), n)))", [EACH, ROWS]),
    ("1.6", "the farthest reach decides, not the interval", C, 'if verdict != "unlike":', "if False:", [FARTHEST, "test_a_right_simulator_whose_interval_passes_the_limit_by_the_second_implementation"]),
    ("1.6", "unlike stays the interval's", C, 'if verdict != "unlike":', "if True:", [FARTHEST, "test_a_margin_for_each_moves_a_row_in_one_direction_only"]),
    ("1.6", "a smaller difference may reach farthest", C, "(np.abs(gaps) + own).argmax()", "np.abs(gaps).argmax()", [FARTHEST, "test_a_margin_for_each_moves_a_row_in_one_direction_only"]),
    ("1.6", "a reach of the limit is not inside it", C, "abs(reach) < limit", "abs(reach) <= limit", [FARTHEST]),
    ("1.6", "the reach has its difference's sign", C, "np.copysign(own[far], gaps[far])", "own[far]", [FARTHEST]),
    ("1.6", "the farthest reach stands in the row's words", P, 'if "farthest" in x:\n        out.append(', "if False:\n        out.append(", ["test_the_farthest_reach_in_words", "test_what_a_verdict_adds"]),
    ("1.6", "and in the table", P, 'if "farthest" in x:\n        out |= ', "if False:\n        out |= ", ["test_the_farthest_reach_stands_beside_the_interval"]),
    ("1.6", "not on the in-sample side", P, '"shown_by", "farthest", "farthest_at")', '"shown_by")', ["test_the_farthest_reach_stands_beside_the_interval"]),
    ("1.6", "one fault can show in several rows", P, "return [*out, SAME_COUNTS]", "return out", ["test_the_opening_sentence"]),
    ("1.6", "that stands in git too", P, 'return [SAME_COUNTS,\n            "The comparisons', 'return ["The comparisons', ["test_what_stands_beside_the_comparisons"]),
    ("1.6", "u + a + c = n", P, "{len(unlike) + len(within) + len(unsettled)} comparisons", "{len(rows)} comparisons", ["test_the_opening_sentence"]),
    ("2.1", "days with a sale only", C, "1 - self.seen.zero, 1 - self.sim.zero)", "np.ones(self.seen.zero.shape), np.ones(self.sim.zero.shape))", [ROWS]),
    ("2.1", "every count up to the largest recorded one", C, "top = recorded.shape[1]", "top = min(recorded.shape[1], 32)", ["test_daily_sales_do_not_depend_on_how_many_counts_are_worked_out_at_a_time"]),
    ("2.1", "counts begin at 1", C, '"farthest_at": row["farthest_at"] + 1', '"farthest_at": row["farthest_at"]', [ROWS]),
    ("2.2", "over all days only too many count", C, "too_many = more - wide > 0", "too_many = abs(more) - wide > 0", [LOOKS]),
    ("2.2", "too many over all days is unlike", C, "if too_many and more > limit:", "if False:", [LOOKS, "test_a_surplus_of_zero_days_among_slow_sellers_needs_the_second_look"]),
    ("2.2", "within the limit over all days too", C, 'elif verdict == "within the limit" and more + wide >= limit:', "elif False:", [LOOKS]),
    ("2.2", "a limit of at least 1 point", C, "max(0.01, min(", "max(0.0, min(", ["test_the_limit_for_zero_days"]),
    ("2.2", "and of at most 5", C, "min(0.05, max(", "min(0.25, max(", ["test_the_limit_for_zero_days"]),
    ("2.2", "the recorded share sets it", C, "zero_limit(t[0] / t[1])", "zero_limit(t[2] / t[3])", ["test_which_side_sets_a_limit"]),
    ("2.3", "the count's sentence stands with the weekday rows", P, 'if name == "weekdays" and a["verdict"]', 'if name == "high_days" and a["verdict"]', ["test_the_weekday_rows_say_how_often_a_right_simulator_was_confirmed"]),
    ("2.3", "with the count of these rows alone", P, "e = ends(weekday_rows(lines))", "e = ends(lines)", ["test_the_sentence_with_the_weekday_rows"]),
    ("2.3", "a right simulator that was called unlike is not left out", P, 'if unlike == ["0"] else', "if True else", ["test_the_sentence_with_the_weekday_rows", "test_the_weekday_rows_say_how_often_a_right_simulator_was_confirmed"]),
    ("2.3", "event days are left out", C, ".sum(axis=0) * ~self.r.event)", ".sum(axis=0))", ["test_event_days_are_left_out_of_the_weekdays_alone", ROWS]),
    ("2.3", "over the average of the seven means", C, "mean / mean.mean(axis=-1, keepdims=True)", "mean / (t[..., :7].sum(axis=-1, keepdims=True) / t[..., 7:14].sum(axis=-1, keepdims=True))", [ROWS]),
    ("2.4", "the data's suspect days are out of M", C, "self.on[mine] * (1 - self.seen.suspect[mine])", "self.on[mine] * 1.0", [ROWS]),
    ("2.4", "a free level for each item-store", C, "self.y.sum(axis=1) * (e * self.v).sum(axis=1) / e.sum(axis=1))", "self.y.sum() * (e * self.v).sum(axis=1) / e.sum())", ["test_a_wrong_level_is_no_price_response"]),
    ("2.4", "no difference is a factor of 1", C, "PRICE_LIMITS, none=1.0)", "PRICE_LIMITS)", ["test_a_right_simulator_and_five_wrong_ones"]),
    ("2.4", "five items with a move", C, "if len(items) < FEW:", "if len(items) < 1:", ["test_a_row_needs_five_items_and_for_prices_five_with_a_move"]),
    ("2.4", "`weak` elasticities are drawn too", S, '("data", "weak")', '("data",)', ["test_the_groups"]),
    ("2.4", "an interval that holds 0 and 1 says so", P, "if low <= 0 and high >= 1:", "if low <= 0:", ["test_what_prices_say"]),
    ("2.5", "the count that 95% do not exceed", C, "HIGH = 0.95 ", "HIGH = 0.90 ", [ROWS, "test_the_limits_are_the_definitions"]),
    ("2.5", "a high day lies above it", C, "(self.y > c)", "(self.y >= c)", [ROWS, "test_expected_counts_against_the_simulators_own_draws"]),
    ("2.5", "half of the simulated share sets the limit", C, "limit = float(t[2] / t[3] / 2)", "limit = float(t[0] / t[1] / 2)", ["test_which_side_sets_a_limit"]),
    ("2.5", "which way the tail errs", P, '"The simulator\'s tail is too light, which makes the store easier for every arm." if x["estimate"] < 0', '"The simulator\'s tail is too light, which makes the store easier for every arm." if x["estimate"] > 0', ["test_what_high_days_say"]),

    ("4", "a mark fails below 1 in 1,000", N, 'binom.sf(c - 1, n, target["at_most"]) < chance', 'binom.sf(c, n, target["at_most"]) < chance', ["test_the_marks_fail_on_counts_less_likely_than_one_in_a_thousand"]),
    ("4", "a mark is missed from its count on", N, 'x["count"] >= c if "at_most" in t else x["count"] <= c', 'x["count"] > c if "at_most" in t else x["count"] < c', ["test_a_mark_is_missed_from_its_count_on"]),
    ("4", "at least 100 sets", N, 'if judge and x["sets"] >= config["least_sets"]:', 'if judge and x["sets"] > 0:', ["test_a_row_is_judged_over_the_sets_that_have_a_result_if_they_are_enough"]),
    ("4", "any row at all counts over every set", N, 'x |= {"sets": len(mine), "unlike"', 'x |= {"sets": sum(map(bool, mine)), "unlike"', ["test_a_set_without_a_fit_has_no_result_and_is_named"]),
    ("4", "the fault of the limit has the true values", "rates.json", '"simulator": "the limit", "values": "true"', '"simulator": "the limit", "values": "fitted"', ["test_a_mark_is_missed_from_its_count_on"]),
    ("4", "at an edge the right simulator has the edge", N, 'right=side({i: own[i]["b_hat"] for i in items}, share)', "right=side({i: -beta[i] for i in items}, share)", ["test_the_right_simulator_departs_from_the_sales_only_by_its_own_rules"]),
    ("4", "in a stockout nothing sells", N, "np.where(empty, 1.0, share) if empty.any() else share", "share", ["test_the_truth_is_the_generators"]),
    ("4", "2.2's faults go by the recorded limit", N, "seen = compare.Recorded(m.record)\n    window", "seen = compare.Simulated(m.record, m.data)\n    window", ["test_a_fault_of_the_zero_days_is_sized_by_the_limit_that_the_report_will_use"]),
    ("4", "moved all the way the weekdays come late, not early", N, "effects[dept_of[i]][weekday - 1]", "effects[dept_of[i]][(weekday + 1) % 7]", ["test_moved_all_the_way_the_weekday_effects_come_a_day_late"]),
    ("4", "no fault without a judged row", N, "        if none := sorted(", "        if False and sorted(", ["test_it_stops_before_the_first_fit_if_a_fault_has_no_row"]),
    ("4", "the config is committed first", N, "recovery.last_commit(CONFIG)", '""', ["test_an_uncommitted_config_is_refused"]),
    ("4", "the code is hashed before it runs", N, '"config": config_file, "code": code,', '"config": config_file, "code": sides.code_version(),', ["test_the_code_is_hashed_before_it_runs"]),
    ("4", "development judges nothing", N, "judge=a.development is None)", "judge=True)", ["test_development_judges_nothing_and_uses_its_own_seeds"]),
    ("4", "only the whole count", P, 'need(x["count"] == rates.WHOLE', "need(True", [COUNT]),
    ("4", "made with these comparisons", P, 'need(x["code"]["realism"][name] == ', "need(True or ", [COUNT]),
    ("4", "how often a right simulator was within the limit", P, '("right", "within the limit", "fewest")', '("right", "count", "fewest")', ["test_what_the_count_says", "test_each_row_says_how_often_its_verdict_was_right"]),
    ("4", "a row that was not tested stays out of the ranges", P, 'r["mark"] in ("holds", "missed") and', 'r["mark"] and', ["test_what_the_count_says", "test_the_sentence_with_the_weekday_rows"]),
    ("4", "a missed mark is named", P, 'for mark in ("missed", "not tested"))', 'for mark in ("nothing", "not tested"))', ["test_what_the_count_says"]),
    ("4", "the slowest group's tail where some kinds of set test it", P, "if none and tested:", "if False:", ["test_what_the_count_says_when_nothing_is_missed", "test_what_the_count_says_of_the_slowest_groups_tail"]),
    ("4", "and no word of it where all do", P, "    elif none:", "    else:", ["test_what_the_count_says_of_the_slowest_groups_tail"]),

    ("5", "five items", C, "FEW = 5 ", "FEW = 4 ", ["test_a_row_needs_five_items_and_for_prices_five_with_a_move", "test_the_limits_are_the_definitions"]),
    ("5", "the curves stop at 99%", P, "SHOWN = 0.99 ", "SHOWN = 0.999 ", ["test_the_curves_stop_where_99_percent_of_the_selling_days_end"]),
    ("5", "no volume group in git", P, 'OPEN = ("weekdays",)', 'OPEN = ("weekdays", "zero_days")', ["test_what_stands_in_git"]),
    ("5", "the caption says what panel (c)'s intervals cover", P, "The intervals cover all seven at once. ", "", ["test_the_figure_is_drawn_from_the_closed_file"]),
    ("5", "the caption asks git", P, "return code == 0", "return True", ["test_the_caption_says_whether_the_definitions_came_first"]),
    ("5", "a repeat of the fit is not the first one", P, 'fits[0]["run_id"], fits[0]["commit"]', 'fits[-1]["run_id"], fits[-1]["commit"]', ["test_a_repeat_of_the_fit_is_not_the_first_one"]),
    ("5", "both programs stop at an old simulator", S, "need(not stale,", "need(True,", ["test_an_old_simulator_in_the_environment_stops_both_programs"]),
    ("5", "the paper's own report is an official run", P, 'in ("analysis", "official")', '== "analysis"', ["test_a_run_of_another_kind_or_without_its_inputs"]),
    ("5", "the runs stand among the inputs", P, 'need(Path(folder).name in os.environ.get("HARNESS_INPUTS", "").split(",")', "need(True", ["test_a_run_of_another_kind_or_without_its_inputs"]),
    ("5", "the reads are the ones that were asked for", S, "need(made == want", "need(True", ["test_a_read_that_was_not_asked_for_stops_the_program"]),
    ("5", "the files that T2.4 hashed", P, 'need(all(theirs["inputs"]["sha256"].get(name) == h for name, h in hashes.items())', "need(True", [TOGETHER]),
    ("5", "the worlds of this fit", S, 'need(index["inputs"]["params"] == fit.sha256(parameters)', "need(True", [WORLDS]),
    ("5", "no file of a sealed world", S, 'e["path"].startswith("open/dev/") and ', "", [WORLDS]),
    ("5", "the file that the index names", S, ' and fit.sha256(path) == e["sha256"]', "", [WORLDS]),
    ("5", "nothing in the figure is smoothed", G, 'drawstyle="steps-post", ', "", ["test_the_curves_are_the_files"]),
    ("5", "the figure shades the limits", G, '2 * a["limit"], color=GRID', 'a["limit"], color=GRID', ["test_the_limits_are_shaded"]),
    ("5", "a figure of simulated sales says so", G, 'if data["data_origin"] == "simulated":', "if False:", ["test_a_figure_from_simulated_sales_says_so_itself"]),
]

if __name__ == "__main__":
    runner.CODE, runner.TESTS, runner.BREAKS = "analysis/realism", "analysis/tests", BREAKS
    runner.main(sys.argv[1:])

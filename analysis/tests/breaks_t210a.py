"""Deliberate breaks for the realism report of T2.10a. Not a test module: pytest does not collect it. Run it under ./h run exec,
from a checkout whose code and tests are committed:

    env PYTHONPYCACHEPREFIX=<a new, empty folder> uv run --locked --no-editable --group figures python analysis/tests/breaks_t210a.py [--jobs N]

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
TABLE = "test_the_table_and_the_claims_are_the_open_rows"
OPENING = "test_the_opening_sentences"
OPEN = "test_which_rows_are_open"
APART = "test_nothing_comes_out_by_subtraction"
COUNTS = "test_the_printed_counts_by_hand"
LINK = "test_the_link_between_weeks_by_hand"
WORLDS_TAIL = "test_high_days_of_a_world_by_the_second_implementation"
SAYS = "test_what_the_count_says"
RIGHT = "test_each_row_says_how_often_its_verdict_was_right"
WEEKDAYS = "test_the_sentence_with_the_weekday_rows"
LEDGER = "test_a_folder_that_is_not_the_ledgers_run_is_refused"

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
    ("1.2", "in-sample a row is never like the data", P, '"unlike" if b["verdict"] == "unlike" else NO_FLAG', 'b["verdict"]', ["test_every_comparison_set_beforehand_is_in_the_report"]),
    ("1.4", "a price that cannot be charged counts on neither side", C, "r.listed[:, window] & s.inside[:, window]", "r.listed[:, window]", ["test_days_at_a_price_that_the_simulator_cannot_charge_count_on_neither_side"]),
    ("1.4", "in-sample that is asked around the list price", S, "rules.chargeable(cents, list_cents))", "np.ones(cents.shape, dtype=bool))", ["test_a_world_with_draws_and_another_list_price"]),
    ("1.4", "each side loses its own long runs", C, "in_long_runs(zero * r.listed[:, -zero.shape[1]:], r.run)[:, window]", "r.suspect[:, window].astype(float)", [ROWS, "test_expected_counts_against_the_simulators_own_draws"]),
    ("1.4", "the runs that hold a day are apart", C, "whole * (1 - before[j, :days - n + 1])", "whole", ["test_the_chance_of_a_long_run_by_enumeration"]),
    ("1.4", "a run is suspect from seven days on", C, "np.maximum(7, np.ceil", "np.maximum(6, np.ceil", ["test_sure_days_give_the_suspect_days_of_the_fit"]),
    ("1.4", "an unlisted day ends a run", C, "zero * r.listed[:, -zero.shape[1]:]", "zero", [ROWS]),
    ("1.4", "the run length comes from the fitted days", S, "listed & (np.arange(days) < sales.last_fit)", "listed", ["test_the_scored_days_are_those_of_t24s_holdout"]),
    ("1.4", "a day counts on both sides or on neither", S, "inside=np.hstack([s.inside[:, :-days], both])", "inside=np.hstack([s.inside[:, :-days], s.inside[:, -days:]])", ["test_a_day_counts_on_both_sides_or_on_neither", "test_both_sides_have_the_same_recorded_figures"]),
    ("1.4", "in the count too", N, "ours, right = sides.same_days(fitted.side, m.right, days)", "ours, right = fitted.side, m.right", ["test_the_sets_own_list_price_takes_no_day_away"]),
    ("1.4", "an item without a day that counts stands behind nothing", C, "r.item[mine][pair.on[mine].any(axis=1)]", "r.item[mine]", ["test_an_item_without_a_day_that_counts_stands_behind_no_row"]),
    ("1.4", "what the narrower days do is worked out", P, "wider = compare.compare(record, held.side, by_selection)", "wider = found", ["test_the_closed_rows_are_those_of_the_comparisons"]),
    ("1.4", "the program stops at two recorded sides", P, 'need(a["comparison"] == "prices" or of(a) == of(b), ', "need(True, ", ["test_two_recorded_sides_stop_the_program", "test_in_every_comparison_but_the_prices"]),
    ("1.5", "protocol 7.3's seed", C, "20_000, 20261223", "20_000, 20261224", ["test_the_resamples_are_protocol_7_3s"]),
    ("1.5", "a distance lies between two curves", C, "np.abs(difference(w @ sums) - estimate)", "np.abs(np.abs(difference(w @ sums)) - np.abs(estimate))", ["test_the_margin_is_the_distance_between_two_curves"]),
    ("1.5", "the interval's margin covers all differences at once", C, "far.max(axis=1))", "far[:, 0])", [EACH, ROWS]),
    ("1.5", "and those of every block", C, "np.maximum(largest_distance, far.max(axis=1))", "far.max(axis=1)", [EACH, "test_daily_sales_do_not_depend_on_how_many_counts_are_worked_out_at_a_time"]),
    ("1.5", "95% of the distances", C, "-(-19 * len(distances) // 20) - 1", "-(-9 * len(distances) // 10) - 1", ["test_the_margin"]),
    ("1.5", "95% of the price factors", C, "len(drawn) // 20", "len(drawn) // 10", ["test_the_margin_needs_no_fit_of_each_resample"]),
    ("1.5", "the factor for few units", C, "point * math.sqrt(n / (n - 1)) * student.ppf(0.975, n - 1) / norm.ppf(0.975)", "point", ["test_the_margin"]),
    ("1.5", "a resample that gives nothing is infinitely far", C, "np.where(np.isnan(far), math.inf, far)", "np.nan_to_num(far)", ["test_a_resample_that_gives_nothing_is_infinitely_far"]),
    ("1.5", "for prices the larger of two margins", C, "f, max(by_week, by_item), PRICE_LIMITS, none=1.0)\n        return {**interval(f, max(by_week, by_item))", "f, by_week, PRICE_LIMITS, none=1.0)\n        return {**interval(f, by_week)", ["test_one_lasting_move_of_one_item_counts_once"]),
    ("1.5", "the link leaves out one week at a time", C, "without = difference(sums.sum(axis=0) - sums)[:, at]", "without = difference(sums)[:, at]", [LINK]),
    ("1.5", "it is from one week to the next", C, "float(gap[1:] @ gap[:-1])", "float(gap[2:] @ gap[:-2])", [LINK]),
    ("1.5", "about the values' own mean", C, "gap = without - without.mean()", "gap = without - difference(sums.sum(axis=0))[at]", [LINK]),
    ("1.5", "of the row's largest difference", C, 'row |= link(sums, gap, row["at"])', "row |= link(sums, gap)", [ROWS]),
    ("1.5", "zero days go by the larger of two links", C, '"link_between_weeks": max((x[', '"link_between_weeks": min((x[', ["test_zero_days_go_by_the_larger_link"]),
    ("1.5", "above 0.4 the weeks hang together", C, "LINKED = 0.4 ", "LINKED = 0.5 ", ["test_the_limits_are_the_definitions", "test_a_row_whose_weeks_hang_together_says_so_last"]),
    ("1.5", "the row says so", P, "if compare.linked(a):", "if False:", ["test_a_row_whose_weeks_hang_together_says_so_last"]),
    ("1.5", "more than a quarter of the rows bring a later count", P, "4 * above > len(have)", "4 * above >= len(have)", ["test_when_a_later_count_is_due"]),
    ("1.5", "closed rows are among them", P, "links_of(found), theirs", 'links_of([r for r in found if not why_closed(r["comparison"], r)]), theirs', ["test_at_the_real_thresholds_a_set_of_25_items_prints_no_row_by_volume_group"]),
    ("1.5", "their number is said", P, "{said_of_links(links)}", "", ["test_the_sentences_on_the_interval"]),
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
    ("1.6", "and in the table", P, 'if "farthest" in x:\n        out |= ', "if False:\n        out |= ", [TABLE]),
    ("1.6", "not on the in-sample side", P, '"shown_by", "farthest", "farthest_at", "link_between_weeks", "without_each_week")', '"shown_by")', ["test_the_closed_rows_are_those_of_the_comparisons"]),
    ("1.6", "one fault can show in several rows", P, "return [*out, SAME_COUNTS]", "return out", [OPENING]),
    ("1.6", "that stands in git too", P, 'return [SAME_COUNTS,\n            "The comparisons', 'return ["The comparisons', ["test_what_stands_beside_the_comparisons"]),
    ("1.6", "u + a + c = n", P, "{len(rows) - len(none)} comparisons", "{len(rows)} comparisons", [OPENING]),
    ("1.6", "a row that claims a difference says how often a right simulator showed one", P, 'if a["a_difference_is_there"]:\n                said.insert', 'if a["a_difference_is_there"] and a["verdict"] != "unlike":\n                said.insert', ["test_a_row_that_claims_a_difference_says_how_often_a_right_simulator_showed_one"]),
    ("1.6", "at an edge that is no rate of false claims", P, "if row in EDGES else", "if False else", ["test_a_row_that_claims_a_difference_says_how_often_a_right_simulator_showed_one"]),
    ("1.6", "what was changed for the simulator says whether that was before the fit", P, "The definitions were {when(before)} the recorded", "The definitions were fixed before the recorded", ["test_the_caption_says_whether_the_definitions_came_first"]),
    ("2.1", "days with a sale only", C, "1 - self.seen.zero, 1 - self.sim.zero)", "np.ones(self.seen.zero.shape), np.ones(self.sim.zero.shape))", [ROWS]),
    ("2.1", "every count up to the largest recorded one", C, "top = recorded.shape[1]", "top = min(recorded.shape[1], 32)", ["test_daily_sales_do_not_depend_on_how_many_counts_are_worked_out_at_a_time"]),
    ("2.1", "counts begin at 1", C, '"farthest_at": row["farthest_at"] + 1', '"farthest_at": row["farthest_at"]', [ROWS]),
    ("2.1", "a curve is printed at chosen counts only", P, 'at = [n for n in curve["printed_at"] if n <= end]', "at = list(range(1, end + 1))", [APART, "test_the_shares_at_an_x_that_is_no_printed_count_stay_closed"]),
    ("2.1", "five items stand between two of them", C, ".any(axis=1).sum() >= FEW\n", ".any(axis=1).sum() >= 1\n", [COUNTS, "test_at_least_five_items_stand_between_printed_counts", APART]),
    ("2.1", "and beyond the last", C, "while out and not enough(out[-1] + 1):", "while False:", [COUNTS, "test_at_least_five_items_stand_between_printed_counts"]),
    ("2.1", "items are counted, not item-stores", C, "np.unique(item, return_inverse=True)\n    sold", "np.arange(len(item)), np.arange(len(item))\n    sold", [COUNTS]),
    ("2.1", "the two shares of a row are no further point", P, 'if x["at"] not in at:', "if False:", ["test_the_shares_at_an_x_that_is_no_printed_count_stay_closed"]),
    ("2.1", "a row names its x, and a weekday row its day", P, 'if "at" in x:\n        out["difference_at"]', 'if False:\n        out["difference_at"]', [TABLE]),
    ("2.2", "over all days only too many count", C, "too_many = more - wide > 0", "too_many = abs(more) - wide > 0", [LOOKS]),
    ("2.2", "too many over all days is unlike", C, "if too_many and more > limit:", "if False:", [LOOKS, "test_a_surplus_of_zero_days_among_slow_sellers_needs_the_second_look"]),
    ("2.2", "within the limit over all days too", C, 'elif verdict == "within the limit" and more + wide >= limit:', "elif False:", [LOOKS]),
    ("2.2", "a limit of at least 1 point", C, "max(0.01, min(", "max(0.0, min(", ["test_the_limit_for_zero_days"]),
    ("2.2", "and of at most 5", C, "min(0.05, max(", "min(0.25, max(", ["test_the_limit_for_zero_days"]),
    ("2.2", "the recorded share sets it", C, "zero_limit(t[0] / t[1])", "zero_limit(t[2] / t[3])", ["test_which_side_sets_a_limit"]),
    ("2.3", "the count's sentence stands with the weekday rows", P, 'said += [confirmed(lines)] * (name == "weekdays")', 'said += [confirmed(lines)] * (name == "high_days")', ["test_the_weekday_rows_say_how_often_a_right_simulator_was_confirmed"]),
    ("2.3", "with the count of these rows alone", P, "in ends(weekday_rows(lines)).items()}\n", "in ends(lines).items()}\n", [WEEKDAYS]),
    ("2.3", "a right simulator that was called unlike is not left out", P, "f\"and unlike in {e['right_fitted_called_unlike']}. One", "f\". One", [WEEKDAYS, "test_the_weekday_rows_say_how_often_a_right_simulator_was_confirmed"]),
    ("2.3", "event days are left out", C, ".sum(axis=0) * ~self.r.event)", ".sum(axis=0))", ["test_event_days_are_left_out_of_the_weekdays_alone", ROWS]),
    ("2.3", "nothing is concluded from not settled", P, "The columns beside each row give the three kinds of set apart.", "Not settled is therefore no sign of a fault here.", [WEEKDAYS, "test_no_sentence_draws_a_conclusion_from_not_settled"]),
    ("2.3", "over the average of the seven means", C, "mean / mean.mean(axis=-1, keepdims=True)", "mean / (t[..., :7].sum(axis=-1, keepdims=True) / t[..., 7:14].sum(axis=-1, keepdims=True))", [ROWS]),
    ("2.4", "the data's suspect days are out of M", C, "self.on[mine] * (1 - self.seen.suspect[mine])", "self.on[mine] * 1.0", [ROWS]),
    ("2.4", "a free level for each item-store", C, "self.y.sum(axis=1) * (e * self.v).sum(axis=1) / e.sum(axis=1))", "self.y.sum() * (e * self.v).sum(axis=1) / e.sum())", ["test_a_wrong_level_is_no_price_response"]),
    ("2.4", "no difference is a factor of 1", C, "PRICE_LIMITS, none=1.0)", "PRICE_LIMITS)", ["test_a_right_simulator_and_five_wrong_ones"]),
    ("2.4", "five items with a move", C, "if len(items) < FEW:", "if len(items) < 1:", ["test_a_row_needs_five_items_and_for_prices_five_with_a_move"]),
    ("2.4", "`weak` elasticities are drawn too", S, '("data", "weak")', '("data",)', ["test_the_groups"]),
    ("2.4", "an interval that holds 0 and 1 says so", P, "if low <= 0 and high >= 1:", "if low <= 0:", ["test_what_prices_say"]),
    ("2.4", "in-sample a verdict and a side of 1", P, 'if name == "prices" and not held:', "if False:", ["test_the_price_rows_in_sample_say_a_verdict_and_a_side_of_1", APART]),
    ("2.4", "item-store-weeks in all rows or in none", P, 'if weeks and name == "prices" else {}', 'if name == "prices" else {}', ["test_item_store_weeks_stand_in_every_price_row_or_in_none"]),
    ("2.4", "in the sentence too", P, 'out["says"] = x["says"] if weeks else', 'out["says"] = x["says"] if True else', ["test_item_store_weeks_stand_in_every_price_row_or_in_none"]),
    ("2.4", "a row without a result has no weeks to add up", P, 'whole = lambda x: x["verdict"] and not', "whole = lambda x: not", ["test_item_store_weeks_stand_in_every_price_row_or_in_none"]),
    ("2.5", "the count that 95% do not exceed", C, "HIGH = 0.95 ", "HIGH = 0.90 ", [ROWS, "test_the_limits_are_the_definitions"]),
    ("2.5", "a high day lies above it", C, "(self.y > c)", "(self.y >= c)", [ROWS, "test_expected_counts_against_the_simulators_own_draws"]),
    ("2.5", "half of the simulated share sets the limit", C, "limit = float(limits[0] / limits[1] / 2)", "limit = float(t[0] / t[1] / 2)", ["test_which_side_sets_a_limit"]),
    ("2.5", "the worlds are held against the held-out side's count", C, "return self.standard.high if self.standard else self.sim.high()", "return self.sim.high()", [WORLDS_TAIL]),
    ("2.5", "and against its limit", C, "(self.standard.above(self.standard.sim, mine) if self.standard else simulated).sum(axis=0)", "simulated.sum(axis=0)", [WORLDS_TAIL]),
    ("2.5", "the report hands them over", P, "of_worlds, by_refit, standard=ours)", "of_worlds, by_refit)", [APART]),
    ("2.5", "which way the tail errs", P, '"The simulator\'s tail is too light, which makes the store easier for every arm." if x["estimate"] < 0', '"The simulator\'s tail is too light, which makes the store easier for every arm." if x["estimate"] > 0', ["test_what_high_days_say"]),

    ("4", "a mark fails below 1 in 1,000", N, 'binom.sf(c - 1, n, target["at_most"]) < chance', 'binom.sf(c, n, target["at_most"]) < chance', ["test_the_marks_fail_on_counts_less_likely_than_one_in_a_thousand"]),
    ("4", "a mark is missed from its count on", N, 'x["count"] >= c if "at_most" in t else x["count"] <= c', 'x["count"] > c if "at_most" in t else x["count"] < c', ["test_a_mark_is_missed_from_its_count_on"]),
    ("4", "each simulator has its own threshold and limit", N, "compare.compare(m.record, side, groups, seen=seen)}", "compare.compare(m.record, side, groups, seen=seen, standard=right)}", ["test_every_simulator_in_the_count_has_its_own_threshold_and_limit"]),
    ("4", "a difference is counted beside the verdicts", N, "THERE: sum(there for _, there, _ in has)", "THERE: 0", ["test_a_difference_and_linked_weeks_are_counted_beside_the_verdicts"]),
    ("4", "and weeks that hang together", N, 'None if comparison == "prices" else sum(linked for *_, linked in has)', "0", ["test_a_difference_and_linked_weeks_are_counted_beside_the_verdicts"]),
    ("4", "what a right simulator is off by is the fitted one's", N, "own = own_differences(m, fitted.side,", "own = own_differences(m, m.right,", ["test_the_sets_own_list_price_takes_no_day_away"]),
    ("4", "in the middle set, not in the worst", N, "float(np.median(own))", "float(np.max(own))", ["test_what_the_right_simulator_is_itself_off_by"]),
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
    ("4", "and by this program", P, '("compare.py", "sides.py", "rates.py"):', '("compare.py", "sides.py"):', [COUNT]),
    ("4", "from this config", P, 'need(x["config"]["sha256"] == fit.sha256(rates.CONFIG)', "need(True", [COUNT]),
    ("4", "how often a right simulator was within the limit", P, '("right", "fitted", "within the limit", "fewest")', '("right", "fitted", "count", "fewest")', [SAYS, RIGHT]),
    ("4", "a fault of the limit's size stands with both kinds of values", P, '"the_limit_fitted_called_within": ("the limit", "fitted",', '"the_limit_fitted_called_within": ("the limit", "true",', [SAYS, RIGHT, WEEKDAYS]),
    ("4", "what a fault does to other rows is left out", P, ' and (r["fault"] is None or r["comparison"] == rates.FAULTS[r["fault"]].comparison)]', "]", [SAYS, RIGHT]),
    ("4", "a fault that the calibration can hide is named from the mark's own count on", P, 'r["within the limit"] >= rates.fails_at(', 'r["within the limit"] > rates.fails_at(', ["test_where_the_calibrations_own_error_can_hide_a_fault", SAYS]),
    ("4", "only where its own error goes against the fault", P, "if off is not None and off < 0 else", "if off is not None else", ["test_where_the_calibrations_own_error_can_hide_a_fault"]),
    ("4", "the edge rows are out of the range of false claims", P, ' and not (values == "true" and key == rates.THERE and r["row"] in EDGES)', "", [SAYS]),
    ("4", "every row says for which sales its rates hold", P, '"on_recorded_sales": ON_RECORDED_SALES}', '"on_recorded_sales": ""}', ["test_for_which_sales_the_rates_hold"]),
    ("4", "which way each rate moves", P, '("wrong by twice the limit: unlike", "lower", "lower")', '("wrong by twice the limit: unlike", "lower", "higher")', ["test_for_which_sales_the_rates_hold"]),
    ("4", "a row that was not tested stays out of the ranges", P, 'for r in lines if r["tested"] and (', "for r in lines if (", [SAYS, WEEKDAYS]),
    ("4", "a missed mark is named", P, 'for mark in ("missed", "not tested"))', 'for mark in ("nothing", "not tested"))', ["test_what_the_count_says"]),
    ("4", "the slowest group's tail where some kinds of set test it", P, "if none and tested:", "if False:", ["test_what_the_count_says_when_nothing_is_missed", "test_what_the_count_says_of_the_slowest_groups_tail"]),
    ("4", "and no word of it where all do", P, "    elif none:", "    else:", ["test_what_the_count_says_of_the_slowest_groups_tail"]),

    ("5", "five items", C, "FEW = 5 ", "FEW = 4 ", ["test_a_row_needs_five_items_and_for_prices_five_with_a_move", "test_the_limits_are_the_definitions"]),
    ("5", "the curves stop at 99%", P, "SHOWN = 0.99 ", "SHOWN = 0.999 ", ["test_the_shares_at_an_x_that_is_no_printed_count_stay_closed"]),
    ("5", "a row needs ten items behind it", P, "TEN = 10 ", "TEN = 5 ", [OPEN, OPENING, "test_what_the_days_left_out_do"]),
    ("5", "for prices ten with a move", P, 'if name == "prices" and compare.FEW <= x["items_with_a_move"] < TEN else None', "if False else None", [OPEN]),
    ("5", "a closed row keeps its verdict to itself", P, 'return out | {"not_printed": why}', 'return out | {"not_printed": why, "verdict": x["verdict"]}', [OPEN, "test_at_the_real_thresholds_a_set_of_25_items_prints_no_row_by_volume_group"]),
    ("5", "no list names a closed row", P, "for r in unlike if r not in closed])}. \"", "for r in unlike])}. \"", [OPENING]),
    ("5", "how many closed rows are unlike", P, " {found} the data.\")", "\")", [OPENING]),
    ("5", "the numbers of verdicts are over all rows", P, 'Counter(r[side]["verdict"] or NO_RESULT for r in whole)', 'Counter(r[side]["verdict"] or NO_RESULT for r in whole if not why_closed(r["comparison"], r[side]))', ["test_the_counts_of_verdicts_are_over_all_rows"]),
    ("5", "the order of the rows says nothing of a closed one", P, "rows, opens_with = opened(whole), ", 'rows, opens_with = opened(sorted(whole, key=lambda r: r["held_out"]["verdict"] != "within the limit")), ', ["test_every_comparison_set_beforehand_is_in_the_report"]),
    ("5", "unlike rows come first in the table", P, 'for r in sorted(rows, key=lambda r: r["held_out"].get("verdict") != "unlike"):', "for r in rows:", ["test_a_line_is_not_put_first_for_a_verdict_that_it_does_not_print"]),
    ("5", "no more digits than are printed", P, "return None if x is None else float(num(x, marks, digits))", "return None if x is None else float(x)", ["test_the_open_numbers_are_the_closed_ones_as_printed", "test_the_shares_at_an_x_that_is_no_printed_count_stay_closed"]),
    ("5", "a number that looks like a limit gets more of them", P, "while digits < 12 and any(", "while False and any(", ["test_a_rounded_number_does_not_hide_where_it_lies"]),
    ("5", "few items that lose days have no number", P, "if items >= TEN else", "if items else", ["test_what_the_days_left_out_do", APART]),
    ("5", "the program prints nothing", P, "one_recorded_side(found, in_sample)\n", "one_recorded_side(found, in_sample)\n    print(found)\n", ["test_the_program_prints_nothing"]),
    ("5", "a line knows its count", P, '"says": text, "count_run": count_run}', '"says": text}', ["test_every_comparison_set_beforehand_is_in_the_report"]),
    ("5", "the caption says what panel (c)'s intervals cover", P, "The intervals cover all seven at once. ", "", ["test_the_figure_is_drawn_from_the_open_file"]),
    ("5", "the caption asks git", P, "return code == 0", "return True", ["test_the_caption_says_whether_the_definitions_came_first"]),
    ("5", "a repeat of the fit is not the first one", P, 'fits[0]["run_id"], fits[0]["commit"]', 'fits[-1]["run_id"], fits[-1]["commit"]', ["test_a_repeat_of_the_fit_is_not_the_first_one"]),
    ("5", "a fit through a shell or by its file is a fit", P, 'program.replace(".", "[./]") + r"(\\.py)?(?![\\w.])", " ".join(start["cmd"])', '" -m " + program + "( |$)", " ".join(start["cmd"][:-1])', ["test_a_fit_is_found_however_it_was_started"]),
    ("5", "a folder has the ledger's files", P, 'need(of["run_end"]["files"].get(name, {}).get("sha") == sha', "need(True", [LEDGER]),
    ("5", "of a run that ended without an error", P, 'need(len(of) == 2 and of["run_end"]["exit"] == 0', "need(len(of) == 2", [LEDGER]),
    ("5", "and of the right program", P, 'need(runs_of(of["run_start"], program)', "need(True", [LEDGER]),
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
    ("5", "an interval in the figure is half of its width to each side", G, 'else (x["high"] - x["low"]) / 2', 'else x["high"] - x["low"]', ["test_the_marks_are_the_files"]),
    ("5", "a row that is not printed says so", G, 'return "not printed" if "not_printed" in x else None if x["verdict"] else "no result"', 'return None if x.get("verdict") else "no result"', ["test_a_row_that_is_not_drawn_says_why"]),
    ("5", "no two group numbers lie on each other", G, "at = min(end, at - 0.075 * longest)", "at = end", ["test_no_two_texts_lie_on_each_other"]),
    ("5", "a figure of simulated sales says so", G, 'if data["data_origin"] == "simulated":', "if False:", ["test_a_figure_from_simulated_sales_says_so_itself"]),
]

if __name__ == "__main__":
    runner.CODE, runner.TESTS, runner.BREAKS = "analysis/realism", "analysis/tests", BREAKS
    runner.main(sys.argv[1:])

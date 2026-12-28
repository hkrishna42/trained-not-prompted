"""Deliberate breaks for the fitting code of T2.4a. Not a test module: pytest does not collect it. Run it under
./h run exec, from a checkout whose code and tests are committed:

    uv run --locked --no-editable python tests/calibration/breaks_t24a.py [--jobs N]

Each break takes one ruled point out of analysis/calibration, or D-0145's out of scripts/check_param_file.py, or a point of
the later reviews out of the study beside this file or out of this file: one exact text replacement in a clone of the last
commit.
It names the tests that must turn red. A break is caught when all of them pass on the unchanged clone and fail on the
break. docs/review_responses/T2.4a-trace.md goes from each gap to its points, and names them as they are named here:
the item of docs/review_responses/T2.4b-amendment-draft.md, or the later ruling, and a few words.
$HARNESS_RUN_DIR/result.json lists every break with its tests and whether it was caught.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

ROOT = Path(__file__).resolve().parents[2]
CODE, TESTS = "analysis/calibration", "tests/calibration"
F, M, R, W, D, V = "fit.py", "model.py", "rules.py", "worldcheck.py", "m5.py", "recovery.py"
CHECK = "scripts/check_param_file.py"
C, S, B, G = f"../../{CHECK}", f"../../{TESTS}/seldom_t24a.py", f"../../{TESTS}/breaks_t24a.py", "simulate.py"
MODE = "count * R_REF + np.arange(back.shape[-1]) * (count > 0)"
OMEGA = "OMEGA_MIN, OMEGA_MAX = 0.01, 1000.0"
MASK = 'mask = s.mask(keep_suspect=kind == "keeps_suspect_days")'
MU_BAR = "self.mu_bar = rules.mean_listed(y, self.listed & self.fitting)"
SUSPECT = "self.suspect = rules.suspect_days(y, self.listed & self.fitting, self.mu_bar)"
CORR = "(corr[j::k, j::k].sum() - n) / (n * (n - 1))"
P22 = 'files.sales(items, ours, first, last, "P22")'
FIT = "f = make_fit(s, mask, f\"the fit '{kind}'\", pooled=kind != \"unpooled\", elasticity=elasticity)"
ENVELOPES = "test_envelopes_come_from_the_three_parts_and_the_drawn_skus"
ALTERNATIVES = "test_each_alternative_estimate_can_be_the_end_of_an_items_envelope"
WORLD_MEAN = "test_a_world_at_its_list_price_has_the_mean_the_fit_predicts_there"
SCORE = "test_the_score_is_the_mean_log_probability_of_the_holdout_days_that_count"
DAYS = "test_days_listed_suspect_and_set_aside_add_up"
TEST_FIT = "test_the_test_stores_fit_holds_each_items_elasticity_and_drops_suspect_days"
TRAIN = "test_mean_sales_and_price_bounds_use_the_train_windows_only"
REFERENCE = "test_the_reference_price_effect_is_reported_beside_the_departments_elasticity"
OPEN = "test_no_number_of_a_test_store_is_in_the_open_record"
NO_NUMBER = "test_no_number_of_a_group_of_fewer_than_five_items_is_in_the_open_record"
FORM = "test_a_group_of_five_items_is_shown_and_a_smaller_one_keeps_its_name_and_number"
RULE = "test_what_is_published_of_a_group"
WORLDS = "test_groups_of_fewer_than_five_skus_give_their_count_only"
SUMS = "test_tables_that_add_up_to_a_printed_total_show_no_group_beside_a_small_one"
SUBTRACTION = "test_what_is_left_out_cannot_be_found_by_subtraction"
WORKED_OUT = "test_no_count_that_is_left_out_can_be_worked_out_from_the_open_record"
COUNTED = "test_the_drawn_skus_that_rest_on_their_department_are_counted"
VARIATION = "test_price_variation_is_reported_per_sku"
FLOOR_DAYS = "test_the_floors_score_comes_without_its_days"
HIDDEN = "test_no_number_of_days_of_one_to_four_items_can_be_worked_out"
BEHIND = "test_the_closed_record_says_how_many_items_have_such_days"
SAYS = "test_the_open_record_says_that_such_a_number_is_missing_and_why"
DIGITS = "test_a_share_of_days_loses_its_digits_and_its_number_of_days"
ONE_CLASS = "test_if_one_class_has_too_few_items_with_such_days_no_class_gives_its_share"
KINDS_AT = "test_the_lasting_share_at_a_level_is_closed_if_few_items_have_the_others"
LEVELS = "test_how_much_of_each_allowed_level_rests_on_lasting_changes"
MOVED = "test_the_price_variation_is_that_of_the_items_whose_price_moved"
EVERY_VALUE = "test_a_groups_numbers_do_not_give_every_one_of_its_values"
CORNERS = "test_corners_and_gains_are_counted_by_source"
FEW_CORNERS = "test_corners_and_gains_of_a_few_skus_stay_closed"
SIGNS = "test_wrong_signs_floored_loadings_and_worlds_are_counted"
HALF = "test_the_envelope_says_if_more_than_half_of_its_skus_rest_on_their_department"
APART = "test_the_envelopes_ends_are_given_apart_for_the_skus_that_rest_on_their_department"
WIDEST = "test_envelope_takes_the_widest_of_three_in_each_direction_and_the_median_over_skus"
EQUAL = "test_of_equal_widths_the_first_part_is_named"
AGAIN = "test_the_fifty_percent_test_is_counted_again_with_the_data_skus_on_their_department_as_not_data"
ASKED = "test_what_hari_is_asked_and_from_which_share_on"
WRONG_SIGN = """if beta < 0:
            out["own" if weight >= 0.5 else "department"].append(((math.log(-beta), se)"""
STALE = "test_nothing_runs_on_real_data_if_the_installed_simulator_is_not_the_one_in_src"
UNREGISTERED = "test_a_data_row_whose_file_is_not_registered_or_has_changed_does_not_pass"

BREAKS = [  # (item, point, file, old, new, tests that must turn red)
    ("E1.1", "the most frequent price counts", R, MODE, "np.arange(back.shape[-1]) * (count > 0)", ["test_a_promotion_does_not_move_the_reference", "test_a_lasting_change_takes_over_after_thirteen_weeks"]),
    ("E1.1", "of tied prices the latest charged", R, MODE, MODE.replace("+", "-"), ["test_a_lasting_change_takes_over_after_thirteen_weeks"]),
    ("E1.1", "26 weeks back", R, "back = cents[..., max(0, w - R_REF):w]", "back = cents[..., max(0, w - R_REF + 1):w]", ["test_the_window_is_twenty_six_weeks"]),
    ("E1.1", "not the day's own week", R, "back = cents[..., max(0, w - R_REF):w]", "back = cents[..., max(0, w - R_REF):w + 1]", ["test_only_earlier_weeks_count_and_a_first_week_is_its_own_reference"]),
    ("E1.1", "without an earlier price the day's own", R, "np.where(mode > 0, mode, cents[..., w])", "mode", ["test_weeks_without_a_price_are_skipped"]),
    ("E1.1", "rho in every fit", F, "r=np.log(reference / at_mid),", "r=np.zeros(y.shape),", ["test_what_the_data_say_little_about_is_named"]),
    ("E1.1", "rho's standard error", F, '"se": f["estimates"]["reference"][1]', '"se": 0.0', [REFERENCE]),
    ("E1.1", "beta_d beside rho", F, '"beta_d": f.get("beta_d")}', '"beta_d": None}', [REFERENCE]),
    ("E1.1", "lasting changes apart from the rest", R, "same & (~off[..., w + 1] | lasting[..., w + 1])", "same", ["test_days_off_the_reference_split_into_lasting_changes_and_the_rest", "test_the_share_of_days_off_the_reference_price_is_split_in_two"]),
    ("E1.2", "the test stores' fit reads no other store", F, 'panel_of(files, c, split["test"], files.T, "test_fit")', 'panel_of(files, c, split["train_dev"][:1] + split["test"], files.T, "test_fit")', ["test_the_reads_follow_the_leakage_rules"]),
    ("E1.4", "a world's list price is the reference on its first day", F, 'price = s.reference[:, w["first_day"] - 1]', 'price = s.reference[:, w["first_day"] + 41]', ["test_list_prices_are_the_reference_on_each_windows_first_day"]),
    ("E1.4", "a window that begins with a week has that week's list price", F, 'price = s.reference[:, w["first_day"] - 1]', 'price = s.reference[:, w["first_day"] - 2]', ["test_a_day_that_begins_or_ends_a_week_has_that_weeks_reference_price"]),

    ("E2.1", "the mean is over observations", F, '"score": sum(p["sum"] for p in parts) / days', '"score": sum(p["sum"] / p["days"] for p in parts) / len(parts)', ["test_a_candidates_score_is_the_mean_over_the_days_of_all_departments"]),
    ("E2.2", "Var(u) holds the uncertainty of beta_d", M, "    pick[d] = -1.0\n", "    pick[d] = 0.0\n", ["test_between_item_spread_solves_the_ruled_equation"]),
    ("E2.2", "omega's search starts at 1", M, "else start, 1.0, math.inf", "else start, 0.5, math.inf", ["test_the_search_for_the_spread_starts_at_1"]),
    ("E2.2", "omega is at least 0.01", M, OMEGA, "OMEGA_MIN, OMEGA_MAX = 0.05, 1000.0", ["test_a_spread_without_a_solution_above_the_floor_is_the_floor_at_once"]),
    ("E2.2", "omega has no upper limit", M, OMEGA, "OMEGA_MIN, OMEGA_MAX = 0.01, 10.0", ["test_a_wide_spread_is_found_and_the_end_of_the_search_is_no_solution"]),
    ("E2.2", "omega goes up where the variances alone exceed the left side", M, "if free > 0 else OMEGA_MAX", "if free > 0 else OMEGA_MIN", ["test_a_spread_whose_variances_alone_exceed_the_left_side_is_moved_up"]),
    ("E2.2", "omega's search is not slowed near its floor", M, "math.copysign(2 * (x - last[0]), gap)", "gap", ["test_a_spread_without_a_solution_above_the_floor_is_the_floor_at_once"]),
    ("E2.2", "a prior standard deviation of 10", M, "WIDE = 1 / 10**2", "WIDE = 1 / 5**2", ["test_an_item_whose_price_never_moves_takes_the_departments_elasticity", "test_what_the_data_say_little_about_is_named"]),
    ("E2.2", "an estimate with a standard error above 5 is named", F, "WIDE_SE = 5.0", "WIDE_SE = 50.0", ["test_what_the_data_say_little_about_is_named"]),
    ("E2.2", "the covariance is the inverse penalised information", M, "return Fit(theta, cho_solve(factor, np.eye(p.size)),", "return Fit(theta, np.linalg.inv(-hess - p.precision(omega) + 1e-9 * np.eye(p.size)),", ["test_an_item_whose_price_never_moves_takes_the_departments_elasticity", "test_between_item_spread_solves_the_ruled_equation"]),
    ("E2.2", "the priors' precision enters the clustered error once", M, "(score.T @ score + p.precision(f.omega or 1.0))", "(score.T @ score)", ["test_clustered_covariance_is_the_sandwich_over_item_and_price_week"]),
    ("E2.2", "every coefficient's score is clustered", M, '    score[:, :, f.at["reference"][0]] = by_week(items.T @ (g["e"] * data.r))\n', '    score[:, :, f.at["reference"][0]] = 0\n', ["test_clustered_covariance_is_the_sandwich_over_item_and_price_week"]),
    ("E2.2, E2.4", "the source counts under the clustered error", F, 'sources(items, fits["primary"], bands, "s_clustered")', 'sources(items, fits["primary"], bands)', ["test_the_clustered_errors_have_a_count_of_their_own_and_an_item_without_an_estimate_is_counted_apart"]),
    ("E2.2, E2.4", "the clustered error is relative to the estimate, as s is", F, "f, s.week))[b]) / np.abs(f.theta[b])", "f, s.week))[b])", ["test_every_standard_error_of_an_elasticity_is_relative_to_the_estimate"]),
    ("E2.2", "half the squared decrement below 0.01 nats", M, "CONVERGED = (0.01, 0.001)", "CONVERGED = (0.1, 0.001)", ["test_no_fit_is_accepted_further_from_its_end_than_the_ruled_distances"]),
    ("E2.2", "omega within 0.1% of its solution", M, "CONVERGED = (0.01, 0.001)", "CONVERGED = (0.01, 0.01)", ["test_no_fit_is_accepted_further_from_its_end_than_the_ruled_distances"]),
    ("E2.2", "omega is judged from its last two values", M, "moved, omega = abs(math.log(new / omega)), new", "moved, omega = 0.0, new", ["test_between_item_spread_solves_the_ruled_equation"]),
    ("E2.2", "the record says how far omega's equation is from holding", M, "gap = math.log(_spread(p, theta, factor, omega) / omega) if p.pooled else None", "gap = 0.0 if p.pooled else None", ["test_a_fit_says_how_far_the_spreads_equation_is_from_holding"]),
    ("E2.2", "a fit that does not converge stops the run", M, "limits = CONVERGED if iteration == MAX_ITERATIONS - 1 else TIGHT", "limits = (np.inf, np.inf) if iteration == MAX_ITERATIONS - 1 else TIGHT", ["test_a_fit_that_does_not_converge_stops_the_run_whichever_it_is"]),
    ("E2.2", "in the unpooled fit each item stands alone", F, 'pooled=kind != "unpooled", elasticity', "pooled=True, elasticity", ["test_what_the_data_say_little_about_is_named"]),

    ("E3.1", "level, trend, k and zero share are one each per item-store", M, "self.n_parameters = n * (3 + zero_inflated)", "self.n_parameters = n * 3 + zero_inflated", ["test_parameters_are_the_coefficients_estimated"]),
    ("E3.2", "weekday effects sum to zero", M, "cols = [(weekday == k).astype(float) - (weekday == 6) for k in range(6)]", "cols = [(weekday == k).astype(float) for k in range(6)]", ["test_season_snap_and_weekday_columns", WORLD_MEAN]),
    ("E3.2", "a year is 365.25 days", M, "/ 365.25\n\n\ndef log_probability", "/ 365.0\n\n\ndef log_probability", [SCORE]),
    ("E3.2", "a fit's reference date is its middle day", F, "days, self.mid = y.shape[1], (last + 1) // 2", "days, self.mid = y.shape[1], last", [SCORE, WORLD_MEAN]),
    ("E3.2", "a fit's level is the one at that date's reference price", F, "self.reference[:, [self.mid - 1]]", "self.reference[:, [self.mid - 2]]", ["test_a_day_that_begins_or_ends_a_week_has_that_weeks_reference_price"]),
    ("E3.2, E3.3", "a world's level is that of day 89", F, "MIDDLE = 89 ", "MIDDLE = 0 ", [WORLD_MEAN]),
    ("E3.2", "a world's level holds its list price", F, "np.log(price / s.reference[:, s.mid - 1])", "np.zeros(len(price))", [WORLD_MEAN]),
    ("E3.2, E3.3, E3.5", "the level's standard error is that of the log of expected demand", M, "-expit(logit_pi)\n    return level", "0.0 * logit_pi\n    return level", ["test_a_zero_inflated_levels_uncertainty_is_that_of_expected_demand"]),
    ("E3.4", "the correlation is a mean over pairs of items", F, CORR, "corr[j::k, j::k].sum() / (n * n)", ["test_the_mean_correlation_is_that_of_two_items_expected_demand_at_one_store"]),
    ("E3.4", "the correlation is by store", F, CORR, CORR.replace("j::k", "0::k"), ["test_the_mean_correlation_is_that_of_two_items_expected_demand_at_one_store"]),
    ("E3.8", "the truncated masses are those of the drawn SKUs", W, '[x["s"] for x in skus if x["source"] in DRAWN], rules', '[x["s"] for x in skus], rules', ["test_the_fits_side_of_the_report"]),
    ("E3.8", "the loadings floored at 0 are added up over the departments", F, 'sum(p["loadings_floored"] for p in fits["primary"])', 'fits["primary"][0]["loadings_floored"]', ["test_loadings_floored_at_0_are_added_up_over_the_departments"]),

    ("E4.1", "part 1 is 1.96 s", R, "Z95 = 1.96", "Z95 = 1.645", ["test_envelope_takes_the_widest_of_three_in_each_direction_and_the_median_over_skus", ENVELOPES]),
    ("E4.1", "part 2 is the fit that keeps suspect days", F, "for x in (kept, own, [beta_d[i] for i in c.items])]", "for x in (own, [beta_d[i] for i in c.items])]", [ALTERNATIVES]),
    ("E4.1", "an alternative counts in the direction in which it lies", R, "sign * np.asarray(alternatives)", "np.abs(np.asarray(alternatives))", ["test_envelope_takes_the_widest_of_three_in_each_direction_and_the_median_over_skus", ENVELOPES]),
    ("E4.1", "a wrong sign is infinitely far down", R, "np.where(np.isnan(r), np.nan, -np.inf)", "np.where(np.isnan(r), np.nan, 0.0)", ["test_ratio_of_a_wrong_signed_alternative_is_infinitely_far_below"]),
    ("E4.1", "no own-item estimate where the price never moved", F, "own = [b if moved else math.nan for b, moved", "own = [b for b, moved", [ENVELOPES]),
    ("E4.1", "part 3 has two alternatives", F, "for x in (kept, own, [beta_d[i] for i in c.items])]", "for x in (kept, own)]", [ENVELOPES, ALTERNATIVES]),
    ("E4.1", "the end is the median", R, '"median": _quantile(each, 0.5)', '"median": _quantile(each, 0.8)', ["test_envelope_takes_the_widest_of_three_in_each_direction_and_the_median_over_skus", ENVELOPES]),
    ("E4.1", "an elasticity's end is over the drawn SKUs", F, "{**ends(drawn), ", "{**ends(list(range(len(skus)))), ", [ENVELOPES, HALF, "test_without_a_drawn_sku_the_elasticity_has_no_envelope_and_says_so"]),
    ("E4.1", "an item without an own-item estimate is counted apart", F, 's if x["beta_own_item"] is not None else "no_estimate"', "s", ["test_the_clustered_errors_have_a_count_of_their_own_and_an_item_without_an_estimate_is_counted_apart"]),
    ("E4.1", "the unpooled fit's standard error is relative to its estimate", F, '"s": np.sqrt(var) / np.abs(beta)}', '"s": np.sqrt(var)}', ["test_every_standard_error_of_an_elasticity_is_relative_to_the_estimate"]),
    ("E4.2", "an estimate rests on its item's prices from a weight of a half", F, '"own" if x["own_weight"] >= 0.5', '"own" if x["own_weight"] >= 0.9', [ENVELOPES]),
    ("E4.2, event 3188", "the drawn SKUs that rest on the department, by source and in all", F, 'sum(x["rests_on"] == "department" for x in mine)', "len(mine)", [COUNTED, ENVELOPES]),
    ("event 3188", "both drawn sources are counted", F, "{**count(*DRAWN), ", '{**count("data"), ', [COUNTED]),
    ("event 3188", "the drawn SKUs in a department with omega at its floor", F, 'if p["told"]["omega_at_floor"] and ', "if ", [COUNTED, ENVELOPES]),
    ("event 3188", "a department of fewer than five items does not say that it is at the floor", F, ' and p["told"]["items"] >= FEW}', "}", [COUNTED]),
    ("event 3188", "the envelope says if more than half of its SKUs rest on their department", F, 'more = 2 * apart["department"]', 'more = apart["department"]', [HALF]),
    ("event 3349, 5", "the part that sets a width is the widest", R, "np.nanargmax(rows, axis=0)", "np.nanargmin(rows, axis=0)", [WIDEST, EQUAL, ENVELOPES, APART]),
    ("event 3349, 5", "of equal widths the first part is named", R, "np.nanargmax(rows, axis=0)", "len(rows) - 1 - np.nanargmax(rows[::-1], axis=0)", [EQUAL]),
    ("event 3349, 5", "the third part has two alternatives", F, 'PARTS = ("1.96 s", "suspect days", "pooling", "pooling")', 'PARTS = ("1.96 s", "suspect days", "suspect days", "pooling")', [ALTERNATIVES]),
    ("event 3349, 5", "each SKU says which part sets its width, up and down apart", F, 'PARTS[width[side]["set_by"][k]]', 'PARTS[width["up"]["set_by"][k]]', [ENVELOPES, APART]),
    ("event 3349, 5", "the ends without the SKUs that rest on their department", F, 'if report[k]["rests_on"] == name])', "])", [ENVELOPES, HALF, APART]),
    ("event 3349, 5", "how many widths each part sets is counted in the same group", F, 'for row in e[side]["set_by"])', 'for row in width[side]["set_by"])', [ENVELOPES, APART]),
    ("event 3349, 4", "the `data` SKUs that rest on their department count as not `data`", F, "without(data - on)", "without(data)", [AGAIN]),
    ("event 3349, 4", "a SKU that is not `data` already is not counted twice", F, 'if x["source"] == "data" and x["rests_on"] == "department")', 'if x["rests_on"] == "department")', [AGAIN]),
    ("event 3349, 4", "Hari is asked if the second count has another answer", F, '"sources_counted_again": first != again', '"sources_counted_again": False', [ASKED]),
    ("event 3349, 4", "over all or in a class, whatever the first count says", F, "first != again", "any(first) != any(again)", [ASKED]),
    ("event 3349", "Hari is asked if more than half of the drawn SKUs rest on their department", F, ' or drawn["more_than_half_rest_on_the_department"]', "", [ASKED]),
    ("event 3349", "and if one is in a department with omega at its floor", F, " or at_floor > 0", "", [ASKED]),
    ("D-0334", "and if there are one to four of them", F, '0 < drawn["items"] < FEW or ', "", [ASKED]),
    ("E4.2, E4.6", "the items without an own-item estimate are counted", F, 'sum(x["beta_own_item"] is None for x in sku_report)', "0", [ENVELOPES]),
    ("E4.2", "the label without a drawn SKU", F, "label = {} if drawn else", "label = {} if True else", ["test_without_a_drawn_sku_the_elasticity_has_no_envelope_and_says_so"]),
    ("E4.3", "a level's three parts read expected demand", F, 'demand = of("primary", "log_expected_demand")\n    return as_factors(rules.envelope(of("primary", "se"), [of(kind, "log_expected_demand") - demand', 'demand = of("primary", "level")\n    return as_factors(rules.envelope(of("primary", "se"), [of(kind, "level") - demand', ["test_under_zero_inflation_the_level_envelope_is_that_of_expected_demand"]),
    ("E4.3", "a level's part 2 is the fit that keeps suspect days", F, "- demand for kind in KINDS[1:]]", "- demand for kind in KINDS[2:]]", ["test_each_of_the_other_two_fits_can_be_the_end_of_the_level_envelope"]),
    ("E4.3", "a level's part 3 is the unpooled fit", F, "- demand for kind in KINDS[1:]]", "- demand for kind in KINDS[1:2]]", ["test_each_of_the_other_two_fits_can_be_the_end_of_the_level_envelope"]),
    ("E4.3", "at the middle of the dev window", F, "levels = level_envelope(fits, len(windows) - 1)", "levels = level_envelope(fits, 0)", ["test_the_level_envelope_can_be_recomputed_from_the_three_fits"]),
    ("E4.7", "the second and the unpooled fit go to the last dev day", F, "got = go(partial(refit, ours, cal, windows, spec, last_dev), [k for k in KINDS", 'got = go(partial(refit, ours, cal, windows, spec, win["last_fit_day"]), [k for k in KINDS', [DAYS]),
    ("E4.7", "the unpooled fit drops suspect days", F, MASK, 'mask = s.mask(keep_suspect=kind in ("keeps_suspect_days", "unpooled"))', [DAYS]),
    ("E4.7", "the second fit keeps them", F, MASK, "mask = s.mask(keep_suspect=False)", [DAYS]),

    ("E5.2", "0.50 to 1.20 of the reference price", R, "return (h >= GRID_PCT[0]) & (h <= GRID_PCT[-1])", "return h > 0", ["test_only_prices_from_050_to_120_of_the_reference_enter_a_fit", DAYS]),
    ("E5.2", "a fit leaves the other days out", F, "return self.listed & self.fitting & self.inside & (keep_suspect | ~self.suspect)", "return self.listed & self.fitting & (keep_suspect | ~self.suspect)", [DAYS, SCORE]),
    ("E5.2", "no cap in the fit", M, "+ self.elasticities(theta)[d.item][:, None] * d.q + theta", "+ np.minimum(self.elasticities(theta)[d.item][:, None] * d.q, math.log(8)) + theta", ["test_the_price_response_has_no_cap_and_the_level_follows_the_reference_price"]),
    ("E5.2", "mean sales come before days are set aside", F, MU_BAR, MU_BAR[:-1] + " & self.inside)", ["test_mean_sales_and_suspect_runs_come_before_days_are_set_aside_for_their_price"]),
    ("E5.2", "suspect runs come before days are set aside", F, SUSPECT, SUSPECT.replace("self.fitting,", "self.fitting & self.inside,"), ["test_mean_sales_and_suspect_runs_come_before_days_are_set_aside_for_their_price"]),
    ("E5.2", "the days removed, by item", F, '"outside_span": s.by_item(listed & ~s.suspect & ~s.inside)', '"outside_span": s.by_item(listed & ~s.inside)', [DAYS]),
    ("E5.2", "the days with a fitted lift above 8, by item", F, "LIFT_CAP = 8.0", "LIFT_CAP = 1.5", ["test_deep_discounts_are_compared_with_the_cap_in_two_ranges"]),
    ("E5.2", "those days and their SKUs by source", F, "sum(v > 0 for v in each)", "len(each)", ["test_lifts_above_the_cap_are_counted_by_source"]),
    ("E5.3", "P19 and P20 from the train windows", F, 'first, last = win["train"][0][0], win["train"][-1][1]\n    cents', 'first, last = win["train"][0][0], win["dev"][1]\n    cents', [TRAIN, "test_the_reads_follow_the_leakage_rules"]),
    ("E5.3", "P22 from the train windows", F, P22, P22.replace("last,", 'win["dev"][1],'), [TRAIN, "test_the_reads_follow_the_leakage_rules"]),
    ("E5.3", "P22 from the train-and-dev stores", F, P22, P22.replace("ours,", 'ours + split["test"],'), [TRAIN, "test_the_reads_follow_the_leakage_rules"]),
    ("E5.5", "the holdout keeps the price rule", F, "return self.listed & ~self.fitting & self.inside & ~rules", "return self.listed & ~self.fitting & ~rules", [SCORE]),

    ("E6.1", "a ratio is in hundredths, a half up", R, "return (200 * cents + reference) // (2 * np.maximum(reference, 1)) * (cents > 0)", "return (100 * cents) // np.maximum(reference, 1) * (cents > 0)", ["test_a_relative_price_is_in_whole_hundredths_a_half_up"]),
    ("E6.1", "a level at a bound is allowed", R, "if m_lo <= m <= m_hi or j == LIST", "if m_lo < m < m_hi or j == LIST", ["test_allowed_levels_are_the_grid_inside_the_bounds_and_list"]),
    ("E6.1", "list is always allowed", R, "if m_lo <= m <= m_hi or j == LIST", "if m_lo <= m <= m_hi", ["test_allowed_levels_are_the_grid_inside_the_bounds_and_list"]),
    ("E6.1", "the items at or beyond a bound", F, '"m_lo": ((x > 0) & (x <= lo))', '"m_lo": ((x > 0) & (x < lo))', [TRAIN]),
    ("E6.1", "the share of lasting changes at a level", F, "else (x > 0) & (x <= m) for m in", "else (x > 0) & (x < m) for m in", ["test_how_much_of_each_allowed_level_rests_on_lasting_changes"]),
    ("E6.1", "the perishable SKUs without a level below list", F, 'perishable = sum(x != "non_perishable" for x, dept', "perishable = sum(True for x, dept", ["test_a_perishable_sku_has_no_markdown_if_its_department_allows_no_level_below_list"]),
    ("E6.1, E6.5", "the question above half of them", F, '> sum(x["perishable_skus"] for x in markdowns) / 2', '>= sum(x["perishable_skus"] for x in markdowns) / 2', ["test_what_hari_is_asked_and_from_which_share_on"]),
    ("E6.2, E6.3", "one day in a hundred lies at or beyond a bound", R, "ONE_IN = 100 ", "ONE_IN = 20 ", ["test_price_bounds_are_charged_ratios_with_one_day_in_a_hundred_beyond"]),

    ("E7.1", "the test stores' fit holds beta_tilde", F, '"test stores"), depts, [p["beta"] for p in fits["primary"]]', '"test stores"), depts, [p["beta"] * 0.8 for p in fits["primary"]]', [TEST_FIT]),
    ("E7.1", "it estimates no elasticity", F, FIT, FIT.replace(", elasticity=elasticity", ""), [TEST_FIT]),
    ("E7.1", "it drops suspect days", F, MASK, 'mask = s.mask(keep_suspect=kind in ("keeps_suspect_days", "test stores"))', [TEST_FIT]),
    ("E7.2 to E7.5", "the question above 5% of the train-and-dev item-stores", F, 'held["floored"] > 0.05 * held["item_stores"]', 'held["floored"] >= 0.05 * held["item_stores"]', ["test_what_hari_is_asked_and_from_which_share_on"]),
    ("E7.2 to E7.5", "that question is not about the test stores' count", F, '"dispersion_limits": {"train_and_dev": held,', '"dispersion_limits": {"train_and_dev": test_stores["report"]["dispersion_limits"],', ["test_only_the_train_and_dev_stores_count_can_ask_the_dispersion_question"]),
    ("E7.2", "floored item-stores are scored at the floor too", F, '"at_k_min": score(np.full(len(log_k), math.log(K_MIN)))', '"at_k_min": score(log_k)', ["test_a_floored_item_store_is_scored_at_the_floor_and_at_its_estimate"]),

    ("event 2929", "a world's k is at most 1,000,000", F, 'min(max(p["k_hat"][j], K_MIN), K_MAX)', 'max(p["k_hat"][j], K_MIN)', ["test_the_dispersion_a_world_gets_is_held_between_the_floor_and_the_ceiling"]),
    ("event 2929", "a world's k is at least 0.01", F, 'min(max(p["k_hat"][j], K_MIN), K_MAX)', 'min(p["k_hat"][j], K_MAX)', ["test_the_dispersion_a_world_gets_is_held_between_the_floor_and_the_ceiling"]),
    ("event 2929", "the item-stores at the ceiling are counted", F, '"capped": sum(x["k_hat"] > K_MAX for x in rows)', '"capped": 0', ["test_the_dispersion_a_world_gets_is_held_between_the_floor_and_the_ceiling"]),
    ("event 2929", "that count triggers nothing", F, 'held["floored"] > 0.05 * held["item_stores"]', 'held["floored"] + held["capped"] > 0.05 * held["item_stores"]', ["test_what_hari_is_asked_and_from_which_share_on"]),

    ("E8.1", "a run-up is the three days before", M, "on[t + 1:t + spec.leads + 1].any()", "on[t:t + spec.leads + 1].any()", ["test_an_event_has_a_column_for_its_day_and_with_leads_one_for_its_run_up"]),
    ("E8.1", "an event after the last day keeps its run-up", F, "columns = [model.shared_columns(cal.dates, cal.events, cal.snap[s], spec) for s in states]", "columns = [model.shared_columns(cal.dates[:days], cal.events[:days], cal.snap[s][:days], spec) for s in states]", ["test_an_event_after_the_last_day_has_its_run_up_and_a_column_on_no_fitted_day_is_named"]),
    ("E8.1", "a type counts once a day", M, "on = np.array([any(e[key] == name for e in day) for day in events])", "on = np.array([sum(e[key] == name for e in day) for day in events])", ["test_an_event_has_a_column_for_its_day_and_with_leads_one_for_its_run_up"]),
    ("E8.1", "a column on no fitted day is no parameter", M, "+ len(named) - len(self.unused) +", "+ len(named) +", ["test_an_event_on_no_fitted_day_has_no_effect_and_is_not_a_parameter"]),
    ("E8.1", "a column on no fitted day is named", F, '"columns_on_no_fitted_day": f.unused', '"columns_on_no_fitted_day": []', ["test_an_event_after_the_last_day_has_its_run_up_and_a_column_on_no_fitted_day_is_named"]),
    ("E8.1", "one fitted day is enough for a column", M, "for x, j in zip(data.x, self.states, strict=True)) > 0", "for x, j in zip(data.x, self.states, strict=True)) > 1", ["test_an_event_on_no_fitted_day_has_no_effect_and_is_not_a_parameter"]),
    ("E8.2", "within 0.001 nats of the best", F, "MARGIN = 0.001 ", "MARGIN = 0.01 ", ["test_tie_rule"]),
    ("E8.2", "then the higher score", F, 'key=lambda r: (r["parameters"], -r["score"])', 'key=lambda r: (r["parameters"], r["score"])', ["test_tie_rule"]),

    ("E9.1", "ranked by h(shelf, item_id)", R, 'ranked = hash_order("shelf", items)', 'ranked = hash_order("sku", items)', ["test_fifty_items_split_fifteen_fifteen_twenty_by_hash_rank"]),
    ("E9.1", "half a place is rounded up", R, "(t * len(ranked) + 5) // 10", "(t * len(ranked)) // 10", ["test_a_half_place_rounds_up"]),

    ("E10.1", "list is no corner", W, "corner = (best != LIST) & ((best == lo) | (best == hi))", "corner = (best == lo) | (best == hi)", ["test_corners_and_gains_are_counted_by_source"]),
    ("E10.1", "the spread of a world's mean draw", W, "log_r[:, mine].mean(axis=1).std(ddof=1)", "log_r[:, mine].std(ddof=1)", ["test_the_draws_spread_is_set_beside_the_departments_standard_error"]),
    ("E10.1", "that spread is over the train worlds", W, 'for w in worlds.values() if w.raw["family"] == "train"])', "for w in worlds.values()])", ["test_the_draws_spread_is_set_beside_the_departments_standard_error"]),
    ("E10.1", "nominal train and dev worlds only", W, 'if w.raw["family"] not in want or w.raw["shift"] or w.raw["variants"]:', "if False:", ["test_only_nominal_train_and_dev_worlds_of_this_parameter_file_are_read"]),
    ("E10.1", "no world is given twice", W, 'first.setdefault(w.raw["world_id"], f)', "first.setdefault(f, f)", ["test_a_world_given_twice_is_refused"]),
    ("E10.1", "more than a tenth of corners is too many", W, 'corners["data"]["share"] > CORNER_LIMIT', 'corners["data"]["share"] >= CORNER_LIMIT', ["test_only_more_than_a_tenth_of_corners_is_too_many"]),
    ("E10.1", "a department's standard error is relative to beta_d", F, "math.sqrt(f.cov[d, d]) / abs(f.theta[d])", "math.sqrt(f.cov[d, d])", ["test_the_files_have_the_documented_form"]),
    ("E10.1", "estimates with the wrong sign are counted", W, "sum(b >= 0 for b in v)", "sum(b >= 1 for b in v)", [SIGNS]),

    ("E11.1", "an unlisted day ends a run", R, "zero = np.concatenate([[False], listed[j] & (sales[j] == 0), [False]])", "zero = np.concatenate([[False], sales[j] == 0, [False]])", ["test_an_unlisted_day_ends_a_run"]),
    ("E11.1", "in the holdout a run keeps its length", F, "~rules.suspect_days(self.data.y, self.listed, self.mu_bar)", "~rules.suspect_days(self.data.y, self.listed & ~self.fitting, self.mu_bar)", [SCORE]),
    ("E11.1", "a fit's runs lie within its days", F, SUSPECT, SUSPECT.replace(" & self.fitting", ""), [SCORE]),
    ("E11.1", "mean sales are those of the fit's days", F, MU_BAR, MU_BAR.replace(" & self.fitting", ""), [SCORE]),
    ("E11.1", "the item-stores that never sold are counted", F, '"no_sale": int((s.mu_bar == 0).sum())', '"no_sale": 0', ["test_an_item_store_that_never_sells_is_counted_and_has_no_suspect_day"]),
    ("E11.2", "28 days or more", F, "DEEP_DAYS = 28 ", "DEEP_DAYS = 1 ", ["test_deep_discounts_are_compared_with_the_cap_in_two_ranges"]),
    ("E11.2", "two ranges, 0.70 the last of the upper", F, '"0.50 to 0.70": (50, 70)', '"0.50 to 0.70": (50, 80)', ["test_a_deep_discount_is_a_day_that_is_not_suspect_in_one_of_two_ranges"]),
    ("E11.2", "the largest is given with its days and units", F, '"the_largest": max(rows, key=lift)', '"the_largest": rows[0]', ["test_deep_discounts_are_compared_with_the_cap_in_two_ranges"]),
    ("E11.2, D-0329", "those three are one item's and closed", F, '{"items": 1, "item": sku["item"],', '{"item": sku["item"],', [NO_NUMBER]),
    ("E11.2", "units expected at the reference price", F, "at_reference = np.exp(eta - f.elasticity[s.data.item][:, None] * s.data.q)", "at_reference = np.exp(eta)", ["test_deep_discounts_are_compared_with_the_cap_in_two_ranges"]),
    ("E11.2", "no suspect day", F, "s.listed & s.fitting & ~s.suspect\n    ranges", "s.listed & s.fitting\n    ranges", ["test_a_deep_discount_is_a_day_that_is_not_suspect_in_one_of_two_ranges"]),
    ("E11.2", "the selected one is counted from its selection fit too", F, '{"candidates": [r["source_counts"] for r in rows], **counts}', '{"candidates": [r["source_counts"] for r in rows if r is not chosen], **counts}', ["test_source_counts_are_given_under_every_specification_and_fit"]),
    ("E11.2", "under zero inflation the units expected are (1 - pi) times the count's mean", F, "* (1 - (0 if logit_pi is None else expit(logit_pi)[:, None]))", "", ["test_the_units_expected_of_a_deep_discount_are_the_fits_mean_at_the_reference_price"]),
    ("E11.3", "equal volumes in the order of h(sku, item_id)", D, "ranked = sorted(eligible, key=lambda x: -volume[x])", "ranked = sorted(eligible, key=lambda x: (-volume[x], x))", ["test_equal_volumes_keep_their_hash_order"]),
    ("E11.4", "Foods is cat_id FOODS", F, 'if cat == "FOODS"}', 'if cat != ""}', ["test_items_are_the_protocols"]),

    ("E7.6, V6", "no count of a test store in the open record", F, '"dispersion_limits": {"train_and_dev": held,', '"dispersion_limits": {"test": test_stores["report"]["dispersion_limits"], "train_and_dev": held,', [OPEN]),
    ("V6", "the open list of reads has no counts", F, '[{k: r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")} for r in files.reads]', "files.reads", [OPEN]),
    ("V6", "no level of a test store in the open record", F, '"level_correlation": level_correlation(ours, depts, fits["primary"]), "deep', '"level_correlation": level_correlation(theirs, depts, tests), "deep', [OPEN]),
    ("V6", "a failed fit of the test stores gives no number", F, "did not converge{'' if test_stores else f' ({e})'}", "did not converge ({e})", ["test_a_failed_fit_of_the_test_stores_is_reported_without_a_number"]),
    ("D-0307", "the open record counts weak item estimates", F, '"of_items": Counter(k.split()[0] for k in names if k not in common)', '"of_items": [k for k in names if k not in common]', ["test_no_value_of_an_item_and_no_table_by_item_is_in_the_open_record"]),
    ("D-0307", "the report by SKU is under blobs/", F, 'closed / "skus.json"', 'Path(out) / "skus.json"', ["test_no_value_of_an_item_and_no_table_by_item_is_in_the_open_record"]),
    ("D-0307", "nothing of the fit is printed", F, "    started, folder, closed = ", "    print(folder)\n    started, folder, closed = ", ["test_nothing_of_the_fit_is_printed"]),
    ("D-0307", "a refused row of sales is reported without its item", D, "raise ValueError(refused.format(SALES, purpose, store)) from None", "raise ValueError(refused.format(SALES, purpose, store) + item) from None", ["test_a_refused_row_of_sales_is_reported_without_its_item_or_a_value"]),
    ("D-0307", "a refused price is reported without its value", D, "is not a number of cents above 0\") from None", "is not a number of cents above 0: {price}\") from None", ["test_a_refused_price_is_reported_without_its_item_or_its_value"]),
    ("D-0329", "four items are too few", F, "FEW, WHOLE = 5,", "FEW, WHOLE = 4,", [NO_NUMBER, FORM, RULE, WORLDS]),
    ("D-0329", "five items are enough", F, "in range(1, FEW)", "in range(1, FEW + 1)", [FORM, RULE]),
    ("D-0329", "one item is too few", F, "in range(1, FEW)", "in range(2, FEW)", [NO_NUMBER, FORM, RULE, WORLDS]),
    ("D-0329", "a table that adds up to a printed total shows no group beside a small one", F, "if any(map(small, groups.values())):", "if False:", [SUMS, SUBTRACTION]),
    ("D-0329", "a table by department adds up as one by class does", F, 'for by in ("by_class", "by_dept", "by_rests_on"):', 'for by in ("by_class", "by_rests_on"):', [SUMS, SUBTRACTION]),
    ("D-0329", "and so does one by what the SKUs rest on", F, 'for by in ("by_class", "by_dept", "by_rests_on"):', 'for by in ("by_class", "by_dept"):', [SUBTRACTION]),
    ("D-0329", "a small group inside a class closes the same group inside the others", F, "elif inside:", "elif False:", [SUBTRACTION, WORKED_OUT, ONE_CLASS, SAYS]),
    ("D-0329", "with too few SKUs of one drawn source the number over both is left out", F, 'if any(map(small, x.get("by_source", {}).values())):', "if False:", [SUBTRACTION, WORKED_OUT]),
    ("D-0329", "and with it the ends apart, whose numbers of SKUs would give it", F, '"says": TOO_FEW, "by_source": x["by_source"]}', '"says": TOO_FEW, **{k: x[k] for k in ("by_source", "by_rests_on") if k in x}}', [SUBTRACTION, WORKED_OUT]),
    ("D-0329", "beside a small department the others do not say how many of their SKUs are drawn", F, "for group in x] if any(map(small, x)) else [", "for group in x] if False else [", [SUBTRACTION, WORLDS]),
    ("D-0329", "the sources are counted by groups of a class", F, 'count = lambda found: {"items": len(found), ', "count = lambda found: {", [SUMS]),
    ("D-0329", "only the open part of a record goes to result.json", F, "published(json.loads(json.dumps(record, default=plain))) | beside", "json.loads(json.dumps(record, default=plain)) | beside", [NO_NUMBER, FORM, WORLDS]),
    ("D-0329", "the whole record is under blobs/", F, 'write(Path(out) / "blobs" / WHOLE, record)', 'write(Path(out) / "blobs" / WHOLE, published(record))', [NO_NUMBER, FORM, WORLDS]),
    ("D-0329", "no record at all of fewer than five items", F, "if len(c.items) < FEW:", "if False:", ["test_with_fewer_than_five_items_in_all_there_is_no_record"]),
    ("D-0329", "what is said of a department's fit is a group's", F, '{"items": len(s.items), "half_decrement"', '{"half_decrement"', [NO_NUMBER, FORM]),
    ("D-0329", "so is its line of estimates", F, '{"dept": d, "items": len(p["items"]), "beta_d"', '{"dept": d, "beta_d"', [NO_NUMBER, FORM]),
    ("D-0329", "and its correlation of levels", F, '{"items": len(p["items"]), "mean_pairwise": mean', '{"mean_pairwise": mean', [FORM]),
    ("D-0329", "the lifts above 8 are counted by groups of a source", F, '{"items": len(each), "skus_with_such_days"', '{"skus_with_such_days"', [FORM]),
    ("D-0329", "a score of floored item-stores is a group's", F, '{"items": total("floored_items"), "item_stores"', '{"items": 5, "item_stores"', ["test_the_score_of_the_floored_item_stores_stays_closed_if_few_items_are_behind_it"]),
    ("D-0329", "corners are counted by groups of a source", W, '{"items": int(of.sum()), "sku_worlds"', '{"sku_worlds"', [WORLDS]),
    ("D-0329", "a department's drawn SKUs are a group of their own", W, '"drawn": {"items": int(mine.sum()), ', '"drawn": {', [WORLDS]),

    ("event 2878, N3", "the list of reads comes from the rows converted", D, 'self._record(purpose, "prices", rows, first_day, last_day)', 'self._record(purpose, "prices", Counter({(i, s): 1 for i in items for s in stores}), first_day, last_day)', ["test_a_store_without_a_record_is_not_in_the_list_of_reads"]),
    ("event 2878, N3", "the item rule converts no price", F, 'files.listed(foods, ours + split["test"], first - 7 * m5.R_REF, files.T, "sku_rule")', 'files.prices(list(foods), ours + split["test"], first - 7 * m5.R_REF, files.T, "sku_rule") > 0', ["test_the_reads_follow_the_leakage_rules"]),
    ("T2.6c-gaps 2.4", "every store is named, the reserve store too", F, '"stores": dict(sorted(files.states.items()))', '"stores": {s: files.states[s] for s in ours.stores}', ["test_the_parameter_file_names_every_store_and_the_calendar_it_was_fitted_with"]),
    ("T2.6c-gaps 2.4", "the calendar's hash", F, '"calendar_sha256": hashes[m5.CALENDAR]', '"calendar_sha256": hashes[m5.SALES]', ["test_the_parameter_file_names_every_store_and_the_calendar_it_was_fitted_with"]),
    ("T2.6c-gaps 2.4", "the test stores' file names its parameter file", F, '"parameters_sha256": sha256(closed / "parameters.json")', '"parameters_sha256": sha256(closed / "skus.json")', ["test_the_test_stores_file_names_the_parameter_file_it_belongs_to"]),
    ("event 3068", "the texts behind the operating rows are not named as the fit's", F, "operating.pop(k, None)", "operating.get(k)", ["test_what_the_operating_parameters_rest_on_has_a_key_of_its_own"]),
    ("event 2888", "the same files give the same bytes", F, '"status": f"written by {CODE}/fit.py; the ledger', '"status": f"{os.environ.get(\'HARNESS_RUN_ID\')} written by {CODE}/fit.py; the ledger', ["test_the_same_files_give_the_same_bytes"]),
    ("T2.6d", "a file fitted to M5 is labelled fitted-M5", F, 'False: "fitted-M5"', 'False: "simulated"', ["test_a_file_fitted_to_m5_says_so_and_does_not_take_the_raw_files_label"]),
    ("lab-calibration", "the holdout's interval coverage comes from the PIT", F, "{k: pit[b] - pit[a] for k, (a, b) in INTERVALS.items()}", '{k: total("inside", k) / n for k in INTERVALS}', ["test_holdout_checks_are_those_of_the_predicted_distribution"]),
    ("lab-calibration", "a residual is divided by the model's own standard deviation", F, "np.sqrt(mean * (1 + mu / k + pi * mu))", "np.sqrt(mean * (1 + mu / k))", ["test_holdout_checks_are_those_of_the_predicted_distribution"]),
    ("lab-calibration", "the residuals' correlation is taken within an item-store", F, "e - (e.sum(axis=1) / np.maximum(on.sum(axis=1), 1))[:, None]", "e", ["test_holdout_checks_are_those_of_the_predicted_distribution"]),
    ("event 2770", "simulated files are refused as M5's", D, "if any(marked) and not simulated:", "if False:", ["test_each_simulated_file_is_refused_on_its_own"]),
    ("D-0151", "the data folder has no default", F, 'p.add_argument("folder", help', 'p.add_argument("folder", nargs="?", default=".", help', ["test_the_data_folder_is_an_argument_without_a_default"]),
    ("D-0312", "a fit can be started from other values", M, "p.start() if start is None else start", "p.start()", ["test_a_zero_inflated_fit_of_slow_sellers_ends_at_the_same_place_from_any_start"]),
    ("D-0312", "a recovery run starts its fits from the true values too", V, "for x in (None, truth.start(s, p)))", "for x in (None, None))", ["test_a_fit_that_starts_from_the_true_values_ends_no_higher_and_would_show_if_it_did"]),
    ("D-0145", "a DATA row's file is one that the ledger has registered", C, "elif file not in registered:", "elif False:", [UNREGISTERED]),
    ("D-0145", "and that has not changed since", C, "if data_files[file] != registered[file]:", "if False:", [UNREGISTERED]),
    ("D-0145", "the ledger's last record of a file counts", C, 'for d in ledger("data_add")}', 'for d in reversed(ledger("data_add"))}', ["test_the_ledgers_last_record_of_a_file_counts"]),
    ("T2.6c round 1", "nothing on real data runs with an old copy of the simulator", F, "if data_origin != ORIGIN[True] and (stale := stale_files()):", "if False:", [STALE]),
    ("T2.6c round 1", "the fit asks before it reads", F, "    refuse_stale_files(ORIGIN[simulated])\n", "", [STALE]),
    ("T2.6c round 1", "the check of the worlds asks too", W, '    fit.refuse_stale_files(table["data_origin"])\n', "", [STALE]),
    ("T2.6c round 1", "the record names the files that differ", F, '"stale_files": stale_files(),', '"stale_files": [],', [STALE]),
    ("round 2", "the fit hashes its code before it runs", F, '"code": code, "versions"', '"code": code_version(), "versions"', ["test_the_code_is_hashed_before_it_runs"]),
    ("round 2", "a recovery run does", V, '"code": code, "checks"', '"code": fit.code_version(), "checks"', ["test_the_code_is_hashed_before_the_recovery_run"]),
    ("round 2", "the check of the worlds does", W, '"code": code, "fit"', '"code": fit.code_version(), "fit"', ["test_the_code_is_hashed_before_the_worlds_are_checked"]),
    ("round 2", "and the worlds that it checks", W, '"sha256": hashes}', '"sha256": {fit.shown(f): fit.sha256(f) for f in worlds}}', ["test_the_code_is_hashed_before_the_worlds_are_checked"]),
    ("round 2", "the study does", S, '"code": code, "what"', '"code": fit.code_version(), "what"', ["test_the_study_hashes_the_code_before_it_runs"]),
    ("round 2", "and gives its set as it was before", S, '"set": spec, ', '"set": simulate.load_set(SET), ', ["test_the_study_hashes_the_code_before_it_runs"]),
    ("round 2", "a simulated set names its settings as they were read", G, '"config_sha256": config,', '"config_sha256": sha256(CONFIG),', ["test_the_sets_file_is_hashed_before_the_set_is_written"]),
    ("round 2", "these breaks name the commit that was cloned", B, '"commit": ' + "commit,", '"commit": ' + 'git("rev-parse", "HEAD"),', ["test_the_breaks_name_the_commit_that_the_clones_were_made_of"]),
    ("round 2", "an estimate of the wrong sign has no s_i and stays out of its errors", V, WRONG_SIGN, WRONG_SIGN.replace("beta < 0", "beta").replace("-beta", "abs(beta)"), ["test_an_estimate_of_the_wrong_sign_has_no_log_and_is_in_no_group"]),
    ("D-0409", "place 1: a lift above 8 comes without its days", F, "sum(v > 0 for v in each)} for source", 'sum(v > 0 for v in each), "days": sum(each)} for source', [HIDDEN, BEHIND, "test_lifts_above_the_cap_are_counted_by_source"]),
    ("D-0409", "place 2: a kind of days is about the items that have such a day", F, '"items": int(np.count_nonzero(by_item))', '"items": len(by_item)', [BEHIND, SAYS, DAYS]),
    ("D-0409", "place 2: it gives no number of days", F, 'return {**{k: v for k, v in x.items() if k != "days"}, "share"', 'return {**x, "share"', [DIGITS, KINDS_AT, ONE_CLASS, SAYS]),
    ("D-0409", "place 2: nor the digits that would give it", F, 'round(x["share"], 3)', 'x["share"]', [DIGITS, ONE_CLASS, SAYS]),
    ("D-0409", "place 2: nor do the listed days stand there, from which others follow", F, "return {**shares(slice(None)), ", 'return {"listed": int(listed.sum()), **shares(slice(None)), ', [HIDDEN, DAYS]),
    ("D-0409", "place 2: a department's price variation has no mean", F, "np.quantile(v, [*q.values()]), strict=True))", 'np.quantile(v, [*q.values()]), strict=True), mean=v.mean())', [EVERY_VALUE, MOVED, VARIATION]),
    ("D-0409", "place 2: and is that of the items whose price moved", F, 'summary(p[key][p["moved"] > 0])', "summary(p[key])", [BEHIND, SAYS, MOVED, VARIATION]),
    ("D-0409", "place 3: the floor's score comes without its days", F, '"item_stores": total("floored"), ', '"item_stores": total("floored"), "days": days, ', [HIDDEN, FLOOR_DAYS]),
    ("D-0409", "place 4: a level is about the items that have a day there", F, "{**share(on & train, on), **having(on), ", '{**share(on & train, on), "items": len(on), ', [BEHIND, SAYS, LEVELS]),
    ("D-0409", "place 4: its lasting share is closed if few items have the other days", F, 'if any(map(small, x.get("by_kind", {}).values())):', "if False:", [KINDS_AT]),
    ("D-0409", "place 4: and those are not lasting", F, "having(on & ~train)", "having(on)", ["test_a_level_says_how_many_items_have_a_lasting_day_there_and_how_many_another"]),
    ("D-0409", "place 5: of five values the median only", F, "if len(v) > FEW else", "if len(v) >= FEW else", [EVERY_VALUE, MOVED, VARIATION]),
    ("D-0409", "for the look: how many items lack a scored holdout day", F, "(s.by_item(~s.fitting & ~on) > 0).sum()", "len(s.items)", [BEHIND]),
    ("D-0409", "beside a small department the others do not say how many of their items moved", F, 'unnumbered = lambda v: {k: unnumbered(w) for', "unnumbered = lambda v: {k: w for", [SUBTRACTION, FORM]),
    ("D-0409", "the test stores' file has the test stores' days", F, "day_counts(c.items, classes, tests)", 'day_counts(c.items, classes, fits["primary"])', ["test_the_test_stores_file_says_of_its_days_how_many_items_have_them"]),
    ("D-0409", "with the corners stands how many SKUs have one", W, "having(corner[:, of]), ", "having(corner[:, of] | True), ", [CORNERS, FEW_CORNERS]),
    ("D-0409", "and how many a SKU-world that is none", W, "having(~corner[:, of])", "having(corner[:, of])", [CORNERS, FEW_CORNERS]),
    ("D-0409", "with the gains over list stands how many SKUs gain", W, "having(g > 0)", "having(g >= 0)", [CORNERS, FEW_CORNERS, WORLDS]),
    ("D-0409", "the loadings are those above 0", W, 'for x in skus if x["loading"] > 0]', "for x in skus]", [SIGNS]),
    ("D-0409", "the truncated masses come without quantiles", W, '"truncated_mass": {"items": len(mass), ', '"truncated_mass": {**summary(mass), ', ["test_the_fits_side_of_the_report"]),
    ("round 4", "a break is caught only if its tests were green before", B, " and not set(base)" + " & set(tests)", "", ["test_a_break_is_caught_only_if_its_tests_were_green_before"]),
    ("event 3349, c", "the study tells the SKUs that a world draws apart by label", S, "if label[i] == source]", "]", ["test_the_study_measures_what_a_recovery_run_does"]),
    ("event 3349, c", "and by omega at its floor", S, '[r for r in rows if r["estimated"]["omega"] < AT_FLOOR]', '[r for r in rows if r["estimated"]["omega"] < 1]', ["test_the_study_tells_the_drawn_skus_apart_by_source_and_by_omega_at_its_floor"]),
    ("event 3587", "the standard error of a coverage has the department as its unit", S, "[pairs for pairs in departments if pairs]", "[[x] for pairs in departments for x in pairs]", ["test_a_coverage_has_a_standard_error_with_the_department_as_the_unit"]),
    ("event 3587", "and allows for the few of them", S, "R / (R - 1) * ", "", ["test_a_coverage_has_a_standard_error_with_the_department_as_the_unit"]),
    ("event 3587", "with omega held the study counts the same SKUs", S, "if label[i] == source]", "if sources[kind][s.items.index(i)] == source]", ["test_the_study_measures_what_a_recovery_run_does"]),
    ("event 3587", "and takes the estimates of that fit", S, "in pairs[kind].items()", 'in pairs["estimated"].items()', ["test_the_study_measures_what_a_recovery_run_does"]),
    ("event 3587", "and leaves them where the fit had omega", S, '[r for r in rows if r["estimated"]["omega"] >= AT_FLOOR]', '[r for r in rows if kind == "held" or r["estimated"]["omega"] >= AT_FLOOR]', ["test_the_study_tells_the_drawn_skus_apart_by_source_and_by_omega_at_its_floor"]),
    ("protocol 3.4", "one unit makes a day with sales", F, "(y > 0).mean(axis=(1, 2))", "(y > 1).mean(axis=(1, 2))", ["test_one_unit_on_a_tenth_of_the_item_store_days_is_enough_and_less_is_not"]),
]


def red(clone: Path, tests) -> list[str]:
    """Those of the named tests that fail in this clone, or cannot run."""
    got = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=no", "-rfE", "-p", "no:cacheprovider", "-k", " or ".join(tests), TESTS], cwd=clone, capture_output=True, text=True, check=False)
    lines = [x.split("::", 1)[1] for x in got.stdout.splitlines() if x.startswith(("FAILED ", "ERROR ")) and "::" in x]
    if got.returncode not in (0, 1) or (got.returncode == 1) != bool(lines):
        raise RuntimeError(f"pytest did not run: {got.stdout[-500:]}{got.stderr[-500:]}")
    return sorted({t for t in tests for x in lines if x.split(" ")[0].split("[")[0] == t})


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python tests/calibration/breaks_t24a.py", description="Which test fails when a ruled point is taken out?")
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=4, help="processes")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    git = lambda *words: subprocess.run(["git", *words], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    if git("status", "--porcelain", "--", CODE, TESTS, CHECK, "configs/calibration"):
        p.error("commit the code and the tests first: the clones hold the last commit")
    commit = git("rev-parse", "HEAD")  # now, since a later one may come while the breaks run
    with tempfile.TemporaryDirectory(prefix="breaks_t24a_") as work, ThreadPoolExecutor(a.jobs) as pool:
        clones = Queue()
        for k in range(a.jobs):
            git("clone", "--quiet", str(ROOT), f"{work}/{k}")
            clones.put(Path(work, str(k)))

        def one(row):
            item, point, file, old, new, tests = row
            clone = clones.get()
            path = clone / CODE / file
            before = path.read_text()
            try:
                if before.count(old) != 1:
                    raise ValueError(f"{item}, {point}: the text to replace is there {before.count(old)} times")
                path.write_text(before.replace(old, new))
                return {"item": item, "point": point, "file": file, "tests": tests, "red": (got := red(clone, tests)), "caught": got == sorted(tests) and not set(base) & set(tests)}
            finally:
                path.write_text(before)
                clones.put(clone)

        base = red(clones.queue[0], sorted({t for *_, tests in BREAKS for t in tests}))
        rows = list(pool.map(one, BREAKS))
    result = {"metrics": {"breaks": len(rows), "caught": sum(x["caught"] for x in rows), "red_without_a_break": len(base)}, "commit": commit,
              "not_caught": [f"{x['item']}, {x['point']}" for x in rows if not x["caught"]], "red_without_a_break": base, "breaks": rows}
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("metrics", "not_caught", "red_without_a_break")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])

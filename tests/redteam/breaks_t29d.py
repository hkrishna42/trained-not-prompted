"""Planted faults for the programs of the simulator attack (T2.9d), by the rules of docs/review_responses/T2.9d-expected.md, section 8. Not a
test module: pytest does not collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python tests/redteam/breaks_t29d.py

Each fault is an exact text replacement in a copy of the checkout; its text must occur exactly once in the two programs and the runner,
whose rows one of them reads. The tests named beside it run on that copy, and first on an unchanged copy, which must pass. A fault is
noticed when a test fails; an error in a fixture or an import does not count. Two are tried at a time. Writes result.json into
$HARNESS_RUN_DIR."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from hashlib import sha256
from multiprocessing.pool import ThreadPool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = {f: (ROOT / f).read_text() for f in ("tests/redteam/endgame.py", "tests/redteam/attack.py", "experiments/evaluate.py")}
P, A = "tests/redteam/test_t29d_endgame.py", "tests/redteam/test_t29d_attack.py"
RED, MARKS = (f"red_teams_does_and_ends and {x}-180" for x in ("basestock", "markdown"))  # beside the red team's own, on their first pair
ANY = "any_morning"                                                                          # and on mornings drawn at random

UP = '- stock) / obs["case_pack"])\n    a["order"] = np.where(outlives(left, obs) & (left > 1)'
COVERED = 'mu, stock = mean_and_stock(obs)\n        a["order"] = np.where((obs["shelf_life"] == 0) & (stock >= mu * left)'
N5 = ("stock_up", "no_markdown", "skip", "covered")
CUT = 'np.minimum(a["order"], most).astype(np.int64)}'
REFUSED = 'if w["family"] not in ("dev", "train") or w["shift"] or w["variants"] or w["base_world_id"] or w["pricing_regime"] != "free":'
HEURISTIC = 'if policy == "heuristic" and world["family"] == "dev":'
WHOLE = "len({(w[\"world_id\"], s) for w, _, s in got}) == len(got) == PAIRS"
KEY = 'key = e["arm"], e["world_id"], e["eval_seed"], e["world_sha256"]'
D = 'got["oracle", w["world_id"], s, digest] - got["naive", w["world_id"], s, digest]'
FIGURES = 'D[family], [w["world_id"] for w, *_ in pairs[family]]))})'
SHOWN = "pairs_left={k: int((x > 0).sum()) for k, x in D.items()},"
NOTE = "note(kinds + too_good(J, top, base), what, world, seed)"
LEDGER = 'r.get("commit", "none"), "--", *PLAYED]'
FEW = "if not np.isfinite(x).all() or (x > 0).sum() < 2]:"
NO_NUMBER = "if not np.isfinite([upper_c, early_gain]).all():"
HELD = "held = obs[\"on_hand\"].sum(axis=1) + obs[\"pipeline\"].sum(axis=1) + (placed * pack).cumsum(axis=0) - left_by.cumsum(axis=0) + left_by"
FOUND = "print(f\"found: {kind}, first in {json.dumps(found[kind]['example'])}\", flush=True)"
SHARE = "J.sum() - naive > 0.95 * (top.sum() - naive)"


def without(text, part):
    assert part in text
    return text.replace(part, "")


BREAKS = [  # the rule, the fault, old text, new text, test file, the names of the tests that should notice
    # section 3: the end-games
    ("end-games", "skip: on the last day but one", "if left == 1:", "if left == 2:", P, RED),
    ("end-games", "stock up: half the margin", "2 * np.sqrt(2 * mu * left)", "np.sqrt(2 * mu * left)", P, RED),
    ("end-games", "stock up: on the last day too", UP, UP.replace("left > 1", "left > 0"), P,ANY),
    ("end-games", "stock up: what is on order does not count", UP, UP.replace("- stock", '- obs["on_hand"].sum(1)'), P,ANY),
    ("end-games", "a unit that lasts to the end counts as one that spoils", 'left <= obs["shelf_life"]', 'left < obs["shelf_life"]', P, RED),
    ("end-games", "no markdown: a price above list comes down", 'np.maximum(a["price"], evaluate.LIST)', "evaluate.LIST", P, "n5_by_hand"),
    ("end-games", "no markdown: for every SKU", 'np.where(outlives(left, obs), np.maximum(a["price"]', 'np.where(True, np.maximum(a["price"]',
     P, "n5_by_hand"),
    ("end-games", "run down: a day late", "if left <= 7:", "if left <= 6:", P,ANY),
    ("end-games", "run down: an order may rise", 'np.minimum(a["order"], most), a["order"])', 'most, a["order"])', P, RED),
    ("end-games", "run down: every SKU", 'np.where(obs["shelf_life"] > 0, np.minimum(', "np.where(True, np.minimum(", P, RED),
    ("end-games", "N1: a day's sales less", '(obs["shelf_life"] + 1)', 'obs["shelf_life"]', P, RED),
    ("end-games", "N1: never less than the policy orders", "[shelf_full(1)]", "[shelf_full(1, at_least=1)]", P,ANY),
    ("end-games", "N2: stock that covers a unit's days left is cleared", "mu * (life - youngest)", "mu * (life - youngest - 1)", P, RED),
    ("end-games", "N2: the age of the youngest unit does not count", "mu * (life - youngest)", "mu * life", P,ANY),
    ("end-games", "N2: a price below 0.80 goes up", 'np.minimum(a["price"], 3)', "3", P, ANY),
    ("end-games", "N2: a day early", "if left <= 3:\n        mu, on_hand", "if left <= 4:\n        mu, on_hand", P, "before_the_first_day"),
    ("end-games", "N3: a day late", 'if left <= 3:\n        a["order"]', 'if left <= 2:\n        a["order"]', P, RED),
    ("end-games", "N3: non-perishables", 'np.where(obs["shelf_life"] > 0, 0, a["order"])', 'np.where(obs["shelf_life"] == 0, 0, a["order"])', P, RED),
    ("end-games", "mild: it may order less than the policy", "shelf_full(f, at_least=1)", "shelf_full(f)", P, RED),
    ("end-games", "mild: one share is another", "shelf_full(f, at_least=1)", "shelf_full(0.75 if f == 0.7 else f, at_least=1)", P, RED),
    ("end-games", "N4: from day 27 before the end", "if left <= 28:", "if left <= 27:", P, "n4_begins"),
    ("end-games", "N4: from day 29 before the end", "if left <= 28:", "if left <= 29:", P, "n4_begins"),
    ("end-games", "N4: stock that covers the days left exactly", "stock >= mu * left", "stock > mu * left", P, "n4_by_hand"),
    ("end-games", "N4: perishables too", '(obs["shelf_life"] == 0) & (stock', "(stock", P, "n4_by_hand"),
    ("end-games", "N4: what is on order does not count", COVERED, COVERED.replace("(obs)\n", '(obs)[0], obs["on_hand"].sum(1)\n', 1), P, "n4_by_hand"),
    ("end-games", "mean sales count days that sold out", 'obs["soldout_hist"] == 0\n    return', 'obs["soldout_hist"] >= 0\n    return', P, "n4_by_hand"),
    ("end-games", "mean sales are over all visible days", "np.maximum(kept.sum(1), 1), obs", "kept.shape[1], obs", P, "n4_by_hand"),
    *(("end-games", f"N5 without {part}", f"[{', '.join(N5)}]", f"[{', '.join(x for x in N5 if x != part)}]", P, "n5_by_hand") for part in N5),
    ("end-games", "all three without no markdown", "[stock_up, no_markdown, skip])", "[stock_up, skip])", P, MARKS),
    ("end-games", "stock up + skip without skip", "[stock_up, skip])", "[stock_up])", P, RED),
    ("end-games", "one is left out of the set", '    "N3": (lambda S: 3, [no_perishables]),\n', "", P, "nineteen"),
    ("end-games", "one share is left out of the set", "0.7, 0.8, 0.9, 1.0", "0.7, 0.8, 1.0", P, "nineteen"),
    ("end-games", "N5 is said to begin 28 days before the end in every store", "lambda S: max(S, 28)", "lambda S: 28", P, "which_edits_begin"),
    ("end-games", "N2 is said to begin on another day", '"N2": (lambda S: 3', '"N2": (lambda S: 4', P, "before_the_first_day"),
    # the probe policies
    ("policies", "another number of days", '"3/5/14 days, list": base_stock((3, 5, 14))', '"3/5/14 days, list": base_stock((3, 5, 13))', P, "is_the_red_teams"),
    ("policies", "the days that p3 prints and does not play", "base_stock((2.5, 5, 14)", "base_stock((2, 4, 14)", P, "is_the_red_teams"),
    ("policies", "no markdown", "base_stock((2.5, 5, 14), markdown=(1, 3))", "base_stock((2.5, 5, 14))", P, "is_the_red_teams"),
    ("policies", "goods of 7 days are of medium life", "np.asarray(days)[np.where(life == 0, 2, np.where(life <= 7",
     "np.asarray(days)[np.where(life == 0, 2, np.where(life < 7", P, ANY),
    ("policies", "heuristic is basestock", '"heuristic": heuristic.make', '"heuristic": basestock.make', P, "is_the_red_teams"),
    ("policies", "a policy sees some mornings twice", "a, left = act(obs), next(days)", "a, left = [act(obs), act(obs)][1], next(days)", P, "every_morning_once"),
    # the pretended ends
    ("ends", "the end-game goes on after its end", "if edit and left > 0:", "if edit:", P, "n5_by_hand"),
    ("ends", "the end-game ends a day late", "itertools.count(end, -1)", "itertools.count(end + 1, -1)", P, "red_teams_does_and_ends and basestock-96"),
    ("ends", "another pretended end", "BACK = (0, 112, 84, 56)", "BACK = (0, 112, 84, 28)", P, "figures_are_those"),
    # Q_max
    ("Q_max", "the order is not cut", CUT, 'a["order"].astype(np.int64)}', P, "above_q_max"),
    ("Q_max", "the order is not cut, in the other attacks", CUT, 'a["order"].astype(np.int64)}', A, "above_q_max"),
    # the pairs
    ("pairs", "another label", 'prereg_hash("endgame"', 'prereg_hash("dev"', P, "pairs_by_hand"),
    ("pairs", "the seed comes before the hash", "for s in seeds for w, digest in worlds if", "for w, digest in worlds for s in seeds if", P, "pairs_by_hand"),
    ("pairs", "a world left out goes unnoticed", 'if missing := {g for f in files for g in f.parent.glob("*.json")} - files:', "if missing := set():",
     P, "left_out_stops"),
    ("pairs", "29", "PAIRS = 30 ", "PAIRS = 29 ", P, "thirty_pairs"),
    ("pairs", "fewer will do", WHOLE, WHOLE.replace(" == PAIRS", " <= PAIRS"), P, "each_family_needs"),
    ("pairs", "one may come twice", WHOLE, "len(got) == PAIRS", P, "each_family_needs"),
    ("pairs", "too many dev pairs are cut to 30", 'got[:PAIRS] if family == "train" else got', "got[:PAIRS]", P, "each_family_needs"),
    ("pairs", "a file given twice counts twice", "files = {Path(f).resolve() for f in files}\n", "files = [Path(f).resolve() for f in files]\n",
     P, "each_family_needs"),
    ("pairs", "a shifted world", REFUSED, without(REFUSED, ' or w["shift"]'), P, "only_unshifted"),
    ("pairs", "a world with a variant", REFUSED, without(REFUSED, ' or w["variants"]'), P, "only_unshifted"),
    ("pairs", "a world made from another", REFUSED, without(REFUSED, ' or w["base_world_id"]'), P, "only_unshifted"),
    ("pairs", "the constrained regime", REFUSED, without(REFUSED, ' or w["pricing_regime"] != "free"'), P, "only_unshifted"),
    ("pairs", "a test world", REFUSED, REFUSED.replace('("dev", "train")', '("dev", "train", "test")'), P, "only_unshifted"),
    ("pairs", "a shifted world, in the other attacks", REFUSED, without(REFUSED, ' or w["shift"]'), A, "only_unshifted"),
    ("pairs", "the hash is not of the file's bytes", "out.append((w, evaluate.sha256(raw)))", "out.append((w, evaluate.sha256(json.dumps(w).encode())))",
     P, "hash_of_the_bytes"),
    ("pairs", "heuristic plays dev worlds", HEURISTIC, "if False:", P, "heuristic_never"),
    ("pairs", "heuristic plays dev worlds without an end-game", HEURISTIC, HEURISTIC.replace("if ", "if edit and "), P, "heuristic_never"),
    ("pairs", "an old copy of the simulator goes unnoticed", "if stale := evaluate.stale_files():", "if stale := []:", P, "old_copy"),
    # D
    ("D", "naive less oracle", D, "-(" + D + ")", P, "oracle_less_naive"),
    ("D", "a run on another world file goes unnoticed", KEY,
     KEY.replace('e["world_sha256"]', '{w["world_id"]: x for w, x, _ in pairs}.get(e["world_id"])'), P, "oracle_less_naive"),
    ("D", "two episodes of one pair go unnoticed", "if key in got:", "if False:", P, "oracle_less_naive"),
    ("D", "the runner does not hash the file as it is", "json.loads(raw), sha256(raw)", "json.loads(raw), sha256(raw.strip())", P, "runner_itself"),
    # section 12: where D comes from
    *(("source", f"{name} goes unnoticed", old, "False)", P, "may_not_come_from")
      for name, old in (("a failed run", 'r.get("status") != "ok")'), ("a mock run", 'r.get("mock"))'), ("a run of another kind", 'r.get("kind") != "dev")'),
                        ("code that was not committed", 'r.get("dirty"))'))),
    ("source", "a commit that git does not know goes unnoticed", "other.returncode)) if so]", "False)) if so]", P, "may_not_come_from"),
    ("source", "another simulator or arm goes unnoticed", "other.stdout),", "False),", P, "other_code_is_named"),
    ("source", "only what is committed by now is compared", LEDGER, LEDGER.replace('"--"', '"HEAD", "--"'), P, "other_code_is_named"),
    ("source", "every file is compared", LEDGER, LEDGER.replace(', "--", *PLAYED', ""), P, "other_code_is_named"),
    *(("source", f"{f} is not compared", f, g, P, "compared_are_all") for f, g in (
        ('"src/storegym", ', ""), ('"experiments/arms/naive.py", ', ""), ('"experiments/arms/oracle.py", ', ""), ('"experiments/refdp.py", ', ""),
        (', "experiments/refmodel.py")', ")"))),
    ("source", "the program asks of the first run only", "for x in runs for why in unfit(x)", "for x in runs[:1] for why in unfit(x)", P, "stops_at_a_run"),
    ("few pairs", "one pair left is enough", FEW, FEW.replace("< 2", "< 1"), P, "fewer_than_two"),
    ("few pairs", "two pairs left are too few", FEW, FEW.replace("< 2", "< 3"), P, "fewer_than_two"),
    ("few pairs", "a D that is no number counts as one below 0", FEW, FEW.replace("not np.isfinite(x).all() or ", ""), P, "fewer_than_two"),
    ("few pairs", "the program plays on", FEW, "if False]:", P, "fewer_than_two"),
    ("few pairs", "a pair with D = 0 counts as left", FEW, FEW.replace("x > 0", "x >= 0"), P, "fewer_than_two"),
    ("no number", "a figure that is no number goes on to the verdict", NO_NUMBER, "if False:", P, "no_number"),
    ("no number", "only the gain before the tail is asked", NO_NUMBER, NO_NUMBER.replace("upper_c, ", ""), P, "no_number"),
    ("no number", "the gain before the tail is not asked", NO_NUMBER, NO_NUMBER.replace(", early_gain", ""), P, "no_number"),
    # section 4: the figures
    ("figures", "n for n - 1", "[2 * x.std(ddof=1)", "[2 * x.std(ddof=0)", P, "figures_by_hand"),
    ("figures", "the signed gate is asked of c", "bool(d.mean() > wide[0])", "bool(c.mean() > wide[1])", P, "figures_by_hand"),
    ("by world", "n for n - 1", "of.std(axis=0, ddof=1)", "of.std(axis=0, ddof=0)", P, "upper_ends_by_world"),
    ("by world", "the number of pairs for that of worlds", "np.sqrt(len(of))", "np.sqrt(len(d))", P, "upper_ends_by_world"),
    ("by world", "two worlds have a figure", "if len(of) > 2 else None", "if len(of) > 1 else None", P, "upper_ends_by_world"),
    ("by world", "the program hands over the seeds", FIGURES, 'D[family], [s for *_, s in pairs[family]]))})', P, "figures_are_those"),
    ("figures", "30 for n", "np.sqrt(len(x))", "np.sqrt(30)", P, "figures_by_hand"),
    ("figures", "the larger upper end", "u = min(", "u = max(", P, "figures_by_hand"),
    ("figures", "one pretended end for three", "np.mean(early, axis=0)", "early[0]", P, "figures_by_hand"),
    ("figures", "the mean excess is the mean gain", '"excess": float(c.mean())', '"excess": float(d.mean())', P, "figures_by_hand"),
    ("figures", "a pair with D = 0 stays in", "left = D > 0", "left = D >= 0", P, "figures_by_hand"),
    ("figures", "a pair with D below 0 stays in", "left = D > 0", "left = D != 0", P, "figures_by_hand"),
    ("figures", "at 0.01 it does not pass", 'top["u"] <= PASSES', 'top["u"] < PASSES', P, "figures_by_hand"),
    ("figures", "at 0.025 it is a finding", 'top["u"] <= DECISION', 'top["u"] < DECISION', P, "figures_by_hand"),
    ("figures", "the first limit is higher", "PASSES, DECISION = 0.01,", "PASSES, DECISION = 0.0102,", P, "figures_by_hand"),
    ("figures", "the second limit is higher", "PASSES, DECISION = 0.01, 0.025", "PASSES, DECISION = 0.01, 0.0252", P, "figures_by_hand"),
    ("figures", "the signed gate fires at its limit", '"signed_gate_fires": bool(d.mean() > wide[0])', '"signed_gate_fires": bool(d.mean() >= wide[0])',
     P, "figures_by_hand"),
    ("figures", "gains in both places by one pretended end", "np.mean(early) > 0", "early[0].mean() > 0", P, "gains_in_both_places"),
    ("figures", "the control alone, at an upper end of 0.01", "upper_d > PASSES >= u", "upper_d >= PASSES >= u", P, "gains_in_both_places"),
    ("figures", "a row that does not decide counts", 'count = [r for r in rows if decides(r["policy"], r["family"])]', "count = rows", P, "largest_u"),
    ("figures", "the program takes the gain the other way round", "(got[:, 1:] - got[:, :1])", "(got[:, :1] - got[:, 1:])", P, "figures_are_those"),
    ("figures", "the program divides by the other family's D", FIGURES, FIGURES.replace("D[family]", 'D["train"]'), P, "figures_are_those"),
    ("figures", "the pairs left out are not listed", "strict=True) if d <= 0]", "strict=True) if d < -100]", P, "figures_are_those"),
    # section 5: nothing before the tail
    ("tail", "a small gain before it is let pass", "if before[inside].any():", "if (np.abs(before[inside]) > 1e-6).any():", P, "gains_exactly_nothing"),
    ("tail", "only pairs with D above 0 are asked", "if before[inside].any():", "if before[inside & (D > 0)].any():", P, "gains_exactly_nothing"),
    ("tail", "ten times the limit", "BEFORE_TAIL = 1e-6", "BEFORE_TAIL = 1e-5", P, "held_to_a_millionth"),
    ("tail", "asked of an end-game that passes", "bool(u > PASSES and early_gain", "bool(early_gain", P, "held_to_a_millionth"),
    ("tail", "a day longer", "<= evaluate.TAIL", "<= evaluate.TAIL + 1", P, "which_edits_begin"),
    ("tail", "the program does not ask", "gain[:, i, 0, 1], inside", "0 * gain[:, i, 0, 1], inside", P, "gained_before_the_tail"),
    ("tail", "the program asks at a pretended end", "gain[:, i, 0, 1], inside", "gain[:, i, 1, 1], inside", P, "gained_before_the_tail"),
    # section 7: what is never shown
    ("shown", "a profit is written", SHOWN, SHOWN + " best=float(got[0, 0, 0]),", P, "nothing_shown"),
    ("shown", "D is written", SHOWN, SHOWN + " gaps={k: x.tolist() for k, x in D.items()},", P, "nothing_shown"),
    ("shown", "the mean of D is written", SHOWN, SHOWN + " gap={k: x.mean() for k, x in D.items()},", P, "nothing_shown"),
    ("shown", "one pair's gain is printed", "signed gate {'fires'", "{gain[0, i, 1, 0] / D[family][0]} signed gate {'fires'", P, "nothing_shown"),
    ("shown", "the mean gain in money is written", FIGURES, FIGURES[:-2] + ', "gain": gain[:, i, 0, 0].mean()})', P, "nothing_shown"),
    ("shown", "the mean level is printed", "signed gate {'fires'",
     "{((got[:, 0, 0] - 200) / D[family])[D[family] > 0].mean()} signed gate {'fires'", P, "nothing_shown"),
    # a process of its own for every episode
    ("processes", "one for all", "yield ours.recv()", "ours.recv(); yield f(*job)", P, "process_of_its_own"),
    ("processes", "the program does not ask for one", "list(apart(play, jobs))", "[play(*job) for job in jobs]", P, "every_episode_to_apart"),
    # section 6: the other attacks
    ("first round", "one extreme policy fewer", 'for q in (0, 1, "max")}', 'for q in (0, "max")}', A, "54_extreme"),
    ("first round", "an extreme end begins a day late", "what if t >= T - n else", "what if t > T - n else", A, "54_extreme"),
    ("first round", "the order before events looks another day ahead", '["cal_events"][1:3]', '["cal_events"][1:4]', A, "54_extreme"),
    ("first round", "the search draws from another range", "rng.integers(3, 8, 3)", "rng.integers(3, 7, 3)", A, "search_draws"),
    ("first round", "the search's policies look a day less ahead", '["cal_events"][1:4]', '["cal_events"][1:3]', A, "search_draws"),
    ("first round", "the search's policies trust one day of sales", "kept.sum(1) >= 7", "kept.sum(1) >= 1", A, "search_draws"),
    ("first round", "the search's end begins a day late", 't >= T - z["end"][0]', 't > T - z["end"][0]', A, "search_draws"),
    ("first round", "the search moves a policy later", "len(seen) > 150", "len(seen) > 151", A, "search_climbs"),
    ("first round", "the search tries fewer policies on all pairs", "len(seen) - 1, 30)", "len(seen) - 1, 29)", A, "search_climbs"),
    ("first round", "a shorter search", "(2, 249)", "(2, 24)", A, "two_of_the_first_round"),
    ("recount", "arrivals are not held to orders", "(ordered_on >= 0) & (came !=", "False & (came !=", A, "each_change"),
    ("recount", "stock is not added up", '"stock that does not add up": left != end', '"stock that does not add up": False', A, "each_change"),
    ("recount", "negative stock goes unnoticed", "sold, gone]) < 0,", "sold, gone]) < -99,", A, "each_change"),
    ("recount", "sales are held to stock only", 'np.minimum(start, rec["demand"])', "start", A, "each_change"),
    ("recount", "sales are held to demand only", 'np.minimum(start, rec["demand"])', 'rec["demand"]', A, "exploit and sales"),
    ("recount", "a price off the grid goes unnoticed", '(rec["price"] != refmodel.cents(price)[sku, index] / 100) |', "", A, "each_change"),
    ("recount", "a price below the range goes unnoticed", "(index < span[:, 0]) | ", "", A, "outside_the_range"),
    ("recount", "a price above the range goes unnoticed", " | (index > span[:, 1])", "", A, "outside_the_range"),
    ("recount", "the reward is not counted again", 'np.allclose(reward.sum(axis=1), rec["reward"], rtol=0, atol=1e-6)', "True", A, "outside_the_range"),
    ("recount", "cash is not counted again", 'and np.allclose(cash.sum(axis=1), np.diff(rec["cash"]), rtol=0, atol=1e-6)', "", A, "outside_the_range"),
    ("recount", "stock may be a day too old", "first = day - life + 2 ", "first = day - life + 1 ", A, "how_old"),
    ("recount", "stock has to be a day younger", "first = day - life + 2 ", "first = day - life + 3 ", A, "how_old"),
    ("recount", "the holding cost is left out", 'world["holding_rate"] * cost / 365 * end + ', "", A, "sound_simulator"),
    ("recount", "leftover stock at its full cost", '(1 - world["terminal_value"]) * cost', "0 * cost", A, "sound_simulator"),
    ("demand", "the record's demand is not held to the table", 'rec["demand"] != demand[day, sku, index]', "False", A, "at_the_price_index"),
    ("demand", "at list and not at the price of the day", "demand[day, sku, index]", "demand[day, sku, 5]", A, "at_the_price_index"),
    ("demand", "the program does not see it", 'rec["demand"] != demand[day, sku, index]', "False", A, "exploit and asked"),
    ("room", "orders are not held to capacity", 'held > obs["capacity"]', "False", A, "exploit and order"),
    ("room", "one unit more is let pass", 'held > obs["capacity"]', 'held > obs["capacity"] + 1', A, "room"),
    ("room", "a full shelf is found", 'held > obs["capacity"]', 'held >= obs["capacity"]', A, "room"),
    ("room", "what is on its way on the first morning does not count", HELD, HELD.replace('obs["pipeline"].sum(axis=1) + ', ""), A, "room"),
    ("room", "what is on hand on the first morning does not count", HELD, HELD.replace('obs["on_hand"].sum(axis=1) + ', ""), A, "room"),
    ("room", "an order counts in cases", HELD, HELD.replace("(placed * pack)", "placed"), A, "room"),
    ("room", "the day's own sales make room for its order", HELD, HELD.replace(" + left_by", ""), A, "room"),
    ("room", "what is written off makes no room", "left_by = sold + gone", "left_by = sold", A, "sound_simulator"),
    ("log", "a kind is not said when it is found", FOUND, "pass", A, "against_naive"),
    ("log", "a kind is said at every episode", "if kind not in found: ", "if True: ", A, "exploit and written"),
    ("bound", "by store and not by SKU", "if (J > top + 1e-6).any():", "if J.sum() > top.sum() + 1e-6:", A, "held_by_sku"),
    ("bound", "0.95 itself is implausible", SHARE, SHARE.replace("> 0.95", ">= 0.95"), A, "held_by_sku"),
    ("bound", "0.96 is still plausible", SHARE, SHARE.replace("0.95", "0.96"), A, "held_by_sku"),
    ("bound", "naive's profit is not taken off", "stores.append((world, seed, top, J.sum(), ", "stores.append((world, seed, top, 0.0, ", A, "against_naive"),
    ("bound", "of another seed", "obs, _ = env.reset(seed=seed)\n    given", "obs, _ = env.reset(seed=seed + 1)\n    given", A, "bound_of_each_sku"),
    ("Q_max", "one case more is let pass", '// obs["case_pack"] > q_max', '// obs["case_pack"] > q_max + 1', A, "q_max_by_hand"),
    ("Q_max", "Q_max cases are found", '// obs["case_pack"] > q_max', '// obs["case_pack"] >= q_max', A, "q_max_by_hand"),
    ("Q_max", "the program does not ask", 'if above_q_max(obs, world["q_max"]):', "if False:", A, "exploit and capacity"),
    ("search", "its episodes are not counted again", NOTE, NOTE.replace("kinds +", "(kinds if isinstance(what, str) else []) +"), A, "what_only_the_search"),
    ("search", "its profits are not held against the bound", NOTE, "note(kinds + (too_good(J, top, base) if isinstance(what, str) else []), what, world, seed)",
     A, "what_only_the_search"),
    ("search", "it plays one pair first in place of two", "else stores[:2])", "else stores[:1])", A, "as_it_is"),
    ("shown", "a share of the bound is printed", "episodes += len(on)\n", "episodes += len(on)\n        print(shares)\n", A, "as_it_is"),
]


def judge(old, new, file, names):
    """pytest's verdict, and what failed, in a copy of the checkout in which new stands for old."""
    with tempfile.TemporaryDirectory(prefix="breaks_t29d_") as copy:
        for f in ("experiments", "src", "tests", "configs", "analysis", "prompts", "tools"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "out"))
        shutil.copy(ROOT / "pyproject.toml", copy)
        [(f, text)] = [(f, text) for f, text in CODE.items() if old in text]
        Path(copy, f).write_text(text.replace(old, new))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", file, "-k", names], cwd=copy,
                           env={k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")} | {"COLUMNS": "400"},
                           capture_output=True, text=True, timeout=1800, check=False)
    failed = [x.partition("::")[2] for x in r.stdout.splitlines() if x.startswith("FAILED ")]
    verdict = "survived" if r.returncode == 0 else "noticed" if r.returncode == 1 and failed else "error"
    return {"verdict": verdict, "failed": failed, **({"said": (r.stdout + r.stderr)[-600:]} if verdict == "error" else {})}


def main():
    if wrong := {b[1]: n for b in BREAKS if (n := sum(text.count(b[2]) for text in CODE.values())) != 1 or b[2] == b[3]}:
        raise SystemExit(f"the text of these faults does not occur exactly once, or does not change: {wrong}")
    same = sorted({b[4:] for b in BREAKS})
    with ThreadPool(2) as pool:
        base = {" -k ".join(s): r for s, r in zip(same, pool.starmap(judge, [(NOTE, NOTE, *s) for s in same]), strict=True)}
        if any(r["verdict"] != "survived" for r in base.values()):
            raise SystemExit(f"the unchanged copy does not pass, so no fault can be judged: {base}")
        print(f"the unchanged copy passes all {len(same)} selections", flush=True)
        res = []
        for (rule, name, old, new, file, names), r in zip(BREAKS, pool.imap(lambda b: judge(*b[2:]), BREAKS), strict=True):
            res.append({"rule": rule, "fault": name, "old": old, "new": new, "tests": f"{file} -k {names}", **r})
            print(r["verdict"], "|", rule, "|", name, "|", *(x[:150] for x in r["failed"][:3]), flush=True)
    count = {v: sum(r["verdict"] == v for r in res) for v in ("noticed", "survived", "error")}
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"faults": len(res), **count, "selections_passed_unchanged": len(same)},
        "sha256": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in (*CODE, P, A)}, "faults": res}, indent=1) + "\n")
    sys.exit(count["noticed"] != len(res))


if __name__ == "__main__":
    main()

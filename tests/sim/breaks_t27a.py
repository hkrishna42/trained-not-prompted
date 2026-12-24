"""Deliberate breaks of storegym.text for T2.7a's tests (test-engineer). Not a test module: pytest does not
collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t27a.py

T2.7a's tests were written after text.py, so each is shown by a break instead of a first failure. Each
break is exact text replacements in a copy of the checkout's src/storegym/text.py, with T2.3b's helpers
(breaks_t23b.py: an edit whose text does not occur exactly once stops the driver, and every run checks
that storegym imports from the copy). The label breaks change render and parse_observation together, so
T2.2's parity tests stay green and only the label tests can see them (D-0183). The breaks after the label
breaks (round 2) are written for text.py as D-0185 fixed it: its FENCE, the _number hook and EXPONENT;
fence-marked-json-refused's anchor moved to that FENCE too. On text.py before the fix those anchors do not
exist, and the driver stops with SystemExit naming the break.
The breaks of round 3 (T2.7b) move EXPONENT's threshold from 18 to 19 digits, alone and with Decimal's
errors caught as a whole-day fallback, and narrow FENCE to D-0190's rejected options (b) and (c), or
widen the closing line's indent to any space.

SELECT runs against each copy and against an unchanged copy (the base): the four test files that call
storegym.text (every other file only imports it, through storegym/__init__.py). A break is caught when
every T2.7a case it names passes on the base and fails on the break. breaks.json records, per break,
named_red, named_not_red, extra_red (other cases of SELECT it turns red) and each red case's message.
Writes breaks.json and result.json into $HARNESS_RUN_DIR (or the folder given as argv[1]).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from breaks_t23b import ROOT, _copy, _is, _pytest, _red

NEW = ["tests/sim/test_text_reply.py", "tests/sim/test_text_labels.py"]
SELECT = [*NEW, "tests/sim/test_text_wrapper.py", "tests/sim/test_bounds.py"]
R, L = NEW[0] + "::test_", NEW[1] + "::test_"
ALONE, FENCED = R + "one_json_object_alone_is_read", R + "one_json_object_inside_one_code_fence_is_read"
NOT_ONE = R + "anything_but_one_object_alone_or_in_one_fence_cannot_be_parsed"
PRICES = R + "prices_are_read_exactly_and_only_grid_prices_are_usable"
ORDERS = R + "orders_are_read_exactly_and_only_whole_non_negative_numbers_are_usable"
NUMERAL = R + "a_decimal_string_holds_a_plain_decimal_numeral_only"
REPEAT = R + "a_repeated_key_in_any_object_makes_the_reply_unparseable"
TIES = R + "a_price_two_levels_share_maps_to_the_level_nearest_list"
OUTSIDE = R + "a_grid_price_outside_the_allowed_range_is_passed_on_and_the_view_clips_it"
QMAX = R + "an_order_above_q_max_is_set_to_q_max_and_flagged_and_is_not_a_clip"
SET_DOWN_FB = R + "a_set_down_is_reported_even_when_the_sku_falls_back"
PER_SKU = R + "each_sku_falls_back_alone_on_an_unusable_or_missing_field"
FALLBACK = R + "fallback_action_keeps_yesterdays_charged_level_and_orders_nothing"
LABELS = R + "only_the_labels_s01_to_sn_are_read_and_other_keys_are_ignored"
NOTES = R + "notes_are_returned_as_given_when_a_string_else_empty"
R_NUMBERS = R + "rules_text_states_no_number_but_its_step_numbers_and_the_flag_values"
R_WORDS = R + "rules_text_names_no_episode_length_identity_true_value_split_or_demand_coefficient"
R_FORM = R + "the_reply_form_in_the_rules_text_is_the_one_the_parser_reads"
R_DAY = R + "the_rules_texts_held_weekday_is_the_one_the_simulator_holds_to"
TOK_ANY = R + "token_count_is_d0179s_definition_on_any_text"
TOK_HAND = R + "token_count_on_the_wrappers_texts_and_hand_counted_vectors"
HIST, PIPE, AGE = (L + "history_rows_are_the_days_they_name_oldest_first", L + "on_order_cells_are_units_by_days_since_ordered",
                   L + "on_hand_cells_are_units_by_age_with_age_0_on_arrival")
TERMS, SKU, ALLOWED, CAL = (L + "store_terms_are_the_worlds_and_the_regime_word_is_its_own",
                            L + "each_sku_line_carries_its_own_skus_book_values",
                            L + "allowed_prices_list_each_allowed_levels_grid_price_and_multiplier",
                            L + "calendar_lines_name_each_days_weekday_events_and_snap")
TOKENS = [TOK_ANY, TOK_HAND]
INFO = R + "a_code_fence_with_another_info_string_or_crlf_line_ends_is_still_one_fence"
D185_READ = R + "a_three_backtick_fence_with_any_info_string_and_any_line_end_is_read"
D185_REFUSED = R + "tilde_longer_unclosed_and_crowded_fences_are_refused"
EMPTY = R + "an_empty_skus_object_parses_and_every_sku_falls_back_on_its_own"
LENGTH = R + "numbers_of_any_length_are_read"
LONG_EXP = R + "a_number_whose_exponent_has_any_number_of_digits_is_read"
EXP_EDGE = R + "an_exponent_at_decimals_limit_is_read_and_never_raises"
EXP_BAND = R + "a_number_whose_exponent_is_near_decimals_limits_is_read_by_its_value"
INDENT = R + "any_spaces_and_tabs_may_indent_a_fence_line_and_any_space_may_surround_the_fence"


def fence(pattern):
    """The FENCE line of text.py with `pattern` as its regular expression."""
    return f'FENCE = re.compile(r"{pattern}", re.DOTALL)'


NEW_FENCE = fence(r"\s*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```\s*")  # D-0185

LOADS = "msg = json.loads(fenced[1] if fenced else reply,"
ORDER_OK = "if order is not None and order >= 0 and order == order.to_integral_value():"
AT_CENT = "price == Decimal(int(grid[i, j])).scaleb(-2)]"
SET_DOWN = "report[\"order_set_down\"][i] = False, order > q_max"
FB = 'report["fallback"] = report["price_unusable"] | report["order_unusable"]'
YESTERDAY = 'yesterday = np.abs(np.asarray(obs["price_hist"])[:, -1, None] - MULT).argmin(axis=1)'
ENTRY = 'entry = msg["skus"].get(f"S{i + 1:02d}")'
COUNT = "return max(len(PIECES.findall(text)), math.ceil(len(text.encode()) / BYTES_PER_TOKEN))"
SAME_RULES = "How the store works. The same rules hold every day."
MULTIPLIER = "(x{GRID[j]:.2f})\""
T = "text.py"

BREAKS = [  # (name, [(file, old, new)], T2.7a cases it must turn red)
    # the form: one JSON object, alone or in one fence (D-0180)
    ("bare-json-refused", [(T, LOADS, 'msg = json.loads(fenced[1] if fenced else "",')], [ALONE]),
    ("whitespace-around-json-refused", [(T, LOADS, 'msg = json.loads(fenced[1] if fenced else reply if reply == reply.strip() else "",')],
     [ALONE]),
    ("fence-refused", [(T, "fenced = FENCE.fullmatch(reply) if isinstance(reply, str) else None", "fenced = None")], [FENCED]),
    ("fence-marked-json-refused", [(T, r'FENCE = re.compile(r"\s*```[^`\r\n]*', r'FENCE = re.compile(r"\s*```[ \t]*')],
     [FENCED]),  # anchor moved to D-0185's FENCE; the same mutation: no info string is read
    ("first-object-found-anywhere", [(T, LOADS, 'msg = json.loads(fenced[1] if fenced else re.search(r"\\{.*\\}", reply, re.DOTALL)[0],')],
     [NOT_ONE]),
    ("fence-found-anywhere", [(T, "fenced = FENCE.fullmatch(reply)", "fenced = FENCE.search(reply)")], [NOT_ONE]),
    ("skus-not-checked-for-an-object", [(T, 'or not isinstance(msg.get("skus"), dict):', 'or "skus" not in msg:')], [NOT_ONE]),
    ("unusable-flags-start-clear", [(T, '"price_unusable": np.ones(n, dtype=bool),', '"price_unusable": np.zeros(n, dtype=bool),'),
                                    (T, '"order_unusable": np.ones(n, dtype=bool),', '"order_unusable": np.zeros(n, dtype=bool),')],
     [NOT_ONE, PER_SKU]),
    # a repeated key (D-0180)
    ("repeated-key-last-wins", [(T, "if len({k for k, _ in pairs}) < len(pairs):", "if False:")], [REPEAT, R_FORM]),
    ("repeated-key-checked-only-in-sku-entries",
     [(T, "if len({k for k, _ in pairs}) < len(pairs):",
       'if len({k for k, _ in pairs}) < len(pairs) and any(k in ("price", "order") for k, _ in pairs):')], [REPEAT]),
    # numbers and decimal strings, read exactly (14.2, D-0180)
    ("json-numbers-through-float", [(T, "return Decimal(v) if Decimal(v).is_finite() else None",
                                     "return Decimal(repr(float(v))) if Decimal(v).is_finite() else None")], [PRICES, ORDERS]),
    ("strings-through-float", [(T, "return Decimal(v) if NUMERAL.fullmatch(v) else None",
                                "return Decimal(repr(float(v))) if NUMERAL.fullmatch(v) else None")], [PRICES, ORDERS]),
    ("price-rounded-to-the-cent", [(T, AT_CENT, 'price.quantize(Decimal("0.01")) == Decimal(int(grid[i, j])).scaleb(-2)]')], [PRICES]),
    ("off-grid-price-snapped-to-the-nearest-level",
     [(T, "levels = [j for j in range(len(GRID)) if price is not None and " + AT_CENT,
       "levels = [] if price is None else [min(range(len(GRID)), key=lambda j: abs(price - Decimal(int(grid[i, j])).scaleb(-2)))]")],
     [PRICES]),
    ("exponent-strings-accepted", [(T, 'NUMERAL = re.compile(r"-?[0-9]+(?:\\.[0-9]+)?")',
                                    'NUMERAL = re.compile(r"-?[0-9]+(?:\\.[0-9]+)?(?:[eE][-+]?[0-9]+)?")')], [NUMERAL]),
    ("booleans-read-as-numbers", [(T, "if isinstance(v, bool) or not isinstance(v, (int, Decimal)):",
                                   "if not isinstance(v, (int, Decimal)):")], [ORDERS]),
    ("negative-orders-accepted", [(T, ORDER_OK, "if order is not None and order == order.to_integral_value():")],
     [ORDERS, SET_DOWN_FB]),
    ("fractional-orders-floored", [(T, ORDER_OK, "if order is not None and order >= 0:")], [ORDERS, SET_DOWN_FB]),
    # the grid's ties and range (14.2, D-0180)
    ("ties-to-the-lowest-level", [(T, "min(levels, key=lambda j: abs(j - LIST))", "min(levels)")], [TIES]),
    ("ties-to-the-highest-level", [(T, "min(levels, key=lambda j: abs(j - LIST))", "max(levels)")], [TIES]),
    ("ties-unusable", [(T, "if levels:  # levels at one price", "if len(levels) == 1:  # levels at one price")], [TIES]),
    ("outside-range-unusable", [(T, AT_CENT, ('price == Decimal(int(grid[i, j])).scaleb(-2) and '
                                              'obs["price_range"][i][0] <= j <= obs["price_range"][i][1]]'))], [OUTSIDE]),
    # an order above Q_max (14.2, D-0178)
    ("orders-above-q_max-unusable", [(T, ORDER_OK, "if order is not None and 0 <= order <= q_max and order == order.to_integral_value():")],
     [QMAX, SET_DOWN_FB]),
    ("set-down-not-flagged", [(T, SET_DOWN, 'report["order_set_down"][i] = False, False')], [QMAX, SET_DOWN_FB]),
    ("set-down-off-by-one", [(T, SET_DOWN + "\n            order_q[i] = q_max if order > q_max else int(order)",
                              ('report["order_set_down"][i] = False, order >= q_max\n'
                               "            order_q[i] = q_max if order >= q_max else int(order)"))], [QMAX]),
    ("q_max-fixed-at-64", [(T, 'int(action_space["order"].nvec[0]) - 1', "64")], [QMAX]),
    ("set-down-cleared-on-fallback", [(T, FB, FB + '\n    report["order_set_down"] &= ~report["fallback"]')], [SET_DOWN_FB]),
    # per-SKU flags and the fallback (14.2, D-0034, D-0180)
    ("fallback-to-list", [(T, YESTERDAY, 'yesterday = np.full(len(obs["price_hist"]), LIST)')], [PER_SKU, FALLBACK, NOT_ONE]),
    ("fallback-reads-the-oldest-day", [(T, YESTERDAY, YESTERDAY.replace("[:, -1, None]", "[:, 0, None]"))],
     [PER_SKU, FALLBACK, NOT_ONE]),
    ("fallback-keeps-the-good-order", [(T, 'action["order"] = np.where(report["fallback"], 0, order_q)',
                                        'action["order"] = np.where(report["order_unusable"], 0, order_q)')], [PER_SKU]),
    ("fallback-keeps-the-good-price", [(T, 'action["price"] = np.where(report["fallback"], action["price"], price_idx)',
                                        'action["price"] = np.where(report["price_unusable"], action["price"], price_idx)')],
     [PER_SKU]),
    ("fallback-only-when-both-unusable", [(T, FB, FB.replace(" | ", " & "))], [PER_SKU]),
    # labels, other keys, notes (D-0180)
    ("labels-case-insensitive", [(T, ENTRY, 'entry = {str(k).upper(): v for k, v in msg["skus"].items()}.get(f"S{i + 1:02d}")')],
     [LABELS]),
    ("labels-read-as-numbers", [(T, ENTRY, ('entry = {int(k[1:]): v for k, v in msg["skus"].items() '
                                            'if k[:1] == "S" and k[1:].isdigit()}.get(i + 1)'))], [LABELS]),
    ("notes-kept-when-not-a-string", [(T, 'msg["notes"] if isinstance(msg.get("notes"), str) else ""', 'msg.get("notes", "")')],
     [NOTES]),
    # the rules text (14.2; protocol 9.2)
    ("rules-state-q_max", [(T, "reduced\n  to it.\n", "reduced\n  to it, 64 cases.\n")], [R_NUMBERS]),
    ("rules-state-episode-length", [(T, SAME_RULES, SAME_RULES[:-1] + " of the 180-day episode.")], [R_NUMBERS, R_WORDS]),
    ("rules-state-holding-rate", [(T, "costs the holding cost rate times", "costs the holding cost rate, 0.25, times")], [R_NUMBERS]),
    ("rules-name-the-chain", [(T, "You manage one grocery store.", "You manage one Walmart grocery store in California.")], [R_WORDS]),
    ("rules-state-the-demand-model", [(T, "   Demand beyond the stock is lost",
                                       "   Demand has a constant price elasticity. Demand beyond the stock is lost")], [R_WORDS]),
    ("rules-hint-at-shift-worlds", [(T, SAME_RULES, SAME_RULES[:-1] + ", though lead times may have shifted.")], [R_WORDS]),
    ("rules-wrong-weekday", [(T, "changes its price only on Saturdays", "changes its price only on Sundays")], [R_DAY]),
    ("rules-template-renamed", [(T, '{"skus": {"S01": {"price": "<price>"', '{"items": {"S01": {"price": "<price>"')], [R_FORM]),
    # the token count (D-0179)
    ("tokens-count-characters", [(T, "math.ceil(len(text.encode()) / BYTES_PER_TOKEN))", "math.ceil(len(text) / BYTES_PER_TOKEN))")],
     TOKENS),
    ("tokens-floor", [(T, COUNT, COUNT.replace("math.ceil(", "math.floor("))], TOKENS),
    ("tokens-pieces-only", [(T, COUNT, "return len(PIECES.findall(text))")], TOKENS),
    ("tokens-bytes-only", [(T, COUNT, "return math.ceil(len(text.encode()) / BYTES_PER_TOKEN)")], TOKENS),
    ("tokens-three-bytes", [(T, "BYTES_PER_TOKEN = 4", "BYTES_PER_TOKEN = 3")], TOKENS),
    ("digits-unbounded", [(T, "|[0-9]{1,3}+|", "|[0-9]++|")], [TOK_HAND]),
    ("no-contractions", [(T, "r\"\"\"'(?i:[sdmt]|ll|ve|re)|[^\\r\\nA-Za-z0-9]", 'r"""[^\\r\\nA-Za-z0-9]')], [TOK_HAND]),
    ("contractions-case-sensitive", [(T, "'(?i:[sdmt]|ll|ve|re)", "'(?:[sdmt]|ll|ve|re)")], [TOK_HAND]),
    ("pattern-not-ascii", [(T, '|\\s+(?!\\S)|\\s""", re.ASCII)', '|\\s+(?!\\S)|\\s""", 0)')], [TOK_HAND]),
    ("render-not-ascii", [(T, MULTIPLIER, MULTIPLIER.replace("(x", "(×"))], [TOK_HAND, ALLOWED]),
    # labels, each made in render and parse_observation together (D-0183)
    ("history-newest-first-both",
     [(T, '" ".join(_num(v) for v in np.asarray(obs[field])[i]) for', '" ".join(_num(v) for v in np.asarray(obs[field])[i][::-1]) for'),
      (T, "block, re.MULTILINE)[1].split()]", "block, re.MULTILINE)[1].split()][::-1]")], [HIST]),
    ("history-labels-swapped-both", [(T, '(("sales_hist", "sold"),', '(("sales_hist", "spoiled"),'),
                                     (T, '("spoiled_hist", "spoiled"))', '("spoiled_hist", "sold"))')], [HIST]),
    ("pipeline-offset-0-both", [(T, '"on order by days since ordered", 1))', '"on order by days since ordered", 0))')], [PIPE]),
    ("on-hand-age-offset-1-both", [(T, '"on hand by age in days", 0)', '"on hand by age in days", 1)')], [AGE]),
    ("plus-on-the-wrong-bin", [(T, "a == n_age - 1 else ''}", "a == n_age - 2 else ''}")], [AGE]),
    ("regime-word-swapped-both", [(T, "{'constrained' if obs['pricing_regime'][0] else 'free'}",
                                   "{'free' if obs['pricing_regime'][0] else 'constrained'}"),
                                  (T, 'float(terms[4] == "constrained")', 'float(terms[4] == "free")')], [TERMS]),
    ("fee-and-holding-swapped-both", [(T, "order fee {_num(obs['order_fee'][0])}", "order fee {_num(obs['holding_rate'][0])}"),
                                      (T, "f\"{_num(obs['holding_rate'][0])} of unit cost per year",
                                       "f\"{_num(obs['order_fee'][0])} of unit cost per year"),
                                      (T, 'zip(("order_fee", "holding_rate", "disposal_rate")', 'zip(("holding_rate", "order_fee", "disposal_rate")')],
     [TERMS]),
    ("sku-labels-shifted-both", [(T, 'f"S{i + 1:02d}, department', 'f"S{i + 2:02d}, department'),
                                 (T, "i = int(first[1]) - 1", "i = int(first[1]) - 2")], [SKU]),
    ("lead-and-shelf-swapped-both", [(T, 'shelf = _num(obs["shelf_life"][i])', 'shelf = _num(obs["lead_time"][i])'),
                                     (T, "lead time {_num(obs['lead_time'][i])} days", "lead time {_num(obs['shelf_life'][i])} days"),
                                     (T, '"case_pack", "lead_time", "shelf_life", "capacity"', '"case_pack", "shelf_life", "lead_time", "capacity"')],
     [SKU]),
    ("department-offset-both", [(T, "{int(np.argmax(obs['category'][i])) + 1}:", "{int(np.argmax(obs['category'][i])) + 2}:"),
                                (T, 'out["category"][i, int(first[2]) - 1] = 1.0', 'out["category"][i, int(first[2]) - 2] = 1.0')], [SKU]),
    ("allowed-price-of-the-next-level", [(T, "{_money(int(grid[j]))} (x", "{_money(int(grid[min(j + 1, 7)]))} (x")], [ALLOWED]),
    ("multiplier-of-another-level", [(T, MULTIPLIER, MULTIPLIER.replace("GRID[j]", "GRID[7 - j]"))], [ALLOWED]),
    ("calendar-offset-both", [(T, 'f"  day +{k} (', 'f"  day +{k + 1} ('),
                              (T, 'out["cal_events"][int(k), column[name]]', 'out["cal_events"][int(k) - 1, column[name]]'),
                              (T, 'out["cal_snap"][int(k)] = float(snap)', 'out["cal_snap"][int(k) - 1] = float(snap)')], [CAL]),
    ("calendar-weekday-off-by-one", [(T, "({WEEKDAYS[(wd + k) % 7]})", "({WEEKDAYS[(wd + k + 1) % 7]})")], [CAL]),
    ("event-names-reversed-both", [(T, 'raise ValueError("event names must be distinct")\n    return names',
                                    'raise ValueError("event names must be distinct")\n    return names[::-1]')], [CAL]),
    # round 2, on D-0185's fix: the two faults the first round found, its fence decisions, long exponents
    ("fence-as-before-the-fix", [(T, NEW_FENCE, fence(r"\s*```(?:json)?[ \t]*\n(.*)\n[ \t]*```\s*"))], [INFO, D185_READ]),
    ("fence-info-string-json-only", [(T, NEW_FENCE, fence(r"\s*```[ \t]*(?i:json)?[ \t]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```\s*"))],
     [D185_READ]),
    ("lone-cr-not-a-line-end", [(T, NEW_FENCE, fence(r"\s*```[^`\r\n]*(?:\r\n|\n)(.*)(?:\r\n|\n)[ \t]*```\s*"))], [D185_READ]),
    ("tilde-fence-read", [(T, NEW_FENCE, fence(r"\s*(?:```|~~~)[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*(?:```|~~~)\s*"))],
     [D185_REFUSED]),
    ("longer-backtick-fence-read", [(T, NEW_FENCE, fence(r"\s*````?[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*````?\s*"))],
     [D185_REFUSED]),
    ("backtick-in-info-string-read", [(T, NEW_FENCE, fence(r"\s*```[^\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```\s*"))],
     [D185_REFUSED]),
    ("unclosed-fence-read", [(T, NEW_FENCE, fence(r"\s*```[^`\r\n]*(?:\r\n?|\n)(.*?)(?:(?:\r\n?|\n)[ \t]*```)?\s*"))],
     [D185_REFUSED]),
    ("closing-fence-on-the-objects-line-read", [(T, NEW_FENCE, fence(r"\s*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)?[ \t]*```\s*"))],
     [D185_REFUSED]),
    ("text-after-the-closing-fence-read", [(T, NEW_FENCE, fence(r"\s*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```[^\r\n]*\s*"))],
     [D185_REFUSED]),
    ("integers-read-by-int", [(T, "parse_int=_number", "parse_int=int")], [LENGTH]),
    ("long-exponents-not-shortened", [(T, r'return Decimal(EXPONENT.sub(r"E\g<1>" + str(10**17), text))', "return Decimal(text)")],
     [LONG_EXP]),
    ("long-exponent-sign-dropped", [(T, r'r"E\g<1>" + str(10**17)', r'r"E" + str(10**17)')], [LONG_EXP]),
    ("exponent-leading-zeros-counted", [(T, "0*+[0-9]{18,}", "[0-9]{18,}")], [LONG_EXP]),
    ("long-exponent-shortened-too-far", [(T, "+ str(10**17), text)", '+ "2", text)')], [LONG_EXP]),
    ("empty-skus-unparseable", [(T, 'or not isinstance(msg.get("skus"), dict):',
                                 'or not isinstance(msg.get("skus"), dict) or not msg["skus"]:')], [EMPTY]),
    # round 3 (T2.7b): EXPONENT's 18-digit boundary (D-0185, D-0190) and D-0190's fence indentation
    ("exponent-threshold-19-digits", [(T, "0*+[0-9]{18,}", "0*+[0-9]{19,}")], [EXP_EDGE, EXP_BAND]),
    ("exponent-threshold-19-and-decimal-errors-fall-back",  # no crash, but no set-down either: a whole-day fallback
     [(T, "0*+[0-9]{18,}", "0*+[0-9]{19,}"),
      (T, "except (TypeError, ValueError, RecursionError):", "except (TypeError, ValueError, RecursionError, ArithmeticError):")],
     [EXP_EDGE, EXP_BAND]),
    ("fence-indent-commonmark", [(T, NEW_FENCE, fence(r"(?:\s*\n)?[ ]{0,3}```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ ]{0,3}```\s*"))],
     [INDENT]),  # D-0190's option (b)
    ("fence-surrounded-by-json-space-only", [(T, NEW_FENCE, fence(r"[ \t\r\n]*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```[ \t\r\n]*"))],
     [INDENT]),  # D-0190's option (c)
    ("closing-fence-indented-by-any-space", [(T, NEW_FENCE, fence(r"\s*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)\s*```\s*"))],
     [INDENT]),
]


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t27a_"))
    base = _pytest(_copy(work, "base", []), SELECT)
    print(json.dumps({"base": "checkout", **base}), flush=True)

    def one(spec):
        name, edits, tests = spec
        r = _pytest(_copy(work, name, edits), SELECT)
        caught = all(not _red(base["failed"], t) for t in tests) and all(_red(r["failed"], t) for t in tests)
        new_red = [f for f in r["failed"] if f not in base["failed"]]
        return {"name": name, "must_turn_red": tests, "caught": caught,
                "named_red": [t for t in tests if _red(new_red, t)],
                "named_not_red": [t for t in tests if not _red(new_red, t)],
                "extra_red": [f for f in new_red if not any(_is(f, t) for t in tests)], **r}

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, BREAKS))
    for x in res:
        print(json.dumps(x), flush=True)
    collected = subprocess.run([sys.executable, "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider", *NEW],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout
    cases = [x for x in collected.splitlines() if "::" in x]
    shown = {c for x in res for c in cases if any(_is(c, t) for t in x["named_red"])}
    metrics = {"base_failed": base["failed"], "base_summary": base["summary"],
               "new_cases": cases, "new_cases_failing_on_base": [c for c in cases if c in base["failed"]],
               "breaks": len(res), "caught": sum(x["caught"] for x in res),
               "not_caught": [x["name"] for x in res if not x["caught"]],
               "new_cases_shown_by_no_break": [c for c in cases if c not in shown and c not in base["failed"]],
               "named_not_red": {x["name"]: x["named_not_red"] for x in res if x["named_not_red"]},
               "extra_red": {x["name"]: x["extra_red"] for x in res},
               "label_breaks_caught_by_a_parity_test": sorted(x["name"] for x in res if x["name"].endswith("-both") and any(
                   f.startswith("tests/sim/test_text_wrapper.py") for f in x["extra_red"]))}
    (out / "breaks.json").write_text(json.dumps([{"base": "checkout", **base}] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()

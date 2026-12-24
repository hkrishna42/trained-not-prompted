"""T2.7a: storegym.text's reply parser, whole-day fallback, rules text and token count (test-engineer).

Spec: env_spec 1.3.6 section 14.2 (reply to action, D-0034; rules text; tokens), sections 3 and 6, protocol
9.2 to 9.4, and the rules 14.2 leaves to T2.7, as src/storegym/text.py's module docstring writes them down:
D-0178 (the set-down above Q_max), D-0179 (the token count), D-0180 (the reply's form). Where those are
silent, the readings pinned here are D-0184's; the fence cases D-0184 left to D-0180's owner are D-0185's.

The contract (text.py, D-0180):
  parse_reply(reply, obs, action_space) -> (action, report)
      action  {"price": int[N], "order": int[N]}, inside action_space
      report  parsed (bool), notes (str), and per SKU price_unusable, order_unusable, fallback,
              order_set_down (bool[N])
  fallback_action(obs) -> action      protocol 9.4's whole-day fallback
  RULES: str                          the rules text
  count_tokens(text) -> int

No oracle here calls text.py. Grid prices come from simkit.grid_price_cents (section 6's integer rule);
yesterday's level from o_t's price_hist by P06's multipliers, or from the episode record, which the
parser never reads; the token pattern from tiktoken 0.14.0's own source text by D-0179's substitutions.
Each test is shown to catch a deliberate break of text.py by tests/sim/breaks_t27a.py.
"""
import decimal
import json
import math
import re

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)
RANGES = [[0, 7], [3, 6], [2, 7]]  # S01..S03's allowed levels
DAY0 = [3, 4, 2]                   # day 0's levels, so that on o_1 yesterday is not list
LEVELS, ORDERS = [4, 5, 6], [1, 2, 3]  # the good reply's levels and orders
FLAGS = ("price_unusable", "order_unusable", "fallback", "order_set_down")
MISSING = object()
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _tx():
    return K.sg().text


def _o1(sku=None, **store):
    """o_1 of a 3-SKU world (list prices 2.49, 5.00, 0.99; no two levels share a price) after day 0 at
    DAY0's levels. Returns the env, at day 1, and o_1. Its Q_max is the kit's, K.Q_KIT, unless `store`
    sets one (T2.3a: simkit's header)."""
    env = K.env_for(K.make_world(n=3, t=4, sku={"price_range": RANGES, **(sku or {})}, **store))
    env.reset(seed=0)
    obs = env.step({"price": np.array(DAY0), "order": np.zeros(3, dtype=np.int64)})[0]
    assert _yesterday(obs) == DAY0
    return env, obs


def _yesterday(obs):
    """Yesterday's charged level: the grid index of o_t's last price_hist column, by P06's multipliers."""
    return [K.GRID.index(round(float(m), 2)) for m in np.asarray(obs["price_hist"])[:, -1]]


def _price(obs, i, j):
    c = K.grid_price_cents(float(obs["list_price"][i]), j)
    return f"{c // 100}.{c % 100:02d}"


def _good(obs):
    return {f"S{i + 1:02d}": {"price": _price(obs, i, LEVELS[i]), "order": ORDERS[i]} for i in range(3)}


def _reply(skus, notes="n", **top):
    return json.dumps({"skus": skus, "notes": notes, **top})


def _with(obs, i, entry):
    """The good reply with SKU i's entry replaced, or removed if entry is MISSING."""
    skus = _good(obs)
    if entry is MISSING:
        del skus[f"S{i + 1:02d}"]
    else:
        skus[f"S{i + 1:02d}"] = entry
    return _reply(skus)


def _raw(obs, i, field, text):
    """The good reply with SKU i's field written as the raw JSON text `text` (a number json cannot write)."""
    skus = _good(obs)
    skus[f"S{i + 1:02d}"][field] = "@@RAW@@"
    return _reply(skus).replace('"@@RAW@@"', text)


def _parse(reply, obs, env):
    action, report = _tx().parse_reply(reply, obs, env.action_space)
    assert set(report) == {"parsed", "notes", *FLAGS}
    assert env.action_space.contains({k: np.asarray(v) for k, v in action.items()}), action
    return action, report


def _flags(report):
    return {k: np.asarray(report[k], dtype=bool).tolist() for k in FLAGS}


def _expect(action, report, obs, *, price=(), order=(), set_down=(), level=None, cases=None, why=""):
    """SKUs in `price` and `order` have that field unusable and fall back (yesterday's level, order 0);
    SKUs in `set_down` were set down; every other SKU gets the good reply's level and order, or the
    `level` and `cases` given for it ({sku: value})."""
    n = len(action["price"])
    want_p = [_yesterday(obs)[i] if i in price or i in order else (level or {}).get(i, LEVELS[i]) for i in range(n)]
    want_q = [0 if i in price or i in order else (cases or {}).get(i, ORDERS[i]) for i in range(n)]
    assert report["parsed"], why
    assert _flags(report) == {"price_unusable": [i in price for i in range(n)],
                              "order_unusable": [i in order for i in range(n)],
                              "fallback": [i in price or i in order for i in range(n)],
                              "order_set_down": [i in set_down for i in range(n)]}, why
    assert action["price"].tolist() == want_p and action["order"].tolist() == want_q, why


def _whole_day_fallback(action, report, obs, why=""):
    """D-0180: parsed False, every field of every SKU unusable, no set-down, notes empty; the action is
    yesterday's level and order 0 for every SKU (14.2, D-0034), and equals fallback_action(o_t)."""
    n = len(action["price"])
    assert not report["parsed"] and report["notes"] == "", why
    assert _flags(report) == {"price_unusable": [True] * n, "order_unusable": [True] * n, "fallback": [True] * n,
                              "order_set_down": [False] * n}, why
    assert action["price"].tolist() == _yesterday(obs) and action["order"].tolist() == [0] * n, why
    want = _tx().fallback_action(obs)
    assert [action[k].tolist() for k in ("price", "order")] == [want[k].tolist() for k in ("price", "order")], why


# ------------------------------------------------- the form: one JSON object, alone or in one fence
def test_one_json_object_alone_is_read():
    """D-0180: the reply is one JSON object {"skus": {"S01": {"price": p, "order": q}, ...}, "notes": ...}.
    Whitespace around it or inside it is JSON's own and changes nothing."""
    env, obs = _o1()
    body = _reply(_good(obs))
    for reply in (body, f"\n  {body}  \n", json.dumps(json.loads(body), indent=2),
                  f"\t{json.dumps(json.loads(body), indent=4)}\n\n"):
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, why=reply)
        assert report["notes"] == "n"


def test_one_json_object_inside_one_code_fence_is_read():
    """D-0180, and RULES' "that object inside one ``` code fence": a bare fence or one marked json, on its
    own lines, with blank space or an indent of up to three spaces around it."""
    env, obs = _o1()
    body = _reply(_good(obs))
    pretty = json.dumps(json.loads(body), indent=2)
    for reply in (f"```\n{body}\n```", f"```json\n{body}\n```", f"```json\n{pretty}\n```",
                  f"\n\n```json\n{pretty}\n```\n", f"   ```\n{body}\n   ```  "):
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, why=reply)
        assert report["notes"] == "n"


def test_a_code_fence_with_another_info_string_or_crlf_line_ends_is_still_one_fence():
    """D-0184 (1). D-0180 accepts the object "inside one Markdown code fence", and RULES tells the model
    "inside one ``` code fence". In Markdown (CommonMark 0.31.2, 4.5) an opening ``` fence may carry any
    info string, after optional spaces, and a line may end in CR LF. Each reply here is the object inside
    one ``` fence, so it is read."""
    env, obs = _o1()
    body = _reply(_good(obs))
    for reply in (f"```JSON\n{body}\n```", f"``` json\n{body}\n```", f"```json\r\n{body}\r\n```"):
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, why=repr(reply[:12]))


def test_a_three_backtick_fence_with_any_info_string_and_any_line_end_is_read():
    """D-0185, by D-0180's owner: RULES' fence is three backticks and an info string with no backtick, any
    tag in any case or none (CommonMark 0.31.2, 4.5), and a line ends in LF, CR LF or CR (CommonMark 2.1);
    blank space around the fence lines is ignored."""
    env, obs = _o1()
    body = _reply(_good(obs))
    pretty = json.dumps(json.loads(body), indent=2)
    for reply in (f"```python\n{body}\n```", f"```jsonc\n{body}\n```", f"```json\r{body}\r```",
                  f"```Json  \r\n{body}\r\n   ```\r\n", f"```\t json\n{body}\n```", "```json\r" + pretty.replace("\n", "\r") + "\r```"):
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, why=repr(reply[:12]))


def test_tilde_longer_unclosed_and_crowded_fences_are_refused():
    """D-0185, where D-0184 left the choice to D-0180's owner: only RULES' literal form is read, three
    backticks on an opening line and on a closing line of its own. A tilde fence, four or more backticks
    on either line, a backtick in the info string, an unclosed fence, a fence closed on the object's last
    line and text after the closing backticks are not that form: the whole-day fallback."""
    env, obs = _o1()
    body = _reply(_good(obs))
    for reply in (f"~~~\n{body}\n~~~", f"~~~json\n{body}\n~~~", f"````json\n{body}\n````", f"````json\n{body}\n```",
                  f"```json\n{body}\n````", f"```js`on\n{body}\n```", f"```json\n{body}", f"```json\n{body}\n",
                  f"```json\n{body}```", f"```json\n{body}\n``` json", f"```json\n{body}\n``` Done."):
        action, report = _parse(reply, obs, env)
        _whole_day_fallback(action, report, obs, why=repr(reply[:12]) + repr(reply[-8:]))


def test_any_spaces_and_tabs_may_indent_a_fence_line_and_any_space_may_surround_the_fence():
    """D-0190 (sim-engineer, on test-engineer's T2.7 r3 question 2), wider than CommonMark 0.31.2, 4.5 on
    purpose: any number of spaces and tabs before the opening and the closing backticks is ignored (an
    opening fence indented 4 spaces or by a tab, a closing one indented 8, a whole reply indented 4), and
    so is any whitespace Python's \\s matches before the opening line and after the closing line (blank
    lines, a form feed, a vertical tab, U+00A0, U+2028). Each such reply is read. Before the closing
    backticks only spaces and tabs are (D-0190's Context, kept by its choice (a)): with other space there
    the line is not a closing fence, the fence is unclosed, and D-0185 refuses it."""
    env, obs = _o1()
    body = _reply(_good(obs))
    pretty = json.dumps(json.loads(body), indent=2)
    indented = "\n".join("    " + line for line in f"```json\n{pretty}\n```".split("\n"))
    for reply in (f"    ```json\n{body}\n```", f"\t```json\n{body}\n```", f"```json\n{body}\n        ```",
                  f" \t  ```\n{body}\n\t \t```", indented, f"\t```json\r\n{body}\r\n\t```\r\n",
                  f"\f```json\n{body}\n```\v", f" ```json\n{body}\n``` ",
                  f" \n\v```json\n{body}\n```\n \f"):
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, why=repr(reply[:8]) + repr(reply[-8:]))
    for reply in (f"```json\n{body}\n ```", f"```json\n{body}\n\f```", f"```json\n{body}\n  ```"):
        action, report = _parse(reply, obs, env)
        _whole_day_fallback(action, report, obs, why=repr(reply[-8:]))


def test_anything_but_one_object_alone_or_in_one_fence_cannot_be_parsed():
    """D-0180 and protocol 9.4 (no repair): prose around the object or the fence, two objects, two fences,
    a fence on one line, an object without a skus object, and anything that is not an object cannot be
    parsed as a whole, and give the whole-day fallback, on a day when yesterday was not list."""
    env, obs = _o1()
    good = _good(obs)
    body = _reply(good)
    fence = f"```json\n{body}\n```"
    replies = ["", " ", "not json", f"Here is my reply: {body}", f"{body}\nThat is all.", f"Sure.\n{fence}",
               f"{fence}\nDone.", f"{fence}\n{fence}", f"{body}\n{body}", f"{body}{body}", f"{body}\n{fence}",
               f"{body}\n```", f"```json {body} ```", f"[{body}]", json.dumps(body), "null", "42", "true",
               json.dumps({"notes": "n"}), json.dumps({"skus": list(good.values()), "notes": "n"}),
               json.dumps({"skus": "S01", "notes": "n"}), json.dumps({"skus": None, "notes": "n"}),
               json.dumps({"SKUS": good, "notes": "n"})]
    for reply in replies:
        action, report = _parse(reply, obs, env)
        _whole_day_fallback(action, report, obs, why=reply[:60])


def test_an_empty_skus_object_parses_and_every_sku_falls_back_on_its_own():
    """D-0180: only a reply that is not one such object, or has no skus object, cannot be parsed as a whole.
    {"skus": {}} has one, so it parses (not fallback_days_parse; prof-rl T2.7a r1 minor), and every SKU is
    missing, so each falls back on its own (14.2): both fields unusable, yesterday's level, order 0."""
    env, obs = _o1()
    for reply in ('{"skus": {}, "notes": "n"}', '```json\n{"skus": {}, "notes": "n"}\n```'):
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, price={0, 1, 2}, order={0, 1, 2}, why=reply)
        assert report["notes"] == "n"
    action, report = _parse('{"skus": {}}', obs, env)
    _expect(action, report, obs, price={0, 1, 2}, order={0, 1, 2})
    assert report["notes"] == ""


# ------------------------------------------------- numbers and decimal strings, read exactly
def test_prices_are_read_exactly_and_only_grid_prices_are_usable():
    """14.2: a price must equal one of the SKU's eight grid prices to the cent. D-0180: as a JSON number or
    a string holding a decimal numeral, read exactly, never rounded. Every allowed grid price, in either
    form and with trailing zeros, gives its level. A value off the grid, by a cent, by a tenth of a cent
    or by 1e-19 (which a binary float would round onto it), makes that price unusable, and that SKU alone
    falls back."""
    env, obs = _o1()
    for i in range(3):
        for j in range(RANGES[i][0], RANGES[i][1] + 1):
            p = _price(obs, i, j)
            for text in (json.dumps(p), json.dumps(p + "000"), p, p + "0", repr(float(p))):
                action, report = _parse(_raw(obs, i, "price", text), obs, env)
                _expect(action, report, obs, level={i: j}, why=(i, j, text))
    # S01's list price is 2.49; its grid is 1.25 1.49 1.74 1.99 2.24 2.49 2.74 2.99
    for text in ('"2.50"', '"2.48"', "2.5", '"2.491"', "2.491", '"2.4900000000000000001"', "2.4900000000000000001",
                 "2.48999999999999999999", '"1.245"', "0", '"-2.49"', "-2.49", '"24.9"', "249"):
        action, report = _parse(_raw(obs, 0, "price", text), obs, env)
        _expect(action, report, obs, price={0}, why=text)


def test_orders_are_read_exactly_and_only_whole_non_negative_numbers_are_usable():
    """14.2: an order must be a whole, non-negative number of cases. D-0180: a JSON number or a decimal
    string, read exactly. 3, 3.0, 3.000, "3", "3.0", 1e1 and 0.5e1 are whole; 3.0000000000000000001 is
    not, though a binary float would round it to 3. Fractions, negatives, booleans, null, text, lists and
    objects are unusable, and that SKU alone falls back."""
    env, obs = _o1()
    for text, q in (("3", 3), ("3.0", 3), ("3.000", 3), ('"3"', 3), ('"3.0"', 3), ("0", 0), ('"0"', 0), ("0.0", 0),
                    ("1e1", 10), ("1E1", 10), ("0.5e1", 5), ("64", 64)):
        action, report = _parse(_raw(obs, 1, "order", text), obs, env)
        _expect(action, report, obs, cases={1: q}, why=text)
    for text in ("3.0000000000000000001", '"3.0000000000000000001"', "2.9999999999999999999", "2.5", '"2.5"', "0.5",
                 "-1", '"-1"', "-3.0", "-1e1", "true", "false", "null", '"three"', '""', "[3]", '{"cases": 3}'):
        action, report = _parse(_raw(obs, 1, "order", text), obs, env)
        _expect(action, report, obs, order={1}, why=text)


def test_a_decimal_string_holds_a_plain_decimal_numeral_only():
    """D-0184 (2): D-0180's "a string holding a decimal number" is the docstring's "decimal numeral":
    digits with at most one decimal point. A string in exponent form, with a currency sign, a decimal or
    thousands comma, a unit, or NaN or Infinity is unusable."""
    env, obs = _o1()
    for text in ('"2.49e0"', '"249e-2"', '"2.49E0"', '"$2.49"', '"2,49"', '"2.49 USD"', '"NaN"', '"Infinity"', '"two"'):
        action, report = _parse(_raw(obs, 0, "price", text), obs, env)
        _expect(action, report, obs, price={0}, why=text)
    for text in ('"3e0"', '"1e1"', '"3 cases"', '"3,0"', '"NaN"', '"Infinity"', '"-Infinity"'):
        action, report = _parse(_raw(obs, 1, "order", text), obs, env)
        _expect(action, report, obs, order={1}, why=text)


def test_numbers_of_any_length_are_read():
    """D-0184 (3). 14.2 and JSON (RFC 8259, 6) set no length on a number. An order of 5,000 digits is a
    whole number above Q_max, so it is set to Q_max and flagged as set down (D-0178); a price of 5,000
    digits is off the grid, so that price alone is unusable. Whether the number is written as a JSON
    integer, in exponent form or as a string, the reply is one JSON object and parses (D-0180)."""
    env, obs = _o1()
    big = "9" * 5000
    for text in (big, "1e5000", f'"{big}"'):
        action, report = _parse(_raw(obs, 2, "order", text), obs, env)
        _expect(action, report, obs, set_down={2}, cases={2: K.Q_KIT}, why=text[:12])  # the world's Q_max (T2.3a)
        action, report = _parse(_raw(obs, 2, "price", text), obs, env)
        _expect(action, report, obs, price={2}, why=text[:12])


def test_a_number_whose_exponent_has_any_number_of_digits_is_read():
    """14.2 and D-0184 (3): a number is read exactly, whatever its length, exponent included (sim-engineer
    found that a long exponent made parse_reply raise, D-0185. T2.7b's note: this docstring said "19 or more
    digits"; D-0190 corrects that, since Decimal's exponent limits are the trigger, and the next two tests
    pin that boundary). An order of 1e followed by
    19 nines, or 1.2345 times that, is whole and above Q_max, so it is set down; with a minus sign it is
    negative, and with a negative exponent it is not whole, so it is unusable; a zero is an order of 0. An
    exponent padded with zeros is its value: 3e+00...0 is 3. A price like these is off the grid and
    unusable, unless its value is a grid price, as 2.49e+00...0 is. The reply always parses."""
    env, obs = _o1()  # Q_max is the kit's, K.Q_KIT (T2.3a)
    nines, zeros, q_max = "9" * 19, "0" * 25, K.Q_KIT
    for text, q, down in ((f"1e{nines}", q_max, True), (f"1.5E+{nines}", q_max, True), (f"1.2345e+{nines}", q_max, True),
                          (f"0e{nines}", 0, False), (f"-0.0e-{nines}", 0, False), (f"3e{zeros}", 3, False),
                          (f"0.5e+{zeros}1", 5, False), (f"7e-{zeros}", 7, False)):
        action, report = _parse(_raw(obs, 2, "order", text), obs, env)
        _expect(action, report, obs, set_down={2} if down else set(), cases={2: q}, why=text[:16])
    for text in (f"-1e{nines}", f"1e-{nines}", f"-1.5e-{nines}"):
        action, report = _parse(_raw(obs, 2, "order", text), obs, env)
        _expect(action, report, obs, order={2}, why=text[:16])
    for text in (f"1e{nines}", f"-1e{nines}", f"1e-{nines}", f"0e{nines}", f"2.49e-{nines}", f"249e{nines}"):
        action, report = _parse(_raw(obs, 0, "price", text), obs, env)
        _expect(action, report, obs, price={0}, why=text[:16])
    for text in (f"2.49e{zeros}", f"249e-{zeros}2"):
        action, report = _parse(_raw(obs, 0, "price", text), obs, env)
        _expect(action, report, obs, level={0: 5}, why=text[:16])


def test_an_exponent_at_decimals_limit_is_read_and_never_raises():
    """T2.7b (prof-rl T2.7a r2, test-engineer T2.7 r3): the boundary of D-0185's EXPONENT rule. D-0190:
    Decimal raises InvalidOperation for a numeral whose adjusted exponent (its exponent plus its
    coefficient's digits less one) is above MAX_EMAX = 10**18 - 1. So with an exponent of 18 nines a
    mantissa of two or more digits raises (15e, 10e, 99e), and 1e or 1.5e does not; 249e<17 nines>8 raises
    and 10e<17 nines>8 sits exactly at the limit. The premise is checked on Decimal itself. Each such order
    is whole and above Q_max, so it is set down to Q_max (D-0178); with a minus sign, or a negative
    exponent, it is unusable; a zero is an order of 0. Each such price is off the grid and unusable. The
    reply always parses and parse_reply never raises."""
    env, obs = _o1()  # Q_max is the kit's, K.Q_KIT (T2.3a)
    n18, n17 = "9" * 18, "9" * 17
    raising = [f"15e{n18}", f"15E+{n18}", f"10e{n18}", f"99e{n18}", f"249e{n17}8", f"-15e{n18}", f"-99E+{n18}"]
    for text in raising:
        with pytest.raises(decimal.InvalidOperation):
            decimal.Decimal(text)
    for text in (f"1e{n18}", f"1.5e{n18}", f"10e{n17}8", f"15e{n17}", f"0e{n18}", f"15e-{n18}"):
        decimal.Decimal(text)  # at or inside the limit: Decimal alone reads it
    for text in raising[:5] + [f"1e{n18}", f"1.5e{n18}", f"10e{n17}8", f"15e{n17}"]:
        action, report = _parse(_raw(obs, 2, "order", text), obs, env)
        _expect(action, report, obs, set_down={2}, cases={2: K.Q_KIT}, why=text[:8])
    for text in raising[5:] + [f"15e-{n18}"]:
        action, report = _parse(_raw(obs, 2, "order", text), obs, env)
        _expect(action, report, obs, order={2}, why=text[:8])
    action, report = _parse(_raw(obs, 2, "order", f"0e{n18}"), obs, env)
    _expect(action, report, obs, cases={2: 0})
    for text in raising + [f"1e{n18}", f"0e{n18}", f"15e-{n18}"]:
        action, report = _parse(_raw(obs, 0, "price", text), obs, env)
        _expect(action, report, obs, price={0}, why=text[:8])


FRACTIONS = st.one_of(st.just(""), st.text("0123456789", min_size=1, max_size=4).map(lambda d: "." + d))
NEAR_LIMIT = st.sampled_from([10**17, 10**18 - 1, 10**18]).flatmap(lambda b: st.integers(b - 6, b + 6))


@given(st.sampled_from(["", "-"]), st.integers(0, 10**6), FRACTIONS, st.sampled_from(["e", "E", "e+", "E-", "e-"]),
       st.sampled_from(["", "0", "00"]), NEAR_LIMIT)
def test_a_number_whose_exponent_is_near_decimals_limits_is_read_by_its_value(sign, whole, frac, mark, pad, exponent):
    """T2.7b: any JSON number whose exponent is within 6 of 10**17, of MAX_EMAX = 10**18 - 1 or of 10**18,
    with an integer part of up to 7 digits, a fraction of up to 4, a sign and zeros padding the exponent.
    The oracle is integer arithmetic on the text: the exponent's size is at least 10**17 - 10 even after
    the fraction's digits are taken from it, so a non-zero value is whole and above Q_max when its exponent
    is positive, and not whole when it is negative, and never a grid price. So an order is 0 if the
    mantissa's digits are all zero, else unusable if it has a minus sign or a negative exponent, else set
    down to Q_max; a price is unusable. The reply parses and parse_reply never raises."""
    text = f"{sign}{whole}{frac}{mark}{pad}{exponent}"
    env, obs = _o1()
    action, report = _parse(_raw(obs, 2, "order", text), obs, env)
    if int(f"{whole}{frac[1:]}") == 0:
        _expect(action, report, obs, cases={2: 0}, why=text)
    elif sign or mark.endswith("-"):
        _expect(action, report, obs, order={2}, why=text)
    else:
        _expect(action, report, obs, set_down={2}, cases={2: K.Q_KIT}, why=text)
    action, report = _parse(_raw(obs, 0, "price", text), obs, env)
    _expect(action, report, obs, price={0}, why=text)


# ------------------------------------------------- a repeated key
def _obj(*pairs):
    """A JSON object's text from (key, value text) pairs; a key may repeat, which json.dumps cannot write."""
    return "{" + ", ".join(f'"{k}": {v}' for k, v in pairs) + "}"


def test_a_repeated_key_in_any_object_makes_the_reply_unparseable():
    """D-0180: a reply that repeats a key in any object cannot be parsed as a whole, even when the two
    values agree, since taking either would be a repair: at the top, in skus, in a SKU's entry, in an
    ignored label's entry and in an ignored key's object; alone and in a fence."""
    env, obs = _o1()
    e = {k: json.dumps(v) for k, v in _good(obs).items()}
    p2, p3 = json.dumps(_good(obs)["S02"]["price"]), json.dumps(_good(obs)["S03"]["price"])
    skus, n = _obj(*e.items()), ("notes", '"n"')
    replies = [
        _obj(("skus", skus), ("skus", skus), n),
        _obj(("skus", skus), n, ("notes", '"m"')),
        _obj(("skus", _obj(*e.items(), ("S01", e["S01"]))), n),
        _obj(("skus", _obj(("S01", e["S01"]), ("S02", _obj(("price", p2), ("price", p2), ("order", "2"))), ("S03", e["S03"]))), n),
        _obj(("skus", _obj(("S01", e["S01"]), ("S02", e["S02"]), ("S03", _obj(("price", p3), ("order", "3"), ("order", "1"))))), n),
        _obj(("skus", _obj(*e.items(), ("S99", _obj(("price", "1"), ("price", "1"))))), n),
        _obj(("skus", skus), n, ("extra", _obj(("a", "1"), ("a", "1")))),
        "```json\n" + _obj(("skus", skus), n, n) + "\n```",
    ]
    for reply in replies:
        assert json.loads(reply.strip("`json\n"))  # JSON that a parser keeping the last value would accept
        action, report = _parse(reply, obs, env)
        _whole_day_fallback(action, report, obs, why=reply[:80])


# ------------------------------------------------- the grid, its ties and its range
def test_a_price_two_levels_share_maps_to_the_level_nearest_list():
    """Section 6's integer rounding gives adjacent levels one price at list prices of 0.09 or less
    (D-0180). The parser takes the level nearest list (5), which is unique, since tied levels are
    adjacent, and inside the allowed range whenever any tied level is. For every list price from 0.01 to
    0.24, every level and eight allowed ranges, the parser gives the oracle's level, with no flag, and the
    price the view charges for it is the price the reply named whenever that level is allowed."""
    cents = list(range(1, 25))
    n = len(cents)
    ranges = K._cycle([[0, 7], [5, 5], [3, 5], [5, 7], [4, 6], [2, 7], [0, 5], [5, 6]], n)
    world = K.make_world(n=n, t=1, sku={"list_price": [c / 100 for c in cents], "unit_cost": [0.01] * n,
                                        "price_range": ranges})
    ties = 0
    for j in range(8):
        env = K.env_for(world)
        obs, _ = env.reset(seed=0)
        named = [K.grid_price_cents(c / 100, j) for c in cents]
        reply = _reply({f"S{i + 1:02d}": {"price": f"{named[i] / 100:.2f}", "order": 0} for i in range(n)})
        action, report = _parse(reply, obs, env)
        assert report["parsed"] and not np.any(report["fallback"]), j
        for i, c in enumerate(cents):
            tied = [k for k in range(8) if K.grid_price_cents(c / 100, k) == named[i]]
            want = min(tied, key=lambda k: abs(k - K.LIST))
            assert len([k for k in tied if abs(k - K.LIST) == abs(want - K.LIST)]) == 1
            ties += len(tied) > 1
            assert action["price"][i] == want, (c, j, tied, action["price"][i])
            lo, hi = ranges[i]
            if any(lo <= k <= hi for k in tied):
                assert lo <= want <= hi, (c, j, tied, ranges[i])
        *_, truncated, _ = env.step(action)
        assert truncated
        charged = np.rint(env.episode_record()["price"][0] * 100).astype(int)
        for i in range(n):
            if ranges[i][0] <= action["price"][i] <= ranges[i][1]:
                assert charged[i] == named[i], (cents[i], j)
    assert ties > 0


def test_a_grid_price_outside_the_allowed_range_is_passed_on_and_the_view_clips_it():
    """14.2: a grid price outside the SKU's allowed range is passed on and clipped like any action (section
    6). The parser gives its level and flags nothing; the view clips it and flags the clip."""
    env, obs = _o1()  # S02's range is [3, 6], S03's [2, 7]
    reply = _reply({"S01": {"price": _price(obs, 0, 0), "order": 0}, "S02": {"price": _price(obs, 1, 7), "order": 0},
                    "S03": {"price": _price(obs, 2, 1), "order": 0}})
    action, report = _parse(reply, obs, env)
    _expect(action, report, obs, level={0: 0, 1: 7, 2: 1}, cases={0: 0, 1: 0, 2: 0})
    info = env.step(action)[4]
    assert np.asarray(info["price_clipped"]).tolist() == [False, True, True]


# ------------------------------------------------- an order above Q_max (D-0178)
def _finish(env, t, T):
    for _ in range(t, T):
        env.step({"price": np.full(3, K.LIST), "order": np.zeros(3, dtype=np.int64)})
    return env.episode_record()


def test_an_order_above_q_max_is_set_to_q_max_and_flagged_and_is_not_a_clip():
    """14.2 and D-0178: an order above Q_max, the action space's (12 in this world), is set to Q_max and
    reported as order_set_down, with no field unusable; Q_max itself is not set down. The view is sent
    Q_max, so its order_clipped flag is the capacity's clip alone, and the set-down is not one.
    T2.3a: the world is one P07 allows at Q_max = 12 (test_qmax.py), so it still loads once storegym
    refuses the rest. S03 sells nothing, so it opens day 1 with no stock and capacity n_min x pack = 12
    cases: room for Q_max (checked). S01 and S02 sell and hold stock, so an order of 12 may be clipped."""
    low = {"log_base": [[math.log(3.0), 0.0, -30.0]] * 12, "case_pack": [4, 1, 6]}  # W + T = 12 rows
    for orders, set_down in ((["12", "13", str(10**30)], {1, 2}), (['"13"', '"12"', "1e3"], {0, 2})):
        env, obs = _o1(sku=low, q_max=12, n_min=12, j_init=0, d_cap=1)
        cap, pack = np.asarray(obs["capacity"]), np.asarray(obs["case_pack"])
        assert np.all(np.ceil(cap / pack) <= 12), ("P07 at Q_max = 12", cap, pack)
        assert cap[2] == 12 * pack[2] and np.asarray(obs["on_hand"])[2].sum() + np.asarray(obs["pipeline"])[2].sum() == 0
        skus = _good(obs)
        reply = _reply(skus)
        for i, text in enumerate(orders):
            reply = reply.replace(f'"order": {ORDERS[i]}', f'"order": {text}', 1)
        action, report = _parse(reply, obs, env)
        _expect(action, report, obs, set_down=set_down, cases={0: 12, 1: 12, 2: 12}, why=orders)
        info = env.step(action)[4]
        r = _finish(env, 2, 4)
        assert r["order_requested"][1].tolist() == [12, 12, 12]
        assert np.asarray(info["order_clipped"]).tolist() == (r["order_placed"][1] != 12).tolist()
        assert not all(info["order_clipped"][i] for i in set_down), "a set-down SKU must have room for Q_max"


def test_a_set_down_is_reported_even_when_the_sku_falls_back():
    """D-0184 (4): D-0178 counts the SKU-days on which a reply's order exceeded Q_max (the kit's, K.Q_KIT,
    here; T2.3a). A SKU whose price is unusable sends order 0 (14.2), and its set-down is still reported.
    An order that is unusable is never a set-down."""
    env, obs = _o1()
    reply = _reply({"S01": {"price": "2.50", "order": K.Q_KIT + 1}, "S02": {"price": _price(obs, 1, 5), "order": 99.5},
                    "S03": {"price": _price(obs, 2, 6), "order": -99}})
    action, report = _parse(reply, obs, env)
    _expect(action, report, obs, price={0}, order={1, 2}, set_down={0})


# ------------------------------------------------- per-SKU unusable fields and the fallback
def test_each_sku_falls_back_alone_on_an_unusable_or_missing_field():
    """14.2 (D-0034): a SKU with an unusable or missing field keeps yesterday's level (the last column of
    o_t's price_hist, D-0180) and orders 0 cases, whichever field it was. The report marks which field,
    fallback is set exactly when one is, and the other SKUs get what they sent."""
    env, obs = _o1()
    for i in range(3):
        p, q = _price(obs, i, LEVELS[i]), ORDERS[i]
        for entry, price, order in (({"price": "0.01", "order": q}, True, False), ({"price": p, "order": 2.5}, False, True),
                                    ({"order": q}, True, False), ({"price": p}, False, True), ({}, True, True),
                                    (MISSING, True, True), (p, True, True), ([p, q], True, True), (None, True, True),
                                    (q, True, True), ({"price": None, "order": None}, True, True)):
            action, report = _parse(_with(obs, i, entry), obs, env)
            _expect(action, report, obs, price={i} if price else set(), order={i} if order else set(),
                    why=(i, "missing" if entry is MISSING else entry))


@given(K.worlds(), K.policies(), SEEDS)
def test_fallback_action_keeps_yesterdays_charged_level_and_orders_nothing(world, pol, seed):
    """D-0034, D-0180: fallback_action(o_t) is, for every SKU, the level the view charged on day t-1 (the
    episode record's price_index, which the parser never reads), list (5) on day 0, the prehistory's
    price, and order 0; inside the action space; on every day, o_T included, of random worlds of both
    regimes. An empty reply gives the same action."""
    tx, env = _tx(), K.env_for(world)
    ep = K.rollout(env, K.make_policy(pol), seed, world["T"])
    for t, obs in enumerate(ep.obs):
        want = [K.LIST] * world["N"] if t == 0 else ep.record["price_index"][t - 1].tolist()
        fb = tx.fallback_action(obs)
        assert fb["price"].tolist() == want and fb["order"].tolist() == [0] * world["N"], t
        assert env.action_space.contains({k: np.asarray(v) for k, v in fb.items()})
        action, report = tx.parse_reply("", obs, env.action_space)
        assert action["price"].tolist() == want and action["order"].tolist() == [0] * world["N"]
        assert not report["parsed"] and np.all(report["fallback"])


# ------------------------------------------------- labels, other keys and notes
def test_only_the_labels_s01_to_sn_are_read_and_other_keys_are_ignored():
    """D-0180: labels outside S01..S<N> and other keys are ignored. Extra labels, extra keys at every level
    and near-miss labels change nothing; a SKU given only under a near-miss label (S1, s01, S001, "S01 ")
    is missing, and falls back."""
    env, obs = _o1()
    other = {"price": _price(obs, 1, 3), "order": 7}
    skus = _good(obs) | {"S00": other, "S04": other, "S2": other, "s02": other, "S002": other, "S02 ": other,
                         "comment": "x"}
    skus["S01"] = skus["S01"] | {"why": "x", "Price": "9.99"}
    action, report = _parse(_reply(skus, extra={"S02": other}, version=2), obs, env)
    _expect(action, report, obs)
    for label in ("S1", "s01", "S001", "S01 ", " S01", "S 01"):
        skus = _good(obs)
        skus[label] = skus.pop("S01")
        action, report = _parse(_reply(skus), obs, env)
        _expect(action, report, obs, price={0}, order={0}, why=label)


def test_notes_are_returned_as_given_when_a_string_else_empty():
    """D-0180: notes is returned as given if it is a string, else "" (protocol 9.3: the text the model
    keeps for tomorrow). A reply without string notes still parses."""
    env, obs = _o1()
    for notes, want in (('S02 low; "quoted"\nline two é', 'S02 low; "quoted"\nline two é'), ("", ""),
                        (5, ""), (None, ""), (["a"], ""), ({"a": "b"}, ""), (True, "")):
        action, report = _parse(_reply(_good(obs), notes=notes), obs, env)
        _expect(action, report, obs, why=notes)
        assert report["notes"] == want, notes
    action, report = _parse(json.dumps({"skus": _good(obs)}), obs, env)
    _expect(action, report, obs)
    assert report["notes"] == ""


# ------------------------------------------------- the rules text (14.2; protocol 9.2)
def test_rules_text_states_no_number_but_its_step_numbers_and_the_flag_values():
    """14.2: the rules text states no parameter value (the observation carries the book values) and no
    episode length. Its only numbers are its steps 1 to 8, the labels S01 and S02 of the reply form, and
    0 and 1: an empty shelf life, an order of 0, sales of 0, units of age 0, SNAP 1 and sold out 1. So
    no Q_max, grid multiplier, rate, fee, day count or calendar figure."""
    rules = _tx().RULES
    assert isinstance(rules, str) and rules.strip()
    assert re.findall(r"(?m)^(\d+)\. ", rules) == [str(k) for k in range(1, 9)]
    rest = re.sub(r"S0[12]\b", "", re.sub(r"(?m)^\d\. ", "", rules))
    assert set(re.findall(r"\d+(?:[.,]\d+)*", rest)) <= {"0", "1"}, sorted(set(re.findall(r"\d+(?:[.,]\d+)*", rest)))


FORBIDDEN = [  # 14.2 and protocol 9.2: no episode length, identity, true value, demand coefficient or split
    r"episode", r"remaining", r"horizon", r"days? left", r"final day", r"last day", r"until the end",
    r"M5", r"Walmart", r"California", r"Texas", r"Wisconsin", r"\b(?:CA|TX|WI)_?\d", r"FOODS", r"HOBBIES",
    r"HOUSEHOLD", r"item_id", r"store_id", r"world", r"\btrain", r"\btest", r"\bdev\b", r"shift", r"variant",
    r"split", r"\btrue\b", r"book value", r"elastic", r"coefficient", r"Poisson", r"binomial", r"dispersion",
    r"lambda", r"alpha", r"beta", r"seasonal", r"shock", r"Q_max", r"\bcap\b",
]


def test_rules_text_names_no_episode_length_identity_true_value_split_or_demand_coefficient():
    """14.2: no true parameter, no demand-model coefficient, no episode length and no store or M5 item
    identity; protocol 9.2: nothing about test or shift worlds. The demand model's form is the arm's
    prompt's to state (protocol 4.8), not the wrapper's."""
    rules = _tx().RULES
    found = [p for p in FORBIDDEN if re.search(p, rules, re.IGNORECASE)]
    assert found == [], found


def test_the_reply_form_in_the_rules_text_is_the_one_the_parser_reads():
    """The rules text's reply line, filled in for one SKU, is read by parse_reply, alone and inside one ```
    fence, as RULES says; the same object with a repeated key is not, as RULES says."""
    rules = _tx().RULES
    template = re.findall(r'(?m)^(\{"skus".*\})$', rules)
    assert len(template) == 1
    one = template[0].replace(', "S02": {...}, ...', "")
    env = K.env_for(K.make_world(n=1, t=2))
    obs, _ = env.reset(seed=0)
    reply = one.replace("<price>", _price(obs, 0, 3)).replace("<cases>", "2").replace("<text>", "keep it")
    for r in (reply, f"```\n{reply}\n```"):
        action, report = _parse(r, obs, env)
        assert report["parsed"] and not np.any(report["fallback"]) and report["notes"] == "keep it", r
        assert action["price"].tolist() == [3] and action["order"].tolist() == [2]
    action, report = _parse(reply.replace('"notes"', '"notes": "x", "notes"'), obs, env)
    assert not report["parsed"]


def test_the_rules_texts_held_weekday_is_the_one_the_simulator_holds_to():
    """RULES: under the constrained regime no price is above list, and an item that never spoils changes its
    price only on one named weekday. Over 22 days of a constrained world in which both SKUs ask for a new
    level every day, the non-perishable's charged level changes only on mornings whose text names that
    weekday, and does change on one; the perishable's changes on other days too; no level is above list."""
    tx = _tx()
    day = re.findall(r"changes its price only on (\w+?)s\b", tx.RULES)
    assert len(day) == 1 and day[0] in WEEKDAYS, day
    w = K.make_world(n=2, t=22, pricing_regime="constrained", sku={"shelf_life": [3, 0], "price_range": [[0, 7], [0, 7]]})
    env = K.env_for(w)
    ep = K.rollout(env, lambda obs, t: {"price": np.full(2, 1 + 3 * (t % 2)), "order": np.zeros(2, dtype=np.int64)}, 0, 22)
    idx = ep.record["price_index"]
    assert idx.max() <= K.LIST
    moved = {i: [t for t in range(1, 22) if idx[t, i] != idx[t - 1, i]] for i in range(2)}
    names = {t: re.search(r"^Today is (\w+),", tx.render(ep.obs[t]), re.MULTILINE)[1] for t in range(22)}
    assert moved[1] and {names[t] for t in moved[1]} == {day[0]}, (moved[1], day)
    assert {names[t] for t in moved[0]} - {day[0]}, "the perishable is not held"


# ------------------------------------------------- the token count (D-0179)
# cl100k_base's pre-tokenizer pattern, copied from tiktoken 0.14.0's tiktoken_ext/openai_public.py,
# cl100k_base()["pat_str"]. The file was read, not installed or run, from this machine's uv cache; its
# sha256 954392738e60d0fb6dca1dad80872efc47c8e2733babecbbf0a23970ed66c2cb matches the wheel's RECORD.
CL100K = r"""'(?i:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?+\p{L}++|\p{N}{1,3}+| ?[^\s\p{L}\p{N}]++[\r\n]*+|\s++$|\s*[\r\n]|\s+(?!\S)|\s"""


def _d0179_pattern():
    """D-0179's substitutions on that pattern: the classes p{L} and p{N} as A-Za-z and 0-9, under re.ASCII,
    and end of text as Z."""
    p = CL100K
    assert p.count(r"\p{L}\p{N}") == 2 and p.count("$") == 1
    p = p.replace(r"\p{L}\p{N}", "A-Za-z0-9")  # inside the two negated classes
    assert p.count(r"\p{L}") == 1 and p.count(r"\p{N}") == 1
    return re.compile(p.replace(r"\p{L}", "[A-Za-z]").replace(r"\p{N}", "[0-9]").replace("$", r"\Z"), re.ASCII)


PIECES = _d0179_pattern()


def _d0179(text):
    return max(len(PIECES.findall(text)), math.ceil(len(text.encode("utf-8")) / 4))


ASCII = st.text(alphabet=st.characters(min_codepoint=0, max_codepoint=127), max_size=200)


@given(st.one_of(st.text(max_size=200), ASCII, st.lists(st.sampled_from(
    ["a", "Z", "'", "s", "LL", "1", "2345", " ", "  ", "\n", "\r\n", "\t", "!", ".", "é", " ", "　"]),
    max_size=40).map("".join)))
def test_token_count_is_d0179s_definition_on_any_text(text):
    """D-0179: count_tokens is the larger of the number of pieces cl100k_base's pre-tokenizer pattern, as
    D-0179 rewrites it, splits the text into, and ceil(UTF-8 bytes / 4); for any text."""
    assert _tx().count_tokens(text) == _d0179(text), repr(text)


def test_token_count_on_the_wrappers_texts_and_hand_counted_vectors():
    """D-0179 on the texts the wrapper makes, which are ASCII, so that D-0179's lower-bound premise holds:
    the rules text, a rendered official-size observation and a full reply. Then vectors counted by hand
    from D-0179's pattern, so a mistake shared by this file's pattern and the module's is caught."""
    tx = _tx()
    env = K.env_for(K.official_size_world())
    obs, _ = env.reset(seed=0)
    text = tx.render(obs)
    reply = _reply({f"S{i + 1:02d}": {"price": "1.25", "order": 3} for i in range(50)}, notes="keep S07 low")
    for t in (tx.RULES, text, reply):
        assert t.isascii()
        assert tx.count_tokens(t) == _d0179(t)
    hand = {"": 0,
            "Today is Monday": 4,        # 3 pieces; 15 bytes -> 4
            "1 2 3 4 5": 9,              # 1, " ", 2, ... : 9 pieces
            "12345 67": 4,               # 123, 45, " ", 67
            "a" * 400: 100,              # 1 piece; 400 bytes -> 100
            "x\n\n  y": 4,               # x, "\n\n", " ", " y"
            "he'sok": 3,                 # he, 's, ok
            "HE'SOK": 3,                 # HE, 'S, OK: the contraction is case-blind
            "é" * 5: 3,             # 1 piece (not an ASCII letter); 10 bytes -> 3
            "  !": 2,          # 1 piece (U+00A0 is not ASCII space); 5 bytes -> 2
            "  sold": 2,                 # " ", " sold"
            "S01: 12, 3+: 4\n": 12}      # S, 01, :, " ", 12, ",", " ", 3, +:, " ", 4, "\n"; 15 bytes -> 4
    for s, n in hand.items():
        assert _d0179(s) == n, (s, _d0179(s), n)
        assert tx.count_tokens(s) == n, (s, tx.count_tokens(s), n)

"""Text wrapper (env_spec 14.2): the observation as text and back, the rules text, replies to actions, the
token count and the end-of-episode summary.

render(obs, event_names) is a function of the observation and of the fixed event-name list alone, so the
text carries nothing the array does not (14.2; D-0143: the list is the same for every world and never read
from it). parse_observation(text, space, event_names) reads every value back, with shapes from the space;
tests/sim/test_text_wrapper.py checks parity field by field.

Field by field (section 10 -> text), the mapping 14.2 asks T2.7 to document:
  weekday, day_of_year, season
                  "Today is <weekday>, day <doy> of the year." with doy = day_of_year, whatever K_s is
                  (D-0135). season is sin and cos of 2 pi k doy / 365.25, k = 1..K_s, so it follows from doy
  cal_events, cal_snap
                  one line per day, today first: "  day +<k> (<weekday>): events <names>; SNAP <0|1>",
                  where <names> lists the event columns that are 1 that day, by name from the fixed list,
                  or E1..E_cat without one (D-0143), and "none" if no column is 1
  order_fee, holding_rate, disposal_rate, pricing_regime
                  the "Store terms:" line, stated once per message
  category        "S<nn>, department <d>": the SKU's stable label (position + 1) and one-hot index + 1
  list_price, unit_cost
                  to the cent, from whole cents
  case_pack, lead_time, shelf_life, capacity
                  integers on the SKU's first line; shelf life 0 is printed "0 days (never spoils)"
  price_range     "allowed prices:" every allowed index as "[j] <price> (x<multiplier>)", the price from
                  list_price and P06's grid by section 6's integer-cent rule (D-0138, D-0139)
  on_hand         non-zero bins "<age>: <units>"; the last bin prints as "<A-1>+"; "none" if empty (14.2)
  pipeline        non-zero bins "<days since ordered>: <units>"; "none" if empty
  sales_hist, price_hist, soldout_hist, spoiled_hist
                  rows "sold", "price multiplier", "sold out", "spoiled" over the last H days, oldest first
Numbers print exactly: integers without a decimal point, money to the cent, other values in Python's
shortest round-trip form.

The rules below on replies and on the token count are env_spec 14.2's, which has held them since version 1.4.0.

RULES is the rules text: the mechanics of sections 3 and 6 and the reply's form, with no parameter value,
true value, demand coefficient, episode length or identity (14.2; protocol 9.2).

Replies: parse_reply(reply, obs, action_space) -> (action, report) (14.2, D-0034, D-0180).
  form      one JSON object, alone or inside one Markdown code fence:
            {"skus": {"S01": {"price": ..., "order": ...}, ...}, "notes": "..."}. The fence is RULES' ```: a
            line of three backticks and an info string with no backtick (any tag, in any case, or none;
            CommonMark 0.31.2, 4.5), the object, and a line of three backticks; blank space around the
            fence lines is ignored, and a line ends in LF, CR LF or CR (CommonMark 2.1). A tilde fence, a
            longer run of backticks, an unclosed fence or text outside the fence is not that form (D-0184 (1),
            D-0185). A price or an order is a JSON number of any length or a string holding a decimal
            numeral, read exactly (Decimal, compared, never rounded; D-0184 (3), D-0185). A reply that is
            not such an object, has no skus object, or repeats a key in any object cannot be parsed as a
            whole: parsed is False, every SKU gets the fallback with every field marked unusable, and
            protocol 9.4 counts the day as fallback_days_parse. Labels outside S01..S<N>, and other keys,
            are ignored; notes is returned if it is a string, else "".
  price     must equal one of the SKU's eight grid prices to the cent. A level outside the allowed range
            is passed on for section 6 to clip. At a list price of 0.09 or less adjacent levels can share
            a price; the parser takes the level nearest list (5), which is unique, and inside the allowed
            range whenever any of the tied levels is. The charged price is the same either way.
  order     a whole number of cases, 0 or more. Above Q_max (read from action_space) it is set to Q_max
            and reported as order_set_down. The set-down is not a clip: the runner counts it as protocol
            5.1's order_qmax_setdowns, and order_clips counts section 6's clips only (D-0178).
  fallback  a SKU with an unusable or missing field keeps yesterday's level, the grid index of the last
            column of o_t's price_hist (list on day 0), and orders 0. fallback_action(obs) gives that for
            every SKU: protocol 9.4's whole-day fallback.
  report    parsed, notes, and per SKU price_unusable, order_unusable, fallback and order_set_down. Which of
            them fallback_sku_fields counts is protocol 9.4's.

Tokens: count_tokens(text) (14.2, D-0179) is the larger of the number of pieces cl100k_base's pre-tokenizer
splits the text into (its pattern, with letters and digits as ASCII classes) and ceil(UTF-8 bytes / 4). It
is the same for every model, needs no download and calls no API, and protocol 9.3's notes cap uses it. On
ASCII text, wherever the piece count is the larger term, it is a lower bound on cl100k_base's count. A
model's own token counts come from its call log (T4.1). scripts/text_tokens.py reports it per simulated day.

Recorder(view) passes an arm view's reset and step through and builds the end-of-episode summary from
the observations and actions alone (14.2; D-0149, D-0169, D-0177).
"""
from __future__ import annotations

import json
import math
import numbers
import re
from decimal import Decimal

import numpy as np

from storegym.env import season_of
from storegym.world import GRID, LIST, grid_cents

MULT = np.asarray(GRID)

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
HIST = (("sales_hist", "sold"), ("price_hist", "price multiplier"), ("soldout_hist", "sold out"),
        ("spoiled_hist", "spoiled"))
BINS = (("on_hand", "on hand by age in days", 0), ("pipeline", "on order by days since ordered", 1))


def _num(x) -> str:
    x = float(x)
    return str(int(x)) if x.is_integer() else repr(x)


def _money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def _names(event_names, n_cols: int) -> list[str]:
    """The fixed event-name list (D-0143), or the codes E1..E_cat when there is none."""
    if event_names is None:
        return [f"E{j + 1}" for j in range(n_cols)]
    names = list(event_names)
    if len(names) != n_cols:
        raise ValueError(f"event_names has {len(names)} names for {n_cols} event columns (D-0143)")
    for name in names:
        if not isinstance(name, str) or not name.strip() or name == "none" or re.search(r", |;|\n", name):
            raise ValueError(f"event name {name!r} is empty, 'none', or holds ', ', ';' or a line break")
    if len(set(names)) != len(names):
        raise ValueError("event names must be distinct")
    return names


def render(obs, event_names=None) -> str:
    wd = int(np.argmax(obs["weekday"]))
    events, snap = np.asarray(obs["cal_events"]), np.asarray(obs["cal_snap"])
    names = _names(event_names, events.shape[1])
    lines = [f"Today is {WEEKDAYS[wd]}, day {int(obs['day_of_year'][0])} of the year.",
             f"Calendar for today and the next {len(snap) - 1} days (SNAP 1 means SNAP purchases are allowed):"]
    for k in range(len(snap)):
        marked = ", ".join(n for n, v in zip(names, events[k], strict=True) if v) or "none"
        lines.append(f"  day +{k} ({WEEKDAYS[(wd + k) % 7]}): events {marked}; SNAP {_num(snap[k])}")
    lines.append(f"Store terms: order fee {_num(obs['order_fee'][0])} per order line; holding cost rate "
                 f"{_num(obs['holding_rate'][0])} of unit cost per year; disposal cost "
                 f"{_num(obs['disposal_rate'][0])} of unit cost per written-off unit; pricing regime "
                 f"{'constrained' if obs['pricing_regime'][0] else 'free'}.")
    n_age = np.asarray(obs["on_hand"]).shape[1]
    for i, p in enumerate(np.asarray(obs["list_price"])):
        cents = round(float(p) * 100)
        shelf = _num(obs["shelf_life"][i])
        lines.append(f"S{i + 1:02d}, department {int(np.argmax(obs['category'][i])) + 1}: list price {_money(cents)}, "
                     f"unit cost {_money(round(float(obs['unit_cost'][i]) * 100))}, case pack {_num(obs['case_pack'][i])} "
                     f"units, lead time {_num(obs['lead_time'][i])} days, shelf life {shelf} days"
                     f"{' (never spoils)' if shelf == '0' else ''}, capacity {_num(obs['capacity'][i])} units.")
        lo, hi = (int(v) for v in obs["price_range"][i])
        grid = grid_cents(cents)
        lines.append("  allowed prices: " + ", ".join(f"[{j}] {_money(int(grid[j]))} (x{GRID[j]:.2f})"
                                                       for j in range(lo, hi + 1)))
        for field, label, offset in BINS:
            row = np.asarray(obs[field])[i]
            cells = [f"{a + offset}{'+' if field == 'on_hand' and a == n_age - 1 else ''}: {_num(v)}"
                     for a, v in enumerate(row) if v]
            lines.append(f"  {label}: {', '.join(cells) or 'none'}")
        lines.append(f"  last {np.asarray(obs['sales_hist']).shape[1]} days, oldest first:")
        lines += [f"    {label}: " + " ".join(_num(v) for v in np.asarray(obs[field])[i]) for field, label in HIST]
    return "\n".join(lines) + "\n"


def parse_observation(text: str, observation_space, event_names=None) -> dict:
    """The observation back from render's text: shapes from the space, values from the text only."""
    out = {k: np.zeros(s.shape, dtype=np.float64) for k, s in observation_space.spaces.items()}
    column = {n: j for j, n in enumerate(_names(event_names, out["cal_events"].shape[1]))}
    head = re.search(r"^Today is (\w+), day (\d+) of the year\.$", text, re.MULTILINE)
    out["weekday"][WEEKDAYS.index(head[1])] = 1.0
    out["day_of_year"][0] = int(head[2])
    out["season"][:] = season_of(int(head[2]), out["season"].size // 2)
    for k, marked, snap in re.findall(r"^  day \+(\d+) \(\w+\): events (.*); SNAP (\S+)$", text, re.MULTILINE):
        for name in [] if marked == "none" else marked.split(", "):
            out["cal_events"][int(k), column[name]] = 1.0
        out["cal_snap"][int(k)] = float(snap)
    terms = re.search(r"^Store terms: order fee (\S+) per order line; holding cost rate (\S+) of unit cost per "
                      r"year; disposal cost (\S+) of unit cost per written-off unit; pricing regime (\w+)\.$", text, re.MULTILINE)
    for field, value in zip(("order_fee", "holding_rate", "disposal_rate"), terms.groups()[:3], strict=True):
        out[field][0] = float(value)
    out["pricing_regime"][0] = float(terms[4] == "constrained")
    for block in re.split(r"^(?=S\d+, department )", text, flags=re.MULTILINE)[1:]:
        first = re.match(r"S(\d+), department (\d+): list price (\S+), unit cost (\S+), case pack (\S+) units, "
                         r"lead time (\S+) days, shelf life (\S+) days(?: \(never spoils\))?, capacity (\S+) units\.", block)
        i = int(first[1]) - 1
        out["category"][i, int(first[2]) - 1] = 1.0
        for field, value in zip(("list_price", "unit_cost", "case_pack", "lead_time", "shelf_life", "capacity"),
                                first.groups()[2:], strict=True):
            out[field][i] = float(value)
        allowed = [int(j) for j in re.findall(r"\[(\d+)\]", re.search(r"allowed prices: (.*)", block)[1])]
        out["price_range"][i] = (min(allowed), max(allowed))
        for field, label, offset in BINS:
            cells = re.search(rf"{label}: (.*)", block)[1]
            for cell in [] if cells == "none" else cells.split(", "):
                a, v = cell.split(": ")
                out[field][i, int(a.rstrip("+")) - offset] = float(v)
        for field, label in HIST:
            out[field][i] = [float(v) for v in re.search(rf"^    {label}: (.*)$", block, re.MULTILINE)[1].split()]
    return out


# ------------------------------------------------------------------ rules text (14.2; protocol 9.2)
RULES = """\
How the store works. The same rules hold every day.

You manage one grocery store. Each message is one morning. Items keep their labels S01, S02, ... from day
to day. Reply with today's price and order for every item.

A day, in order:
1. Deliveries arrive before opening, in full, as units of age 0. An order arrives its lead time in days
   after the day it was placed.
2. You see the store as it stands this morning, and you reply.
3. Each item is sold at one of its allowed prices: its list price times fixed multipliers, rounded to the
   cent. A price outside the item's allowed range is moved into it. Under the constrained pricing regime
   no price is above list price, and an item that never spoils changes its price only on Saturdays; on
   other days it keeps yesterday's price.
4. An order is a whole number of cases; the item's line gives the units per case. An order is cut, in
   whole cases, so that the units on hand plus the units on order do not exceed the item's capacity. An
   order still above zero pays the order fee once, whatever its size.
5. Customers buy at today's prices. An item's sales are the smaller of its demand and its units on hand.
   Demand beyond the stock is lost and is not shown to you. Units are sold oldest first.
6. After closing, a unit at the end of its shelf life is written off: a unit with a shelf life of S days
   can be sold on S days, counting the day it arrived. A written-off unit costs its unit cost plus the
   disposal cost, a share of its unit cost. An item with shelf life 0 never spoils.
7. Each unit on hand at the end of the day, after write-offs, costs the holding cost rate times its unit
   cost per year, charged daily.
8. Overnight every unit ages by one day.

Reading the message:
- "on hand by age in days" lists units by age; the last bin, marked "+", holds that age or older.
- "on order by days since ordered" lists units ordered that many days ago that have not yet arrived.
- The daily rows run oldest first: units sold, the price multiplier charged (price over list price),
  whether the item sold out, and units written off.
- "sold out" is 1 when every unit on hand was sold that day, so demand was at least the sales. It is also
  1 when demand exactly equalled the stock, and on a day that opened with nothing to sell, when the sales
  of 0 say nothing about demand.
- An event named on a calendar day means the store's calendar marks that day for that event. SNAP 1
  means SNAP purchases are allowed that day.
- Allowed prices are listed as "[level] price (x multiplier)".

Your reply is one JSON object and nothing else, or that object inside one ``` code fence:
{"skus": {"S01": {"price": "<price>", "order": <cases>}, "S02": {...}, ...}, "notes": "<text>"}
- "price" equals one of the item's listed prices, to the cent.
- "order" is a whole number of cases, 0 or more. An order above the largest the store accepts is reduced
  to it.
- An item whose price or order is missing or unusable keeps yesterday's price and orders nothing.
- If the reply cannot be read as that object, or repeats a key, every item keeps yesterday's price and
  orders nothing.
- "notes" is your text for tomorrow's message.
"""


# ------------------------------------------------------------------ replies (14.2, D-0034, D-0180)
FENCE = re.compile(r"\s*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```\s*", re.DOTALL)
NUMERAL = re.compile(r"-?[0-9]+(?:\.[0-9]+)?")
EXPONENT = re.compile(r"[eE]([-+]?)0*+[0-9]{18,}")  # beyond Decimal's exponent range (MAX_EMAX ~ 10**18)


def _object(pairs):
    if len({k for k, _ in pairs}) < len(pairs):
        raise ValueError("a key is repeated (D-0180)")
    return dict(pairs)


def _number(text):
    """json's parse_int and parse_float: a JSON number of any length as an exact Decimal. An exponent of 18 or
    more digits is written as 10**17, which keeps all the parser asks: zero stays zero, any other number stays
    whole and above every order and price, or not whole and below a cent, with its sign."""
    return Decimal(EXPONENT.sub(r"E\g<1>" + str(10**17), text))


def _decimal(v):
    """A JSON number, or a string holding a decimal numeral, as an exact finite Decimal; else None."""
    if isinstance(v, str):
        v = v.strip()
        return Decimal(v) if NUMERAL.fullmatch(v) else None
    if isinstance(v, bool) or not isinstance(v, (int, Decimal)):  # NaN and Infinity arrive as float
        return None
    return Decimal(v) if Decimal(v).is_finite() else None


def fallback_action(obs) -> dict:
    """Every SKU keeps yesterday's level, the last column of o_t's price_hist, and orders 0 (D-0034, D-0180)."""
    yesterday = np.abs(np.asarray(obs["price_hist"])[:, -1, None] - MULT).argmin(axis=1)
    return {"price": yesterday.astype(np.int64), "order": np.zeros(len(yesterday), dtype=np.int64)}


def parse_reply(reply, obs, action_space) -> tuple[dict, dict]:
    """The action for a reply, and per SKU what happened to it. A reply that cannot be parsed as a whole
    gives the whole-day fallback with parsed False and every field unusable; protocol 9.4 counts it."""
    action = fallback_action(obs)
    n, q_max = len(action["order"]), int(action_space["order"].nvec[0]) - 1
    report = {"parsed": False, "notes": "", "price_unusable": np.ones(n, dtype=bool),
              "order_unusable": np.ones(n, dtype=bool), "fallback": np.ones(n, dtype=bool),
              "order_set_down": np.zeros(n, dtype=bool)}
    fenced = FENCE.fullmatch(reply) if isinstance(reply, str) else None
    try:
        msg = json.loads(fenced[1] if fenced else reply, parse_float=_number, parse_int=_number, object_pairs_hook=_object)
    except (TypeError, ValueError, RecursionError):
        return action, report
    if not isinstance(msg, dict) or not isinstance(msg.get("skus"), dict):
        return action, report
    report["parsed"], report["notes"] = True, msg["notes"] if isinstance(msg.get("notes"), str) else ""
    grid = grid_cents(np.rint(np.asarray(obs["list_price"], dtype=np.float64) * 100))
    price_idx, order_q = action["price"].copy(), np.zeros(n, dtype=np.int64)
    for i in range(n):
        entry = msg["skus"].get(f"S{i + 1:02d}")
        entry = entry if isinstance(entry, dict) else {}
        price, order = _decimal(entry.get("price")), _decimal(entry.get("order"))
        # Exact comparisons only: Decimal arithmetic rounds to 28 digits, comparison and to_integral do not.
        levels = [j for j in range(len(GRID)) if price is not None and price == Decimal(int(grid[i, j])).scaleb(-2)]
        if levels:  # levels at one price are adjacent; the one nearest list is unique (D-0180)
            price_idx[i], report["price_unusable"][i] = min(levels, key=lambda j: abs(j - LIST)), False
        if order is not None and order >= 0 and order == order.to_integral_value():
            report["order_unusable"][i], report["order_set_down"][i] = False, order > q_max
            order_q[i] = q_max if order > q_max else int(order)
    report["fallback"] = report["price_unusable"] | report["order_unusable"]
    action["price"] = np.where(report["fallback"], action["price"], price_idx)
    action["order"] = np.where(report["fallback"], 0, order_q)
    return action, report


# ------------------------------------------------------------------ tokens (14.2, D-0179)
# cl100k_base's pre-tokenizer pattern as tiktoken 0.14.0 gives it (tiktoken_ext/openai_public.py), with
# \p{L} and \p{N} written as ASCII classes and $ as \Z, so on ASCII text it splits exactly as cl100k_base
# does. Each piece is at least one cl100k_base token.
PIECES = re.compile(r"""'(?i:[sdmt]|ll|ve|re)|[^\r\nA-Za-z0-9]?+[A-Za-z]++|[0-9]{1,3}+| ?[^\sA-Za-z0-9]++[\r\n]*+"""
                    r"""|\s++\Z|\s*[\r\n]|\s+(?!\S)|\s""", re.ASCII)
BYTES_PER_TOKEN = 4  # the floor: no text counts fewer than its UTF-8 bytes / 4, so a long run is not one token


def count_tokens(text: str) -> int:
    return max(len(PIECES.findall(text)), math.ceil(len(text.encode()) / BYTES_PER_TOKEN))


# ------------------------------------------------------------------ end-of-episode summary (14.2, D-0149)
COUNTS = ("fallback_days_transport", "fallback_days_timeout", "fallback_days_parse", "fallback_days_refusal",
          "fallback_sku_fields", "price_clips", "order_clips", "notes_truncations")  # protocol 9.4's eight
STORE = ("revenue", "cogs", "writeoff_cost", "holding_cost", "order_fees", "profit")
SKU = ("units_sold", "units_written_off", "soldout_share", "price_multiplier", "profit")
PRINTED = ("fallback_days", "fallback_sku_fields", "price_clips", "order_clips", "notes_truncations")


def _cent(x: float) -> str:
    s = f"{x:.2f}"
    return "0.00" if s == "-0.00" else s


def _band(count: int, of: int) -> str:
    """Protocol 9.8's words for `count` out of `of`, in whole numbers."""
    return ("none" if count == 0 else "all" if count == of else "up to a tenth" if 10 * count <= of
            else "up to a half" if 2 * count <= of else "more than a half")


SKU_FORMAT = {"units_sold": "{:.1f}".format, "units_written_off": "{:.1f}".format, "soldout_share": "{:.0%}".format,
              "price_multiplier": "{:.2f}".format, "profit": _cent}  # 14.2's precisions (D-0169)


class Recorder:
    """reset and step pass through to the arm view; the recorder keeps o_0..o_T, the info returned and the
    action sent, and reads nothing else (D-0169). After a step returns truncated=True, summary_values and
    summary give 14.2's table for that episode, at the book values the observations carry, as means per
    day over days 0..T-1. Day t's sales, write-offs, charged multiplier and sold-out flag are the last
    columns of o_{t+1}'s histories; its holding stock is o_{t+1}'s on-hand of age 1 or more; its order
    after clipping is min(sent, floor(max(0, cap - IP) / pack)), with IP from o_t. Protocol 9.4's counts
    are kept as numbers by summary_values and printed as bands of their denominators (D-0465)."""

    def __init__(self, view):
        self._view, self._obs, self._done = view, [], False

    def reset(self, *, seed=None, options=None):
        obs, info = self._view.reset(seed=seed, options=options)
        self._obs, self._infos, self._actions, self._done = [obs], [info], [], False
        return obs, info

    def step(self, action):
        out = self._view.step(action)
        self._actions.append({key: np.array(v) for key, v in action.items()})
        self._obs.append(out[0])
        self._infos.append(out[4])
        self._done = bool(out[3])
        return out

    def _denominators(self) -> dict:
        days, n = len(self._actions), len(self._obs[0]["unit_cost"])
        return dict(zip(PRINTED, (days, 2 * n * days, n * days, n * days, days), strict=True))  # 14.2, in PRINTED's order

    def summary_values(self, counts) -> dict:
        if not self._done:
            raise RuntimeError("the summary exists only after a step returns truncated=True (14.2, D-0169)")
        if set(counts) != set(COUNTS) or any(isinstance(v, bool) or not isinstance(v, numbers.Integral) or v < 0
                                             for v in counts.values()):
            raise ValueError(f"counts are exactly protocol 9.4's {COUNTS}, each a non-negative int (D-0169)")
        o0, before, after = self._obs[0], self._obs[:-1], self._obs[1:]

        def stack(obs, f):
            return np.array([f(o) for o in obs], dtype=np.float64)  # (T, N)

        s, z, m, so = (stack(after, lambda o, k=k: np.asarray(o[k])[:, -1])
                       for k in ("sales_hist", "spoiled_hist", "price_hist", "soldout_hist"))
        c, pack = (np.asarray(o0[k], dtype=np.float64) for k in ("unit_cost", "case_pack"))
        d, hr, fee = (float(o0[k][0]) for k in ("disposal_rate", "holding_rate", "order_fee"))
        cents = grid_cents(np.rint(np.asarray(o0["list_price"], dtype=np.float64) * 100))
        p = cents[np.arange(len(c)), np.abs(m[..., None] - MULT).argmin(axis=-1)] / 100
        ip = stack(before, lambda o: np.sum(o["on_hand"], axis=1) + np.sum(o["pipeline"], axis=1))
        room = np.floor(np.maximum(0.0, stack(before, lambda o: o["capacity"]) - ip) / pack)
        q = np.minimum(np.array([a["order"] for a in self._actions], dtype=np.float64), room)
        end = stack(after, lambda o: np.asarray(o["on_hand"])[:, 1:].sum(axis=1))
        per = {"revenue": p * s, "cogs": c * s, "writeoff_cost": (1 + d) * c * z,
               "holding_cost": hr * c / 365.0 * end, "order_fees": fee * (q > 0),
               "units_sold": s, "units_written_off": z, "soldout_share": so, "price_multiplier": m}
        per = {k: v.mean(axis=0) for k, v in per.items()}
        per["profit"] = per["revenue"] - per["cogs"] - per["writeoff_cost"] - per["holding_cost"] - per["order_fees"]
        out = {k: float(per[k].sum()) for k in STORE} | {"skus": {k: per[k] for k in SKU}}
        out["fallback_days"] = int(sum(counts[k] for k in COUNTS[:4]))
        out |= {k: int(counts[k]) for k in COUNTS[4:]}
        if any(out[k] > of for k, of in self._denominators().items()):
            raise ValueError(f"a count is at most its denominator (14.2): {self._denominators()}")
        return out

    def summary(self, counts) -> str:
        v, of = self.summary_values(counts), self._denominators()
        lines = [f"{k}: {_cent(v[k])}" for k in STORE] + [""]
        for i in range(len(v["skus"]["profit"])):
            lines += [f"S{i + 1:02d} {k}: {SKU_FORMAT[k](v['skus'][k][i])}" for k in SKU] + [""]
        return "\n".join(lines + [f"{k}: {_band(v[k], of[k])}" for k in PRINTED]) + "\n"

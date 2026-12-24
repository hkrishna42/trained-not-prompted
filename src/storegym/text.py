"""Text wrapper, observation side (env_spec 14.2). T2.7 adds the rules text, replies, the per-SKU fallback
and token counts.

render(obs, event_names) is a function of the observation and of the fixed event-name list alone, so the
text carries nothing the array does not (14.2; D-0143: the list is the same for every world and never read
from it). parse_observation(text, space, event_names) reads every value back, with shapes from the space;
tests/sim/test_text_wrapper.py checks parity field by field.

Field by field (section 10 -> text):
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
"""
from __future__ import annotations

import re

import numpy as np

from storegym.env import season_of
from storegym.world import GRID, grid_cents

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

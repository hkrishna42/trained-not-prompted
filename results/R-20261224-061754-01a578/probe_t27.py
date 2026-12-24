"""Scratch probes of T2.7's storegym.text, test-engineer review. Not a lab file and not a test.

Run from the clean copy's root under ./h run exec:  uv run --locked --no-editable python <this> <out_dir>
A. what the round-trip parity tests cannot pin: the text's labels mean what they say;
B. the rules text against the simulator (constrained regime weekday, lead time);
C. parse_reply against env_spec 14.2 and D-0180, case by case;
D. count_tokens and RULES spot checks.
Each probe records what was expected and what happened; ok is their equality.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "tests/sim")
import simkit as K  # noqa: E402
from storegym import text as tx  # noqa: E402
from storegym.world import grid_cents  # noqa: E402

OUT = Path(sys.argv[1])
rows = []


def check(probe, expected, got):
    rows.append({"probe": probe, "expected": expected, "got": got, "ok": expected == got})


def play(world, seed, actions):
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    seen = [obs]
    for a in actions:
        obs, *_ = env.step(a)
        seen.append(obs)
    return env, seen, env.episode_record()


def sku_block(text, label):
    return re.split(r"^(?=S\d+, department )", text, flags=re.MULTILINE)[int(label[1:])]


# ---------------------------------------------------------------- A. labels mean what they say
w = K.make_world(n=3, t=8, sku={"lead_time": [3, 2, 4], "shelf_life": [3, 0, 5], "case_pack": [4, 1, 6]})
acts = [{"price": np.full(3, 5), "order": np.array([2, 2, 2]) if t == 0 else np.zeros(3, dtype=int)} for t in range(8)]
env, seen, r = play(w, 1, acts)
for t in range(8):
    b = sku_block(tx.render(seen[t + 1]), "S01")
    sold = [int(x) for x in re.search(r"^    sold: (.*)$", b, re.M)[1].split()]
    check(f"A1 day {t}: last number of S01's 'sold' row in o_{t + 1} is day {t}'s sales (oldest first)",
          int(r["sales"][t, 0]), sold[-1])
placed = int(r["order_placed"][0, 0])
for k in (1, 2):
    b = sku_block(tx.render(seen[k]), "S01")
    # o_1 also holds an order placed before day 0 (section 8's initial pipeline), so test membership
    check(f"A2 o_{k}: S01's day-0 order prints as '{k}: <units>' (days since ordered)",
          True, f"{k}: {placed * 4}" in re.search(r"on order by days since ordered: (.*)", b)[1].split(", "))
b = sku_block(tx.render(seen[3]), "S01")
check("A3 o_3: S01's day-0 order (lead time 3) has arrived and prints as age 0",
      True, f"0: {int(r['arrivals'][3, 0])}" in re.search(r"on hand by age in days: (.*)", b)[1]
      and int(r["arrivals"][3, 0]) == placed * 4)
check("A3 o_3: nothing of S01 is left on order", "none", re.search(r"on order by days since ordered: (.*)", b)[1])

# ---------------------------------------------------------------- B. rules text against the simulator
wc = K.make_world(n=2, t=16, sku={"shelf_life": [0, 3], "price_range": [[0, 7], [0, 7]]}, pricing_regime="constrained")
acts = [{"price": np.full(2, 3 + t % 2), "order": np.zeros(2, dtype=int)} for t in range(16)]
env, seen, r = play(wc, 2, acts)
days = []
for t in range(16):
    wd = re.search(r"^Today is (\w+),", tx.render(seen[t]), re.M)[1]
    days.append((wd, int(r["price_index"][t, 0]), int(r["price_index"][t, 1])))
idx0 = [i for _, i, _ in days]
change_days = sorted({days[t][0] for t in range(16) if idx0[t] != (idx0[t - 1] if t else 5)})
check("B1 constrained: the non-perishable SKU's index changes only on days the text calls Saturday",
      ["Saturday"], change_days)
check("B1 constrained: the perishable SKU follows the request every day (3/4 alternating, at most list)",
      [3 + t % 2 for t in range(16)], [i for *_, i in days])
check("B2 action space: Q_max is 64, which RULES does not state",
      [64, False], [int(env.action_space["order"].nvec[0]) - 1, "64" in tx.RULES])

# ---------------------------------------------------------------- C. parse_reply, case by case
w3 = K.make_world(n=3, t=3)  # list prices 2.49, 5.00, 0.99; ranges [0,7], [3,6], [5,5]
env3 = K.env_for(w3)
o0, _ = env3.reset(seed=0)
cents = grid_cents(np.rint(np.asarray(o0["list_price"]) * 100))
check("C0 S01's grid at list 2.49 (section 6 rounding)", [125, 149, 174, 199, 224, 249, 274, 299], [int(x) for x in cents[0]])


def reply(s01=None, s02=None, s03=None, notes="n", raw=None):
    if raw is not None:
        return raw
    d = {"skus": {}, "notes": notes}
    for lab, v in (("S01", s01), ("S02", s02), ("S03", s03)):
        if v is not None:
            d["skus"][lab] = v
    return json.dumps(d)


GOOD = reply({"price": "2.49", "order": 1}, {"price": "5.00", "order": 0}, {"price": "0.99", "order": 2})


def parse(rep, obs=o0):
    a, rp = tx.parse_reply(rep, obs, env3.action_space)
    return {"parsed": bool(rp["parsed"]), "price": a["price"].tolist(), "order": a["order"].tolist(),
            "fallback": rp["fallback"].tolist(), "set_down": rp["order_set_down"].tolist(), "notes": rp["notes"]}


ok3 = {"parsed": True, "price": [5, 5, 5], "order": [1, 0, 2], "fallback": [False] * 3, "set_down": [False] * 3, "notes": "n"}
whole = {"parsed": False, "price": [5, 5, 5], "order": [0, 0, 0], "fallback": [True] * 3, "set_down": [False] * 3, "notes": ""}
cases = [
    ("plain JSON", GOOD, ok3),
    ("plain JSON with surrounding whitespace", "\n  " + GOOD + "\n", ok3),
    ("one ```json fence", f"```json\n{GOOD}\n```", ok3),
    ("one bare ``` fence", f"```\n{GOOD}\n```", ok3),
    ("one ```JSON fence (upper case tag)", f"```JSON\n{GOOD}\n```", whole),
    ("fence closed on the JSON's own line", f"```json\n{GOOD}```", whole),
    ("prose, then a fence", f"Here is my plan.\n```json\n{GOOD}\n```", whole),
    ("a fence, then prose", f"```json\n{GOOD}\n```\nThanks.", whole),
    ("two fences", f"```json\n{GOOD}\n```\n```json\n{GOOD}\n```", whole),
    ("UTF-8 byte order mark before the object", "﻿" + GOOD, whole),
    ("repeated top-level key", GOOD[:-1] + ', "notes": "m"}', whole),
    ("repeated key inside a SKU", GOOD.replace('"order": 1}', '"order": 1, "order": 2}', 1), whole),
    ("a JSON array", "[" + GOOD + "]", whole),
    ("skus is a list", '{"skus": [], "notes": ""}', whole),
    ("price as a JSON number 2.49", reply({"price": 2.49, "order": 1}, {"price": 5, "order": 0}, {"price": 0.99, "order": 2}), ok3),
    ("price '2.490'", reply({"price": "2.490", "order": 1}, {"price": "5", "order": 0}, {"price": "0.99", "order": 2}), ok3),
    ("price ' 2.49 ' (spaces)", reply({"price": " 2.49 ", "order": 1}, {"price": "5.00", "order": 0}, {"price": "0.99", "order": 2}), ok3),
    ("order 3.0, '3', '3.0'", reply({"price": "2.49", "order": 3.0}, {"price": "5.00", "order": "3"}, {"price": "0.99", "order": "3.0"}),
     dict(ok3, order=[3, 3, 3])),
    ("order 65 and 1e2 set down to Q_max; '1e2' unusable",
     reply({"price": "2.49", "order": 65}, {"price": "5.00", "order": 1e2}, {"price": "0.99", "order": "1e2"}),
     dict(ok3, order=[64, 64, 0], fallback=[False, False, True], set_down=[True, True, False])),
]
for name, rep, want in cases:
    check(f"C1 {name}", want, parse(rep))

per_field = [
    ("price '$2.49'", {"price": "$2.49", "order": 1}),
    ("price '2.5' (not a grid price)", {"price": "2.5", "order": 1}),
    ("price '2.495'", {"price": "2.495", "order": 1}),
    ("price '1e0' string", {"price": "2.49e0", "order": 1}),
    ("order -1", {"price": "2.49", "order": -1}),
    ("order 2.5", {"price": "2.49", "order": 2.5}),
    ("order true", {"price": "2.49", "order": True}),
    ("order null", {"price": "2.49", "order": None}),
    ("order missing", {"price": "2.49"}),
    ("price missing", {"order": 1}),
    ("SKU entry a string", "2.49"),
]
for name, s01 in per_field:
    got = parse(reply(s01, {"price": "5.00", "order": 0}, {"price": "0.99", "order": 2}))
    check(f"C2 {name}: S01 alone falls back (yesterday's level 5, order 0)",
          {"parsed": True, "price0": 5, "order0": 0, "fallback": [True, False, False]},
          {"parsed": got["parsed"], "price0": got["price"][0], "order0": got["order"][0], "fallback": got["fallback"]})
got = parse(GOOD.replace("NaN", "x").replace('"order": 1', '"order": NaN', 1))
check("C2 order NaN: S01 falls back", [True, False, False], got["fallback"])
got = parse(reply({"price": "2.50", "order": 99}, {"price": "5.00", "order": 0}, {"price": "0.99", "order": 2}))
check("C3 unusable price with order 99: S01 sends order 0, and order_set_down is still reported",
      {"order0": 0, "fallback0": True, "set_down0": True},
      {"order0": got["order"][0], "fallback0": got["fallback"][0], "set_down0": got["set_down"][0]})
big = "1" + "0" * 5000
got = parse(GOOD.replace('"order": 1', f'"order": {big}', 1))
check("C4 order as a 5001-digit JSON integer: set down to Q_max (14.2) rather than the whole reply unparseable",
      {"parsed": True, "order0": 64}, {"parsed": got["parsed"], "order0": got["order"][0]})
got = parse(GOOD.replace('"order": 1', f'"order": "{big}"', 1))
check("C4 the same order as a string: set down to Q_max", {"parsed": True, "order0": 64},
      {"parsed": got["parsed"], "order0": got["order"][0]})
check("C5 labels S1 and s01 are ignored: S01 falls back, extra S04 ignored",
      [True, False, False],
      parse(json.dumps({"skus": {"S1": {"price": "2.49", "order": 1}, "s01": {"price": "2.49", "order": 1},
                                 "S02": {"price": "5.00", "order": 0}, "S03": {"price": "0.99", "order": 2},
                                 "S04": {"price": "1", "order": 1}}}))["fallback"])
check("C6 notes not a string gives ''", "", parse(GOOD.replace('"notes": "n"', '"notes": 7'))["notes"])

# yesterday's level after a charged move, and day 0
env, seen, r = play(w3, 0, [{"price": np.array([3, 4, 5]), "order": np.zeros(3, dtype=int)}] * 3)
check("C7 fallback_action on o_1 keeps the level charged on day 0", r["price_index"][0].tolist(),
      tx.fallback_action(seen[1])["price"].tolist())
check("C7 fallback_action on o_0 is list (5) for every SKU", [5, 5, 5], tx.fallback_action(o0)["price"].tolist())

# a tie at a list price of 0.05: levels {0,1} 0.03, {2,3} 0.04, {4,5} 0.05, {6,7} 0.06
try:
    wt = K.make_world(n=1, t=2, sku={"list_price": [0.05], "unit_cost": [0.03], "price_range": [[0, 7]]})
    envt = K.env_for(wt)
    ot, _ = envt.reset(seed=0)
    check("C8 grid at list 0.05", [3, 3, 4, 4, 5, 5, 6, 6], [int(x) for x in grid_cents(np.array([5.0]))[0]])
    lv = []
    for p in ("0.03", "0.04", "0.05", "0.06"):
        a, _ = tx.parse_reply(json.dumps({"skus": {"S01": {"price": p, "order": 0}}}), ot, envt.action_space)
        lv.append(int(a["price"][0]))
    check("C8 tied prices map to the level nearest list", [1, 3, 5, 6], lv)
except Exception as e:  # the loader may refuse such a world; record it
    check("C8 world at list price 0.05 loads", "loads", f"{type(e).__name__}: {e}"[:200])

# ---------------------------------------------------------------- D. count_tokens and RULES
check("D1 count_tokens('')", 0, tx.count_tokens(""))
check("D2 8,000 letters with no space count by bytes (2,000)", 2000, tx.count_tokens("a" * 8000))
check("D3 '  sold: 0 3 12 1000' splits into pieces",
      [" ", " sold", ":", " ", "0", " ", "3", " ", "12", " ", "100", "0"], tx.PIECES.findall("  sold: 0 3 12 1000"))
# (corrected: cl100k's \s+(?!\S) leaves the last space to join the word, so "  sold" is " ", " sold")
check("D4 every character of a rendered observation is covered by some piece (no gaps)", True,
      "".join(tx.PIECES.findall(tx.render(o0))) == tx.render(o0))
digits = sorted(set(re.findall(r"\d+", tx.RULES)))
check("D5 numerals in RULES (list numbering, labels, flag values, shelf life 0)", ["0", "01", "02", "1", "2", "3", "4", "5", "6", "7", "8"], digits)
banned = [b for b in ("64", "365", "180", "episode", "remaining", "M5", "Walmart", "CA_", "TX_", "WI_", "FOODS", "HOBBIES", "HOUSEHOLD")
          if b in tx.RULES]
check("D6 RULES names no Q_max, day count, episode length, data set or store", [], banned)
check("D7 count_tokens(RULES)", 798, tx.count_tokens(tx.RULES))

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "probes.json").write_text(json.dumps(rows, indent=1, default=str))
shutil_src = Path(__file__).read_text()
(OUT / "probe_t27.py").write_text(shutil_src)
bad = [x for x in rows if not x["ok"]]
(OUT / "result.json").write_text(json.dumps({"metrics": {"probes": len(rows), "as_expected": len(rows) - len(bad),
                                                         "not_as_expected": [x["probe"] for x in bad]}}, indent=1))
for x in rows:
    print(("ok   " if x["ok"] else "DIFF ") + x["probe"] + ("" if x["ok"] else f"\n       expected {x['expected']}\n       got      {x['got']}"))

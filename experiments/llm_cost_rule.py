"""The cost rule of protocol 9.6 (T4.3b): what the language-model work still costs, part by part, and which of the seven
cuts is reached. It reads costs only and no score. docs/review_responses/T4.3b-expected.md has the place in the protocol of
every number below, the hand cases, and the readings (R1 to R9) where 9.6 leaves something open.

    ./h run exec --actor ACTOR --arm smoke --kind smoke --task T4.3 --config INPUT.json -- \\
        uv run --locked --no-editable python -m experiments.llm_cost_rule

INPUT.json, after T4.3's pilot has measured (costs in USD; the first model of a choice is model A):
    {"unspent_usd": 598.4, "fee": 0.055, "choices": [["maker/a", "maker/b"]],
     "models": {"maker/a": {"usd_per_day": ..., "usd_per_iteration": ..., "usd_reserve": ...}, "maker/b": {...}}}
  unspent_usd        what is left of Hari's cap, every fee on buying credits in it; money spent counts with its fee
  fee                that fee as a share of the credits bought, 0.055 for 5.5% (0: none)
  usd_per_day        one simulated day, which is one call
  usd_per_iteration  one policy-as-code iteration
  usd_reserve        the largest reserve of one try of a daily call, as the call log has it (reserve_usd)
INPUT.json, before it (a planning estimate; needs --mock): "prices" (OpenRouter's, by model) in place of "models", and
    "tokens": {"<case>": {"day": [input, output], "iteration": [input, output]}}, "prompt_bytes": ..., "max_tokens": ...
  The logged client prices these tokens itself, through its test double, so there is no second price formula here.

Writes result.json (metrics: the step reached for each case and choice) and prints two tables: the totals of all steps beside
the limit, and the money that must be unspent for four of the steps, rounded up to whole dollars. Step 5 is the cheapest that
still plays 12 pairs (cut 6 makes H3 descriptive), and step 3 the cheapest that keeps an llm-C. A planning estimate adds the
output tokens a day, the same for every model, up to which 12 pairs and 6 pairs hold.

The second use (T4.4a; protocol 9.6 from "The rule is applied a second time" on). docs/review_responses/T4.4a-expected.md has its hand
cases and readings (S1 to S7). An input with "arms" starts it. run-operator makes the calculation, and its result goes to the lead and
to Hari, not to the author of the prompts:

    ./h run exec --actor run-operator --arm smoke --kind analysis --inputs R-...,R-... --task T4.4 --config INPUT.json -- \\
        uv run --locked --no-editable python -m experiments.llm_cost_rule

    {"before": 3, "unspent_usd": 431.2, "fee": 0.055, "step": 3, "t4_3": "D-...", "last_step": 3, "models": ["maker/a", "maker/b", "maker/c"],
     "arms": {"llm-A": {"runs": ["R-..."]}, "llm-B": {"runs": ["R-..."], "passed_over": true}, "llm-A-practice": {},
              "pac-A": {"iterations": 12, "usd_per_iteration": ...}}, "absent": {"llm-C": "D-...: why it has no work left"}}
  before       the round of attempts that comes next (1 to 8), "guards" or "practice": the warning, which cuts nothing. "llm-v1": the
               second decision
  unspent_usd  as above, but it may be 0 or less, for a cap that is overdrawn
  step         the step of T4.3's decision, which t4_3 names; only cuts 1, 3, 6 and 7 are open from there on
  models       the models' IDs in the order of T4.3's decision, A first; the call logs must have the same
  last_step    in a warning, the step that the calculation before this one gave, at first T4.3's
  declined_at  before a round, only once Hari has declined to raise the cap: the number of attempts that has held since
  arms         the arms that still have work to do. runs: the last run of each attempt, guard or practice that gives the arm's cost of a
               day, T4.3's for a model without a version. passed_over: before a round its loop has ended, before the guards it has none
               to play. left_out: [{"episode": "<world ID>/<seed>", "decision": "D-..."}], the pairs of the guard and the practice
               episodes that 10.4 leaves out. pac: its iterations still to come, at T4.3's cost
  absent       every other arm that is open at T4.3's step, with the reason why it is not in the sum
--inputs names every run in "runs" and every earlier run of theirs. Of a run only llm_calls.jsonl is opened. What the input states and
no log can show is printed, for whoever holds it against the records (section 6 of the page).
result.json: metrics (the step, with the pairs of P_LLM at the second decision and the number of attempts before a round) and
second_use, with the whole input, go_on (whether the work may start), tell_hari, each arm's cost and where it comes from, and every part
of the sum.
"""
import functools
import json
import math
import os
import re
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from experiments.llm_client import Client, Scripted, merge_result, response

DAYS = 180         # of an episode, one call each (10.7, 9.3)
ATTEMPTS = 9       # attempts 0 to 8 (9.5)
GUARD = 4          # episodes per model (9.5)
PRACTICE = 6       # episodes, each with one reflection call after it (9.7)
ITERATIONS = 31    # iteration 0 and iterations 1 to 30, one call each (9.8)
TRANSFER = 24      # episodes per arm: 4 levels, 6 worlds, seed 0 (8.10)
OUTAGE_TRIES = 50  # 19 days of 2 tries (10.4, D-0264), and the 6 calls of 2 tries of T2.9c's test (U5)
CUTS = ("no cut: the full plan", "no LLM transfer set", "no pac-B", "P_LLM at 12 pairs", "no llm-C",
        "1 dev episode per prompt attempt", "P_LLM at 6 pairs", "stop: Hari decides")
COSTS = {"usd_per_day", "usd_per_iteration", "usd_reserve"}
SOURCES = {1030: "guard", 1000: "evaluator", 1020: "practice"}  # by the evaluation seed (6)
PILOT_DAYS = 30    # of T4.3's episode (9.6)


def parts(models, step):
    """Every part of 9.6's list with cuts 1 to step made: its arm, episodes, calls and cost."""
    pairs, evaluator = 24 if step < 3 else 12 if step < 6 else 6, 2 if step < 5 else 1
    rows = []

    def add(part, arm, model, episodes, calls=None, cost="usd_per_day"):
        calls = episodes * DAYS if calls is None else calls
        rows.append({"part": part, "arm": arm, "episodes": episodes, "calls": calls, "usd": calls * model[cost]})

    for letter, model in zip("ABC", models[:2] if step >= 4 else models, strict=False):
        add("prompt attempts 0 to 8", f"llm-{letter}", model, ATTEMPTS * evaluator)
        add("prompt guard", f"llm-{letter}", model, GUARD)
        add("test episodes", f"llm-{letter}", model, pairs)
        if letter == "A":
            add("practice", "llm-A-practice", model, PRACTICE)
            add("reflection", "llm-A-practice", model, 0, PRACTICE)  # each at the cost of a day (R1)
            add("test episodes", "llm-A-practice", model, pairs)
            if step < 1:
                add("transfer set", "llm-A", model, TRANSFER)
                add("transfer set", "llm-A-practice", model, TRANSFER)
        if letter == "A" or letter == "B" and step < 2:
            add("policy-as-code", f"pac-{letter}", model, 0, ITERATIONS, "usd_per_iteration")
    return rows


def check_fee(fee):
    if not isinstance(fee, int | Decimal) or not Decimal(fee).is_finite() or not 0 <= fee < 1:
        raise ValueError(f"the fee is a share of the credits bought, at least 0 and below 1, not {fee!r}")


def project(unspent, models, fee=0):
    """9.6 for one choice of models, in Hari's order. Amounts are int or Decimal, so the limit is exact."""
    if not 1 <= len(models) <= 3:
        raise ValueError(f"one to three models, not {len(models)}")
    for name, x, low in [("unspent", unspent, "above"), *((k, m[k], "above" if k == "usd_reserve" else "at least")
                                                          for m in models for k in sorted(COSTS))]:
        if isinstance(x, bool) or not isinstance(x, int | Decimal) or not Decimal(x).is_finite() or x < 0 or x == 0 and low == "above":
            raise ValueError(f"{name} must be a finite number {low} 0, written out, not {x!r}")
    check_fee(fee)
    limit, totals = unspent * Decimal("0.9") / (1 + fee), [sum(r["usd"] for r in parts(models, s)) for s in range(7)]
    step = next((s for s, total in enumerate(totals) if total <= limit), 7)  # 9.6: cut only what exceeds the limit
    kept = min(step, 6)
    return {"limit_usd": limit, "step": step, "cut": CUTS[step], "total_usd": totals[kept], "totals_usd": totals,
            "unspent_needed_usd": [total * (1 + fee) / Decimal("0.9") for total in totals],
            "outages_in_the_free_tenth": [int(limit / 9 // (OUTAGE_TRIES * m["usd_reserve"])) for m in models],
            "parts": parts(models, kept)}


def planned(model, prices, tokens, prompt_bytes, max_tokens):
    """A model's costs from stated token counts: the table cost (D-0226) and the reserve (D-0227) that the client books when
    its double reports the tokens and no cost. Without a count of reasoning tokens it prices each at the dearer price."""
    frame = [{"role": "user", "content": ""}]
    text = "x" * (prompt_bytes - len(json.dumps(frame)))

    def call(used):
        name = f"planning/{model}"  # so that no line of the call log can pass for a served model
        reply = response("", model=name, provider="none", cost=None, prompt_tokens=used[0], completion_tokens=used[1], reasoning_tokens=None)
        client = Client(name, provider="none", prices=prices, cap_usd=1e9, max_tokens=max_tokens, send=Scripted([reply]))
        return client.call([frame[0] | {"content": text}], context={"purpose": "planning estimate, no model was called"})

    day, iteration = call(tokens["day"]), call(tokens["iteration"])
    return {k: Decimal(str(x)) for k, x in (("usd_per_day", day["cost_usd"]), ("usd_per_iteration", iteration["cost_usd"]),
                                            ("usd_reserve", day["reserve_usd"]))}


def most_output(limit, silent, spoken, tokens, step):
    """The output tokens a day up to which the plan of a step costs at most the limit, from the models' costs without output
    and at `tokens` of it: a price per token makes the total a straight line. None if not even a day without output fits."""
    low, high = (sum(r["usd"] for r in parts(models, step)) for models in (silent, spoken))
    return math.floor((limit - low) * tokens / (high - low)) if low <= limit else None


def only(entries, known, where):
    if set(entries) != known:
        raise ValueError(f"{where} must hold exactly {sorted(known)}, not {sorted(entries)}: the rule reads costs only (9.6)")


# ------------------------------------------------------------------ the second use
def logs(folder, inputs):
    """What gives the lines of a run's call log, for the runs that --inputs names."""
    @functools.cache
    def read(run):
        if run not in inputs:
            raise ValueError(f"{run} is not among the run's --inputs")
        lines = [json.loads(x, parse_float=Decimal) for x in (folder / run / "llm_calls.jsonl").read_bytes().splitlines()]
        if os.environ.get("HARNESS_MOCK") != "1" and any(c["mock"] for c in lines):
            raise ValueError(f"{run} is a mock run, and its costs are scripted")
        return lines
    return read


def daily(c):
    return c["event"] != "budget_stop" and (c["context"] or {}).get("purpose") == "daily"


def paid(c):
    if not isinstance(c["charged_usd"], int | Decimal) or c["charged_usd"] < 0:
        raise ValueError(f"{c['run_id']} booked {c['charged_usd']!r} for its call {c['call']}, which is no cost")
    return Fraction(c["charged_usd"])


def kind(seed, days):
    """The guard, the evaluator or practice, an episode as short as T4.3's, or None. A log does not say more (round 1)."""
    return f"{PILOT_DAYS}-day episode" if days == PILOT_DAYS else SOURCES.get(seed) if days == DAYS else None


def day_cost(runs, read, left_out=()):
    """The mean booked cost of a day over the whole episodes in these runs' logs, and where it comes from. A line is priced at what the
    run that made the call booked, since a line from file has a charge of 0 (10.4). Calls that a further run asked again are not in the
    last run's log and do not count (5.5, S1): what was booked for them stands beside the mean."""
    out, asked, calls, booked, answered, episodes, models, settings = {x["episode"] for x in left_out}, {}, {}, {}, set(), {}, set(), []
    stood = set()                                                # the calls that ended as a transport fallback and were not asked again
    for run in runs:
        for c in filter(daily, read(run)):
            at, by = c["context"], c["run_id"]
            episode = f"{at['world_id']}/{at['seed']}"
            day = episode, at["day"]
            if calls.setdefault(day, (by, c["call"])) != (by, c["call"]):
                raise ValueError(f"two calls stand for day {at['day']} of {episode}: name only the last run of one version")
            if c["served_mismatch"]:
                raise ValueError(f"day {at['day']} of {episode} was served under another name, so {run} is not the last run")
            if by not in asked:
                asked[by] = {(x["call"], x["attempt"]): x for x in read(by) if x["run_id"] == by}
            own = asked[by].get((c["call"], c["attempt"]))
            if own is None or any(own[k] != c[k] for k in ("prompt_sha256", "reply_sha256")):
                raise ValueError(f"{by} has no such call as the one that {run} has for day {at['day']} of {episode}")
            booked[by, c["call"], c["attempt"]] = episode, paid(own)  # a call that stands in two logs counts once
            episodes[episode] = at["seed"], at["days"]
            models.add(c["model"])
            if c["counted_as"]:
                answered.add(day)
            if c["counted_as"] == "transport" and episode not in out:
                stood.add((by, c["call"]))
            if c["request"] not in settings:
                settings.append(c["request"])

    def gone(episode):
        if episode not in episodes:
            raise ValueError(f"left_out: {episode} is in no log of {', '.join(runs)}")
        if kind(*episodes[episode]) not in ("guard", "practice"):
            raise ValueError(f"left_out: 10.4 leaves out a pair of the guard or an episode of practice, and {episode} is neither")
        return {"days": sum(e == episode for e, _ in calls), "usd": sum(usd for e, usd in booked.values() if e == episode)}

    named, sources, days = [x | gone(x["episode"]) for x in left_out], set(), sum(e not in out for e, _ in calls)
    for episode, (seed, length) in episodes.items():
        if episode in out:
            continue
        if any((episode, day) not in answered for day in range(length)):
            raise ValueError(f"{episode} lacks a day in {', '.join(runs)}")
        if not kind(seed, length):
            raise ValueError(f"{episode}, of {length} days with seed {seed}, is no episode of the guard, the evaluator, practice or T4.3")
        sources.add(kind(seed, length))
    if not sources:
        raise ValueError(f"no day in {', '.join(runs)}")
    if len(sources) > 1 or len(models) > 1 or len(settings) > 1:
        raise ValueError(f"one cost from {' and '.join(sorted(sources)) if len(sources) > 1 else 'two models' if len(models) > 1 else 'two settings of the call'}")
    own = {(by, *k): x for by, lines in asked.items() for k, x in lines.items() if daily(x)}
    return {"model": models.pop(), "runs": runs, "booked_by": sorted(asked), "usd_per_day": sum(u for e, u in booked.values() if e not in out) / days,
            "from": sources.pop(), "episodes": len(episodes) - len(out), "days": days, "left_out": named, "request": settings[0],
            "fallback_days": len(stood), "fallback_usd": sum(u for (by, call, _), (_, u) in booked.items() if (by, call) in stood),
            "asked_again_usd": sum(paid(x) for k, x in own.items() if k not in booked), "reserve_usd": max(x["reserve_usd"] or 0 for x in own.values())}


def unused(folder, inputs, used, read):
    """The inputs that gave nothing to the sum, with what their logs hold; None for a run that called no model. A line from file books 0."""
    def held(lines):
        return {"models": sorted({c["model"] for c in lines}), "booked_usd": sum(map(paid, lines)),
                "from": sorted({kind(c["context"]["seed"], c["context"]["days"]) or "another episode" if daily(c) else (c["context"] or {}).get("purpose") or "no purpose"
                                for c in lines if c["event"] != "budget_stop"})}

    found = {}
    for run in inputs:
        if run not in used:
            found[run] = held(read(run)) if (folder / run / "llm_calls.jsonl").exists() else None
    return found


def whole(x, low, high):
    return type(x) is int and low <= x <= high                   # not True, and not 3.0


def decided(x):
    return isinstance(x, str) and re.fullmatch(r"D-\d{4}", x)


def said(x):
    return isinstance(x, str) and x.strip()


def check(given):
    """Refuses an input of the second use that says what it cannot say."""
    before, step = given["before"], given["step"]
    a_round, decision = whole(before, 1, ATTEMPTS - 1), before == "llm-v1"
    if not (a_round or before in ("guards", "practice", "llm-v1")):
        raise ValueError(f"before is a round from 1 to {ATTEMPTS - 1}, 'guards', 'practice' or 'llm-v1', not {before!r}")
    only(given, {"before", "unspent_usd", "fee", "step", "t4_3", "models", "arms", "absent"} | (set() if decision else {"last_step"}) | ({"declined_at"} & set(given) if a_round else set()),
         "the input")
    if isinstance(given["unspent_usd"], bool) or not isinstance(given["unspent_usd"], int | Decimal) or not Decimal(given["unspent_usd"]).is_finite():
        raise ValueError(f"unspent_usd must be a finite number, not {given['unspent_usd']!r}")
    check_fee(given["fee"])
    if not whole(step, 0, 6):
        raise ValueError(f"step is T4.3's, from 0 to 6, not {step!r}")
    if not decided(given["t4_3"]):
        raise ValueError(f"t4_3 is the ID of T4.3's decision, not {given['t4_3']!r}")
    models, absent = given["models"], given["absent"]
    if not isinstance(models, list) or not 1 <= len(models) <= 3 or not all(map(said, models)) or len(set(models)) < len(models):
        raise ValueError(f"models are the IDs of one to three different models, A first, not {models!r}")
    if not decision and not (whole(given["last_step"], 0, 7) and given["last_step"] in (*open_steps(step), 7)):
        raise ValueError(f"last_step cannot be {given['last_step']!r} after T4.3's step {step}")
    if "declined_at" in given and not (whole(given["declined_at"], 0, ATTEMPTS - 2) and given["last_step"] == 7):
        raise ValueError("declined_at is a number of attempts from 0 to 7, after a calculation that gave step 7")
    if not given["arms"]:
        raise ValueError("no arm has work to do")
    opened = ["llm-A", "llm-A-practice", "pac-A", "llm-B", *(["pac-B"] if step < 2 else []), *(["llm-C"] if step < 4 else [])]
    opened, named = [arm for arm in opened if "ABC".index(arm[4]) < len(models)], []
    if not isinstance(absent, dict) or not all(map(said, absent.values())):
        raise ValueError("absent gives for each arm that is not in the sum the reason, in words")
    if wrong := [arm for arm in absent if arm not in opened or arm in given["arms"]]:
        raise ValueError(f"absent: {', '.join(wrong)} is in the sum or no arm of 9.6 after T4.3's step {step}")
    for arm, a in given["arms"].items():
        if arm not in opened:
            raise ValueError(f"{arm} is no arm of 9.6 after T4.3's step {step} with {len(models)} models")
        if arm.startswith("pac"):
            only(a, {"iterations", "usd_per_iteration"}, arm)
            if not whole(a["iterations"], 0, ITERATIONS):
                raise ValueError(f"{arm}: iterations must be a whole number from 0 to {ITERATIONS}")
            usd = a["usd_per_iteration"]
            if isinstance(usd, bool) or not isinstance(usd, int | Decimal) or not Decimal(usd).is_finite() or usd < 0:
                raise ValueError(f"{arm}: usd_per_iteration must be a finite number of at least 0, not {usd!r}")
        elif arm == "llm-A-practice" and not decision:           # it has played nothing and stands at its model's cost (S7)
            only(a, set(), arm)
            if "llm-A" not in given["arms"]:
                raise ValueError("llm-A-practice stands at the cost of llm-A, which is not in the input")
        else:
            only(a, {"runs"} | {"left_out"} & set(a) | ({"passed_over"} & set(a) if a_round or before == "guards" else set()), arm)
            if not a["runs"]:
                raise ValueError(f"{arm} names no run")
            if not isinstance(a["runs"], list) or not all(map(said, a["runs"])):
                raise ValueError(f"{arm}: runs is a list of run IDs, not {a['runs']!r}")
            for run in a["runs"]:
                if run in named:
                    raise ValueError(f"{run} is named twice, and a run gives the cost of one arm, once")
                named.append(run)
            if "left_out" in a:
                out = a["left_out"]
                if not (isinstance(out, list) and out and all(isinstance(x, dict) and set(x) == {"episode", "decision"} and said(x["episode"])
                                                              and decided(x["decision"]) for x in out) and len({x["episode"] for x in out}) == len(out)):
                    raise ValueError(f"{arm}: left_out is a list of different episodes, each with the ID of the decision of 10.4, not {out!r}")
            if a.get("passed_over", True) is not True:
                raise ValueError(f"{arm}: passed_over is true or left out")
    if missing := [arm for arm in opened if arm not in given["arms"] and arm not in absent]:
        raise ValueError(f"{', '.join(missing)} is open at T4.3's step {step} and neither in arms nor in absent, with a reason")


def open_steps(step):
    """The steps that can still be reached short of a stop: T4.3's, and the later ones among cuts 1, 3 and 6."""
    return [step, *(s for s in (1, 3, 6) if s > step)]


def pairs_at(step):
    return 24 if step < 3 else 12 if step < 6 else 6


def still(given, costs, step, attempts=ATTEMPTS - 1):
    """Every part of the work still to do at a step, with this number of attempts for every prompted model."""
    before, rows = given["before"], []
    rounds, pairs = attempts + 1 - before if type(before) is int else 0, pairs_at(step)

    def add(part, arm, episodes, calls=None, usd=None):
        calls = episodes * DAYS if calls is None else calls
        if calls:
            rows.append({"part": part, "arm": arm, "episodes": episodes, "calls": calls, "usd": calls * Fraction(costs[arm] if usd is None else usd)})

    for arm, a in given["arms"].items():
        if arm.startswith("pac"):
            add("policy-as-code", arm, 0, a["iterations"], a["usd_per_iteration"])
            continue
        if arm == "llm-A-practice":
            if before != "llm-v1":
                add("practice", arm, PRACTICE)
                add("reflection", arm, 0, PRACTICE)              # each at the cost of a day (S3)
        else:
            over = a.get("passed_over", False)
            if not over:                                         # T4.3's step says how many episodes an attempt has (S6)
                add("prompt attempts", arm, rounds * (2 if given["step"] < 5 else 1))
            if rounds or before == "guards" and not over:        # before a round every guard is in the sum (S4)
                add("prompt guard", arm, GUARD)
        add("test episodes", arm, pairs)
        if step < 1 and arm.startswith("llm-A"):
            add("transfer set", arm, TRANSFER)
    return rows


def again(given, costs):
    """9.6's second use for one input and each arm's cost of a day. Fractions, so that the limit is exact."""
    check(given)
    before, a_round = given["before"], type(given["before"]) is int

    def total(step, attempts=ATTEMPTS - 1):
        return sum(r["usd"] for r in still(given, costs, step, attempts))

    share = Fraction(9, 10) / (1 + Fraction(given["fee"]))
    limit, totals = Fraction(given["unspent_usd"]) * share, {s: total(s) for s in open_steps(given["step"])}
    step = next((s for s, usd in totals.items() if usd <= limit), 7)
    attempts = ATTEMPTS - 1 if a_round else None
    if a_round and step == 7:                                    # D-0511: the most that fits with the pairs of cut 6
        attempts = next((n for n in range(ATTEMPTS - 2, before - 1, -1) if total(6, n) <= limit), before - 1)
    asks = step == 7 and ("declined_at" not in given or attempts < given["declined_at"])
    return {"before": before, "step": step, "cut": CUTS[step], "pairs": pairs_at(step) if step < 7 else None, "attempts": attempts,
            "go_on": step < 7 or a_round and not asks and before <= attempts, "tell_hari": asks or given.get("last_step", given["step"]) != step,
            "limit_usd": limit, "totals_usd": totals, "unspent_needed_usd": {s: usd / share for s, usd in totals.items()},
            "parts": still(given, costs, min(step, 6))}


def second_use(given, run_dir):
    check(given)
    inputs = [x for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x]
    read, found = logs(run_dir.parent, inputs), {}
    for arm, a in given["arms"].items():
        if "runs" in a:
            c = found[arm] = day_cost(a["runs"], read, a.get("left_out", ()))
            if c["model"] != (model := given["models"]["ABC".index(arm[4])]):
                raise ValueError(f"{arm}'s model is {model}, and {', '.join(a['runs'])} called {c['model']}")
            named = {"practice"} if arm == "llm-A-practice" else {"guard", "evaluator"} | (set() if given["before"] == "llm-v1" else {kind(None, PILOT_DAYS)})
            if c["from"] not in named:
                raise ValueError(f"{arm}'s cost cannot come from {c['from']} here (9.6): {', '.join(sorted(named))}")
    if "llm-A-practice" in given["arms"] and "llm-A-practice" not in found:
        found["llm-A-practice"] = {"model": given["models"][0], "usd_per_day": found["llm-A"]["usd_per_day"], "from": "llm-A"}
    p = again(given, {arm: c["usd_per_day"] for arm, c in found.items()})
    expected = {"guard": GUARD // 2, "practice": PRACTICE, "evaluator": 2 if given["step"] < 5 else 1}  # 9.5: the guard plays two prompts
    for c in found.values():
        if "reserve_usd" in c:                                   # the free tenth is a ninth of the limit
            c["expected_episodes"] = expected.get(c["from"], 1)
            c["outages_in_the_free_tenth"] = int(p["limit_usd"] / 9 // (OUTAGE_TRIES * Fraction(c["reserve_usd"]))) if c["reserve_usd"] else None
    rest = unused(run_dir.parent, inputs, {run for c in found.values() for run in (*c.get("runs", ()), *c.get("booked_by", ()))}, read)
    metrics = {"step": p["step"]} | ({"pairs": p["pairs"]} if p["before"] == "llm-v1" else {"attempts": p["attempts"]} if p["attempts"] is not None else {})
    merge_result(run_dir, metrics=metrics, second_use=json.loads(json.dumps(
        {"input": given, "costs": found, "inputs_not_in_the_sum": rest} | p, default=lambda x: str(Decimal(x.numerator) / x.denominator if isinstance(x, Fraction) else x))))

    print("Stated in the input, to be held against the records (docs/review_responses/T4.4a-expected.md, section 6):\n"
          f"- before {'round ' if type(p['before']) is int else ''}{p['before']}, T4.3's step {given['step']} ({given['t4_3']}), "
          f"{float(given['unspent_usd']):,.2f} USD unspent, fee {given['fee']}"
          + (f", step {given['last_step']} in the calculation before" if "last_step" in given else "")
          + (f", declined at {given['declined_at']} attempts" if "declined_at" in given else "")
          + f"\n- models, A first: {', '.join(given['models'])}")
    for arm, a in given["arms"].items():
        if "iterations" in a:
            print(f"- {arm}: {a['iterations']} iterations at {a['usd_per_iteration']} USD each")
        if "passed_over" in a:
            print(f"- {arm} is passed over")
        for x in found.get(arm, {}).get("left_out", ()):
            print(f"- {arm} leaves out {x['episode']}: {x['days']} days, {float(x['usd']):,.2f} USD, {x['decision']}")
    for arm, c in found.items():
        if c["from"] == "evaluator":
            print(f"- {arm} stands at the evaluator's cost: by the input no guard was played")
        if "request" in c:
            print(f"- {arm} was called with " + ", ".join(f"{k} {json.dumps(v, default=str) if isinstance(v, dict) else v}"
                                                         for k, v in c["request"].items() if k not in ("model", "provider")))
    for arm, why in given["absent"].items():
        print(f"- {arm} is not in the sum: {why}")
    for run, x in rest.items():
        print(f"- {run} gave nothing to the sum: " + (f"{', '.join(x['models'])}, {', '.join(x['from'])}, {float(x['booked_usd']):,.2f} USD" if x else "no call log"))
    print("\nEpisodes: those behind the mean, of those that 9.5 and 9.7 expect. Fallbacks: days that ended as a transport fallback and stand, in "
          "the mean.\nAsked again: booked for calls that a further run asked again, and not in the mean. Outages: how many the free tenth holds.\n"
          "\"Asked again\" is complete only if every run of each arm is among the inputs. Runs named: "
          + ", ".join(f"{arm} {len({*c['runs'], *c['booked_by']})}" for arm, c in found.items() if "runs" in c) + ".\n\n"
          "| Arm | Model | Runs | USD a day | from | Episodes | Days | Fallbacks, USD | Asked again, USD | Outages |\n|---|---|---|---|---|---|---|---|---|---|")
    for arm, c in found.items():
        print(f"| {arm} | {c['model']} | " + (f"{', '.join(c['runs'])} | {float(c['usd_per_day']):.6f} | {c['from']} | {c['episodes']} of {c['expected_episodes']} | {c['days']} | "
              f"{c['fallback_days']} days, {float(c['fallback_usd']):,.2f} | {float(c['asked_again_usd']):,.2f} | {c['outages_in_the_free_tenth']} |" if "runs" in c else f"at llm-A's cost | {float(c['usd_per_day']):.6f} | | | | | | |"))
    print("\n| Part still to do | Arm | Episodes | Calls | USD |\n|---|---|---|---|---|")
    for r in p["parts"]:
        print(f"| {r['part']} | {r['arm']} | {r['episodes']} | {r['calls']:,} | {float(r['usd']):,.2f} |")
    print(f"\nThe limit is {float(p['limit_usd']):,.2f} USD.\n\n| Step | USD | Must be unspent |\n|---|---|---|")
    for s, usd in p["totals_usd"].items():
        print(f"| {s}, {CUTS[s]} | {float(usd):,.2f} | {math.ceil(p['unspent_needed_usd'][s]):,} |")
    print(f"\nStep {p['step']}, {p['cut']}.")
    if p["before"] == "llm-v1":
        if p["tell_hari"]:
            print(f"Tell Hari: the step was {given['step']} at T4.3's decision and is {p['step']} now. P_LLM had {pairs_at(given['step'])} pairs then. "
                  "He may raise the cap in place of the cut (9.6).")
        print(f"P_LLM has {p['pairs']} pairs." if p["go_on"] else "Nothing more is spent before Hari has decided on the cap (cut 7). If he does not raise "
              "it, llm-v1 is not started, and P_LLM is cut 6's for sft-v1.")
        return
    if given["last_step"] != p["step"]:
        print(f"Tell Hari before this work starts: the step that would be reached is {p['step']}, and was {given['last_step']}.")
    if p["step"] == 7 and p["tell_hari"]:
        print("Nothing more is spent before Hari has decided on the cap (cut 7).")
    if p["step"] == 7 and p["attempts"] is not None:
        print(f"Without a raise, {p['attempts']} attempts for every prompted model fit with 6 pairs"
              + ("." if p["attempts"] >= p["before"] else ", so no further round does, and every loop ends with the version kept so far."))


def main():
    run_dir, file = (os.environ.get(k) or sys.exit(f"{k} is unset: run under ./h run exec --config INPUT.json")
                     for k in ("HARNESS_RUN_DIR", "HARNESS_CONFIG"))
    given = json.loads(Path(file).read_text(), parse_float=Decimal)
    if "arms" in given:
        return second_use(given, Path(run_dir))
    planning = "prices" in given
    only(given, {"unspent_usd", "fee", "choices"} | ({"prices", "tokens", "prompt_bytes", "max_tokens"} if planning else {"models"}), "the input")
    for choice in given["choices"]:
        if len({m.split(" @ ")[0] for m in choice}) < len(choice):
            raise ValueError(f"the same model twice in one choice, which 9.1 does not know: {choice}")
    if planning:
        for case, tokens in given["tokens"].items():
            only(tokens, {"day", "iteration"}, case)

        def priced(tokens):
            return {m: planned(m, p, tokens, given["prompt_bytes"], given["max_tokens"]) for m, p in given["prices"].items()}

        cases = {case: priced(tokens) for case, tokens in given["tokens"].items()}
        silent = {case: priced(tokens | {"day": [tokens["day"][0], 0]}) for case, tokens in given["tokens"].items()}
    else:
        cases = {"measured": given["models"]}
        for m, c in given["models"].items():
            only(c, COSTS, m)
    out = [{"case": case, "choice": choice, "models": [costs[m] for m in choice], **project(given["unspent_usd"], [costs[m] for m in choice], given["fee"])}
           for case, costs in cases.items() for choice in given["choices"]]
    if not out:
        raise ValueError("no choice of models to project")
    if planning:
        for p in out:
            models, spoken = [silent[p["case"]][m] for m in p["choice"]], given["tokens"][p["case"]]["day"][1]
            p["output_tokens_a_day_up_to"] = {f"{n} pairs": most_output(p["limit_usd"], models, p["models"], spoken, s) for n, s in ((12, 5), (6, 6))}
    merge_result(run_dir, planning_estimate=planning, projections=json.loads(json.dumps(out, default=str)),
                 metrics={f"{p['case']}: {' + '.join(p['choice'])}": p["step"] for p in out})
    if planning:
        print("Planning estimate from stated token counts at list prices. No model was called; this is no result.\n")
    print("| Case | Models, A first | " + " | ".join(f"step {s}" for s in range(7)) + " | Limit |\n" + "|---" * 10 + "|")
    for p in out:
        print(f"| {p['case']} | {' + '.join(p['choice'])} | " + " | ".join(f"{t:,.2f}" for t in (*p["totals_usd"], p["limit_usd"])) + " |")
    print("\n| Case | Models, A first | Step reached | Needed for step 6 (6 pairs) | step 5 (12 pairs) | step 3 (llm-C kept) | step 0 (all) | Outages in the tenth |"
          + (" Output a day up to which 12 pairs hold | 6 pairs |" if planning else "") + "\n" + "|---" * (10 if planning else 8) + "|")
    for p in out:
        needed = " | ".join(f"{math.ceil(p['unspent_needed_usd'][s]):,}" for s in (6, 5, 3, 0))
        print(f"| {p['case']} | {' + '.join(p['choice'])} | {p['step']}, {p['cut']} | {needed} | {', '.join(map(str, p['outages_in_the_free_tenth']))} |"
              + "".join(" none |" if x is None else f" {x:,} |" for x in p.get("output_tokens_a_day_up_to", {}).values()))


if __name__ == "__main__":
    main()

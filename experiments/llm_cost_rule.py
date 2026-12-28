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
"""
import json
import math
import os
import sys
from decimal import Decimal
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


def project(unspent, models, fee=0):
    """9.6 for one choice of models, in Hari's order. Amounts are int or Decimal, so the limit is exact."""
    if not 1 <= len(models) <= 3:
        raise ValueError(f"one to three models, not {len(models)}")
    for name, x, low in [("unspent", unspent, "above"), *((k, m[k], "above" if k == "usd_reserve" else "at least")
                                                          for m in models for k in sorted(COSTS))]:
        if isinstance(x, bool) or not isinstance(x, int | Decimal) or not Decimal(x).is_finite() or x < 0 or x == 0 and low == "above":
            raise ValueError(f"{name} must be a finite number {low} 0, written out, not {x!r}")
    if isinstance(fee, bool) or not isinstance(fee, int | Decimal) or not Decimal(fee).is_finite() or not 0 <= fee < 1:
        raise ValueError(f"the fee is a share of the credits bought, at least 0 and below 1, not {fee!r}")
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


def main():
    run_dir, file = (os.environ.get(k) or sys.exit(f"{k} is unset: run under ./h run exec --config INPUT.json")
                     for k in ("HARNESS_RUN_DIR", "HARNESS_CONFIG"))
    given = json.loads(Path(file).read_text(), parse_float=Decimal)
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

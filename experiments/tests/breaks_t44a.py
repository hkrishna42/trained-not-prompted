"""Deliberate breaks of the second use of the cost rule in experiments/llm_cost_rule.py (T4.4a), made and judged as breaks_t42d.py says.
Not a test module. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t44a.py"""
from multiprocessing.pool import ThreadPool

import breaks_t42d as kit

TESTS = "experiments/tests/test_llm_cost_rule.py"
STEPS = "for s in (1, 3, 6) if s > step"
GUARDS = 'if rounds or before == "guards" and not over'
KEY = 'booked[by, c["call"], c["attempt"]]'
MANY = "if len(sources) > 1 or len(models) > 1 or len(settings) > 1:"
HASHES = '("prompt_sha256", "reply_sha256")'
KINDS = 'not in ("guard", "practice")'
READ = "        lines = [json.loads(x, parse_float=Decimal)"
BREAKS = [  # old text, new text, the names of the tests that should notice (none: any of the file)
    # the rule
    ("if usd <= limit), 7)", "if usd < limit), 7)", ""),
    (STEPS, "for s in (1, 2, 3, 6) if s > step", ""),
    (STEPS, "for s in (1, 3, 4, 5, 6) if s > step", ""),
    (f"return [step, *(s {STEPS})]", "return [0, 1, 3, 6]", ""),
    ('rounds * (2 if given["step"] < 5 else 1)', "rounds * (2 if step < 5 else 1)", ""),
    ("return 24 if step < 3 else", "return 24 if step < 4 else", ""),
    ("if step < 1 and arm.startswith", "if step < 2 and arm.startswith", ""),
    ('add("reflection", arm, 0, PRACTICE)', 'add("reflection", arm, 0, 0)', ""),
    ('if before != "llm-v1":\n                add', "if True:\n                add", ""),
    (GUARDS, 'if (rounds or before == "guards") and not over', ""),
    (GUARDS, 'if rounds or before == "guards"', ""),
    ("if not over:  ", "if True:  ", ""),
    ("rounds, pairs = attempts + 1 - before", "rounds, pairs = attempts + 2 - before", ""),
    ("if total(6, n) <= limit", 'if total(given["step"], n) <= limit', ""),
    ("before - 1, -1) if total", "before, -1) if total", ""),
    ("<= limit), before - 1)", "<= limit), 0)", ""),
    ('or attempts < given["declined_at"])', "or False)", ""),
    ("a_round and not asks and before <= attempts", "a_round and not asks", ""),
    ('"go_on": step < 7 or a_round', '"go_on": True or a_round', ""),
    ('given.get("last_step", given["step"]) != step', 'given.get("last_step", given["step"]) < step', ""),
    ('Fraction(9, 10) / (1 + Fraction(given["fee"]))', "Fraction(9, 10)", ""),
    ("sum(u for e, u in booked.values() if e not in out) / days", "Fraction(float(sum(u for e, u in booked.values() if e not in out) / days))", ""),
    ('"usd": calls * Fraction(costs[arm]', '"usd": calls * Fraction(round(Fraction(costs[arm]) + Fraction(1, 10**29), 28)', ""),
    # the cost of a day
    ("episode, paid(own)", "episode, paid(c)", ""),
    (KEY, 'booked[by, c["call"]]', ""),
    (KEY, 'booked[run, by, c["call"], c["attempt"]]', ""),
    ('raise ValueError(f"two calls stand', 'ValueError(f"two calls stand', ""),
    ('.get("purpose") == "daily"\n', '.get("world_id") is not None\n', ""),
    ('raise ValueError(f"{episode} lacks', 'ValueError(f"{episode} lacks', ""),
    ("raise ValueError(f\"day {at['day']} of {episode} was served", "ValueError(f\"day {at['day']} of {episode} was served", ""),
    (MANY, "if len(sources) > 1 or len(models) > 1:", ""),
    (MANY, "if len(models) > 1 or len(settings) > 1:", ""),
    (HASHES, '("reply_sha256",)', ""),
    (HASHES, '("prompt_sha256",)', ""),
    ("if run not in inputs:", "if False:", ""),
    ('if os.environ.get("HARNESS_MOCK") != "1" and any', "if False and any", ""),
    ('if not isinstance(c["charged_usd"], int | Decimal) or c["charged_usd"] < 0:', 'if c["charged_usd"] is None:', ""),
    ('if given["before"] == "llm-v1" else {kind(', 'if given["before"] == "x" else {kind(', ""),
    ('if c["from"] not in named:', "if False:", ""),
    ('a.get("left_out", ())', "()", ""),
    ('["llm-C"] if step < 4 else', '["llm-C"] if step < 5 else', ""),
    ('["pac-B"] if step < 2 else', '["pac-B"] if step < 3 else', ""),
    ("else set()), arm)", "else set()) | set(a), arm)", ""),
    (READ, '        (folder / run / "result.json").read_text()\n' + READ, ""),
    # the first mode
    ('unspent * Decimal("0.9") / (1 + fee), [', 'unspent * Decimal("0.90") / (1 + fee), [', "first_mode"),
    # round 1: an arm that is not in the input
    ("and arm not in absent]:", "and arm not in absent and False]:", "needs_a_reason or need_a_reason"),
    ('or arm in given["arms"]]:', "]:", "cannot_be_one"),
    ("if arm not in opened or arm in given", "if arm in given", "need_a_reason"),
    ("or not all(map(said, absent.values()))", "", "cannot_be_one"),
    ('if "ABC".index(arm[4]) < len(models)]', "]", "need_a_reason"),
    # round 1: the models and the runs
    ("or len(set(models)) < len(models)", "", "cannot_be_one"),
    ('if not decided(given["t4_3"]):', "if False:", "cannot_be_one"),
    ("if run in named:", "if False:", "one_arm_and_once"),
    ('not isinstance(a["runs"], list) or ', "", "one_arm_and_once"),
    ('if c["model"] != (model :=', 'if False and c["model"] != (model :=', "another_model"),
    (MANY, "if len(sources) > 1 or len(settings) > 1:", "one_version_is_refused"),
    # round 1: what is left out
    ("            raise ValueError(f\"left_out: {episode} is in no log of {', '.join(runs)}\")\n", "            return {}\n", "left_out_cannot_say"),
    (KINDS, 'not in ("guard", "practice", "evaluator")', "can_be_left_out"),
    (KINDS, 'not in ("guard", "practice", "30-day episode")', "can_be_left_out"),
    ('and set(x) == {"episode", "decision"} ', "", "left_out_cannot_say"),
    ('and decided(x["decision"]) for x in out)', "for x in out)", "left_out_cannot_say"),
    (' and len({x["episode"] for x in out}) == len(out)', "", "left_out_cannot_say"),
    ("booked.values() if e not in out) / days", "booked.values()) / days", "leaves_out"),
    # round 1: what is shown
    ("if k not in booked)", "if False)", "asked_again"),
    ('max(x["reserve_usd"] or 0', 'min(x["reserve_usd"] or 0', "largest_reserve"),
    ('p["limit_usd"] / 9 //', 'p["limit_usd"] / 10 //', "free_tenth"),
    ('(*c.get("runs", ()), *c.get("booked_by", ()))', 'c.get("runs", ())', "free_tenth"),
    ("        if run not in used:\n", "        if False:\n", "everything_that"),
    ('if (folder / run / "llm_calls.jsonl").exists() else None', "if True else None", "everything_that"),
    ('{"input": given, ', "{", "everything_that"),
    ("({given['t4_3']}), ", ", ", "everything_that"),
    ("{float(given['unspent_usd']):,.2f} USD unspent, ", "", "everything_that"),
    ("USD unspent, fee {given['fee']}", "USD unspent", "everything_that"),
    ("models, A first: {', '.join(given['models'])}", "models", "everything_that"),
    ('if "last_step" in given else "")\n', 'if False else "")\n', "everything_that"),
    ('if "declined_at" in given else "")\n', 'if False else "")\n', "everything_that"),
    ('        if "iterations" in a:\n', "        if False:\n", "everything_that"),
    ('        if "passed_over" in a:\n', "        if False:\n", "everything_that"),
    ('for x in found.get(arm, {}).get("left_out", ()):', "for x in ():", "everything_that"),
    ('for arm, why in given["absent"].items():', "for arm, why in ():", "everything_that"),
    ("    for run, x in rest.items():\n", "    for run, x in ():\n", "everything_that"),
    # round 1: Hari is told at the second decision
    ('given.get("last_step", given["step"]) != step', 'given.get("last_step", step) != step', "second_decision_hari or fall_to_step_1"),
    ('        if p["tell_hari"]:\n', "        if False:\n", "second_decision_hari"),
    # round 2: what else is shown
    ('re.fullmatch(r"D-\\d{4}", x)', 're.match(r"D-\\d{4}", x)', "left_out_cannot_say"),
    ('re.fullmatch(r"D-\\d{4}", x)', 'x.startswith("D-")', "cannot_be_one"),
    ('"He may raise the cap in place of the cut (9.6).")', '"")', "second_decision_hari"),
    ('if c["counted_as"] == "transport" and episode not in out:', 'if c["counted_as"] == "transport":', "fallback_days_that_stand"),
    ('if c["counted_as"] == "transport" and episode not in out:', "if False:", "fallback_days_that_stand"),
    ("if (by, call) in stood)", "if False)", "fallback_days_that_stand"),
    ('"guard": GUARD // 2,', '"guard": GUARD,', "number_expected"),
    ('"evaluator": 2 if given["step"] < 5 else 1}', '"evaluator": 2}', "number_expected"),
    ("{c['episodes']} of {c['expected_episodes']}", "{c['episodes']}", "number_expected"),
    ("{c['fallback_days']} days, {float(c['fallback_usd']):,.2f} | ", "", "fallback_days_are_printed"),
    ('        if c["from"] == "evaluator":\n', "        if False:\n", "played_no_guard"),
    ('        if "request" in c:\n', "        if False:\n", "call_parameters"),
    ("complete only if every run of each arm is among the inputs", "complete", "free_tenth"),
    ("len({*c['runs'], *c['booked_by']})", "len(c['runs'])", "free_tenth"),
]

kit.RUNNER, kit.AP, kit.EV, kit.RR = "experiments/llm_cost_rule.py", TESTS, TESTS, TESTS  # result.json gives the sha256 of these
kit.ThreadPool = lambda _: ThreadPool(2)
kit.BREAKS = [(old, new, TESTS, names) for old, new, names in BREAKS]
in_a_copy, ALIKE = kit.judge, "import functools\n"


def judge(old, new, file, names):
    return in_a_copy(*((ALIKE, ALIKE) if old == new else (old, new)), file, names)  # the kit's unchanged line is one of evaluate.py's


if __name__ == "__main__":
    kit.judge = judge
    kit.main()

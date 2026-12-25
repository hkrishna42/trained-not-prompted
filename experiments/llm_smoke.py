"""T4.2's smoke run: the prompted arm through the real runner on a 180-day episode at the reference store size,
with the scripted double in the model's place and every event of protocol 9.4. Mock runs only; nothing here
measures a model. The world is tests/sim/simkit.py's, built in code, and describes no store.

    ./h run exec --mock --actor run-operator --arm smoke --kind smoke --config configs/llm/scripted.json --task T4.2 -- \\
        uv run --locked --no-editable python -m experiments.llm_smoke [--mismatch | --outage]

It writes what the runner writes, the world, and in result.json's metrics the prompt's tokens per day (the
wrapper's count) and the wall time per simulated day with the double's answers included. With --mismatch the
fourth reply comes from another model, and with --outage no attempt gets a reply; both runs must fail as
infrastructure failures (protocol 10.4), the second on its nineteenth day.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

from experiments import evaluate
from experiments.llm_client import TransportError, merge_result, response
from storegym.text import RULES, count_tokens

CONFIG = json.loads((evaluate.ROOT / "configs" / "llm" / "scripted.json").read_text())
# One entry per attempt; an empty plan, or the end of one, is "ok". "drop" is a transport error, which is retried.
EVERY_EVENT = ["ok", "long notes", "drop", "ok", "ok", "drop", "drop", "ok", "late", "ok", "refusal", "ok", "prose",
               "ok", "fields", "ok", "above Q_max", "ok", "clips"]
FAILURES = {"--mismatch": ["ok"] * 3 + ["other model"], "--outage": ["drop"] * 360}
ITEM = re.compile(r"^S(\d+), .*?list price (\S+),.*?case pack (\d+) .*?^    sold: [^\n]*?(\d+)$", re.MULTILINE | re.DOTALL)


class Double:
    """A sender that answers each request from its own message, by the plan's entry for that attempt."""

    mock = True

    def __init__(self, plan):
        self.plan, self.bodies = iter(plan), []

    def __call__(self, body, timeout_s):
        self.bodies.append(body)
        kind, user = next(self.plan, "ok"), body["messages"][1]["content"]
        if kind == "drop":
            raise TransportError("HTTP 429", sent=True, status=429)
        if kind == "late":
            raise TimeoutError("no complete reply in time")
        skus = {f"S{i}": {"price": p, "order": 1 if kind == "one case" else -(-int(sold) // int(pack))}
                for i, p, pack, sold in ITEM.findall(user)}
        noted = re.search(r"mornings noted: (\d+)$", user)
        notes = f"mornings noted: {int(noted[1]) + 1 if noted else 1}"
        if kind == "long notes":
            notes = "word " * 3000
        elif kind == "fields":  # three unusable fields
            skus["S01"]["price"] += " (x1.00)"
            del skus["S02"]["order"]
            skus["S03"]["order"] = 1.5
        elif kind == "above Q_max":
            skus["S01"]["order"] = 10**12
        elif kind == "clips":  # S02's allowed range starts above the 0.50 level, and no capacity holds S03's order
            skus["S02"]["price"] = f"{(round(float(skus['S02']['price']) * 100) * 50 + 50) // 100 / 100:.2f}"
            skus["S03"]["order"] = 10**8
        content = {"prose": "I would keep the prices.", "refusal": None}.get(kind, json.dumps({"skus": skus, "notes": notes}))
        model, provider = CONFIG["served"]
        return response(content, model="lab/other" if kind == "other model" else model, provider=provider, cost=0.125,
                        prompt_tokens=sum(count_tokens(m["content"]) for m in body["messages"]),
                        completion_tokens=count_tokens(content or ""), refusal="no" if kind == "refusal" else None)


def main():
    run_dir = Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec"))
    sys.path.insert(0, str(evaluate.ROOT / "tests" / "sim"))
    import simkit
    (run_dir / "world.json").write_text(json.dumps(simkit.official_size_world()))
    double, start = Double(FAILURES.get(sys.argv[-1], EVERY_EVENT)), time.perf_counter()
    evaluate.main(["--arm", "llm-A", "--world", str(run_dir / "world.json"), "--seeds", "0", "--cap-usd", "50"],
                  send=double, sleep=lambda s: None)
    wall = time.perf_counter() - start
    [e] = map(json.loads, (run_dir / "episodes.jsonl").read_text().splitlines())
    calls = [c for c in map(json.loads, (run_dir / "llm_calls.jsonl").read_text().splitlines()) if c["attempt"] == 1]
    system, user = np.array([c["prompt_tokens_wrapper"] for c in calls]).T
    metrics = {"days": e["days_run"], "calls": len(calls), "attempts": e["api_calls"],
               "wall_seconds_per_day_without_the_model": wall / e["days_run"],
               "system_tokens": int(system[0]), "rules_tokens": count_tokens(RULES),
               "user_tokens_per_day_mean": float(user.mean()), "user_tokens_per_day_max": int(user.max()),
               **{k: e[k] for k in (*evaluate.MODEL_COUNTS, "order_qmax_setdowns", "price_clips", "order_clips")}}
    merge_result(run_dir, metrics=metrics, synthetic=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()

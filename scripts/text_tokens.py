"""T2.7 smoke run: the text wrapper's tokens per simulated day (env_spec 14.2; D-0179).

The world is bench.py's generated timing world (family small, N 50, T 180, H 28, F 14 and the sealed shapes
A 61 and P 12). Its values describe no store, so every count here is synthetic: it measures the format at
the sealed shapes, not the message of any real world. A day's message is render(o_t) for t = 0..T-1, the
days a language-model call is made; the four event columns print as E1..E4, with no name list. Each day's
reply is D-0180's JSON object for every SKU (list price, enough cases to cover yesterday's sales), without
notes, and it is parsed back with parse_reply and played, so the run also checks the reply path end to end.
It writes $HARNESS_RUN_DIR/result.json and refuses to run without it:
  ./h run exec --actor run-operator --arm smoke --kind smoke --seed 0 --task T2.7 -- \
      uv run --locked --no-editable python -m scripts.text_tokens
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

import storegym
from scripts.bench import timing_world
from storegym import text


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("text_tokens: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    print(f"text_tokens: seed {seed}, one episode")
    world = timing_world()
    env = storegym.StoreEnv(world=world)
    obs, _ = env.reset(seed=seed)
    days, exact = [], True
    for _ in range(world["T"]):
        msg = text.render(obs)
        cases = np.minimum(np.ceil(obs["sales_hist"][:, -1] / obs["case_pack"]), world["q_max"]).astype(np.int64)
        sent = {"price": np.full(world["N"], 5, dtype=np.int64), "order": cases}
        reply = json.dumps({"skus": {f"S{i + 1:02d}": {"price": f"{p:.2f}", "order": int(q)}
                                     for i, (p, q) in enumerate(zip(obs["list_price"], cases, strict=True))}})
        action, report = text.parse_reply(reply, obs, env.action_space)
        exact &= report["parsed"] and not report["fallback"].any() and all(
            np.array_equal(action[k], sent[k]) for k in sent)
        days.append({"tokens": text.count_tokens(msg), "pieces": len(text.PIECES.findall(msg)),
                     "bytes_term": math.ceil(len(msg.encode()) / text.BYTES_PER_TOKEN),
                     "reply_tokens": text.count_tokens(reply)})
        obs, *_ = env.step(action)
    tok = np.array([d["tokens"] for d in days])
    result = {
        "metrics": {"obs_tokens_per_day_mean": float(tok.mean()), "obs_tokens_per_day_min": int(tok.min()),
                    "obs_tokens_per_day_max": int(tok.max()), "rules_tokens": text.count_tokens(text.RULES),
                    "reply_tokens_per_day_mean": float(np.mean([d["reply_tokens"] for d in days])),
                    "days_bytes_term_binds": sum(d["bytes_term"] > d["pieces"] for d in days),
                    "days": len(days), "replies_parsed_back_exactly": bool(exact)},
        "synthetic": True,
        "world": "bench.py's generated timing world, family small, N 50, T 180, sealed shapes; describes no store",
        "tokenizer": "storegym.text.count_tokens: max(cl100k_base pre-tokenizer pieces, ceil(UTF-8 bytes / 4)) (D-0179)",
        "seed": seed, "by_day": days,
    }
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["metrics"], indent=1))


if __name__ == "__main__":
    main()

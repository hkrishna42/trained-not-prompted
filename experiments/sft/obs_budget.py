"""T5.1 smoke run: the text wrapper's prompt and reply sizes in real model tokens (protocol 9.3; env_spec 14.2).

T2.7's run counted tokens with storegym.text.count_tokens, a model-free approximation (D-0179). The stretch
tier needs the candidate models' own counts: they set the context window, the KV cache and the prefill
compute. The world is scripts/bench.py's generated timing world (synthetic: it describes no store), at
N = 50 for the evaluation size and at smaller N for the training sizes. The prompt is the 9.3 shape without
the frozen prompt (it does not exist yet) and with empty notes: system = RULES, user = render(o_t). The reply
is scripts/text_tokens.py's canonical reply (D-0180 JSON, no notes).

Tokenizers are downloaded from the Hugging Face Hub at the pinned revisions below into the user's cache.
It needs transformers, so it runs from the scratch environment (not uv.lock):
  ./h run exec --actor rl-engineer --arm sft-obs-budget --kind smoke --seed 0 --task T5.1 -- \
      bash -c 'cd <worktree> && <scratch>/ft-env/bin/python -m experiments.sft.obs_budget'
"""
import json
import os
import subprocess
import sys
from importlib import metadata
from pathlib import Path

import numpy as np
from transformers import AutoTokenizer

import storegym
from scripts.bench import timing_world
from storegym import text

TOKENIZERS = {"Qwen/Qwen3-4B-Instruct-2507": "cdbee75f17c01a7cc42f958dc650907174af0554",  # pinned revisions,
              "Qwen/Qwen3.5-4B": "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a",              # as R-20261224-082525-a376c5
              "Qwen/Qwen3-0.6B": "c1899de289a04d12100db370d81485cdf75e47ca"}              # recorded them
SIZES = ((50, 180), (20, 28), (10, 28), (5, 28))  # (N, days rendered)


def canonical_reply(obs, q_max):
    cases = np.minimum(np.ceil(obs["sales_hist"][:, -1] / obs["case_pack"]), q_max).astype(np.int64)
    return json.dumps({"skus": {f"S{i + 1:02d}": {"price": f"{p:.2f}", "order": int(q)}
                                for i, (p, q) in enumerate(zip(obs["list_price"], cases, strict=True))}})


def days(n, t, seed):
    world = timing_world(n=n, t=t)
    env = storegym.StoreEnv(world=world)
    obs, _ = env.reset(seed=seed)
    for _ in range(t):
        reply = canonical_reply(obs, world["q_max"])
        yield text.render(obs), reply
        action, _ = text.parse_reply(reply, obs, env.action_space)
        obs, *_ = env.step(action)


def stats(xs):
    xs = np.asarray(xs, dtype=np.float64)
    return {"mean": float(xs.mean()), "min": int(xs.min()), "max": int(xs.max())}


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("obs_budget: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
    toks = {}
    for repo, sha in TOKENIZERS.items():
        toks[repo] = (sha, AutoTokenizer.from_pretrained(repo, revision=sha))
    rows = {}
    for n, t in SIZES:
        per = {"wrapper": {"obs": [], "reply": []}} | {r: {"obs": [], "prompt": [], "reply": []} for r in toks}
        for msg, reply in days(n, t, seed):
            per["wrapper"]["obs"].append(text.count_tokens(msg))
            per["wrapper"]["reply"].append(text.count_tokens(reply))
            for repo, (_, tok) in toks.items():
                chat = [{"role": "system", "content": text.RULES}, {"role": "user", "content": msg}]
                ids = tok.apply_chat_template(chat, add_generation_prompt=True, tokenize=True, enable_thinking=False,
                                              return_dict=False)
                per[repo]["obs"].append(len(tok.encode(msg, add_special_tokens=False)))
                per[repo]["prompt"].append(len(ids))
                per[repo]["reply"].append(len(tok.encode(reply, add_special_tokens=False)))
        rows[f"N{n}"] = {"days": t} | {k: {f: stats(v) for f, v in d.items()} for k, d in per.items()}
        print(f"N={n}: " + ", ".join(f"{k} prompt {rows[f'N{n}'][k]['prompt']['mean']:.0f}"
                                     for k in toks))
    rules = {"wrapper": text.count_tokens(text.RULES)} | {
        r: len(tok.encode(text.RULES, add_special_tokens=False)) for r, (_, tok) in toks.items()}
    n50 = rows["N50"]
    metrics = {"rules_tokens_wrapper": rules["wrapper"]}
    for repo in toks:
        key = repo.split("/")[1].replace(".", "_").replace("-", "_")
        metrics |= {f"{key}_prompt_N50_max": n50[repo]["prompt"]["max"],
                    f"{key}_prompt_N50_mean": n50[repo]["prompt"]["mean"],
                    f"{key}_prompt_N5_mean": rows["N5"][repo]["prompt"]["mean"],
                    f"{key}_obs_ratio_to_wrapper_N50": n50[repo]["obs"]["mean"] / n50["wrapper"]["obs"]["mean"],
                    f"{key}_rules_ratio_to_wrapper": rules[repo] / rules["wrapper"],
                    f"{key}_reply_N50_mean": n50[repo]["reply"]["mean"]}
    result = {
        "metrics": metrics,
        "by_size": rows, "rules_tokens": rules,
        "synthetic": True,
        "world": "scripts/bench.py timing_world(n, t): generated, family small, sealed shapes A 61 and P 12; describes no store",
        "prompt": "chat template of [system: RULES, user: render(o_t)], add_generation_prompt, enable_thinking False; "
                  "no frozen prompt (not written yet), notes empty",
        "tokenizers": {r: {"revision": sha} for r, (sha, _) in toks.items()},
        "versions": {p: metadata.version(p) for p in ("transformers", "tokenizers", "huggingface_hub", "numpy")},
        "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
        "seed": seed,
    }
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()

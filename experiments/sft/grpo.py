"""T5.1 smoke run: GRPO with LoRA on storegym episodes, through TRL's GRPOTrainer and a rollout_func.

The design is docs/T5.1_finetune_design.md section 5. One GRPO group is G episodes of T days on the same
world and seed, so every member faces the same demand draws (common random numbers, env_spec 13). Each day
is one call with a fresh prompt (protocol 9.3): the rules as the system message, the rendered observation
and yesterday's notes as the user message. Every day's (prompt, reply) is one training row, and all T rows
of episode g carry episode g's reward. TRL normalises advantages over blocks of num_generations consecutive
rows (trl 1.20.0, GRPOTrainer._generate_and_score_completions), so num_generations = G * T makes one block
one group of episodes; with scale_rewards="none" each row's advantage is R_g - mean(R). The run checks that.

Reward: R_g = (J_g - J_naive) / D - f_g, with J the episode profit (the train view's reward summed), J_naive
protocol 4.5's naive arm on the same world and seed, f_g the share of SKU-days whose reply field was unusable,
and, in this smoke only, D = the naive arm's episode revenue (the design uses D = J_oracle - J_naive).

Smoke only: a generated timing world (synthetic, describes no store), a few SKUs and days, CPU, a small model.
Its numbers describe the pipeline, not any policy. It needs trl, peft and transformers, so it runs from the
scratch environment (not uv.lock). Knobs: SFT_MODEL, SFT_G, SFT_T, SFT_N, SFT_STEPS, SFT_MAXTOK.
  ./h run exec --actor rl-engineer --arm sft-grpo-smoke --kind smoke --seed 0 --task T5.1 -- \
      bash -c 'cd <worktree> && <scratch>/ft-env/bin/python -m experiments.sft.grpo'
"""
import json
import os
import subprocess
import sys
import time
from importlib import metadata
from pathlib import Path

import numpy as np
import torch
from datasets import Dataset
from huggingface_hub import HfApi
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import GRPOConfig, GRPOTrainer

from scripts.bench import timing_world
from storegym import ArmView, StoreEnv, text

MODEL = os.environ.get("SFT_MODEL", "Qwen/Qwen3-0.6B")
G, T, N, STEPS, MAXTOK = (int(os.environ.get(k, d)) for k, d in
                          (("SFT_G", 4), ("SFT_T", 3), ("SFT_N", 2), ("SFT_STEPS", 2), ("SFT_MAXTOK", 160)))
LOG = []  # one entry per group: seed, R, J, J_naive, D, f, parsed share, sample replies


def user_message(obs, notes):
    # ponytail: placeholder layout; the real one is T4.2's frozen user message, and its runner applies 9.3's notes cap
    return text.render(obs) + "\nYour notes from yesterday:\n" + (notes or "(none)") + "\n"


def naive(world, seed):
    """Protocol 4.5's naive arm (list price; replace sales and write-offs in whole cases): (J, revenue)."""
    env = StoreEnv(world=world)
    obs, _ = env.reset(seed=seed)
    u, j = np.zeros(world["N"]), 0.0
    for t in range(world["T"]):
        if t:
            u += obs["sales_hist"][:, -1] + obs["spoiled_hist"][:, -1]
        n = np.minimum(np.floor(u / obs["case_pack"]), world["q_max"])
        u -= n * obs["case_pack"]
        obs, r, *_ = env.step({"price": np.full(world["N"], 5), "order": n.astype(np.int64)})
        j += r
    return j, float(env.episode_record()["revenue"].sum())


def scripted(world, seed, policy):
    view = ArmView(StoreEnv(world=world), train=True)
    obs, _ = view.reset(seed=seed)
    j = 0.0
    for _ in range(world["T"]):
        obs, r, *_ = view.step(policy(obs, view))
        j += r
    return j


def by_horizon(seed, policies):
    """Profit gap to naive, (J - J_naive) / D, of the all-fallback and canonical policies at N = 5, by horizon."""
    rows = []
    for t in (3, 7, 14, 28, 56, 180):
        world = timing_world(n=5, t=t)
        for s in range(seed, seed + 10):
            j_naive, d = naive(world, s)
            rows.append({"T": t, "seed": s} | {k: (scripted(world, s, f) - j_naive) / d for k, f in policies.items()})
    return rows


def canonical(obs, view):  # scripts/text_tokens.py's reply (list price, cover yesterday's sales), parsed back
    q = np.minimum(np.ceil(obs["sales_hist"][:, -1] / obs["case_pack"]), view.action_space["order"].nvec[0] - 1)
    reply = json.dumps({"skus": {f"S{i + 1:02d}": {"price": f"{p:.2f}", "order": int(c)}
                                 for i, (p, c) in enumerate(zip(obs["list_price"], q, strict=True))}})
    return text.parse_reply(reply, obs, view.action_space)[0]


@torch.no_grad()
def generate(model, tok, prompts):
    """Sample one reply per prompt at TRL's defaults (temperature 1, no top-k or top-p); per-token logprobs."""
    width, pad = max(map(len, prompts)), tok.pad_token_id
    x = torch.tensor([[pad] * (width - len(p)) + p for p in prompts])
    mask = (torch.arange(width)[None, :] >= torch.tensor([width - len(p) for p in prompts])[:, None]).long()
    out = model.generate(input_ids=x, attention_mask=mask, do_sample=True, temperature=1.0, top_p=1.0, top_k=0,
                         max_new_tokens=MAXTOK, return_dict_in_generate=True, output_scores=True,
                         pad_token_id=pad, use_cache=True)
    seq = out.sequences[:, width:]
    # one step at a time: stacking every step's full-vocabulary scores cost gigabytes (R-20261224-083507-4d8f94)
    logp = torch.stack([s.float().log_softmax(-1).gather(-1, seq[:, i, None])[:, 0]
                        for i, s in enumerate(out.scores)], 1)
    del out
    eos = model.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, list) else [eos])
    comps, lps = [], []
    for s, lp in zip(seq.tolist(), logp.tolist(), strict=True):
        k = next((i + 1 for i, v in enumerate(s) if v in eos), len(s))
        comps.append(s[:k])
        lps.append(lp[:k])
    return comps, lps


def play(model, tok, seed):
    """G episodes on one world and seed, one call per day per episode. Rows are episode-major."""
    world = timing_world(n=N, t=T)
    views = [ArmView(StoreEnv(world=world), train=True) for _ in range(G)]
    obs = [v.reset(seed=seed)[0] for v in views]
    notes, j, bad, parsed, rows = [""] * G, np.zeros(G), np.zeros(G), 0, [[] for _ in range(G)]
    samples = []
    for t in range(T):
        ids = [tok.apply_chat_template([{"role": "system", "content": text.RULES},
                                        {"role": "user", "content": user_message(o, n)}],
                                       add_generation_prompt=True, tokenize=True, enable_thinking=False,
                                       return_dict=False) for o, n in zip(obs, notes, strict=True)]
        comps, lps = generate(model, tok, ids)
        for g in range(G):
            reply = tok.decode(comps[g], skip_special_tokens=True)
            action, rep = text.parse_reply(reply, obs[g], views[g].action_space)
            notes[g], parsed = rep["notes"], parsed + rep["parsed"]
            bad[g] += int(rep["fallback"].sum())
            obs[g], r, *_ = views[g].step(action)
            j[g] += r
            rows[g].append((ids[g], comps[g], lps[g]))
            if t == 0:
                samples.append(reply[:400])
    j_naive, d = naive(world, seed)
    f = bad / (N * T)
    reward = (j - j_naive) / d - f
    LOG.append({"seed": seed, "R": reward.tolist(), "J": j.tolist(), "J_naive": j_naive, "D": d, "f": f.tolist(),
                "parsed_share": parsed / (G * T), "day0_replies": samples})
    return [(*row, float(reward[g])) for g in range(G) for row in rows[g]]


def rollout(prompts, trainer):
    k = G * T
    assert len(prompts) % k == 0 and all(len(set(prompts[i:i + k])) == 1 for i in range(0, len(prompts), k))
    rows = [r for spec in prompts[::k] for r in play(trainer.model, trainer.processing_class, json.loads(spec)["seed"])]
    p, c, lp, rew = zip(*rows, strict=True)
    return {"prompt_ids": list(p), "completion_ids": list(c), "logprobs": list(lp), "episode_reward": list(rew)}


def episode_reward(prompts, completions, episode_reward, **_):
    return list(episode_reward)


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("grpo: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    os.environ.setdefault("TRL_EXPERIMENTAL_SILENCE", "1")
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
    torch.manual_seed(seed)
    world = timing_world(n=N, t=T)

    # Checks that need no model: common random numbers, and what an invalid reply earns.
    fb = lambda o, v: text.fallback_action(o)  # noqa: E731
    seeds = [seed + s for s in range(STEPS)]
    crn = scripted(world, seeds[0], fb) == scripted(world, seeds[0], fb)
    anchors = []
    for s in seeds:
        j_naive, d = naive(world, s)
        j_fb, j_can = scripted(world, s, fb), scripted(world, s, canonical)
        anchors.append({"seed": s, "J_naive": j_naive, "D": d, "J_all_fallback": j_fb, "J_canonical": j_can,
                        "R_all_fallback": (j_fb - j_naive) / d - 1.0, "R_canonical": (j_can - j_naive) / d})

    horizon = by_horizon(seed, {"gap_all_fallback": fb, "gap_canonical": canonical})
    horizon_summary = {t: {"fallback_beats_naive": sum(r["gap_all_fallback"] >= 0 for r in horizon if r["T"] == t),
                           "seeds": sum(r["T"] == t for r in horizon),
                           "gap_all_fallback_max": max(r["gap_all_fallback"] for r in horizon if r["T"] == t),
                           "gap_canonical_mean": float(np.mean([r["gap_canonical"] for r in horizon if r["T"] == t]))}
                       for t in sorted({r["T"] for r in horizon})}

    sha = HfApi().model_info(MODEL).sha
    tok = AutoTokenizer.from_pretrained(MODEL, revision=sha)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=sha, dtype=torch.float32)
    args = GRPOConfig(
        output_dir=str(Path(out, "trainer")), use_cpu=True, bf16=False, seed=seed, max_steps=STEPS,
        per_device_train_batch_size=1, gradient_accumulation_steps=G * T, num_generations=G * T,
        max_completion_length=MAXTOK, temperature=1.0, beta=0.0, loss_type="dapo", scale_rewards="none",
        learning_rate=2e-5, activation_checkpointing=True, logging_steps=1, save_strategy="no", report_to="none",
    )
    trainer = GRPOTrainer(
        model=model, processing_class=tok, reward_funcs=[episode_reward], args=args,
        train_dataset=Dataset.from_dict({"prompt": [json.dumps({"seed": s}) for s in seeds]}),
        peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules="all-linear",
                               task_type="CAUSAL_LM"),
        rollout_func=rollout,
    )
    advantages, score = [], trainer._generate_and_score_completions

    def spy(inputs):
        result = score(inputs)
        advantages.append(result["advantages"].detach().flatten().tolist())
        return result

    trainer._generate_and_score_completions = spy
    lora = {n: p.detach().clone() for n, p in trainer.model.named_parameters() if "lora_" in n}
    base = {n: p.detach().clone() for n, p in trainer.model.named_parameters() if "lora_" not in n and n.endswith("q_proj.base_layer.weight")}
    t0 = time.perf_counter()
    trainer.train()
    seconds = time.perf_counter() - t0
    params = {n: p.detach() for n, p in trainer.model.named_parameters()}
    lora_delta = max(float((params[n] - p).abs().max()) for n, p in lora.items())
    base_delta = max(float((params[n] - p).abs().max()) for n, p in base.items())

    # Every row of episode g must carry R_g - mean(R) of its group (one group per generation batch here).
    adv_err = 0.0
    for adv, entry in zip(advantages, LOG, strict=True):
        r = np.asarray(entry["R"])
        want = np.repeat(r - r.mean(), T)
        adv_err = max(adv_err, float(np.abs(np.asarray(adv) - want).max()))
    zero_signal_groups = sum(float(np.ptp(e["R"])) == 0.0 for e in LOG)
    metrics = {
        "groups": len(LOG), "rows_per_group": G * T, "seconds_train_total": seconds,
        "seconds_per_step": seconds / max(1, len(LOG)),
        "parsed_share_mean": float(np.mean([e["parsed_share"] for e in LOG])),
        "advantage_max_abs_error": adv_err, "zero_signal_groups": zero_signal_groups,
        "lora_max_abs_change": lora_delta, "base_max_abs_change": base_delta, "crn_repeat_identical": bool(crn),
        "R_all_fallback_max": max(a["R_all_fallback"] for a in anchors),
        "all_fallback_below_naive": all(a["R_all_fallback"] < 0.0 for a in anchors),
    }
    checks = {"advantages_episode_level": adv_err < 1e-5, "base_frozen": base_delta == 0.0,
              "lora_updated_if_signal": lora_delta > 0.0 or zero_signal_groups == len(LOG),
              "crn": bool(crn), "invalid_scores_below_naive": metrics["all_fallback_below_naive"]}
    result = {
        "metrics": metrics, "checks": checks, "groups": LOG, "anchors": anchors,
        "invalid_output_by_horizon": {"N": 5, "summary": horizon_summary, "rows": horizon},
        "log_history": trainer.state.log_history,
        "config": {"model": MODEL, "revision": sha, "G": G, "T": T, "N": N, "steps": STEPS, "max_new_tokens": MAXTOK,
                   "lora": {"r": 16, "alpha": 32, "dropout": 0.0, "target_modules": "all-linear"},
                   "grpo": {"loss_type": "dapo", "scale_rewards": "none", "beta": 0.0, "num_generations": G * T,
                            "lr": 2e-5, "temperature": 1.0}},
        "synthetic": True,
        "world": f"scripts/bench.py timing_world(n={N}, t={T}): generated, family small; describes no store",
        "machine": {"device": "cpu", "torch_threads": torch.get_num_threads()},
        "versions": {p: metadata.version(p) for p in ("torch", "transformers", "peft", "trl", "accelerate",
                                                      "datasets", "numpy")},
        "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
        "seed": seed,
    }
    Path(out, "result.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    print(json.dumps({"metrics": metrics, "checks": checks}, indent=1))
    if not all(checks.values()):
        sys.exit(f"grpo: checks failed: {[k for k, v in checks.items() if not v]}")


if __name__ == "__main__":
    main()

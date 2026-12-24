"""T5.1 smoke run: GRPO with LoRA on storegym episodes, through TRL's GRPOTrainer and a rollout_func.

The design is docs/T5.1_finetune_design.md sections 3 to 5 (round 2). One GRPO group is G episodes on the same
world and seed, so every member faces the same demand draws (common random numbers, env_spec 13). The model
acts on days 0..T-1, one call per day with a fresh prompt (protocol 9.3). Then protocol 4.5's naive arm takes
over the store for L more days (the tail; its first day counts day T-1's flows), with no model call, so that
the stock and orders the model leaves behind are valued by what L days of replenishment make of them (memo
section 5).
Every day's (prompt, reply) is one training row, and all T rows of episode g carry episode g's reward. TRL
normalises advantages over blocks of num_generations consecutive rows (trl 1.20.0,
GRPOTrainer._generate_and_score_completions), so num_generations = G * T makes one block one group of episodes;
with scale_rewards="none" each row's advantage is R_g - mean(R).

Reward (memo section 5): R_g = (J_g - J_naive) / Rev_naive - LAMBDA * f_g, where J is the profit of all T + L days (the
train view's r_t summed), J_naive the naive arm's profit over the same T + L days and Rev_naive its revenue over the
T acting days, on the same world and seed, and f_g the share of the T x N SKU-days whose reply field was
unusable. What an all-invalid reply earns is recorded as a diagnostic only: this smoke's 3-day world is not a
design horizon, and experiments/sft/slice_bias.py checks it at 14 and 28 days. A group whose
R are all equal in float64 carries no signal: its rows get reward None, which TRL turns into an advantage of
exactly 0 (memo section 5).

Sampling (memo section 3.3): the replies are sampled with top-k and top-p, and rollout_func returns each token's candidate
set as "sampling_mask". MaskedGRPOTrainer puts it where TRL 1.20.0's rollout_func path leaves None, so the
trainer renormalises its logprobs over the candidate set, as vLLM's processed logprobs are.

SFT_REWARD=probe replaces R by injected values to test the contract: the first group all equal (zero signal),
every later group all distinct. Smoke only: a generated timing world (synthetic), CPU, a small model; its
numbers describe the pipeline, not any policy. It runs from the scratch environment (not uv.lock).
Knobs: SFT_MODEL, SFT_G, SFT_T, SFT_N, SFT_STEPS, SFT_MAXTOK, SFT_REWARD.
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
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainerCallback
from trl import GRPOConfig, GRPOTrainer

from experiments.sft.naive import naive_policy
from scripts.bench import timing_world
from storegym import ArmView, StoreEnv, text

REVISIONS = {"trl-internal-testing/tiny-Qwen3ForCausalLM": "92ee0a3c801d3ffbec16626c3b9f5fe60e778253",
             "Qwen/Qwen3-0.6B": "c1899de289a04d12100db370d81485cdf75e47ca"}  # pinned, as recorded in round 1's runs
MODEL = os.environ.get("SFT_MODEL", "trl-internal-testing/tiny-Qwen3ForCausalLM")
G, T, N, STEPS, MAXTOK = (int(os.environ.get(k, d)) for k, d in
                          (("SFT_G", 4), ("SFT_T", 3), ("SFT_N", 2), ("SFT_STEPS", 3), ("SFT_MAXTOK", 96)))
PROBE = os.environ.get("SFT_REWARD", "probe") == "probe"
SAMPLING = {"temperature": 0.7, "top_k": 20, "top_p": 0.8}  # the base model's card (memo section 3.3)
LAMBDA = 0.1                                                   # memo section 5
TAIL_MAX = 23  # bench.py's longest shelf life (21) + lead time (1) + 1; the design takes L per instance
LOG, ROWS = [], []  # per group: rewards and counts; per row: the sampler's logprobs, in rollout order


def user_message(obs, notes):
    # shortcut: interim layout; the real one is T4.2's frozen user message, and its runner applies 9.3's notes cap
    return text.render(obs) + "\nYour notes from yesterday:\n" + (notes or "(none)") + "\n"


def episode(world, seed, act):
    """`act` on days 0..T-1, the naive arm taking over for the tail: (J over all days, revenue over days 0..T-1,
    demand over all days)."""
    env = StoreEnv(world=world)
    view = ArmView(env, train=True)
    obs, _ = view.reset(seed=seed)
    tail, j = naive_policy(world["q_max"], counts_yesterday=True), 0.0
    for t in range(world["T"]):
        obs, r, *_ = view.step(act(obs) if t < T else tail(obs))
        j += r
    rec = env.episode_record()
    return j, float(rec["revenue"][:T].sum()), rec["demand"]


def canonical(obs):  # scripts/text_tokens.py's reply (list price, cover yesterday's sales), parsed back
    q = np.ceil(obs["sales_hist"][:, -1] / obs["case_pack"])
    reply = json.dumps({"skus": {f"S{i + 1:02d}": {"price": f"{p:.2f}", "order": int(c)}
                                 for i, (p, c) in enumerate(zip(obs["list_price"], q, strict=True))}})
    return text.parse_reply(reply, obs, ACTION_SPACE)[0]


@torch.no_grad()
def generate(model, tok, prompts):
    """One reply per prompt at SAMPLING; per-token logprobs over the candidate set, and the candidate set."""
    width, pad = max(map(len, prompts)), tok.pad_token_id
    x = torch.tensor([[pad] * (width - len(p)) + p for p in prompts])
    mask = (torch.arange(width)[None, :] >= torch.tensor([width - len(p) for p in prompts])[:, None]).long()
    out = model.generate(input_ids=x, attention_mask=mask, do_sample=True, min_p=None, repetition_penalty=1.0,
                         max_new_tokens=MAXTOK, return_dict_in_generate=True, output_scores=True,
                         pad_token_id=pad, use_cache=True, **SAMPLING)
    seq = out.sequences[:, width:]
    eos = model.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, list) else [eos])
    comps, lps, cands = [], [], []
    for b, s in enumerate(seq.tolist()):
        k = next((i + 1 for i, v in enumerate(s) if v in eos), len(s))
        comps.append(s[:k])
        lps.append([float(out.scores[i][b].float().log_softmax(-1)[s[i]]) for i in range(k)])
        cands.append([torch.nonzero(torch.isfinite(out.scores[i][b])).flatten().tolist() for i in range(k)])
    return comps, lps, cands


def play(model, tok, seed):
    """G episodes on one world and seed. Rows are episode-major."""
    world = timing_world(n=N, t=T + TAIL_MAX)
    views = [ArmView(StoreEnv(world=world), train=True) for _ in range(G)]
    obs = [v.reset(seed=seed)[0] for v in views]
    notes, j, bad, parsed, rows = [""] * G, np.zeros(G), np.zeros(G), 0, [[] for _ in range(G)]
    for _ in range(T):
        ids = [tok.apply_chat_template([{"role": "system", "content": text.RULES},
                                        {"role": "user", "content": user_message(o, n)}],
                                       add_generation_prompt=True, tokenize=True, enable_thinking=False,
                                       return_dict=False) for o, n in zip(obs, notes, strict=True)]
        comps, lps, cands = generate(model, tok, ids)
        for g in range(G):
            action, rep = text.parse_reply(tok.decode(comps[g], skip_special_tokens=True), obs[g], views[g].action_space)
            notes[g], parsed = rep["notes"], parsed + rep["parsed"]
            bad[g] += int(rep["fallback"].sum())
            obs[g], r, *_ = views[g].step(action)
            j[g] += r
            rows[g].append((ids[g], comps[g], lps[g], cands[g]))
    tails = [naive_policy(world["q_max"], counts_yesterday=True) for _ in range(G)]
    for _ in range(T, world["T"]):  # the tail: no model call
        for g in range(G):
            obs[g], r, *_ = views[g].step(tails[g](obs[g]))
            j[g] += r
    j_naive, rev, _ = episode(world, seed, naive_policy(world["q_max"]))
    f = bad / (N * T)
    reward = (j - j_naive) / rev - LAMBDA * f
    if PROBE:  # injected: first group all equal, later groups all distinct
        reward = np.full(G, 0.5) if not LOG else len(LOG) + np.arange(G) / G
    zero = float(np.ptp(reward)) == 0.0  # in float64, before TRL's float32
    LOG.append({"seed": seed, "R": reward.tolist(), "zero_signal": zero, "J": j.tolist(), "J_naive": j_naive,
                "revenue_naive": rev, "f": f.tolist(), "parsed_share": parsed / (G * T), "probe": PROBE})
    return [(*row, None if zero else float(reward[g])) for g in range(G) for row in rows[g]]


def rollout(prompts, trainer):
    # TRL 1.20.0's docstring says rollout_func gets prompts "with no duplication"; its RepeatSampler in fact
    # repeats each dataset row num_generations times (memo section 3.3). Fail loudly if that ever changes.
    k = G * T
    assert len(prompts) % k == 0 and all(len(set(prompts[i:i + k])) == 1 for i in range(0, len(prompts), k)), \
        "rollout_func no longer receives each row num_generations times; the episode grouping is broken"
    rows = [r for spec in prompts[::k] for r in play(trainer.model, trainer.processing_class, json.loads(spec)["seed"])]
    ROWS.extend(r[2] for r in rows)
    p, c, lp, cand, rew = zip(*rows, strict=True)
    return {"prompt_ids": list(p), "completion_ids": list(c), "logprobs": list(lp), "sampling_mask": list(cand),
            "episode_reward": list(rew)}


def episode_reward(prompts, completions, episode_reward, **_):
    return list(episode_reward)


class MaskedGRPOTrainer(GRPOTrainer):
    """TRL 1.20.0's rollout_func path sets the sampling mask to None (_generate). Put back the candidate sets that
    rollout_func returned, so the trainer's logprobs are renormalised over them as vLLM's are (memo section 3.3)."""

    def _generate(self, prompts):
        out = list(super()._generate(prompts))
        assert out[5] is None, "TRL now passes a sampling mask on the rollout_func path; drop this subclass"
        out[5] = out[6].pop("sampling_mask", None)
        return tuple(out)


class StepDelta(TrainerCallback):
    """The largest change of any LoRA weight in each optimizer step."""

    def __init__(self, model):
        self.model, self.deltas = model, []
        self.last = self.snapshot()

    def snapshot(self):
        return {n: p.detach().clone() for n, p in self.model.named_parameters() if "lora_" in n}

    def on_step_end(self, args, state, control, **kwargs):
        now = self.snapshot()
        self.deltas.append(max(float((now[n] - p).abs().max()) for n, p in self.last.items()))
        self.last = now


def main():
    global ACTION_SPACE
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("grpo: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    os.environ.setdefault("TRL_EXPERIMENTAL_SILENCE", "1")
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
    torch.manual_seed(seed)
    world = timing_world(n=N, t=T + TAIL_MAX)
    ACTION_SPACE = StoreEnv(world=world).action_space
    seeds = [seed + s for s in range(STEPS)]

    # Checks that need no model. Common random numbers: two policies with the same prices (list every day) and
    # different orders must face the same demand draws (env_spec 13); a store whose demand depended on the
    # orders would fail it. Determinism: the same policy twice gives the same profit. And what an all-invalid
    # reply earns.
    fb = text.fallback_action
    a, b = episode(world, seeds[0], fb), episode(world, seeds[0], canonical)
    crn = bool(np.array_equal(a[2], b[2])) and a[0] != b[0]
    deterministic = episode(world, seeds[0], fb)[:2] == a[:2]
    anchors = []
    for s in seeds:
        j_naive, rev, _ = episode(world, s, naive_policy(world["q_max"]))
        anchors.append({"seed": s, "R_all_invalid": (episode(world, s, fb)[0] - j_naive) / rev - LAMBDA,
                        "R_canonical": (episode(world, s, canonical)[0] - j_naive) / rev})

    sha = REVISIONS[MODEL]
    tok = AutoTokenizer.from_pretrained(MODEL, revision=sha)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=sha, dtype=torch.float32)
    args = GRPOConfig(
        output_dir=str(Path(out, "trainer")), use_cpu=True, bf16=False, seed=seed, max_steps=STEPS,
        per_device_train_batch_size=1, gradient_accumulation_steps=G * T, num_generations=G * T,
        max_completion_length=MAXTOK, beta=0.0, loss_type="dapo", scale_rewards="none", learning_rate=2e-5,
        activation_checkpointing=True, logging_steps=1, save_strategy="no", report_to="none", **SAMPLING,
    )
    trainer = MaskedGRPOTrainer(
        model=model, processing_class=tok, reward_funcs=[episode_reward], args=args,
        train_dataset=Dataset.from_dict({"prompt": [json.dumps({"seed": s}) for s in seeds]}),
        peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules="all-linear", task_type="CAUSAL_LM"),
        rollout_func=rollout,
    )
    batches, score = [], trainer._generate_and_score_completions

    def spy(inputs):  # what the trainer will train on: advantages, and its logprobs against the sampler's
        result = score(inputs)
        ids = torch.cat([result["prompt_ids"], result["completion_ids"]], 1)
        att = torch.cat([result["prompt_mask"], result["completion_mask"]], 1)
        with torch.no_grad():
            lp = trainer._get_per_token_logps_and_entropies(trainer.model, ids, att, result["completion_ids"].size(1),
                                                            sampling_mask=result.get("sampling_mask"))[0]
        sampler = ROWS[-len(lp):]
        diff = max(float((lp[i, :len(s)] - torch.tensor(s)).abs().max()) for i, s in enumerate(sampler))
        batches.append({"advantages": result["advantages"].detach().flatten().tolist(), "logp_max_abs_diff": diff,
                        "has_sampling_mask": result.get("sampling_mask") is not None})
        return result

    trainer._generate_and_score_completions = spy
    deltas = StepDelta(trainer.model)
    trainer.add_callback(deltas)
    base = {n: p.detach().clone() for n, p in trainer.model.named_parameters() if n.endswith("q_proj.base_layer.weight")}
    t0 = time.perf_counter()
    trainer.train()
    seconds = time.perf_counter() - t0
    params = {n: p.detach() for n, p in trainer.model.named_parameters()}
    base_delta = max(float((params[n] - p).abs().max()) for n, p in base.items())

    adv_err, zero_exact, grad = 0.0, True, [h["grad_norm"] for h in trainer.state.log_history if "grad_norm" in h]
    for b, entry in zip(batches, LOG, strict=True):
        adv = np.asarray(b["advantages"])
        if entry["zero_signal"]:
            zero_exact &= bool(np.all(adv == 0.0))
        else:
            r = np.asarray(entry["R"])
            adv_err = max(adv_err, float(np.abs(adv - np.repeat(r - r.mean(), T)).max()))
    signal = [not e["zero_signal"] for e in LOG]
    metrics = {
        "groups": len(LOG), "rows_per_group": G * T, "seconds_per_step": seconds / max(1, len(LOG)),
        "parsed_share_mean": float(np.mean([e["parsed_share"] for e in LOG])),
        "zero_signal_groups": sum(not s for s in signal), "advantage_max_abs_error": adv_err,
        "logp_trainer_vs_sampler_max_abs_diff": max(b["logp_max_abs_diff"] for b in batches),
        "base_max_abs_change": base_delta, "crn_demand_equal_across_policies": crn, "deterministic": deterministic,
        "R_all_invalid_max": max(a["R_all_invalid"] for a in anchors),
    }
    checks = {
        "advantages_are_R_g_minus_group_mean": adv_err < 1e-5,
        "zero_signal_advantages_exactly_0": zero_exact,
        # A zero-signal first step has zero gradient and, with Adam's moments still 0, moves nothing. A later
        # zero-signal step has zero gradient too, but Adam's momentum still carries the earlier steps' direction.
        "zero_signal_steps_have_zero_gradient": all(gn == 0.0 for gn, s in zip(grad, signal, strict=True) if not s),
        "zero_signal_first_step_moves_nothing": signal[0] or deltas.deltas[0] == 0.0,
        "signal_steps_move_lora": all(d > 0.0 for d, s in zip(deltas.deltas, signal, strict=True) if s),
        "sampling_mask_reaches_the_trainer": all(b["has_sampling_mask"] for b in batches),
        "trainer_logps_match_sampler": metrics["logp_trainer_vs_sampler_max_abs_diff"] < 1e-4,
        "base_frozen": base_delta == 0.0, "crn": crn, "deterministic": deterministic,
    }
    if PROBE:
        checks["probe_has_both_kinds_of_group"] = 0 < sum(signal) < len(signal)
    result = {
        "metrics": metrics, "checks": checks, "groups": LOG, "anchors": anchors, "lora_step_deltas": deltas.deltas,
        "grad_norms": grad, "batches": [{k: v for k, v in b.items() if k != "advantages"} for b in batches],
        "log_history": trainer.state.log_history,
        "config": {"model": MODEL, "revision": sha, "G": G, "T": T, "N": N, "tail_days": TAIL_MAX, "steps": STEPS,
                   "max_new_tokens": MAXTOK, "sampling": SAMPLING, "lambda": LAMBDA, "reward": "probe" if PROBE else "design",
                   "lora": {"r": 16, "alpha": 32, "dropout": 0.0, "target_modules": "all-linear"},
                   "grpo": {"loss_type": "dapo", "scale_rewards": "none", "beta": 0.0, "num_generations": G * T,
                            "lr": 2e-5}},
        "synthetic": True,
        "world": f"scripts/bench.py timing_world(n={N}, t={T + TAIL_MAX}): generated, family small; describes no store",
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

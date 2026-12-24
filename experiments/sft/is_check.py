"""T5.1 round 2 smoke run: do the trainer's recomputed logprobs match the sampler's? (prof-rl B1)

The importance-sampling correction compares the sampler's per-token logprobs with the ones the trainer
recomputes. vLLM returns "processed" logprobs, renormalised over the candidate set that top-k and top-p leave
(trl/generation/vllm_generation.py, logprobs_mode="processed_logprobs"). TRL 1.20.0 recomputes over the whole
vocabulary unless it is given that candidate set as a sampling mask, and its rollout_func path sets the mask to
None (grpo_trainer.py, _generate). This run measures the gap on CPU, with HF generate standing in for vLLM:
its processed scores are the same renormalised quantity, and its candidate set is the tokens whose processed
score is finite.

For each model and each sampling setting it samples G replies to a real storegym prompt (1 SKU, the timing
world's day 0, synthetic) and compares, token by token, the sampler's logprob with
TRL's own GRPOTrainer._get_per_token_logps_and_entropies, without and with the candidate set:
  card         temperature 0.7, top-k 20, top-p 0.8 (Qwen3-4B-Instruct-2507's card)
  untruncated  temperature 0.7, no top-k, no top-p
For the card setting it also measures the probability mass outside the candidate set at temperature 0.7.
That mass is what untruncated sampling would put on tokens the card's sampler never emits.
  ./h run exec --actor rl-engineer --arm sft-is-check --kind smoke --seed 0 --task T5.1 -- \
      bash -c 'cd <worktree> && <scratch>/ft-env/bin/python -m experiments.sft.is_check'
"""
import json
import math
import os
import subprocess
import sys
from importlib import metadata
from pathlib import Path

import numpy as np
import torch
from datasets import Dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import GRPOConfig, GRPOTrainer

import storegym
from scripts.bench import timing_world
from storegym import text

MODELS = {"trl-internal-testing/tiny-Qwen3ForCausalLM": "92ee0a3c801d3ffbec16626c3b9f5fe60e778253",  # pinned
          "Qwen/Qwen3-0.6B": "c1899de289a04d12100db370d81485cdf75e47ca"}
SETTINGS = {"card": {"temperature": 0.7, "top_k": 20, "top_p": 0.8},
            "untruncated": {"temperature": 0.7, "top_k": 0, "top_p": 1.0}}
G, NEW_TOKENS, TOL = 4, int(os.environ.get("SFT_NEW_TOKENS", "64")), 1e-4


def prompt_ids(tok):
    world = timing_world(n=1, t=3)
    obs, _ = storegym.StoreEnv(world=world).reset(seed=0)
    chat = [{"role": "system", "content": text.RULES},
            {"role": "user", "content": text.render(obs) + "\nYour notes from yesterday:\n(none)\n"}]
    return tok.apply_chat_template(chat, add_generation_prompt=True, tokenize=True, enable_thinking=False,
                                   return_dict=False)


def zero_reward(completions, **_):
    return [0.0] * len(completions)


@torch.no_grad()
def check(model_id, setting, out, seed):
    sha = MODELS[model_id]
    tok = AutoTokenizer.from_pretrained(model_id, revision=sha)
    model = AutoModelForCausalLM.from_pretrained(model_id, revision=sha, dtype=torch.float32)
    s = SETTINGS[setting]
    args = GRPOConfig(output_dir=str(Path(out, "trainer")), use_cpu=True, bf16=False, report_to="none",
                      per_device_train_batch_size=G, num_generations=G, max_completion_length=NEW_TOKENS,
                      temperature=s["temperature"], top_k=s["top_k"], top_p=s["top_p"], save_strategy="no")
    trainer = GRPOTrainer(model=model, processing_class=tok, reward_funcs=[zero_reward], args=args,
                          train_dataset=Dataset.from_dict({"prompt": ["x"] * G}),
                          peft_config=LoraConfig(r=16, lora_alpha=32, target_modules="all-linear", task_type="CAUSAL_LM"))
    net = trainer.model.eval()
    p = prompt_ids(tok)
    torch.manual_seed(seed)
    x = torch.tensor([p] * G)
    gen = net.generate(input_ids=x, attention_mask=torch.ones_like(x), do_sample=True, max_new_tokens=NEW_TOKENS,
                       temperature=s["temperature"], top_k=s["top_k"], top_p=s["top_p"], min_p=None,
                       repetition_penalty=1.0, return_dict_in_generate=True, output_scores=True, output_logits=True,
                       pad_token_id=tok.pad_token_id)
    seq = gen.sequences[:, len(p):]
    eos = net.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, list) else [eos])
    lengths = [next((i + 1 for i, v in enumerate(r) if v in eos), len(r)) for r in seq.tolist()]
    sampler = torch.stack([sc.float().log_softmax(-1).gather(-1, seq[:, i, None])[:, 0]
                           for i, sc in enumerate(gen.scores)], 1)
    truncated = s["top_k"] > 0 or s["top_p"] < 1.0
    mask, outside = None, []
    if truncated:  # the candidate set of each token: the ids its processed score left finite, padded with -1
        cand = [torch.isfinite(sc.float()) for sc in gen.scores]
        k = max(int(c.sum(-1).max()) for c in cand)
        mask = torch.full((G, seq.shape[1], k), -1, dtype=torch.long)
        for i, c in enumerate(cand):
            for b in range(G):
                ids = torch.nonzero(c[b]).flatten()
                mask[b, i, :len(ids)] = ids
        for i, (c, lg) in enumerate(zip(cand, gen.logits, strict=True)):
            prob = (lg.float() / s["temperature"]).softmax(-1)
            outside += [float(1.0 - prob[b][c[b]].sum()) for b in range(G) if i < lengths[b]]
    ids = gen.sequences
    att = torch.ones_like(ids)
    for b in range(G):
        att[b, len(p) + lengths[b]:] = 0
    full = trainer._get_per_token_logps_and_entropies(net, ids, att, seq.shape[1])[0]
    renorm = trainer._get_per_token_logps_and_entropies(net, ids, att, seq.shape[1], sampling_mask=mask)[0] \
        if truncated else None
    valid = torch.zeros_like(sampler, dtype=torch.bool)
    for b in range(G):
        valid[b, :lengths[b]] = True
    d_full = (full - sampler)[valid]
    seq_log_ratio = [float((full - sampler)[b, :lengths[b]].sum()) for b in range(G)]
    row = {"model": model_id, "revision": sha, "setting": setting, **s, "tokens": int(valid.sum()),
           "full_vocab_mean_diff": float(d_full.mean()), "full_vocab_max_abs_diff": float(d_full.abs().max()),
           "full_vocab_seq_log_ratio_min": min(seq_log_ratio),
           "full_vocab_seq_ratio_min": math.exp(min(seq_log_ratio)), "full_vocab_seq_ratio_max": math.exp(max(seq_log_ratio))}
    if truncated:
        d_mask = (renorm - sampler)[valid]
        lo = np.log1p(-np.minimum(np.asarray(outside), 1 - 1e-12))
        row |= {"candidate_set_max_size": int(mask.shape[-1]), "with_mask_max_abs_diff": float(d_mask.abs().max()),
                "outside_mass_mean": float(np.mean(outside)), "outside_mass_max": float(np.max(outside)),
                "p_clean_1024_tokens_estimate": float(math.exp(1024 * lo.mean()))}
    return row


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("is_check: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
    rows = [check(m, st, out, seed) for m in MODELS for st in SETTINGS]
    checks = {}
    for r in rows:
        name = f"{r['model'].split('/')[1]} {r['setting']}"
        if r["setting"] == "card":
            checks[f"{name}: with the candidate set, trainer = sampler"] = r["with_mask_max_abs_diff"] < TOL
            checks[f"{name}: without it, trainer < sampler (the bias is there)"] = r["full_vocab_mean_diff"] < -1e-3
        else:
            checks[f"{name}: no truncation, trainer = sampler"] = r["full_vocab_max_abs_diff"] < TOL
    result = {"metrics": {f"{r['model'].split('/')[1]}_{r['setting']}_{k}": v for r in rows for k, v in r.items()
                          if isinstance(v, (int, float)) and not isinstance(v, bool)},
              "checks": checks, "rows": rows, "tolerance": TOL, "new_tokens": NEW_TOKENS, "G": G, "synthetic": True,
              "stand_in": "HF generate's processed scores stand in for vLLM's processed logprobs; T5.2 repeats the "
                          "comparison with vLLM 0.35.0 on the GPU",
              "versions": {p: metadata.version(p) for p in ("torch", "transformers", "peft", "trl")},
              "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
              "seed": seed}
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({"checks": checks, "rows": rows}, indent=1))
    if not all(checks.values()):
        sys.exit(f"is_check: checks failed: {[k for k, v in checks.items() if not v]}")


if __name__ == "__main__":
    main()

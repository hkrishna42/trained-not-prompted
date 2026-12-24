"""T5.1 round 3 smoke run: is a resumed training run the same run, and does an adapter carry from S1 to S2? (prof-rl r2)

The design (memo section 8.1) trains one configuration as two trainers, S1 then S2, each stage spanning several
rentals. This checks the two mechanisms on CPU with the tiny random Qwen3, through experiments/sft/grpo.py's
rollout_func and MaskedGRPOTrainer, unchanged:
  resume   run A trains STEPS steps straight. Run B trains the same configuration, stops after STEPS // 2 steps
           (a checkpoint with the adapter, optimizer, scheduler and random states, as TRL's Trainer saves it), and
           a fresh trainer in the same process resumes it with resume_from_checkpoint. A and B must end with the
           same LoRA weights and log the same per-step loss and gradient norm.
  handoff  run A's final adapter is saved and loaded into a new PeftModel (is_trainable=True), as S2 starts from
           S1. Its LoRA weights must equal A's, and one GRPO step on it must move them.
The rewards are injected and depend only on the data: R = (the instance's seed) + g / G for episode g. Every group
then has signal, and the check fails if the resumed run samples, orders or updates differently. The tiny model's
replies never parse, so its own rewards would all be equal and every update zero, which could not fail.
Learning-rate schedule: constant, as the design sets it. Smoke only: synthetic timing world, CPU, scratch venv.
  ./h run exec --actor run-operator --arm sft-resume-check --kind smoke --seed 0 --task T5.1 -- \
      bash -c '<scratch>/ft-env/bin/python -m experiments.sft.resume_check'
"""
import json
import os
import subprocess
import sys
from importlib import metadata
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainerCallback
from trl import GRPOConfig

import experiments.sft.grpo as g

STEPS = 4
LORA = {"r": 16, "lora_alpha": 32, "lora_dropout": 0.0, "target_modules": "all-linear", "task_type": "CAUSAL_LM"}


def rollout(prompts, trainer):
    """grpo.rollout, with each episode's reward replaced by seed + g / G (rows are episode-major, T per episode)."""
    out = g.rollout(prompts, trainer)
    k = g.G * g.T
    seeds = [json.loads(p)["seed"] for p in prompts[::k]]
    out["episode_reward"] = [float(s) + e / g.G for s in seeds for e in range(g.G) for _ in range(g.T)]
    return out


class StopAt(TrainerCallback):
    def __init__(self, step):
        self.step = step

    def on_step_end(self, args, state, control, **kwargs):
        if state.global_step >= self.step:
            control.should_training_stop = True


def lora_of(model):
    return {n: p.detach().clone() for n, p in model.named_parameters() if "lora_" in n}


def build(out, seed, model=None, save_steps=None, steps=STEPS):
    tok = AutoTokenizer.from_pretrained(g.MODEL, revision=g.REVISIONS[g.MODEL])
    torch.manual_seed(seed)  # the LoRA initialisation draws from torch's generator
    base = model or AutoModelForCausalLM.from_pretrained(g.MODEL, revision=g.REVISIONS[g.MODEL], dtype=torch.float32)
    args = GRPOConfig(
        output_dir=str(out), use_cpu=True, bf16=False, seed=seed, max_steps=steps,
        per_device_train_batch_size=1, gradient_accumulation_steps=g.G * g.T, num_generations=g.G * g.T,
        max_completion_length=g.MAXTOK, beta=0.0, loss_type="dapo", scale_rewards="none", learning_rate=2e-5,
        lr_scheduler_type="constant", activation_checkpointing=True, logging_steps=1, report_to="none",
        save_strategy="steps" if save_steps else "no", save_steps=save_steps or 500, **g.SAMPLING,
    )
    return g.MaskedGRPOTrainer(
        model=base, processing_class=tok, reward_funcs=[g.episode_reward], args=args,
        train_dataset=Dataset.from_dict({"prompt": [json.dumps({"seed": seed + s}) for s in range(STEPS)]}),
        peft_config=None if model is not None else LoraConfig(**LORA), rollout_func=rollout,
    )


def steps_of(trainer):
    return [{"step": h["step"], "loss": h["loss"], "grad_norm": h["grad_norm"]} for h in trainer.state.log_history
            if "grad_norm" in h]


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("resume_check: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    os.environ.setdefault("TRL_EXPERIMENTAL_SILENCE", "1")
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()

    a = build(Path(out, "A"), seed)
    a.train()
    lora_a, log_a = lora_of(a.model), steps_of(a)

    b1 = build(Path(out, "B"), seed, save_steps=STEPS // 2)
    b1.add_callback(StopAt(STEPS // 2))
    b1.train()
    b2 = build(Path(out, "B"), seed, save_steps=STEPS // 2)
    b2.train(resume_from_checkpoint=str(Path(out, "B", f"checkpoint-{STEPS // 2}")))
    lora_b, log_b = lora_of(b2.model), steps_of(b1) + [h for h in steps_of(b2) if h["step"] > STEPS // 2]

    a.model.save_pretrained(str(Path(out, "A", "adapter")))
    base = AutoModelForCausalLM.from_pretrained(g.MODEL, revision=g.REVISIONS[g.MODEL], dtype=torch.float32)
    s2_model = PeftModel.from_pretrained(base, str(Path(out, "A", "adapter")), is_trainable=True)
    lora_s2 = lora_of(s2_model)
    key = {n.replace(".default", ""): p for n, p in lora_a.items()}
    assert {n.replace(".default", "") for n in lora_s2} == set(key) and key, "the loaded adapter has other LoRA tensors"
    loaded_diff = max(float((p - key[n.replace(".default", "")]).abs().max()) for n, p in lora_s2.items())
    s2 = build(Path(out, "S2"), seed + 100, model=s2_model, steps=1)
    s2.train()
    s2_moved = max(float((p - lora_s2[n]).abs().max()) for n, p in lora_of(s2.model).items())

    resume_diff = max(float((lora_b[n] - p).abs().max()) for n, p in lora_a.items())
    logs_equal = log_a == log_b
    metrics = {"steps": STEPS, "resume_lora_max_abs_diff": resume_diff, "resume_logs_identical": logs_equal,
               "handoff_loaded_max_abs_diff": loaded_diff, "handoff_one_step_lora_change": s2_moved,
               "straight_lora_change": max(float(p.abs().max()) for n, p in lora_a.items() if "lora_B" in n)}
    checks = {"resumed_run_equals_straight_run": resume_diff == 0.0 and logs_equal,
              "adapter_carries_to_next_stage": loaded_diff == 0.0, "next_stage_trains": s2_moved > 0.0,
              "updates_were_not_trivial": metrics["straight_lora_change"] > 0.0}
    result = {"metrics": metrics, "checks": checks, "log_straight": log_a, "log_resumed": log_b,
              "config": {"model": g.MODEL, "revision": g.REVISIONS[g.MODEL], "G": g.G, "T": g.T, "N": g.N,
                         "steps": STEPS, "resume_after": STEPS // 2, "lr_scheduler": "constant", "reward": "injected"},
              "synthetic": True, "versions": {p: metadata.version(p) for p in ("torch", "transformers", "peft", "trl")},
              "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
              "seed": seed}
    Path(out, "result.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    print(json.dumps({"metrics": metrics, "checks": checks}, indent=1))
    if not all(checks.values()):
        sys.exit(f"resume_check: checks failed: {[k for k, v in checks.items() if not v]}")


if __name__ == "__main__":
    main()

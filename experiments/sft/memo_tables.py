"""T5.1 analysis run: every number in docs/T5.1_finetune_design.md, formatted by code, never by hand.

Inputs (HARNESS_INPUTS, in this order): the observation-budget run, the tiny-model GRPO smoke and the
Qwen3-0.6B GRPO smoke. Measured values are read from their result.json files. Estimates are arithmetic on
those values and on the constants below, each with its source or marked ASSUMPTION; they are not results.
Writes result.json and tables/t51_memo.md (the memo quotes the tables verbatim).
  ./h run exec --actor rl-engineer --arm sft-memo-tables --kind analysis --task T5.1 --inputs R-a,R-b,R-c -- \
      bash -c 'cd <worktree> && python3 -m experiments.sft.memo_tables'
"""
import json
import os
import subprocess
import sys
from pathlib import Path

# Qwen3-4B-Instruct-2507 config.json and card [M1]
P, LAYERS, Q_HEADS, KV_HEADS, HEAD, HIDDEN, INTER = 4.0e9, 36, 32, 8, 128, 2560, 9728
KV_BYTES = LAYERS * KV_HEADS * HEAD * 2 * 2           # K and V, bf16
ATT = 2 * Q_HEADS * HEAD * LAYERS                     # causal prefill attention FLOPs = L^2 * ATT
WEIGHTS = 2 * P                                       # bf16 bytes
# Qwen3.5-4B card [M2]: 8 full-attention layers of 32, 4 KV heads and 16 query heads of dimension 256
KV_BYTES_35, ATT_35 = 8 * 4 * 256 * 2 * 2, 2 * 16 * 256 * 8
# NVIDIA Ada whitepaper [H1]: RTX 4090 BF16 tensor, FP32 accumulate, dense; bandwidth; RTX 3090 Ti BF16 dense
PEAK, BW, PEAK_3090TI = 165.2e12, 1008e9, 80e12
UTIL, BW_EFF = 0.30, 0.60                             # ASSUMPTION
NOTES, FROZEN, G = 300, 1000, 8                       # ASSUMPTION (notes tokens in and out, frozen prompt); design G
PRICE, CAP = 0.60, 150.0                              # harness/policy.json (D-0005): cap per hour, GPU budget
NOTES_CAP_WRAPPER = 2000                              # protocol 9.3
LORA_R = 16
STAGES = (("S1", 5, 14), ("S2", 5, 28), ("S3", 10, 28), ("S4 (not planned)", 20, 28))
PLAN_STEPS = {"S1": 60, "S2": 40, "S3": 40}           # one configuration, for the budget line only
TOK = "Qwen/Qwen3-4B-Instruct-2507"


def load(run_id):
    return json.loads((Path(os.environ["HARNESS_RUN_DIR"]).parent / run_id / "result.json").read_text())


def f0(x):
    return f"{x:,.0f}"


def step_seconds(p, c, t, g=G, peak=PEAK):
    flops = peak * UTIL
    rows = g * t
    prefill = rows * (2 * P * p + p * p * ATT) / flops
    decode = t * c * (WEIGHTS + g * (p + c / 2) * KV_BYTES) / (BW * BW_EFF)
    train = rows * (6 * P * (p + c) + 4 * (p + c) ** 2 * ATT) / flops
    return prefill, decode, train


def tables(ids, budget, tiny, small):
    md = []
    by = budget["by_size"]
    q, q35, q06 = (budget["rules_tokens"][k] for k in (TOK, "Qwen/Qwen3.5-4B", "Qwen/Qwen3-0.6B"))

    md += ["### A.1 Observation budget (measured, " + ids[0] + ")", "",
           "| N | Days | Wrapper count of the observation (D-0179), mean | Qwen3-4B-2507 prompt: mean / max | "
           "Qwen3.5-4B prompt, mean | Qwen3-4B-2507 reply, mean |", "|---|---|---|---|---|---|"]
    for key in ("N50", "N20", "N10", "N5"):
        r = by[key]
        md.append(f"| {key[1:]} | {r['days']} | {f0(r['wrapper']['obs']['mean'])} | {f0(r[TOK]['prompt']['mean'])} / "
                  f"{f0(r[TOK]['prompt']['max'])} | {f0(r['Qwen/Qwen3.5-4B']['prompt']['mean'])} | "
                  f"{f0(r[TOK]['reply']['mean'])} |")
    ratio = by["N50"][TOK]["obs"]["mean"] / by["N50"]["wrapper"]["obs"]["mean"]
    ratio35 = by["N50"]["Qwen/Qwen3.5-4B"]["obs"]["mean"] / by["N50"]["wrapper"]["obs"]["mean"]
    tmpl = sorted({round(by[k]["Qwen/Qwen3-0.6B"]["prompt"]["mean"] - by[k][TOK]["prompt"]["mean"], 6) for k in by})
    notes = NOTES_CAP_WRAPPER * ratio
    pmax, rmax = by["N50"][TOK]["prompt"]["max"], by["N50"][TOK]["reply"]["max"]
    md += ["", f"- Observation over wrapper count at N = 50: {ratio:.3f} (Qwen3-4B-2507), {ratio35:.3f} (Qwen3.5-4B).",
           f"- Rules text: {q} tokens (Qwen3-4B-2507), {q35} (Qwen3.5-4B), {q06} (Qwen3-0.6B); wrapper count "
           f"{budget['rules_tokens']['wrapper']}.",
           f"- Qwen3-0.6B prompt minus Qwen3-4B-2507 prompt, per message, at every N: {', '.join(map(str, tmpl))} tokens.",
           f"- Estimate, notes at the cap: {NOTES_CAP_WRAPPER:,} wrapper tokens x {ratio:.3f} = {f0(notes)} model tokens.",
           f"- Estimate, evaluation message: {f0(pmax)} (measured maximum) + {f0(notes)} notes = {f0(pmax + notes)} "
           f"+ the frozen prompt.",
           f"- Estimate, evaluation reply: {f0(rmax)} (measured maximum) + {f0(notes)} notes = {f0(rmax + notes)}.",
           f"- Estimate, evaluation context: {f0(pmax + rmax + 2 * notes)} + the frozen prompt.",
           f"- Estimate, training max_completion_length: reply maximum + notes = "
           f"{f0(by['N5'][TOK]['reply']['max'] + notes)} at n = 5, {f0(by['N10'][TOK]['reply']['max'] + notes)} at n = 10.",
           ""]

    md += ["### A.2 Invalid output against naive (measured, " + ids[1] + ", anchors: 2 SKUs, 3 days)", "",
           "| Seed | Policy | Profit J | (J - J_naive) / D | R as defined, smoke scale |", "|---|---|---|---|---|"]
    for a in tiny["anchors"]:
        d = a["D"]
        md += [f"| {a['seed']} | naive | {a['J_naive']:.2f} | 0 | 0 |",
               f"| {a['seed']} | every reply invalid | {a['J_all_fallback']:.2f} | "
               f"{(a['J_all_fallback'] - a['J_naive']) / d:+.4f} | {a['R_all_fallback']:.4f} |",
               f"| {a['seed']} | canonical valid reply | {a['J_canonical']:.2f} | "
               f"{(a['J_canonical'] - a['J_naive']) / d:+.4f} | {a['R_canonical']:.4f} |"]
    md += ["", "| Horizon (days), 5 SKUs, 10 seeds | Seeds where every-reply-invalid earns at least naive | "
               "Largest (J_invalid - J_naive) / D | Mean (J_canonical - J_naive) / D |", "|---|---|---|---|"]
    for t, s in tiny["invalid_output_by_horizon"]["summary"].items():
        md.append(f"| {t} | {s['fallback_beats_naive']} of {s['seeds']} | {s['gap_all_fallback_max']:.4f} | "
                  f"{s['gap_canonical_mean']:+.4f} |")

    md += ["", "### A.3 GRPO smoke (measured, CPU; " + ids[1] + ", " + ids[2] + ")", "",
           "| | " + ids[1] + " (tiny, random weights) | " + ids[2] + " (Qwen3-0.6B) |", "|---|---|---|"]
    rows = (("groups (optimizer steps)", "groups", "{:d}"), ("rows per group (G x T)", "rows_per_group", "{:d}"),
            ("seconds per step on CPU", "seconds_per_step", "{:.0f}"),
            ("share of replies parsed", "parsed_share_mean", "{:.3f}"),
            ("largest advantage error against R_g - mean(R)", "advantage_max_abs_error", "{:.1e}"),
            ("groups with zero signal (all R equal)", "zero_signal_groups", "{:d}"),
            ("largest change in a LoRA weight", "lora_max_abs_change", "{:.1e}"),
            ("largest change in a base weight", "base_max_abs_change", "{:.1e}"),
            ("same seed, same actions, same profit", "crn_repeat_identical", "{}"),
            ("largest R of an every-reply-invalid episode", "R_all_fallback_max", "{:.4f}"))
    for label, key, fmt in rows:
        md.append(f"| {label} | {fmt.format(tiny['metrics'][key])} | {fmt.format(small['metrics'][key])} |")
    md.append("| all checks passed | " + str(all(tiny["checks"].values())) + " | " + str(all(small["checks"].values())) + " |")
    for e in small["groups"]:
        md.append(f"- Qwen3-0.6B group seed {e['seed']}: R = {', '.join(f'{r:.4f}' for r in e['R'])}; "
                  f"f = {', '.join(f'{x:.3f}' for x in e['f'])}; parsed {e['parsed_share']:.3f}.")
    curve = [(h["step"], h["reward"], h.get("reward_std"), h.get("entropy")) for h in small["log_history"] if "reward" in h]
    md.append("- Qwen3-0.6B per-step log (step, mean reward, reward std, entropy): "
              + "; ".join(f"{s}, {r:.4f}, {sd:.4f}, {en:.3f}" for s, r, sd, en in curve) + ".")

    # Estimates
    lora = LORA_R * LAYERS * ((HIDDEN + Q_HEADS * HEAD) * 2 + (HIDDEN + KV_HEADS * HEAD) * 2 + (HIDDEN + INTER) * 3)
    est, table = {}, []
    for name, n, t in STAGES:
        key = f"N{n}" if f"N{n}" in by else None
        p = by[key][TOK]["prompt"]["mean"] + NOTES + FROZEN
        c = by[key][TOK]["reply"]["mean"] + NOTES
        a, b, d = step_seconds(p, c, t)
        tot = a + b + d
        a2, b2, d2 = step_seconds(p, c, t, peak=PEAK * 0.5)
        est[name] = {"p": p, "c": c, "seconds": tot, "seq_tokens": p + c}
        table.append(f"| {name} (n {n}, T {t}) | {f0(a)} | {f0(b)} | {f0(d)} | {f0(tot)} | {3600 / tot:.1f} | "
                     f"{G * 3600 / tot:.0f} | {tot / 3600 * PRICE:.3f} | {3600 / (a2 + b2 + d2):.1f} |")
    p50 = by["N50"][TOK]["prompt"]["mean"] + NOTES + FROZEN
    c50 = by["N50"][TOK]["reply"]["mean"] + NOTES
    pre = 180 * (2 * P * p50 + p50 * p50 * ATT) / (PEAK * UTIL)
    dec = 180 * c50 * (WEIGHTS + 2 * (p50 + c50 / 2) * KV_BYTES) / (BW * BW_EFF) / 2
    ep_h = (pre + dec) / 3600
    dry, pilot = 1.0 * PRICE, 10.0
    official = {k: 2 * k * ep_h for k in (24, 12, 6)}
    dev8 = 8 * 2 * ep_h
    train_usd = CAP - dry - pilot - official[24] * PRICE - dev8 * PRICE
    conf_h = sum(PLAN_STEPS[s] * est[s]["seconds"] for s in PLAN_STEPS) / 3600
    md += ["", "### A.4 Estimates (arithmetic, not results; constants in experiments/sft/memo_tables.py)", "",
           f"- LoRA rank {LORA_R} on every linear layer: {lora:,} trainable parameters, {lora * 2 / 1e6:.0f} MB in bf16.",
           f"- KV cache per token: {KV_BYTES:,} bytes (Qwen3-4B-2507), {KV_BYTES_35:,} (Qwen3.5-4B); at 27,000 tokens "
           f"{27000 * KV_BYTES / 1e9:.1f} GB and {27000 * KV_BYTES_35 / 1e9:.1f} GB; quadratic attention FLOPs ratio "
           f"{ATT / ATT_35:.1f}.",
           f"- Effective compute {PEAK * UTIL / 1e12:.1f} TFLOPS ({UTIL:.0%} of {PEAK / 1e12:.1f}); effective bandwidth "
           f"{BW * BW_EFF / 1e9:.0f} GB/s ({BW_EFF:.0%} of {BW / 1e9:.0f}).", "",
           "| Stage | Prefill (s) | Decode (s) | Training (s) | Seconds per step | Steps per GPU-hour | "
           "Episodes per GPU-hour | USD per step at the cap | Steps per GPU-hour at half the utilisation |",
           "|---|---|---|---|---|---|---|---|---|", *table, "",
           f"- Sequence length per row (prompt + completion): S1 {f0(est['S1']['seq_tokens'])}, S3 {f0(est['S3']['seq_tokens'])}.",
           f"- Rollout memory, S1: weights {WEIGHTS / 1e9:.1f} GB + cache {G} x {f0(est['S1']['seq_tokens'])} tokens = "
           f"{G * est['S1']['seq_tokens'] * KV_BYTES / 1e9:.1f} GB, plus the trainer's copy {WEIGHTS / 1e9:.1f} GB and "
           f"LoRA state {lora * 16 / 1e9:.1f} GB (fp32 weights, gradients, two Adam moments): "
           f"{(2 * WEIGHTS + G * est['S1']['seq_tokens'] * KV_BYTES + lora * 16) / 1e9:.1f} GB in all.",
           f"- Activation checkpoints per row, S1: {LAYERS} x {f0(est['S1']['seq_tokens'])} x {HIDDEN} x 2 bytes = "
           f"{LAYERS * est['S1']['seq_tokens'] * HIDDEN * 2 / 1e9:.2f} GB.",
           f"- Evaluation episode (50 SKUs, 180 days): prompt {f0(p50)}, completion {f0(c50)}; prefill {f0(pre)} s, "
           f"decode {f0(dec)} s per episode (2 decoding together); {ep_h:.2f} GPU-hours, {ep_h * PRICE:.2f} USD at the cap; "
           f"cache per sequence {(p50 + c50) * KV_BYTES / 1e9:.1f} GB.",
           f"- Official evaluation, 2 arms: 24 pairs {official[24]:.1f} h, {official[24] * PRICE:.1f} USD; 12 pairs "
           f"{official[12] * PRICE:.1f} USD; 6 pairs {official[6] * PRICE:.1f} USD.",
           f"- LLM dev evaluator (2 episodes): {2 * ep_h:.2f} h, {2 * ep_h * PRICE:.2f} USD; 8 configurations "
           f"{dev8:.1f} h, {dev8 * PRICE:.1f} USD.",
           f"- Budget: {CAP:.0f} - dry run {dry:.2f} - pilot cap {pilot:.2f} - official (24 pairs) "
           f"{official[24] * PRICE:.1f} - dev (8 configurations) {dev8 * PRICE:.1f} = {train_usd:.1f} USD for "
           f"training, {train_usd / PRICE:.0f} GPU-hours.",
           f"- One configuration ({', '.join(f'{k} {v} steps' for k, v in PLAN_STEPS.items())}): {conf_h:.1f} GPU-hours, "
           f"{conf_h * PRICE:.1f} USD, {G * sum(PLAN_STEPS.values()):,} episodes; configurations that fit: "
           f"{train_usd / (conf_h * PRICE):.1f}.",
           f"- RTX 3090 Ti-class card ({PEAK_3090TI / 1e12:.0f} TFLOPS BF16 dense): compute terms x {PEAK / PEAK_3090TI:.2f}."]
    metrics = {"eval_episode_gpu_hours_estimate": ep_h, "s1_seconds_per_step_estimate": est["S1"]["seconds"],
               "training_usd_left_estimate": train_usd, "configurations_that_fit_estimate": train_usd / (conf_h * PRICE)}
    return md, metrics


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    ids = [i for i in os.environ.get("HARNESS_INPUTS", "").split(",") if i]
    if not out or len(ids) != 3:
        sys.exit("memo_tables: run under ./h run exec with --inputs obs_budget,grpo_tiny,grpo_qwen")
    md, metrics = tables(ids, *(load(i) for i in ids))
    tables_dir = Path(out, "tables")
    tables_dir.mkdir(exist_ok=True)
    (tables_dir / "t51_memo.md").write_text("\n".join(md) + "\n")
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
    result = {"metrics": metrics, "estimate": True, "inputs": ids,
              "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}}
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

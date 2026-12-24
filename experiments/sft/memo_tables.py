"""T5.1 analysis run: every number in docs/T5.1_finetune_design.md, formatted by code, never by hand.

Inputs (HARNESS_INPUTS, in this order): the observation-budget run, the slice-bias run, the logprob check, the two
GRPO smokes (probe and design reward, in either order: each is labelled from its own config) and the resume check.
Measured values are read from their
result.json files. Estimates are arithmetic on those values and on the constants below, each with its source or
marked ASSUMPTION; they are not results. Writes result.json and tables/t51_memo.md (the memo quotes it verbatim).
  ./h run exec --actor run-operator --arm sft-memo-tables --kind analysis --task T5.1 --inputs R-a,R-b,R-c,R-d,R-e,R-f -- \
      bash -c 'cd <worktree> && <scratch>/ft-env/bin/python -m experiments.sft.memo_tables'
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np

# Qwen3-4B-Instruct-2507 config.json and card [M1]
P, LAYERS, Q_HEADS, KV_HEADS, HEAD, HIDDEN, INTER = 4.0e9, 36, 32, 8, 128, 2560, 9728
KV_BYTES = LAYERS * KV_HEADS * HEAD * 2 * 2           # K and V, bf16
ATT = 2 * Q_HEADS * HEAD * LAYERS                     # causal prefill attention FLOPs = L^2 * ATT
WEIGHTS = 2 * P                                       # bf16 bytes
# one layer's recompute working set per token in the backward pass, bf16: q, k, v, o and the MLP's three
# intermediates. ASSUMPTION (an order of magnitude, not a profile)
LAYER_BYTES_PER_TOKEN = 2 * (Q_HEADS * HEAD + 2 * KV_HEADS * HEAD + HIDDEN + 3 * INTER)
# Qwen3.5-4B card [M2]: 8 full-attention layers of 32, 4 KV heads and 16 query heads of dimension 256
KV_BYTES_35, ATT_35 = 8 * 4 * 256 * 2 * 2, 2 * 16 * 256 * 8
# NVIDIA Ada whitepaper [H1]: RTX 4090 BF16 tensor, FP32 accumulate, dense; bandwidth; RTX 3090 Ti BF16 dense
PEAK, BW, PEAK_3090TI = 165.2e12, 1008e9, 80e12
GPU_BYTES = 24e9                                      # [H1] "24 GB"; taken as 24e9 bytes, the smaller reading
UTIL, BW_EFF = 0.30, 0.60                             # ASSUMPTION
CONTEXT, VLLM_OVERHEAD = 1.0e9, 1.5e9                 # ASSUMPTION: CUDA context and allocator reserve; vLLM's non-cache memory
VLLM_UTIL_TRAIN, VLLM_UTIL_EVAL = 0.55, 0.90          # design values (memo section 9): vllm_gpu_memory_utilization
NOTES, FROZEN, G = 300, 1000, 8                       # ASSUMPTION (notes tokens in and out; frozen prompt); design G
NOTES_BUDGET = 512                                    # design (memo section 7): the output budget's room for notes
MML_MARGIN, MML_STEP = 1.25, 1024                     # design (D-0239): vllm_max_model_length = longest call x margin, rounded up
SETUP_HOURS = 0.3                                     # ASSUMPTION: image, install and model download per rental
RENTAL_HOURS = 11.0                                   # usable hours of a 12-hour rental (harness/policy.json), with margin
PRICE, CAP = 0.60, 150.0                              # harness/policy.json (D-0005)
NOTES_CAP_WRAPPER = 2000                              # protocol 9.3
LORA_R = 16
S1_STEPS_AT_28, S2_STEPS = 80, 60                     # one configuration, for the budget line only; S1 keeps its
                                                      # GPU time if the rule moves it to 14 days (twice the steps)
GUARD_EPISODES = 4                                    # memo section 8: chosen and C1 on 2 fresh dev pairs
# D-0236's gate on real train-world instances (memo section 5.1): margins, units, and the variance assumption
REL_MARGIN, ABS_MARGIN, GATE_UNITS, HETERO = 0.15, 0.10, 360, 2.0
Z90 = NormalDist().inv_cdf(0.95)
TOK = "Qwen/Qwen3-4B-Instruct-2507"


def load(run_id):
    return json.loads((Path(os.environ["HARNESS_RUN_DIR"]).parent / run_id / "result.json").read_text())


def f0(x):
    return f"{x:,.0f}"


def gb(x):
    return f"{x / 1e9:.1f}"


def stage(p, c, t, g=G, util=VLLM_UTIL_TRAIN, peak=PEAK, bw_eff=BW_EFF):
    """Seconds for one group, and the memory it needs, at prompt p and completion c tokens."""
    seq = p + c
    kv_budget = util * GPU_BYTES - WEIGHTS - VLLM_OVERHEAD
    conc = min(g, int(kv_budget // (seq * KV_BYTES)))
    waves = math.ceil(g / conc) if conc else math.inf
    flops, bw = peak * UTIL, BW * bw_eff
    rows = g * t
    prefill = rows * (2 * P * p + p * p * ATT) / flops
    decode = t * c * waves * (WEIGHTS + conc * (p + c / 2) * KV_BYTES) / bw if conc else math.inf
    train = rows * (6 * P * seq + 4 * seq ** 2 * ATT) / flops
    lora = LORA_R * LAYERS * ((HIDDEN + Q_HEADS * HEAD) * 2 + (HIDDEN + KV_HEADS * HEAD) * 2 + (HIDDEN + INTER) * 3)
    rollout_mem = util * GPU_BYTES + WEIGHTS + 16 * lora + CONTEXT
    update_mem = WEIGHTS + 16 * lora + CONTEXT + LAYERS * seq * HIDDEN * 2 + seq * LAYER_BYTES_PER_TOKEN
    return {"seq": seq, "conc": conc, "waves": waves, "prefill": prefill, "decode": decode, "train": train,
            "total": prefill + decode + train, "rollout_mem": rollout_mem, "update_mem": update_mem, "lora": lora}


def eval_episode(p, c):
    """Two 180-day episodes decoding together, as one 'group' of 2 with no training, per episode."""
    x = stage(p, c, 180, g=2, util=VLLM_UTIL_EVAL)
    return {"seq": x["seq"], "conc": x["conc"], "prefill": x["prefill"] / 2, "decode": x["decode"] / 2,
            "hours": (x["prefill"] + x["decode"]) / 2 / 3600}


def tables(ids, budget, slices, isc, probe, design, resume):
    md, by = [], budget["by_size"]
    q, q35, q06 = (budget["rules_tokens"][k] for k in (TOK, "Qwen/Qwen3.5-4B", "Qwen/Qwen3-0.6B"))

    md += ["### A.1 Observation budget (measured, " + ids[0] + ")", "",
           ("| N | Days | Wrapper count of the observation (D-0179), mean | Qwen3-4B-2507 prompt: mean / max | "
           "Qwen3.5-4B prompt, mean | Qwen3-4B-2507 reply, mean |"), "|---|---|---|---|---|---|"]
    for key in ("N50", "N20", "N10", "N5"):
        r = by[key]
        md.append(f"| {key[1:]} | {r['days']} | {f0(r['wrapper']['obs']['mean'])} | {f0(r[TOK]['prompt']['mean'])} / "
                  f"{f0(r[TOK]['prompt']['max'])} | {f0(r['Qwen/Qwen3.5-4B']['prompt']['mean'])} | "
                  f"{f0(r[TOK]['reply']['mean'])} |")
    ratio = by["N50"][TOK]["obs"]["mean"] / by["N50"]["wrapper"]["obs"]["mean"]
    ratio35 = by["N50"]["Qwen/Qwen3.5-4B"]["obs"]["mean"] / by["N50"]["wrapper"]["obs"]["mean"]
    tmpl = sorted({round(by[k]["Qwen/Qwen3-0.6B"]["prompt"]["mean"] - by[k][TOK]["prompt"]["mean"], 6) for k in by})
    notes_cap = NOTES_CAP_WRAPPER * ratio
    pmax, rmax = by["N50"][TOK]["prompt"]["max"], by["N50"][TOK]["reply"]["max"]
    md += ["", f"- Observation over wrapper count at N = 50: {ratio:.3f} (Qwen3-4B-2507), {ratio35:.3f} (Qwen3.5-4B).",
           (f"- Rules text: {q} tokens (Qwen3-4B-2507), {q35} (Qwen3.5-4B), {q06} (Qwen3-0.6B); wrapper count "
           f"{budget['rules_tokens']['wrapper']}."),
           f"- Qwen3-0.6B prompt minus Qwen3-4B-2507 prompt, per message, at every N: {', '.join(map(str, tmpl))} tokens.",
           f"- Estimate, notes at the cap: {NOTES_CAP_WRAPPER:,} wrapper tokens x {ratio:.3f} = {f0(notes_cap)} model tokens.",
           (f"- Estimate, evaluation message: {f0(pmax)} (measured maximum) + {f0(notes_cap)} notes = {f0(pmax + notes_cap)} "
           f"+ the frozen prompt."),
           f"- Estimate, evaluation reply: {f0(rmax)} (measured maximum) + {f0(notes_cap)} notes = {f0(rmax + notes_cap)}.",
           f"- Estimate, evaluation context: {f0(pmax + rmax + 2 * notes_cap)} + the frozen prompt.",
           (f"- Estimate, training max_completion_length: reply maximum + notes = "
           f"{f0(by['N5'][TOK]['reply']['max'] + notes_cap)} at n = 5, {f0(by['N10'][TOK]['reply']['max'] + notes_cap)} "
           f"at n = 10.")]
    # The output budget (memo section 7) and vllm_max_model_length per use (D-0239), from the measured maxima.
    out = {n: math.ceil((by[f"N{n}"][TOK]["reply"]["max"] + NOTES_BUDGET) / 128) * 128 for n in (5, 10, 50)}
    assert out == {5: 640, 10: 768, 50: 1664}, f"the output budget no longer matches memo section 7: {out}"
    call = {n: by[f"N{n}"][TOK]["prompt"]["max"] + (notes_cap if n == 50 else NOTES_BUDGET) + FROZEN + out[n]
            for n in (5, 10, 50)}
    mml = {n: math.ceil(call[n] * MML_MARGIN / MML_STEP) * MML_STEP for n in call}
    md += [(f"- Estimate, longest call (measured maximum prompt + notes in, at the output budget in training and at the "
            f"cap at evaluation, + the frozen prompt {FROZEN:,} + the output budget): S1 {f0(call[5])}, S2 {f0(call[10])}, "
            f"evaluation {f0(call[50])}. vllm_max_model_length (x {MML_MARGIN}, rounded up to {MML_STEP:,}): S1 "
            f"{f0(mml[5])}, S2 {f0(mml[10])}, evaluation {f0(mml[50])}."), ""]

    m, sm = slices["metrics"], slices["summary"]
    pols = ["over x2", "over x3", "under x0.5", "all invalid (fallback)", "naive"]
    md += [(f"### A.2 Short slices against 180 days (measured, {ids[1]}; one store, 5 SKUs, {m['seeds']} seeds, "
            f"tail L = {m['tail_days']} days)"), "",
           ("Divisor-free deviation from 180 days: (the policy's gap to the canonical reply / naive's gap, in the same "
            "scoring) over the same ratio at 180 days, minus 1. In brackets, the 5th and 95th percentiles over "
            f"{m['bootstrap']:,} bootstrap resamples of the seeds:"), "",
           "| Slice | over x2 | over x3 | Same ranking of all six policies as 180 days |", "|---|---|---|---|"]
    for t in (14, 28):
        for v in ("raw", "tail_rule", "tail_naive"):
            cells = [f"{m[f'T{t}_{v}_{k}_scale_free']:+.1%} [{m[f'T{t}_{v}_{k}_scale_free_lo90']:+.1%}, "
                     f"{m[f'T{t}_{v}_{k}_scale_free_hi90']:+.1%}]" for k in ("over x2", "over x3")]
            md.append(f"| T{t} {v} | " + " | ".join(cells) + f" | {m[f'T{t}_{v}_same_ranking_as_180']} |")
    md += ["", (f"- The rule, recorded after the lead's note had already given the result (memo 5.1): S1 reopens at 14 "
                f"days if both over-ordering policies' tail_naive intervals at 14 days include 0. Applied by code: "
                f"{m['rule_reopen_14_days']}."), "",
           ("Mean gap to the canonical reply, (J - J_canonical) / naive revenue over the days the policy acts. This "
            "divisor differs between horizons, while tail costs do not scale with them, so compare horizons with the "
            "table above:"), "",
           "| Policy | T14 raw | T14 tail_rule | T14 tail_naive | T28 raw | T28 tail_rule | T28 tail_naive | 180 days |",
           "|---|---|---|---|---|---|---|---|"]
    for k in pols:
        cells = [f"{sm[f'T{t} {v} {k}']['gap']['mean']:+.3f}" for t in (14, 28) for v in ("raw", "tail_rule", "tail_naive")]
        md.append(f"| {k} | " + " | ".join(cells) + f" | {sm[f'T14 raw {k}']['gap_180']['mean']:+.3f} |")
    md += ["", "Paired difference from 180 days of that gap, mean over seeds (standard error):", "",
           "| Slice | over x2 | over x3 |", "|---|---|---|"]
    for t in (14, 28):
        for v in ("raw", "tail_rule", "tail_naive"):
            md.append(f"| T{t} {v} | " + " | ".join(f"{m[f'T{t}_{v}_{k}_paired_diff']:+.3f} ({m[f'T{t}_{v}_{k}_paired_diff_se']:.3f})"
                                                   for k in ("over x2", "over x3")) + " |")
    # Every policy in both directions, computed here from the run's per-seed rows (prof-rl r2, blocking 2).
    rows = slices["rows"]

    def col(t, v, k, key):
        return np.array([r[key] for r in rows if (r["T"], r["variant"], r["policy"]) == (t, v, k)])

    n_seeds, n_boot = m["seeds"], m["bootstrap"]
    boot = np.random.default_rng(slices["seed"]).integers(0, n_seeds, (n_boot, n_seeds))  # slice_bias's own resamples
    idx_all = np.arange(n_seeds)

    def ratio(t, v, k, idx):  # (policy's gap / naive's gap) at T and at 180 days, summed over the seeds in idx
        rt = col(t, v, k, "gap")[idx].sum(-1) / col(t, v, "naive", "gap")[idx].sum(-1)
        r180 = col(t, v, k, "gap_180")[idx].sum(-1) / col(t, v, "naive", "gap_180")[idx].sum(-1)
        return rt, r180

    four = ("over x2", "over x3", "under x0.5", "all invalid (fallback)")
    power = {}
    md += ["", ("Every policy, both ways: relative deviation (r_T / r_180 - 1) and absolute deviation (r_T - r_180, in "
                "units of naive's gap to the canonical reply), where r is the policy's gap over naive's gap, summed over "
                f"the seeds (nearly divisor-free, as above). The slice run's own {n_boot:,} bootstrap resamples, 90% intervals. "
                "D-0236's gate uses the relative form for the over-ordering policies and the absolute form for the "
                "others:"), "",
           "| Slice | Policy | r_T | r_180 | Relative [90%] | Absolute [90%] |", "|---|---|---|---|---|---|"]
    for t in (14, 28):
        for v in ("raw", "tail_naive"):
            for k in four:
                rt, r180 = ratio(t, v, k, idx_all)
                bt, b180 = ratio(t, v, k, boot)
                rel, ab = bt / b180 - 1, bt - b180
                if k.startswith("over"):  # the same resamples must reproduce the slice run's own interval
                    assert math.isclose(np.percentile(rel, 5), m[f"T{t}_{v}_{k}_scale_free_lo90"], abs_tol=1e-12), (t, v, k)
                md.append(f"| T{t} {v} | {k} | {rt:+.3f} | {r180:+.3f} | {rt / r180 - 1:+.1%} [{np.percentile(rel, 5):+.1%}, "
                          f"{np.percentile(rel, 95):+.1%}] | {rt - r180:+.3f} [{np.percentile(ab, 5):+.3f}, "
                          f"{np.percentile(ab, 95):+.3f}] |")
                if v == "tail_naive":  # D-0236's power, from this interval's width on one synthetic store
                    stat, margin = (rel, REL_MARGIN) if k.startswith("over") else (ab, ABS_MARGIN)
                    se = (np.percentile(stat, 95) - np.percentile(stat, 5)) / (2 * Z90)
                    se_gate = se * math.sqrt(n_seeds / GATE_UNITS) * HETERO
                    power[(t, k)] = (se, se_gate, max(0.0, 2 * NormalDist().cdf(margin / se_gate - Z90) - 1))
    md += ["", (f"Estimate, the power of D-0236's gate at a true deviation of 0: the standard error implied by each "
                f"tail_naive interval above, times sqrt({n_seeds}/{GATE_UNITS}) and x {HETERO:.0f} for spread between "
                f"worlds; power = 2 Phi(margin / se - {Z90:.3f}) - 1, with margin {REL_MARGIN} (relative) or {ABS_MARGIN} "
                "(absolute):"), "", f"| Horizon | Policy | se, {n_seeds} seeds | se at the gate | Power |", "|---|---|---|---|---|"]
    for (t, k), (se, se_gate, pw) in power.items():
        md.append(f"| T{t} | {k} | {se:.3f} | {se_gate:.3f} | {pw:.2f} |")
    md += ["", (f"- R of the all-invalid policy (lambda {m['lambda']}), largest over seeds and both horizons: tail_rule "
                f"{m['tail_rule_all_invalid_R_max']:+.3f}, tail_naive {m['tail_naive_all_invalid_R_max']:+.3f}; check passed: "
                f"{all(slices['checks'].values())}."),
           (f"- Proxy for a GRPO group (8 episodes of a randomised scripted policy on one world and seed, tail_naive): "
            f"mean within-group standard deviation of R {m['proxy_group_std_T14']:.3f} at T14, "
            f"{m['proxy_group_std_T28']:.3f} at T28."),
           (f"- Estimate, a fully invalid episode at lambda {m['lambda']} costs {m['lambda'] / m['proxy_group_std_T14']:.2f} "
            f"of the T14 spread and {m['lambda'] / m['proxy_group_std_T28']:.2f} of the T28 spread; one unusable SKU-day "
            f"costs 1/(5 T) of that."), ""]

    md += [f"### A.3 Trainer against sampler logprobs (measured, {ids[2]}; HF generate on CPU stands in for vLLM)", "",
           ("| Model | Sampling | Tokens | Full vocabulary: mean diff per token | Full vocabulary: smallest sequence ratio "
           "| With the candidate set: largest diff | Mass outside the candidate set, mean | P(no such token in 1,024), estimate |"),
           "|---|---|---|---|---|---|---|---|"]
    for r in isc["rows"]:
        trunc = r["setting"] == "card"
        masked = f"{r['with_mask_max_abs_diff']:.1e}" if trunc else "n/a"
        outside = f"{r['outside_mass_mean']:.4f}" if trunc else "n/a"
        clean = f"{r['p_clean_1024_tokens_estimate']:.4f}" if trunc else "n/a"
        md.append(f"| {r['model'].split('/')[1]} | {r['setting']} (t {r['temperature']}, k {r['top_k']}, p {r['top_p']}) | "
                  f"{r['tokens']} | {r['full_vocab_mean_diff']:.2e} | {r['full_vocab_seq_ratio_min']:.3g} | "
                  f"{masked} | {outside} | {clean} |")
    md += [f"- Every check passed: {all(isc['checks'].values())} ({len(isc['checks'])} checks, tolerance {isc['tolerance']}).",
           ""]

    # Label each GRPO run from its own recorded config, never from the order of the inputs.
    grpo = sorted(((i, r) for i, r in zip(ids[3:5], (probe, design), strict=True)), key=lambda x: x[1]["config"]["reward"],
                  reverse=True)  # "probe" before "design"
    assert [r["config"]["reward"] for _, r in grpo] == ["probe", "design"], "need one probe run and one design run"
    names = [f"{i} ({r['config']['model'].split('/')[1]}, {r['config']['reward']} reward)" for i, r in grpo]
    md += ["### A.4 GRPO smoke (measured, CPU)", "", f"| | {names[0]} | {names[1]} |", "|---|---|---|"]
    for label, key, fmt in (("groups (optimizer steps)", "groups", "{:d}"), ("rows per group (G x T)", "rows_per_group", "{:d}"),
                            ("seconds per step on CPU", "seconds_per_step", "{:.0f}"),
                            ("share of replies parsed", "parsed_share_mean", "{:.3f}"),
                            ("zero-signal groups (float64 ptp of R = 0)", "zero_signal_groups", "{:d}"),
                            ("largest advantage error against R_g - mean(R)", "advantage_max_abs_error", "{:.1e}"),
                            ("largest trainer-sampler logprob diff, with the candidate set", "logp_trainer_vs_sampler_max_abs_diff", "{:.1e}"),
                            ("largest change in a base weight", "base_max_abs_change", "{:.1e}"),
                            ("same demand for two policies with equal prices and different orders", "crn_demand_equal_across_policies", "{}"),
                            ("same policy twice, same profit", "deterministic", "{}"),
                            ("largest R of an all-invalid episode (scripted; 3-day world, a diagnostic, not a check)",
                             "R_all_invalid_max", "{:.3f}")):
        md.append(f"| {label} | " + " | ".join(fmt.format(r["metrics"][key]) for _, r in grpo) + " |")
    for name, (_, run) in zip(names, grpo, strict=True):
        md.append(f"- {name}: per step, zero signal {[g['zero_signal'] for g in run['groups']]}; grad_norm "
                  f"{[float(f'{x:.3g}') for x in run['grad_norms']]}; largest LoRA change "
                  f"{[float(f'{x:.3g}') for x in run['lora_step_deltas']]}; checks passed "
                  f"{sum(run['checks'].values())} of {len(run['checks'])}.")
    assert grpo[0][1]["anchors"] == grpo[1][1]["anchors"], "the two GRPO runs should share world and seeds"
    md.append("- R of the all-invalid episode by seed, both runs (3-day world; a diagnostic, not a check): "
              + ", ".join(f"seed {a['seed']} {a['R_all_invalid']:+.3f}" for a in grpo[0][1]["anchors"]) + ".")
    md.append("")

    # Estimates
    def pc(n, notes):
        return by[f"N{n}"][TOK]["prompt"]["mean"] + notes + FROZEN, by[f"N{n}"][TOK]["reply"]["mean"] + notes

    s1 = stage(*pc(5, NOTES), 28)
    md += ["### A.5 Estimates (arithmetic, not results; constants in experiments/sft/memo_tables.py)", "",
           (f"- LoRA rank {LORA_R} on every linear layer: {s1['lora']:,} trainable parameters, {s1['lora'] * 2 / 1e6:.0f} MB in "
           f"bf16; state with fp32 weights, gradients and two Adam moments {gb(16 * s1['lora'])} GB."),
           (f"- KV cache per token: {KV_BYTES:,} bytes (Qwen3-4B-2507), {KV_BYTES_35:,} (Qwen3.5-4B); at 27,000 tokens "
           f"{gb(27000 * KV_BYTES)} GB and {gb(27000 * KV_BYTES_35)} GB; quadratic attention FLOPs ratio {ATT / ATT_35:.1f}."),
           (f"- Effective compute {PEAK * UTIL / 1e12:.1f} TFLOPS ({UTIL:.0%} of {PEAK / 1e12:.1f}); effective bandwidth "
           f"{BW * BW_EFF / 1e9:.0f} GB/s ({BW_EFF:.0%} of {BW / 1e9:.0f})."),
           (f"- vLLM's share in training (vllm_gpu_memory_utilization) {VLLM_UTIL_TRAIN}: {gb(VLLM_UTIL_TRAIN * GPU_BYTES)} GB, "
           f"of which {gb(VLLM_UTIL_TRAIN * GPU_BYTES - WEIGHTS - VLLM_OVERHEAD)} GB is cache."), "",
           "Memory and time per optimizer step (one instance):", "",
           ("| Case | G | Sequence tokens | Sequences decoding at once | Waves | Rollout-phase GB | Update-phase GB | "
           "Prefill s | Decode s | Training s | Seconds per step | Steps per GPU-hour |"), "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    est = {}
    t1 = 14 if m["rule_reopen_14_days"] else 28  # S1's horizon, by the rule applied in A.2
    plan_steps = {"S1": S1_STEPS_AT_28 * 28 // t1, "S2": S2_STEPS}
    s1 = f"S1 (n 5, T {t1})"
    cases = [(s1, 5, t1, G, NOTES, PEAK, BW_EFF), ("S2 (n 10, T 28)", 10, 28, G, NOTES, PEAK, BW_EFF),
             *([("S1 at 28 days, for comparison", 5, 28, G, NOTES, PEAK, BW_EFF)] if t1 != 28 else []),
             ("S1, G 16 (round 1's C4)", 5, t1, 16, NOTES, PEAK, BW_EFF),
             ("S1, 2 instances x G 4 (C4 now)", 5, t1, 4, NOTES, PEAK, BW_EFF),
             ("S1, notes at the output budget", 5, t1, G, NOTES_BUDGET, PEAK, BW_EFF),
             ("S2, notes at the output budget", 10, 28, G, NOTES_BUDGET, PEAK, BW_EFF),
             ("S1, notes at the cap", 5, t1, G, notes_cap, PEAK, BW_EFF),
             ("S2, notes at the cap", 10, 28, G, notes_cap, PEAK, BW_EFF),
             ("S1, half the compute", 5, t1, G, NOTES, PEAK / 2, BW_EFF),
             ("S1, half the bandwidth", 5, t1, G, NOTES, PEAK, BW_EFF / 2),
             ("S2, half the compute and bandwidth", 10, 28, G, NOTES, PEAK / 2, BW_EFF / 2)]
    for name, n, t, g, notes, peak, bwe in cases:
        x = stage(*pc(n, notes), t, g=g, peak=peak, bw_eff=bwe)
        if name.startswith("S1, 2 instances"):
            x = {**x, **{k: 2 * x[k] for k in ("prefill", "decode", "train", "total")}}
        est[name] = x
        md.append(f"| {name} | {g} | {f0(x['seq'])} | {x['conc']} | {x['waves']} | {gb(x['rollout_mem'])} | "
                  f"{gb(x['update_mem'])} | {f0(x['prefill'])} | {f0(x['decode'])} | {f0(x['train'])} | "
                  f"{f0(x['total'])} | {3600 / x['total']:.2f} |")
    ev = eval_episode(*pc(50, NOTES))
    ev_budget = eval_episode(*pc(50, NOTES_BUDGET))
    ev_cap = eval_episode(*pc(50, notes_cap))
    md += ["", (f"- Evaluation episode (50 SKUs, 180 days), notes {NOTES}: sequence {f0(ev['seq'])} tokens, {ev['conc']} "
               f"decoding at once at vllm_gpu_memory_utilization {VLLM_UTIL_EVAL}; prefill {f0(ev['prefill'])} s, decode "
               f"{f0(ev['decode'])} s; {ev['hours']:.2f} GPU-hours, {ev['hours'] * PRICE:.2f} USD at the cap."),
           (f"- Evaluation episode, notes at the output budget ({NOTES_BUDGET}): sequence {f0(ev_budget['seq'])} tokens, "
           f"{ev_budget['conc']} at once; {ev_budget['hours']:.2f} GPU-hours, {ev_budget['hours'] * PRICE:.2f} USD."),
           (f"- Evaluation episode, notes at the protocol cap: sequence {f0(ev_cap['seq'])} tokens, {ev_cap['conc']} at once; "
           f"{ev_cap['hours']:.2f} GPU-hours, {ev_cap['hours'] * PRICE:.2f} USD.")]
    plans = {}
    for label, e, s_1, s_2 in (("notes 300", ev, est[s1], est["S2 (n 10, T 28)"]),
                               (f"notes at the output budget ({NOTES_BUDGET})", ev_budget,
                                est["S1, notes at the output budget"], est["S2, notes at the output budget"]),
                               ("notes at the protocol cap", ev_cap, est["S1, notes at the cap"], est["S2, notes at the cap"])):
        official = 2 * 24 * e["hours"]
        dev = (8 * 2 + GUARD_EPISODES) * e["hours"]
        conf_h = (plan_steps["S1"] * s_1["total"] + plan_steps["S2"] * s_2["total"]) / 3600
        fixed = 1.0 + 10.0 / PRICE + official + dev
        setup = SETUP_HOURS * math.ceil(fixed / RENTAL_HOURS)
        train_usd = CAP - (fixed + setup) * PRICE
        per_conf = (conf_h + SETUP_HOURS * math.ceil(conf_h / RENTAL_HOURS)) * PRICE
        plans[label] = {"official": official, "dev": dev, "conf_h": conf_h, "train_usd": train_usd, "fit": train_usd / per_conf,
                        "per_conf": per_conf}
        md += [(f"- Budget, {label}: 150 - dry run 0.60 - pilot cap 10.00 - official (2 arms x 24 pairs) "
               f"{official * PRICE:.1f} - dev evaluator and guard ({8 * 2 + GUARD_EPISODES} episodes) {dev * PRICE:.1f} "
               f"- setup of those rentals {setup * PRICE:.1f} = {train_usd:.1f} USD for training. One configuration "
               f"({', '.join(f'{k} {v} steps' for k, v in plan_steps.items())}, {G * sum(plan_steps.values()):,} episodes): "
               f"{conf_h:.1f} GPU-hours plus setup, {per_conf:.1f} USD; configurations that fit: {plans[label]['fit']:.1f}.")]
    b = plans[f"notes at the output budget ({NOTES_BUDGET})"]
    per_ep = ev_budget["hours"] * PRICE
    freed = (7 * 2 + GUARD_EPISODES) * per_ep  # the dev evaluator of C2 to C8, and the winner's guard
    left = b["train_usd"] - b["per_conf"]
    md += [(f"- One configuration, at the output budget: training money {b['train_usd']:.2f} USD - C1 {b['per_conf']:.2f} = "
            f"{left:.2f} USD left. Releasing the dev money held for C2 to C8 and the guard ({7 * 2 + GUARD_EPISODES} "
            f"episodes x {per_ep:.4f} USD = {freed:.2f}) gives {left + freed:.2f} USD, against {b['per_conf']:.2f} for a "
            f"second configuration: a second fits: {left + freed >= b['per_conf']}.")]
    md.append(f"- RTX 3090 Ti-class card ({PEAK_3090TI / 1e12:.0f} TFLOPS BF16 dense): compute terms x {PEAK / PEAK_3090TI:.2f}.")
    rm, rc = resume["metrics"], resume["checks"]
    md += ["", f"### A.6 Resume and stage handoff (measured, CPU; {ids[5]})", "",
           (f"- {resume['config']['model'].split('/')[1]}, injected rewards, {rm['steps']} steps straight against "
            f"{resume['config']['resume_after']} steps, a checkpoint, and a fresh trainer resuming: largest LoRA "
            f"difference {rm['resume_lora_max_abs_diff']:.1e}; per-step loss and gradient norm identical: "
            f"{rm['resume_logs_identical']}."),
           (f"- Adapter saved and loaded into a new PeftModel, as S2 starts from S1: largest difference "
            f"{rm['handoff_loaded_max_abs_diff']:.1e}; one GRPO step on it changes LoRA by up to "
            f"{rm['handoff_one_step_lora_change']:.1e}."),
           f"- Checks passed: {sum(rc.values())} of {len(rc)}."]
    metrics = {"eval_episode_gpu_hours_estimate": ev["hours"], "eval_episode_gpu_hours_notes_cap_estimate": ev_cap["hours"],
               "s1_horizon_days": t1, "s1_seconds_per_step_estimate": est[s1]["total"],
               "configurations_that_fit_estimate": plans["notes 300"]["fit"],
               "configurations_that_fit_notes_budget_estimate": plans[f"notes at the output budget ({NOTES_BUDGET})"]["fit"],
               "configurations_that_fit_notes_cap_estimate": plans["notes at the protocol cap"]["fit"]}
    return md, metrics


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    ids = [i for i in os.environ.get("HARNESS_INPUTS", "").split(",") if i]
    if not out or len(ids) != 6:
        sys.exit("memo_tables: run under ./h run exec with --inputs budget,slice_bias,is_check,grpo_probe,grpo_design,resume")
    md, metrics = tables(ids, *(load(i) for i in ids))
    tables_dir = Path(out, "tables")
    tables_dir.mkdir(exist_ok=True)
    (tables_dir / "t51_memo.md").write_text("\n".join(md) + "\n")
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
    result = {"metrics": metrics, "estimate": True, "inputs": ids,
              "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}}
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

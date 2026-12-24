# D-0196: T5.1: the stretch tier's base model is Qwen3-4B-Instruct-2507 (Apache-2.0)

- Date: 2026-12-24T08:45:01Z
- Actor: rl-engineer
- Session: S-0001
- Task: T5.1
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Protocol 4.1 and 4.6: an open model of 8B parameters or fewer, LoRA with GRPO, fixed by the T5.1 memo before any GPU run. Requirements (docs/T5.1_finetune_design.md section 2.1): at most 8B by the card; a licence that allows publishing an adapter; a native context of about 31k tokens or more (R-20261224-082525-a376c5 measured the 50-SKU message at up to 24,932 Qwen3 tokens before notes and the frozen prompt); fits one 24 GB GPU with colocated rollouts; a non-thinking mode; LoRA support in TRL, PEFT and vLLM. Model cards and licence files read on 2026-12-24.

## Options considered

(a) Qwen/Qwen3-4B-Instruct-2507: 4.0B, Apache-2.0 (card and LICENSE file), 262,144 native context, non-thinking only, dense GQA. (b) Qwen/Qwen3.5-4B: 4B language model plus a vision encoder, Apache-2.0, hybrid Gated DeltaNet with a KV cache of 32,768 bytes per token against 147,456, thinking by default, card asks for vLLM and SGLang main branch and the latest transformers. (c) Qwen/Qwen3-8B: 8.2B, over the limit; 32,768 native. (d) meta-llama/Llama-3.1-8B-Instruct: gated, Llama 3.1 Community License with naming and attribution terms. (e) allenai/Olmo-3-7B-Instruct: Apache-2.0, context not stated on the card.

## Decision

(a), revision cdbee75f17c01a7cc42f958dc650907174af0554. sft-base is the same instruct checkpoint without our adapter, with the same prompt, sampling (the card's temperature 0.7, top-p 0.8, top-k 20, min-p 0) and serving. Publishing the adapter is allowed by Apache-2.0 section 4 (give the licence, mark modified files, keep notices) but is Hari's publication decision (PLAN.md H3).

## Why

It meets every requirement with margin: half the parameter limit, a native context about eight times the evaluation context so no RoPE scaling, bounded replies with no thinking tokens, and a standard architecture marked LoRA-capable in vLLM's model table. Its tokenizer is the one the CPU smoke model Qwen3-0.6B uses (4 tokens of template difference per message, same run).

## How we would know it was wrong

T5.2 or T5.3 measure that evaluating this model at 50 SKUs and 180 days does not fit the GPU budget while Qwen3.5-4B would, or that the base model produces no valid replies at 5 SKUs, which leaves GRPO with no signal.

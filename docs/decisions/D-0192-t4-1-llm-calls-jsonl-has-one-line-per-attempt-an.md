# D-0192: T4.1: llm_calls.jsonl has one line per attempt and one per refused call, with a fixed key set; it keeps the reply text and the provider's raw body, stores the prompt as a SHA-256 with its bytes and wrapper token counts rather than as text, and carries the parser's outcome; order_qmax_setdowns stays the runner's (T4.2)

- Date: 2026-12-24T08:43:17Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T4.1's acceptance: each call records request ID, model ID, tokens, cost and hashes of prompt and reply. prof-rl (T2.7a r2): keep each raw reply so refused fences and other parse failures can be classified later. T4.3 measures D-0179's wrong-if (a model's input tokens against storegym.text.count_tokens, factor 1.5; notes over 3,000 of a model's own tokens) and D-0185's (fallbacks for tilde, long or unclosed fences), which need the reply text, the parser's outcome and the provider's token counts. A day's user message is the rendered observation plus the notes; the episode is reproducible from world, seed and actions, and the notes are in the previous day's reply. order_qmax_setdowns is a per-episode count in episodes.jsonl that the language-model runner writes (protocol 5.1, D-0178).

## Options considered

(a) one line per call() with the retry nested inside; (b) one line per HTTP attempt, grouped by a run-wide call number, plus a budget_stop line when the guard refuses a call; (c) (b) with every prompt stored in full; (d) separate files for requests, replies and parser outcomes

## Decision

(b), in experiments/llm_client.py. Keys on every line, null where they do not apply: ts, latency_s, run_id, mock, call, attempt, context, model, request (the body as sent, without messages), prompt_sha256 (SHA-256 of json.dumps(messages, sort_keys=True, ensure_ascii=False, separators=(',', ':'))), prompt_bytes, prompt_tokens_wrapper (count_tokens per message), event, sent, http_status, error, request_id, served_model, served_provider, served_mismatch, finish_reason, native_finish_reason, refusal, input_tokens, output_tokens, reasoning_tokens, cached_tokens (as the provider reports them), cost_usd, cost_source, reserve_usd, charged_usd, run_charged_usd, cap_usd, reply, reply_sha256, reply_tokens_wrapper, response (the provider's body as received), outcome (parse_outcome of parse_reply's report: parsed, notes_tokens and the SKU labels under fallback, price_unusable, order_unusable and order_set_down), outcome_error. Each line is fsynced before call() returns. order_qmax_setdowns is not the client's: the runner (T4.2) sums outcome.order_set_down into it, and the log lets the sum be checked.

## Why

Each attempt is a separate request that the provider may bill and that has its own ID, so T4.9 can match the log to the provider's export line by line, and 9.4's retry is visible. A fixed key set keeps audits simple. The prompt is not stored because it can be rebuilt and is large (the rendered observation every day); its hash checks a rebuild. The raw body keeps the refusal flag, the native finish reason, reasoning and error bodies, so 9.4's counts can be audited; the rules that classify events are fixed before testing and are not changed by reading it. (a) hides billed retries; (c) multiplies the log by the observation's size; (d) splits one event across files.

## How we would know it was wrong

T4.3, T4.8 or T4.9 needs a quantity that a line neither holds nor lets be rebuilt, for example a day's prompt that does not re-render to its logged hash; or the log of one 180-day episode passes the 20 MB blob limit; or the sum of charged_usd over a run's lines differs from its result.json. A known limit: a model's own token count of the notes alone is not among the provider's counts; T4.3 can estimate it from the reply's output_tokens - reasoning_tokens against reply_tokens_wrapper, and an exact count needs the named model's tokenizer.

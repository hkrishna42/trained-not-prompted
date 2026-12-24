# D-0194: T4.1: the hard budget stop is per run: before each attempt the client refuses, unsent, when the run's booked spend plus the attempt's upper-bound reserve passes cap_usd; once refused, the run sends nothing more; spend is read from the run's log and booked to result.json before and after every request; a mock run's scripted costs exercise the cap and book nothing to the lab

- Date: 2026-12-24T08:43:47Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T4.1's acceptance asks for a hard budget stop. Protocol 10.5: if the API guard or a cap stops a campaign, the completed episodes stand. The lab cap (policy.json, 600 USD for the API, D-0005) is booked by ./h run exec from result.json's cost_usd when the run ends, and C12 flags spend over it afterwards. Runs in flight cannot see each other's spend. OpenRouter's parameters page (read 2026-12-24): max_tokens covers reasoning and visible output together 'on most providers'.

## Options considered

(a) a check after the fact only; (b) a check before each call with the expected cost; (c) a check before each attempt with an upper-bound reserve, a sticky stop, and a per-run cap the launcher gives; (d) (c), and the client also reads the lab's remaining API cap from the ledger at start

## Decision

(c). cap_usd is a required argument. The launcher (T4.2's runner config, run by run-operator) sets it to at most the lab's remaining API cap as ./h budget show prints it, less the caps of any language-model run in flight. Reserve = request price + UTF-8 bytes of json.dumps(messages, ensure_ascii=False) x prompt price + max_tokens x max(completion, internal_reasoning) price; max_tokens is required. If spend + reserve > cap, or the run has stopped before, the client writes a budget_stop line and raises BudgetExceeded without sending, and every later call in the run, by any client reading the same log, does the same. Spend is the sum of charged_usd over the run's log lines, so several clients in one run share one total. result.json gets the totals after every line, and before each request with the attempt counted at its reserve, so a crash or a kill still books it. In a mock run (HARNESS_MOCK=1) result.json's cost_usd is 0, and the scripted spend is in llm.charged_usd.

## Why

(a) lets every call pass the cap; (b) lets one dear reply pass it. Under (c) spend passes the cap only when a reply costs more than its reserve, which needs a provider whose max_tokens does not bound reasoning, or a wrong price table; that reply is booked in full and the run then stops, so the excess is at most one reply (test_spend_driven_past_the_cap_by_a_call_dearer_than_its_reserve_...). The stop is sticky so that after it no cheaper call (a reflection, a shorter day) is let through, which would choose what runs by its cost. (d) couples the client to the harness's printed output and still misses runs in flight; the launcher has to allocate the cap across concurrent runs anyway. Bytes bound tokens because each token covers at least one byte, and the JSON's quotes and keys leave room for the chat template.

## How we would know it was wrong

A run's llm.charged_usd passes its cap_usd by more than one reply; or the lab's API spend passes its cap (C12) while every run kept to its own cap; or the reserve stops a campaign while the reported spend is far below the cap (the bound too loose: a tighter one is then set by a new decision before T4.7, not during it); or a provider adds enough hidden prompt tokens that a reply's input_tokens exceed its prompt_bytes.

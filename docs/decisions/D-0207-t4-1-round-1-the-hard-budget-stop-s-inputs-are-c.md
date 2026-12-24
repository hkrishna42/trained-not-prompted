# D-0207: T4.1 round 1: the hard budget stop's inputs are checked, and a run's calls take turns. cap_usd must be a finite number above 0, each price a finite number of at least 0 with one above 0, and max_tokens a whole number of at least 1; the cap check fails closed on a NaN; call() holds an exclusive lock on the run's log for its whole length, so concurrent clients of one run never both pass the cap; merge_result locks the run folder and writes a temporary file of its own. Restates D-0194 whole

- Date: 2026-12-24T09:40:27Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0194

## Context

test-engineer's T4.1 review, round 1 (docs/reviews/task-T4.1__test-engineer__r1.md). B1: on 5bfda7a a cap of NaN or infinity, a price of 'nan', or max_tokens -100000 switched the stop off or made booked spend negative (probes P1 to P4); D-0194's bound did not hold for them. M2: two clients of one run calling at once both passed the cap in 29 of 30 process trials and 6 of 30 thread trials, and the fixed result.json.tmp name crashed calls after they were sent; D-0194's 'several clients in one run share one total' held only one caller at a time. Planned callers: T4.2's prompted arm makes one call per simulated day, in order within an episode; the practice arm adds a reflection call after each episode (9.7).

## Options considered

Concurrency: (a) one call at a time per run, an exclusive flock on the run's log held through the check, the request and the booking; (b) the in-flight reserve written to a shared file under a short lock, so calls may overlap; (c) one client per run, a lock held for the client's life, so a second client refuses. Bad inputs: (d) refuse them when the client is made; (e) clamp them or read inf and -1 as 'no limit'

## Decision

(a) and (d). The full semantics, replacing D-0194's: cap_usd is required, a finite number above 0 (a string, a bool, NaN, infinity, 0 or less is refused). Prices are OpenRouter's fields in USD per token, prompt and completion required, request and internal_reasoning optional; each must be a finite number of at least 0, a string of one accepted; if all are 0 the client refuses, since no reserve could bound a call. max_tokens is a whole number of at least 1 (bool, float, string refused). The launcher sets cap_usd to at most the lab's remaining API cap as ./h budget show prints it, less the caps of any language-model run in flight. Reserve = request price + prompt_bytes x prompt price + max_tokens x max(completion, internal_reasoning) price, where prompt_bytes is the UTF-8 bytes of json.dumps(messages, ensure_ascii=False). call() takes an exclusive flock on the run's llm_calls.jsonl and holds it until the call's last line is written, so calls of one run, from any thread or process, take turns. Unless spend + reserve <= cap (written so that a NaN fails), or if the run has stopped before, the client writes a budget_stop line and raises BudgetExceeded without sending; every later call of the run does the same. Spend is the sum of charged_usd over the run's log. result.json gets the totals after every line, and before each request with the attempt counted at its reserve. merge_result holds a flock on the run folder for its read, write and rename, and writes through a temporary file from tempfile.mkstemp. In a mock run result.json's cost_usd is 0.

## Why

(a) is the shortest change that makes the bound true for any number of threads or processes in a run, and it keeps sequential clients working (the practice arm's daily and reflection calls), which (c) would refuse. (b) lets calls overlap, which no planned arm needs, at the cost of a second file whose state must survive crashes. Its price: a run's calls never overlap, so parallel episodes must be separate runs, each with its own cap, split by the launcher (to be said in T4.2's brief). (d) over (e): inf as 'no cap' and -1 as 'unlimited' are common conventions, and reading either silently weakens the stop; a loud refusal costs one fixed config. The tests: test_a_cap_..., test_a_price_..., test_a_max_tokens_..., test_a_nan_that_reaches_the_cap_check_..., test_two_threads_..., test_two_processes_..., test_merging_into_result_json_from_four_threads_...; on 5bfda7a they fail (60 failing cases in the round-1 suite).

## How we would know it was wrong

A run's llm.charged_usd passes its cap_usd by more than one reply; or two attempts of one run overlap in its log (one's ts falls before the previous attempt's line was written); or a run waits on the lock with no call in progress; or T4.2, T4.5 or T4.7 needs episodes in parallel inside one run (then (b), by a new decision before that work).

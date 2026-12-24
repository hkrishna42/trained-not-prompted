# D-0222: T4.1a: four changes to the budget stop. A live client with no API key is refused when it is made, before anything is booked; the reserve prices max_tokens at completion plus internal_reasoning, not the dearer of the two; a merge_result that fails removes its temporary file; a call made from inside a call to the same run, in the same thread, is refused rather than left waiting. Otherwise D-0207 stands

- Date: 2026-12-24T20:29:17Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.1a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0207

## Context

The lead's code review for Hari (ledger note on T4.1, today): outside a mock run with OPENROUTER_API_KEY unset, _attempt booked the attempt at its reserve (result.json api_calls 1, cost_usd the reserve) before openrouter() looked for the key, so the wrapper would book spend for a request never sent; the existing no-key test called openrouter() directly and could not see it. D-0221 prices reasoning tokens in the table cost on top of the completion price, so under D-0207's reserve (the dearer price) a table cost could exceed its reserve. test-engineer r2 m2: merge_result left result.json.<x>.tmp in the run folder when it failed (probe N1: a numpy integer), and ./h run exec records every file in the folder. r2 m3: an outcome hook that calls the client waits for ever on the run's lock, which its own thread holds (probe N2). Hari asked for all of them fixed (lead note on T4.1a).

## Options considered

No key: (a) check for the key in Client.__init__ when the sender is the live one; (b) undo the in-flight booking when the sender raises before sending. Reserve: (c) keep the dearer price; (d) completion plus internal_reasoning. Failed merge: (e) serialise before making the temporary file; (f) remove the temporary file on any failure. Re-entrant call: (g) a line in the docstring; (h) refuse a call while this thread holds the same run's lock

## Decision

(a), (d), (f), (h). Client.__init__ calls _key() when the sender is openrouter, so a missing key raises RuntimeError before any file is written; openrouter() still reads the key when it sends. Reserve = request price + prompt_bytes x prompt price + max_tokens x (completion + internal_reasoning) price. merge_result writes and renames inside a try, and on any exception unlinks its temporary file and re-raises. call() keeps, per thread, the set of run logs whose lock that thread holds (by real path); a call to a run already in the set raises RuntimeError at once, before any line or booking. Other threads and processes still wait their turn. The rest of D-0207 stands as written: the input checks, the fail-closed cap check, the turn lock, the sticky stop, the in-flight booking, mkstemp names, and cost_usd 0 in a mock run.

## Why

(a) stops the run where the fault is, with nothing on disk; (b) cannot tell a sender that failed before sending from one killed after it, so it could under-book. (d) bounds D-0221's table cost (completion_tokens x completion + reasoning x internal_reasoning, with reasoning at most completion_tokens, at most max_tokens), so D-0207's claim that spend passes the cap only by a reply dearer than its reserve still holds for table costs; with internal_reasoning 0, the common case, the reserve is unchanged. (f) covers every way a merge can fail, a bad value or a full disk, with one guard; (e) alone would miss a failed write or rename. (h) turns a silent hang into an error at the line that caused it; (g) would leave the hang. A hook that starts another thread and waits on it can still deadlock, which the docstring says. Tests: test_without_a_key_a_live_client_is_refused_before_anything_is_booked, test_the_reserve_prices_max_tokens_at_the_completion_and_reasoning_prices_..., test_a_table_cost_is_never_above_the_reserve, test_a_merge_that_cannot_be_serialised_..., test_a_merge_whose_rename_fails_..., test_a_call_made_from_inside_a_call_to_the_same_run_...; all fail on 72a7c3d.

## How we would know it was wrong

A run's result.json books an attempt for which no request was made; or a table-cost line's charged_usd exceeds its reserve_usd; or a run folder holds a result.json.*.tmp after the run; or a run hangs with one thread waiting on its own run's lock; or T4.3 shows the reserve with internal_reasoning above 0 stopping a campaign early while reported costs follow D-0221's option (a), in which case the dearer price comes back by a new decision.

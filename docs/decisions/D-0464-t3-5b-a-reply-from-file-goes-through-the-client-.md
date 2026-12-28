# D-0464: T3.5b: a reply from file goes through the client's own call(), and its line has a charge of 0 in all three fields of cost

- Date: 2026-12-28T15:19:34Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.4: the runner hands the outcome of a call on file to the arm's code without a call, checks that the prompt has the logged hash, and stops if it has not. The retry's log carries the lines from file with a charge of 0 and the ID of the run that made the call; api_calls and the tokens count them, and cost_usd is what the retry booked. prof-rl (event 3619): the client adds up charged_usd and cost_usd over all lines of the log, so these calls would be booked twice and could set off the cap.

## Options considered

Where the reply is handed down: (a) in Client.call(), which takes the next call from the list that resume() was given (pick); (b) in the runner's converse(), beside the client; (c) in a client of its own for the days from file. The fields that become 0: (d) cost_usd, charged_usd and run_charged_usd (pick); (e) charged_usd alone.

## Decision

(a) and (d). Everything else in a line stays as the first run logged it: run_id, ts, the provider's request ID, the served model, the tokens, the reply and the whole response of the provider, which also shows what the call had cost. llm_client.on_file() says which calls of a log are played: it leaves out a budget stop and a call that had not ended, and it cuts the last transport fallbacks, a served-model mismatch and what follows it, and the days that the note calls lost. The arm's report on a reply is worked out anew by the arm's code and is not taken from the file.

## Why

With (a) the rules on mismatches, on the outage limit and on the count of tokens see a day from file and a new day in one place, so that they cannot drift apart. The client's sum for the cap, the harness's sum over the log and the episode's cost each read another of the three fields, so all three have to be 0. The provider's own figure stays in the response, so that nothing about the first run's cost is lost.

## How we would know it was wrong

A cap or a budget counts a call twice, or a figure of cost per episode misses the days from file because it does not add the cited run's (5.5).

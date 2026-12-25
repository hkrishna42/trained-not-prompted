# D-0248: T4.2 r1: an infrastructure failure that the runner can see (a served-model mismatch, or transport fallbacks on more than a tenth of the episode's days, 18 of 180) stops the run at once, with no episode record; what becomes of the episodes not finished and not started

- Date: 2026-12-25T00:07:06Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0243

## Context

prof-rl r1, second major and question 5. Protocol 10.4 makes transport fallbacks on more than 18 of 180 days an infrastructure failure. Under D-0243 the runner flagged the mismatch only; an outage played to its end as an ok run, with its profit on file before anybody applied the rule. D-0243's reason, that an outage is known only from the whole count, was wrong: the count never falls, so the 19th transport day settles it. 10.4 says nothing on episodes of another length, and neither 10.4 nor 7.1 says how episodes that a stopped run had not begun are played.

## Options considered

At the 19th day: (a) stop the run; (b) play on and flag the finished record. Other lengths: (c) the same share, more than a tenth of the days; (d) 18 days whatever the length; (e) no rule. A long outage and the cap: (f) the cap leaves room for it, stated as a rule; (g) the client books nothing for some HTTP errors

## Decision

(a), (c), (f). The runner counts the days whose call counted as transport, consecutive or not; a retry that brings a reply is no such day, and timeouts, refusals and unreadable replies never are. When the count passes a tenth of the episode's days it stops the run, as it does at a mismatch: exit non-zero, no record for that episode, no metrics, and infrastructure_failure in result.json with the cause, world_id, seed, day and count. Both rules read only the call's event and served names, never the profit. Before each episode the runner writes playing and not_started to result.json, so any stop, a killed process included, leaves the lists. THE RULE FOR UNFINISHED WORK. 1. A finished episode stands and is never replayed. 2. The episode under playing in a run with infrastructure_failure, or lost with the machine, may be retried once under 10.4: the ledger note first, then a run of its own, same seed and campaign. 3. The episode under playing in a run that ended in a budget stop falls under 10.5: if Hari raises the cap it is played from its first day in a new run. That is no 10.4 retry and uses none up. 4. Episodes under not_started are first attempts, not retries. All of them are played, in the listed order, in a new run of the same campaign with the same frozen files; a ledger note before that run names the stopped run and says 'first attempts, not_started of R-...'. Each keeps its own one retry. 5. A retry and first attempts never share a run, so the run ID tells them apart. 6. What the finished episodes scored is no reason to play, delay or drop any of these; one that is not played is reported as not run. THE CAP. The operator sets --cap-usd to at least the episodes' expected cost plus 38 reserves (19 days, 2 attempts each).

## Why

(a) over (b): after the 19th day nothing the episode does can be used if it is retried, and with no score on file the retry cannot depend on one. (b) also pays for up to 161 more days. (c): 18 of 180 is a share, equal to 10.4's number at 180 days, the only length that is ever scored; it gives T4.3's 30-day pilot a limit of 3 days, past which its cost measurement would mean little; under (d) a 30-day pilot could lose 18 days unmarked. LIMIT, stated: the client books the whole reserve for a failed attempt that was sent, so if the cap leaves less than 38 reserves, or many days fail once and recover, an outage can still end as a 10.5 budget stop. The log shows the transport lines, and that episode has no score either, so no choice between the two routes can rest on a score. (g) would weaken the bound on spend (D-0226, D-0227) for errors whose billing nobody has checked. D-0243's reasons for stopping at a mismatch stand: the other model's reply is neither played nor turned into a fallback. A written record's served_model_mismatches is therefore 0, or null when no served name is frozen yet. The lead puts rules 2 to 5 and the share on the protocol's amendment list.

## How we would know it was wrong

an official episode record shows fallback_days_transport above 18; or protocol-author reads 10.4 otherwise for other lengths, or wants a mismatch count above 0 in a record; or an outage ends as a budget stop under a cap that left 38 reserves

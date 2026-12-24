# D-0149: Protocol 9.7 and env_spec 14.2: the practice arm's end-of-episode summary is the book-value accounting of the arm's own observations of that episode, as means per day; it shows book profit, never the reward, the record, true values, demand, a score or the day count, and only llm-A-practice's reflection call reads it

- Date: 2026-12-24T03:09:31Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.7's reflection call reads 'the wrapper's end-of-episode summary', which no document defines (protocol-author's T2.2 spec round 1 doubts; lead note seq 675). What it shows decides what the practice arm can learn, so it is a forking path for H3's C3.1 (llm-A-practice against llm-A, on P_LLM): left open, T4.5 could pick its contents after seeing which playbook helps. Practice episodes run on dev worlds through the evaluation view, ArmView(train=False), so under D-0134 the view returns None for the reward on every day, and the summary is the practice arm's only outcome signal.

## Options considered

(a) No money term: units sold, write-offs and sold-out days only. (b) The episode record's totals: J, the sum of the rewards, with its terms at true values, and demand and lost units. (c) NS per practice episode, from naive and oracle runs on the six practice pairs. (d) A per-day trace of profit or reward. (e) The book-value accounting of the arm's own observations and actions of that episode, as means per day, for the store and per SKU, with book profit, plus the wrapper's fallback and clip counts, and no day count, date or identity.

## Decision

(e). Fields (env_spec 14.2): store revenue, cogs, writeoff_cost, holding_cost, order_fees and profit; per SKU S01..S50 units_sold, units_written_off, soldout_share, price_multiplier and profit; counts fallback_days, fallback_sku_fields, price_clips, order_clips, notes_truncations. The wrapper computes every value from o_0..o_T, the info returned and the actions sent, at the book values the observation carries, never from the reward, the episode record, a privileged channel or the world configuration. Only llm-A-practice's reflection call reads it, once after each of its six practice episodes. No daily call, no other arm and no evaluation (the LLM dev evaluator, the 9.5 guard, the cost pilot, official test and shift runs, the LLM transfer set) builds or receives one, and the frozen arm makes no reflection call. Relation to the reward: where true values equal book values (no unit-cost shift), pi_L = 0 and v_T = 1, which holds on every practice world, its profit times the days equals J = sum of r_t. Elsewhere it omits exactly what the reward knows and the observation does not (true cost, the lost-sale penalty, the terminal adjustment). Practice episodes keep train=False. Practice episode e is played with playbook e-1, empty for e = 1.

## Why

(a) biases H3 against practice. A reflection with no outcome measure cannot tell a better playbook from a worse one, so a C3.1 failure would be partly built in, and section 1's contrast with shen2026vendingprograms would wrongly blame the change of business. (b) biases H3 towards practice through leakage. Demand and lost units are hidden from every arm (env_spec 11 item 1), and SKU positions are stable across worlds (D-0047), so a playbook could carry each SKU's uncensored demand level into the test worlds, which heuristic, pto and ppo only ever see censored. J taken from the record would also carry pi_L times lost units, and v_T at their sensitivity values, and the true cost under a shift. Those leaks would be closed only by parameter settings, not by construction, and arm-facing code would read the record, which 14.5 forbids. (c) needs naive and oracle runs on six pairs that are not otherwise planned, and gives the reflection a number computed from the oracle, which is a function of the dev world's true parameters. Practice has no keep rule, so it needs no score that compares across worlds; pac's 9.8 inputs are unchanged. (d) states the day count, which no playbook may carry (9.2, 4.7), and replays the per-day reward that D-0134 withholds. (e) gives practice the outcome that every keep rule scores through NS, profit, and nothing an arm could not compute from its own observations (env_spec 11 item 6). A practice gain then measures learning from experience, not access to hidden information. Means per day keep the day count out. Because the summary is a function of the observations, it cannot change under s_c, pi_L or v_T, and T2.7 can test that.

## How we would know it was wrong

A T2.7 test shows the summary text differs between two episodes with identical observations and actions that differ only in s_c, pi_L or v_T. Or, on an unshifted world at pi_L = 0 and v_T = 1, profit times the days differs from the record's profit. Or a reviewer names a field that cannot be computed from the episode's observations, info and actions. Or a frozen playbook states an episode length, a window date or a world, store or window identity. Or the API logs show a summary in any call other than the six reflection calls.

# D-0098: Protocol heuristic v4: H*'s reorder point carries the lead-time protection (s = mu_L + (z + Delta_z) sigma_L, S = s + q, perishable cap on S); S13 registers the static-price gain H* forgoes, per test pair in NS units, beside C2.1

- Date: 2026-12-23T05:25:02Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0097

## Context

G1 r3, prof-or B4: 4.10 put the protection on S and set s = S - q, so wherever q > S the reorder point is negative; IP' is never negative, so at attempt 0 most SKUs never reorder after the opening stock (assumed-value examples: non-perishable s = -23.2, 5-day perishable s = -28.6). M7: the fourth limit (no static per-SKU price learning) is acceptable only if its size is printed beside H2, since the spec's static gain over list can exceed delta in NS units. M8: the outdating rule was attributed to a paper nobody has read.

## Options considered

B4: keep S as the protected level and order up to S + q when IP' <= S; or set s = protected level and S = s + q (equivalent). M7: describe the limit only; register its size per test pair.

## Decision

Everything in D-0097 stands, including the Q_max cap, except the following. s_i = mu_L + (z(CR_i) + Delta_z[c]) sigma_L; q_i as before (EOQ for non-perishables, min(EOQ, mu_hat SL) for perishables, times m_Q); S_i = s_i + q_i, and for a perishable S_i = max(s_i, min(s_i + q_i, m_cap mu_hat (L + SL))); m_Q = 0 gives S = s, pure base-stock. On the same assumed values the examples become s = 37.2, S = 97.6 and s = 21.4, S = 60, each reordering while IP exceeds lead-time demand. S13 (secondary): Gamma_{i,w} = env_spec 5.2's static gain over list in money (best allowed grid price, true parameters, free regime, stock not limiting); SG(w,s) = sum_i Gamma_{i,w} / D(w,s) on every test pair, mean and range with S10's split, printed beside C2.1 with a fixed sentence; it reads no arm and decides nothing. 4.10's W_i row now says the formula is the lab's own, after Broekmeulen and van Donselaar's idea.

## Why

In any (s,S) policy the reorder point carries the lead-time protection; without it the class cannot express the policy it names, and attempt 0 would start tuning from a store that stops ordering. Printing the forgone static gain lets a reader see how much of a C2.1 difference the class's known limit could explain.

## How we would know it was wrong

The cap leaves S = s for most perishables at attempt 0 (then the class is effectively base-stock there, which the paper reports); or SG is large relative to C2.1 on most pairs (then the paper says the heuristic comparison is dominated by a limit of the class).

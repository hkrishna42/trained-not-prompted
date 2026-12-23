# D-0046: env spec accounting (supersedes D-0031): accounting reward with labelled lost-sale penalty, disposal cost and terminal stock value; horizon hidden from arms but given to the bounds; hindsight reported as a proven bound

- Date: 2026-12-23T02:43:35Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0031

## Context

D-0031 stands in substance (accounting reward, leftover stock at cost, truncation at day 180, no day index observed). prof-or T1.6 r1: B3, the goodwill penalty, the disposal cost and the terminal stock value were fixed at 0, 0 and 1 without a label or range; M8, protocol 5.1's profit identity must match the spec's terms; M10, the bounds' information (t, T) and what makes each a bound were unstated.

## Options considered

(a) keep D-0031 and argue the three are structural; (b) make each a labelled ASSUMPTION with a default that reproduces D-0031 and a range for sensitivity, and define every reward term and episode-record field; (c) change the defaults (for example terminal value below cost)

## Decision

(b). r_t = sum_i [(p - c) s - (1 + d) c z - h I_end - K 1(q > 0) - pi_L p_ref lost], and on day T-1 also - (1 - v_T) c I_T. Defaults d = 0 (P45, range 0 to 0.10), pi_L = 0 (P44, range 0 to 0.5 of list price), v_T = 1 (P46, range 0.5 to 1). Arms never see t, T or days remaining. The privileged channel gives t and T to the oracle and hindsight bounds. The hindsight value reported is the solver's proven upper bound of a per-SKU problem with exactly the simulator's constraints, or of a relaxation of them; at full size the model-oracle is a reference policy that knows the true parameters, not a bound, except where it is solved exactly. The episode record's fields and both identities are defined in env_spec section 14.3.

## Why

(a) leaves three costs that a reviewer cannot vary; (c) would bring back the end-game D-0031 rejected. With (b) the defaults equal D-0031 and the ranges let prof-or's 'what if this cost doubles' be answered by sensitivity runs. Giving the bounds the horizon keeps hindsight an upper bound (any arm's actions are feasible for it) and only loosens it; calling the full-size model-oracle a bound would be false.

## How we would know it was wrong

Sensitivity runs at the range ends of P44 to P46 reorder the arms (then the defaults matter and the paper says so); or T3.3 cannot produce a proven bound for hindsight on full-size worlds (protocol 5.4 then applies).

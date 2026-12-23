# D-0099: Calibration candidate set without the hurdle form: 24 specifications (NB or ZINB x K_s x event coding x leads); supersedes D-0093 in that part only

- Date: 2026-12-23T05:37:03Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0093

## Context

Ledger seq 520. In spec 5.1's hurdle NB, P(0) = pi_i does not move with price, so E[D] = (1 - pi) lambda / (1 - P0(lambda)) is not proportional to lambda. The mean's price response is weaker than beta, most of all for slow movers, so at r = 1 list is not the static optimum. Arithmetic on assumed values, not results (k = 1): b_hat 4 with lambda 1 at list gives a best price of 1.20, +33% over list; lambda 10 gives list. That contradicts spec 5.2 'What it gives', section 16 item 7, L21 and protocol 4.10's 'by construction'. T2.4 has read no M5 sales, so the candidate set may still change.

## Options considered

(a) drop the hurdle, leaving 24 candidates; (b) parameterise the hurdle by its overall mean, pi fixed; (c) let price enter the hurdle's zero part too; (d) keep it and qualify the Lerner claim

## Decision

(a). Everything in D-0093 stands except: spec 5.3's candidate set is count family NB or zero-inflated NB, K_s 0 to 2, events by type or by name, leads 0 or 3, which is 24 specifications. 'The other 35 candidates' becomes 23. P18 applies only if the zero-inflated form is selected. Spec 5.1 states why the hurdle is excluded.

## Why

Both remaining families have a mean proportional to lambda (NB: lambda; ZINB: (1 - pi) lambda), so the Lerner tie holds exactly as 5.2 states, and section 16 item 7 tests it. ZINB already covers excess zeros. (b) is infeasible: with pi fixed, the mean is at least 1 - pi, because a positive count is at least 1, so a lambda(p) below 1 - pi has no solution, and slow movers reach that at a modest price rise. (c) adds a second price-response parameter that neither the source rule nor the Lerner tie covers. (d) keeps an artefact margin that the naive arm loses and any arm that prices up gains.

## How we would know it was wrong

T2.4's holdout shows that the NB and the ZINB both misfit slow movers' share of zero-sales days where a hurdle would not, so the excluded family was the only adequate one; or a section 16 item 7 test finds a SKU at r = 1 whose best static price is not list under either family.

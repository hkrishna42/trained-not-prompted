# D-0138: env_spec 1.3.2 (plan D3, D12): every rounding to the cent rounds a half cent up, computed exactly in integer cents, and the revenue ceiling uses the rounded top grid price

- Date: 2026-12-24T02:01:54Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Section 6 writes p = round(p_ref x M, 2). Half-cent ties are common: any odd-cent list price at 0.50, and prices ending in 5 cents at 0.70, 0.90 and 1.10. Python's round on binary floats settles them by representation, so round(2.49*0.5, 2) gives 1.25 and round(0.99*0.5, 2) gives 0.49 (T2.3 plan D3). Book costs at a band edge (c = p_ref x (1 - g)) tie as often: at g = 0.25, every list price whose cents are 2 mod 4. Separately, section 7's revenue ceiling sum p_ref M[hi] cap can be exceeded by up to half a cent per unit (plan D12; D-0110 (5)).

## Options considered

(a) round half up, in integer cents; (b) round half to even (banker's), in integer cents; (c) keep Python's float round.

## Decision

(a). A grid price in cents is floor((P_i m_j + 50) / 100), with P_i = 100 p_ref_i and m_j = 100 M_j, both integers. Section 5.2 step 3's book cost rounds the same way, computed in exact decimal arithmetic from p_ref_i and 1 - 1/b_hat_i (for an edge SKU, 1 - g, a decimal). The ceiling of section 7 and section 16 item 6 becomes sum_i p_{i,hi_i} cap_i, with p_{i,hi_i} the rounded price at index hi_i.

## Why

Integer arithmetic makes the rule exact and the same in every implementation (the simulator, the wrapper, T3.3's solver, T2.6's generator), so two analysts compute the same prices. Half up is the rule a reader expects for money. Half-even would differ only on ties and has no advantage here. (c) is unpredictable from the spec. The ceiling with the rounded price is exact, not an allowance.

## How we would know it was wrong

Some implementation computes a grid price or a book cost that differs from this rule by a cent on a tie. Or a source for list-price practice shows half-even is the convention that matters for the paper's prices.

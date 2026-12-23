# D-0060: Protocol secondary robustness: register the price-plausibility label, a constrained-regime rerun (S8) and four cost sensitivities at upper range ends (S9); decline the rest as listed limitations; heuristic may hold any grid price

- Date: 2026-12-23T03:01:48Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec r1 response items P5, P6 and P7 (from prof-or's T1.6 review M1-M4 and B2): whether to register a price-plausibility label and a constrained-regime rerun (P47), and sensitivity runs at the range ends of P31, P32, P42, P43, P44, P45 and P46. env_spec 5.2: under the Lerner rule list is optimal at nominal, and parity requires the heuristic to hold any grid price.

## Options considered

Register all; register none and list them as limitations; register the label, the constrained rerun and the cost-doubling ends, and decline the rest.

## Decision

Registered as secondary: (S6) a price-plausibility label per episode, the median SKU changing price on more than 2 days per SKU-week or above list on more than 25% of SKU-days; (S8) every frozen tier-1 arm rerun on P_test under the constrained regime inside tier1-v1, not retuned; (S9) every frozen tier-1 arm on the 12 test worlds, seeds 0-4, with one of P31=0.40, P32=1.00, P42=12, P45=0.10, built and sealed with the shift worlds and run in shift-v1 (asks env_spec for N2: book and true values both changed). Declined, listed in 13.1: P43 picking share, P44 lost-sale penalty, P46 leftover value below cost, and the lower ends of every range. The heuristic's price rule may hold any allowed grid level as a static per-SKU price (T3.1).

## Why

The label and the constrained rerun answer 'would a store run this price path' at CPU cost only. The four upper ends are the 'what if a cost doubles' question. P44 and P46 change the objective the arms were tuned for, and P46 reintroduces the end-game that D-0031 rejected; P43 changes customer behaviour rather than cost; lower ends make the store easier for every arm.

## How we would know it was wrong

S9's CPU cost with oracle and hindsight recomputed breaks the 8.7 budget; or prof-or judges a declined option necessary for the paper's operations claims.

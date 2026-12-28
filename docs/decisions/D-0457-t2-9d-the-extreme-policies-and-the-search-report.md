# D-0457: T2.9d: the extreme policies and the search report what is wrong and never an amount, are held to the hindsight bound by SKU, and leave the arms out

- Date: 2026-12-28T15:05:43Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The first round's p1 and p2 print each policy's profit as a share of naive's and of a ceiling without costs, which reads the simulator's own state. T2.9's programs may print no level. The task wants every profit held against T3.3's hindsight bound, and names unbounded or implausible profit, free stock, negative stock and price exploits. p1 plays naive, basestock and heuristic beside its 54 policies, as yardsticks for the shares.

## Options considered

Policies: (a) the 54 and the three arms; (b) the 54 alone. The search's aim: (c) the share of p2's ceiling; (d) the share of the hindsight bound. What is shown: (e) the best policies' parameters, as p2 does; (f) kinds of fault with the number of episodes and one example each, and no parameter unless a fault was found. Implausible: (g) above the bound only; (h) also above protocol 4.2's line, NS_h over 0.95 on a pair.

## Decision

(b), (d), (f), (h). The searches are the first round's two in the free regime, seeds 1 and 2 with 288 and 249 policies. The bound is compared by SKU and the example names no SKU. The write-offs are recounted too: no perishable is held past its shelf life.

## Why

The three arms were there for a ratio that may not be printed, and leaving them out keeps heuristic off the dev worlds (4.2). The bound is worked out anyway and is the tighter ceiling. With no parameters shown, a search on dev worlds tells no author what pays there. 4.2 has the protocol's only definition of an implausible score. By SKU a gain on one product cannot hide behind a loss on another; protocol 10.1 lets no report give an author a figure by SKU.

## How we would know it was wrong

The red team needs the best parameters to see an exploit that stays below the bound; then they are shown for train worlds only, by a decision.

# D-0118: T1.10: the spoilage realism check is H* attempt 0's expiry write-off rate by perishable class in the pilot, against the 4 to 12 percent all-cause retail loss of US fresh food groups (EIB-121); FIFO's direction is stated; P43 stays not run (prof-or T2.5 r1 M5, question 5)

- Date: 2026-12-24T00:56:11Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or M5: D-0108 P4 puts simulated write-offs 'beside' EIB-121 with no band; P43 = 0 (pure FIFO) is the best case for dated goods, and markdowns are worth more under newest-first picking. buzby2014eib121 (verified, seq 567) Table 1, 2010 retail-level loss, percent of food supply: fresh fruit 12, fresh vegetables 10, fluid milk 12, other dairy 10, meat 4, poultry 4, fish and seafood 8, eggs 7; loss covers all causes; footnote 11: some users suggest the retail estimates are high. episodes.jsonl (protocol 5.1) has spoiled_units and received_units only as store totals. H*'s projected outdating W_i (protocol 4.10) is defined under FIFO. P43 is not in the observation (env_spec 10).

## Options considered

Criterion: report beside, an upper bound only, or a band with a floor. Policy: naive or H* at attempt 0. Action: change P43 or the shelf lives by rule before G2, register a P43 variant, or a fixed sentence. P43: run or not run.

## Decision

For each perishable class c, WR_c = sum spoiled_units_by_class[c] / sum received_units_by_class[c] over heuristic attempt 0's 30 pilot episodes (two new protocol 5.1 fields); naive's and oracle's beside it. In line when 0.04 <= WR_c <= 0.12, the lowest and highest of the eight fresh groups above. The top is an upper reference for expiry alone, since the source's loss covers all causes. The floor is by argument: expiry is part of all-cause loss, so a rate below every fresh group's is flagged as possibly understated, not called wrong. The action is one of three fixed sentences per class (protocol 13.5); no parameter changes for this reason. Direction, stated in env_spec L7 and protocol 13.1: FIFO probably understates spoilage and the value of markdowns, and it is the picking rule under which H*'s outdating formula is exact, so it probably favours H* over the trained policy, against H2; for pto it is not signed by argument. P43 stays not run.

## Why

Naive replaces every write-off and holds its initial position, so its spoilage reflects its own rule more than the store; H* at attempt 0 is the registered policy nearest store practice and costs no extra run. A pre-G2 rule that changed P43 or the shelf lives after seeing simulated spoilage would reshape the store from simulator output with no source for the new value (protocol 10.1's reason for never doing so after the pilot), and a P43 variant would hide an unobserved change from the arms (env_spec 12.1). Both bounds are numbers from the verified source, so no expiry share is invented.

## How we would know it was wrong

A verified source gives the expiry share of US supermarket fresh losses, or the share of shoppers who pick the freshest units, that puts the band or FIFO's direction in doubt; or the pilot puts a class's WR_c above 0.12, in which case the paper says the store's perishables spoil more than US retail data suggest.

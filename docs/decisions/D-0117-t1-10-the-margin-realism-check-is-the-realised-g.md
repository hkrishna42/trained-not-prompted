# D-0117: T1.10: the margin realism check is the realised gross margin of H* at attempt 0 in the pilot, against Census ARTS 2011-2016 for grocery stores and supercenters (0.214 to 0.277); it selects one of three fixed sentences and changes no value (prof-or T2.5 r1 M4, question 4)

- Date: 2026-12-24T00:55:58Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or M4: D-0108 P3 compares the simulated book margin with Census ARTS, which is a realised margin after markdowns and shrink; D-0107's 'far from the Census figures' fixes no threshold or action, and once T2.4 reads M5 any threshold is chosen after seeing the answer. census2026artsgmper (verified, seq 562), 2011-2016: row 16, NAICS 4451 grocery stores, 27.7, 27.2, 26.9, 26.6, 26.9, 26.9; row 34, NAICS 452311 warehouse clubs and supercenters, 22.8, 21.4, 22.5, 23.5, 24.0, 24.0; store-wide, all departments. P30 cannot change after T2.4's first run that reads M5 sales except as a deviation, and no price-response output may feed it (env_spec 5.2 step 0); the edge pile-up of margins is such output. Prof-or also asks whether the M5 retailer's own annual report was searched; protocol-author does not search sources in T1.10.

## Options considered

Quantity: book margin at list, or realised margin. Policy: naive, T2.8's base-stock policy, or H* at attempt 0. Row: 4451, 452311, or both. Threshold: none, or a band. Action: change P30 by rule, a deviation decision, or a fixed sentence.

## Decision

RGM = sum(revenue - cogs - spoilage_cost) / sum(revenue) over heuristic attempt 0's 30 episodes in the Phase 2 pilot (protocol 10.1), from the episode fields of protocol 5.1; naive's and oracle's RGM printed beside it. Comparison set: the twelve values of rows 16 and 34, so in line when 0.214 <= RGM <= 0.277. The action is one of three fixed sentences (protocol 13.5: inside, above, below); no parameter changes for this reason, and a proposal to change one because of it is a deviation that states the check's result was known. If, before T2.4's first run that reads M5 sales, calibration-analyst records a verified ref giving the M5 retailer's own reported gross profit rate for fiscal years in 2011 to 2016, a decision before that run adds those values to the set; nothing is added later.

## Why

The Census figure is after markdowns and shrink, so its counterpart is the realised margin of a policy that marks down and writes off. H* at attempt 0 is the registered policy nearest store practice (base-stock with expiry-triggered markdowns), fixed by hash before any scoring (4.2), and it runs in the pilot anyway; naive never marks down and replaces every write-off, so it overstates realised margin by the markdown rate; T2.8's base-stock policy is not defined in the protocol. Both rows: the store sells Foods only; the supercenter row covers whole stores with general merchandise and the grocery row food stores, so neither matches and the pair brackets it. A rule that moved P30 on this check would feed price-response output into the band, which step 0 forbids, so only the wording may follow; fixing the wording now closes the path.

## How we would know it was wrong

The sentence is used to justify changing P30, P27 or another pricing value; or a verified source gives a US grocer's Foods-only realised gross margin for 2011-2016 outside 21.4 to 27.7 percent, so the bracket misdescribes the counterpart.

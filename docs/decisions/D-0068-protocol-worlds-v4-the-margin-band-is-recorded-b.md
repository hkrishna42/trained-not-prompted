# D-0068: Protocol worlds v4: the margin band is recorded before any elasticity estimate and a later change is a deviation; elasticity results split three ways by source and required beside every pricing claim; the spread label's meaning under s_d > 0 and s_d = 0

- Date: 2026-12-23T03:26:57Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0067

## Context

env_spec T1.6 round 3 (D-0065, supersedes D-0052), items R1 to R6 for protocol v1.2: the lever against corners is narrowing the draw limits; the band P30 that classifies elasticity sources must be fixed before the first run that computes an estimate (env_spec 5.2 step 0), checked at G2, and kept off section 12's not-a-deviation list; split by source three ways (data, weak, edge) and require it for pricing claims; report source counts, s_max and the spec's three fixed sentences; say what the spread label means with and without the department component; cite D-0065 and spec 5.2 step 4.

## Options considered

Band order: a task dependency only vs a protocol rule plus a G2 audit. Source split: two ways (v1.2 draft) vs three ways. Pricing claims: split reported as secondary vs required beside each claim.

## Decision

Everything in D-0067 stands, plus the following. 3.5 and 10.1: P30 is recorded, by T2.5's decision on verified sources or as 'G1 default', before the first registered run that computes any elasticity estimate; the integrity-auditor checks the order at G2; the lead enforces it at dispatch. Section 12: P30 is explicitly not on the list of values that are not deviations, and any later change is a deviation, reported against the counts and the 50% result at the pre-registered band. 3.5: narrowing the draw limits is the only lever against corners; the elasticity draw is cited as env_spec 5.2 step 4; the spread label's meaning is stated for s_d > 0 (department-level misestimates) and for s_d = 0 (a narrow range, nearly every elasticity level outside), and the paper says which case held. S10 is split three ways (data, weak, edge) and is required beside every claim about pricing: any sentence attributing an advantage to prices, every elasticity-family result, S8 and the price-plausibility label. 13.1 reports counts by source and shelf-life class at the pre-registered band and under every specification, s_max, and env_spec 5.2's three fixed sentences, the third beside the truncated-mass figure.

## Why

A band chosen after estimates exist would let the share of 'data' SKUs be tuned; recording it first closes that forking path, and an audit makes it checkable. Weak SKUs are drawn at an imprecise estimate and edge SKUs carry no uncertainty at all, so a pricing result can differ across the three; a claim that holds for one source only must say so.

## How we would know it was wrong

The G2 audit finds an elasticity run before the band record; or most SKUs turn out weak or edge, so the three-way split leaves too few data SKUs to say anything (then the paper uses the spec's second fixed sentence).

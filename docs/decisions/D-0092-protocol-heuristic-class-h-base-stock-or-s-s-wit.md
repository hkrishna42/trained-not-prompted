# D-0092: Protocol heuristic: class H*, base-stock or (s,S) with expiry-triggered markdowns (Fadda et al. 2024 adapted); per-SKU values by formula from observed fields, at most 15 shared parameters tuned; H2's prior restated matched on information

- Date: 2026-12-23T04:41:23Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

G1 r1, prof-advisor B1: 4.1's class (base-stock or (s,S) plus an unspecified price rule) might omit the age- or inventory-triggered discount that the classical joint pricing-and-inventory literature for perishables finds best, so H2 could test PPO against a weak baseline. literature-scout's survey (related_work RQ1, 'Classical OR on the per-SKU problem'; G1-round1-related-work.md) gives class H*, Fadda et al.'s BStr adapted to one price per SKU per day, with two caveats: FIFO and one price per SKU weaken markdowns here (env_spec L7), and per-SKU tuning exceeds 30 attempts. prof-or m1 listed practitioner elements. prof-advisor B2 and the coordinator: the H2 prior must be restated matched on information.

## Options considered

Keep v1.3's class; name H* with per-SKU parameters tuned per SKU (beyond 30 attempts, and test-world SKUs differ); name H* with per-SKU values set by formula and a few shared parameters tuned; run a per-SKU inner search inside E.

## Decision

Class H*, in protocol 4.10. Formula-set per SKU each day from observed fields: censoring-aware demand rate and spread (sold-out days dropped, spread floored at the Poisson value), optional weekday factors, env_spec 7.1's critical ratio from book values, order-up-to S = lead-time demand + m_S[c] z(CR) sigma, capped for perishables at m_cap times expected sales over lead time plus shelf life, reorder gap q = m_Q min(EOQ, demand over shelf life), whole-case orders when IP <= S - q, expiry bands E(k) against thresholds m_psi mu k with depths D_k, an optional overstock trigger, base price list + b. Tuned: theta, at most 15 shared values (m_S per shelf-life class, m_cap, m_Q, K, D_1..D_K, m_psi, m_O and D_O, b, weekday, w) inside stated ranges, with attempt-0 values fixed now. An attempt changes only theta and may search several theta on train worlds within E. The formulas are the class; changing one after attempt 0 is a deviation. Age-aware withdrawal is out because env_spec 6 has no such action. The paper calls it 'a tuned base-stock heuristic with expiry-triggered markdowns (after Fadda et al. 2024)' and claims neither it nor joint pricing and ordering as new. H2's prior: blind RL about 58-64 against blind heuristics 56-61 and informed RL 73-75 against informed heuristics 70-72 in gym-invmgmt, MSSP-I (95) the oracle analogue, field DRL beats incumbents, classical base-stock with a list price or threshold discount near-optimal; a tuned H* could tie or beat ppo. T3.1's text to be amended under Q-024; until then the protocol governs (D-0081).

## Why

H* is the strongest simple class the literature supports for this per-SKU problem, so H2 no longer risks a weak-by-construction comparator. Setting per-SKU values by formula is the only form that transfers to a test world's new SKUs and that 30 attempts can tune, which keeps the matched budgets true.

## How we would know it was wrong

prof-or judges the class or a formula missing a standard element; or the attempt-0 formulas prove so poor on train worlds that 30 attempts of theta cannot reach a sensible policy (then the formula is fixed by amendment before attempt 1, and the paper says so); or the kept theta sets every D to 0 (then the paper reports that markdowns did not pay in this store, as L7 anticipates).

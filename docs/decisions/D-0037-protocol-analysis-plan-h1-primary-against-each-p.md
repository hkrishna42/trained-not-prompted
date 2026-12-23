# D-0037: Protocol analysis plan: H1 primary against each prompted model; H2 two-sided with a stated falsifier; delta 0.05; Bonferroni within families; stratified bootstrap decides; title trigger

- Date: 2026-12-23T02:30:01Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Draft v0 named H1 (PPO minus 'the best prompted model') primary, gave H2 no falsifier, left multiplicity uncorrected and bootstrap at 10,000. docs/related_work.md sec. 5: 'LLMs lose to rules' is established; the trained arm may lose to tuned heuristics; the paper rests on RQ3 and the RL arm of RQ1.

## Options considered

(a) keep H1 primary, made an intersection-union test over every prompted model; H2 confirmatory with Bonferroni k=2; (b) make PPO vs tuned classical (H2) the primary; (c) one composite primary (PPO beats every prompted model and every classical arm); multiplicity: none / Bonferroni within each hypothesis family / across all; inference: stratified (seeds within world) vs two-level bootstrap

## Decision

(a). Primary metric NS (oracle-normalised), aggregated by IQM (scipy trim_mean 0.25). Confirmatory families H1 (IUT, 95%), H2 (k=2), H3 (k=2 or 3), H4 (k=9), H5 (k=2), Bonferroni-adjusted percentile intervals within each family, none across. B=20,000, numpy default_rng(20261223). Stratified bootstrap (seeds within world, PPO training seeds resampled) decides; a sentence generalising beyond the test worlds needs the two-level interval to agree. delta=0.05 NS for 'practically equivalent'. Title kept only if H1 holds and no classical arm is established ahead of PPO. docs/RESEARCH_PROTOCOL.md sections 1, 7, 13.

## Why

Picking the best LLM after test is a forking path; the IUT is the same claim with no choice. (b) and (c) are framing changes for prof-advisor and Hari at T1.7, which can still adopt them before the freeze; this choice keeps PLAN.md's primary. Bonferroni within families is simple, interval-based and conservative; across-family correction would mix separate questions. 20,000 resamples put about 56 resamples beyond the 0.28th percentile that k=9 needs.

## How we would know it was wrong

T1.7 or G1 reviewers make H2 primary; or the bootstrap Monte Carlo error at the adjusted percentiles (rerun with another seed) moves any classification; or delta=0.05 is judged by prof-or to be far from what a retailer would act on.

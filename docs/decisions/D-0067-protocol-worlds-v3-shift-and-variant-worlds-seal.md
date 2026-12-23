# D-0067: Protocol worlds v3: shift and variant worlds sealed by loader refusal, freeze and a ledger audit until Hari extends C14; the date makes test worlds identifiable as later; elasticity draws for data SKUs only; source counts reported

- Date: 2026-12-23T03:21:45Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0058

## Context

T1.5 r2, prof-rl major: C14 flags non-official runs only for --worlds test, so a non-official run on a shift world passes ./h check; storing shift configurations under the test-worlds freeze cannot change that, because C14 reads the declared world family. prof-rl: the observable date identifies test windows as later than train and dev. env_spec T1.6 r2 items Q1 (r for data SKUs only, truncated draw), Q3 (rival explanation for edge-clipped elasticities), Q6 (P11/P27 counts), Q9 (variant field); N2 answered as spec 12.1.

## Options considered

Seal: ask for a harness change only; protocol controls only; both. Date: hide it (rejected in D-0053) vs state it and audit.

## Decision

Everything in D-0058 stands, plus the following. The protocol says the harness does not enforce the shift seal, and that closing it needs C14 to treat shift like test, a harness change that is Hari's (the lead asks him before G2). Until then: the loader refuses shift and variant worlds outside official runs (env_spec 16 item 16, tested in T2.2); their configurations are under the test-worlds freeze (C6); and the integrity-auditor lists every non-official run with worlds = shift, and every non-official run whose config hash matches a sealed configuration, before T6.1 and before G6. Both lists must be empty, the paper reports the counts, and a non-empty list is a deviation. 11.2 says the date shows a test window is later than train and dev; using the date as a demand feature is allowed, using it as a split marker is not; T3.9 compares behaviour across years at the same dates. 3.5: r applies to data SKUs only, and edge SKUs have r = 1; the truncated mass is reported as the share of uncertainty left out; narrowing the limits is the lever for corners. 11.2 adds the edge-clipping rival, checked by S10 (comparisons split by elasticity source, from per-SKU reward terms). 13.1 reports P11/P27 counts by class and the seal audit counts. 5.1 adds the variant field.

## Why

An enforced seal belongs in the harness, and only Hari changes it; the three protocol controls cover the gap without pretending to be enforcement. The date cannot be hidden without distorting demand, so its consequence is stated and audited.

## How we would know it was wrong

The audit finds a non-official shift run; or Hari declines the harness change and the audit is judged insufficient by the integrity-auditor.

# D-0162: H3 is reported as a replication of Shen's question, not of his conditions: a different business, a weaker practice signal and a harder transfer. Its null reading names the practice conditions first, then the transfer, then the business, all exploratory; the replication paragraph prints or names the rows of docs/H3_practice_feedback_comparison.md (prof-advisor M-B, G1 r6)

- Date: 2026-12-24T04:06:22Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

literature-scout's memo docs/H3_practice_feedback_comparison.md (671fd91; refs seq 796 to 803) tabulates what each practising agent saw. In shen2026vendingprograms the practising agent is a stronger author with coding tools, which gets dozens of scored runs on fixed seeds of one business, can experiment, and freezes the best candidate. Ours (9.7) is one reflection call of the same model, after six one-shot summaries from six different dev stores, with no score, no experiment and no keep rule. Shen tests on seeds of the same business, and we test on held-out stores and windows. The memo concludes that H3 replicates Shen's question under a weaker practice signal and a harder transfer, not his conditions. Protocol H3 says 'H3 replicates that in a different business' and names the change of business first. D-0072 (the lead's; RQ2 reported as a replication) still awaits Hari's acceptance.

## Options considered

(a) qualify H3's replication wording and reorder its candidate reasons to match the memo; (b) keep the wording and put the memo into the paper only; (c) change 9.7 to bring the practice signal closer to Shen's (scored runs on fixed seeds, selection among candidates)

## Decision

(a). H3 says it replicates Shen's question, not his conditions. Its contrast names three exploratory candidate reasons, in this order: the practice conditions (the memo's rows), the harder transfer (held-out stores against held-out seeds of one business), and the change of business. The replication paragraph shows the memo's table, or names its rows. No test, alpha, arm or 9.7 rule changes.

## Why

(b) would freeze a sentence that the lab's own source comparison contradicts. (c) would redesign the practice arm at G1: Shen-style selection among candidates on fixed seeds needs repeated scored episodes on the same dev worlds, which is a keep rule with a score, and D-0149 rejected that because the score is oracle-based. It would also spend the language-model budget. (a) states plainly what the comparison is, before any data.

## How we would know it was wrong

The paper calls H3 a replication of Shen's setting or conditions, or names the change of business as the main reason for a contrast with Shen.

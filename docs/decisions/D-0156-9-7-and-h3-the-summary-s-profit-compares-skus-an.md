# D-0156: 9.7 and H3: the summary's profit compares SKUs and cost terms within an episode, not playbooks across practice episodes on different stores; H3's null reading names the summary design as a second exploratory candidate reason; the count of SKU labels in the frozen playbook is reported beside C3.1; the integrity-auditor reads the frozen playbook against 9.2's list at its freeze. D-0149's choice stands; its reason is corrected (prof-stats G1 r5 M2, m6; prof-advisor G1 r5 m1; prof-rl G1 r5 minor)

- Date: 2026-12-24T03:35:37Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats r5 M2: 9.7's 'Why profit' bullet (from D-0149's Why) says a reflection without an outcome measure cannot tell a better playbook from a worse one. Episode e and e+1 run on different dev worlds, which are different stores, so a change in book profit between consecutive summaries confounds the playbook with the store; profit compares playbooks only through NS, which option (c) gave and D-0149 rejected for sound reasons. H3's fixed rule names only the change of business as a candidate reason for a contrast with Shen. prof-advisor m1 and prof-stats m6: the summary's per-SKU units_sold, soldout_share, price_multiplier and profit from dev worlds can be carried into test worlds through stable SKU labels; that is observed information, not leakage, but C3.1 cannot separate strategy from remembered item facts. prof-rl minor: D-0149's wrong-if names a frozen playbook stating an episode length, a window date or an identity, and no duty-map row owns that check.

## Options considered

(a) correct the bullet, add the second candidate reason, register the SKU-label count and the freeze-time read, keep the summary's design; (b) change the design to give the reflection a cross-store comparison (NS per practice episode, D-0149's option (c)); (c) leave the bullet and the H3 sentence as they are

## Decision

(a). 9.7's bullet says what profit allows within one episode and not across episodes. H3's contrast sentence names two candidate reasons, both exploratory: the change of business, and, for C3.1, the summary's design. H3 says C3.1 cannot separate a better strategy from remembered dev-world item facts, and the paper reports beside C3.1 the number of distinct labels S01 to S50 the frozen playbook names, counted at the freeze. 10.10's T6.0 row: at arm:llm-A-practice's freeze the integrity-auditor reads the frozen playbook against 9.2's prohibited content and records the label count; T4.5's row points to it.

## Why

(b) brings back D-0149's rejected option: it needs naive and oracle runs on the six practice pairs and puts a number computed from the dev worlds' true parameters into the reflection, so it trades a stated limitation for a leak. (c) leaves a sentence that claims a comparison the summary cannot support, and a null reading that blames the business when the design may be the cause. (a) changes no design, field, test or alpha; it makes the null reading complete and gives readers the one descriptive number that bears on item memory. The checker is not the playbook's author (T4.5 is llm-engineer's).

## How we would know it was wrong

The paper presents a C3.1 null as evidence about the business alone; or the SKU-label count or the freeze-time read is missing at the llm-A-practice freeze; or a reviewer shows a summary field that compares playbooks across stores.

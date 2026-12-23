# Response to the G1 review, round 1 (index)

All five reviewers say revise. This file says where each finding goes. The answers are in the authors'
own files:

- `docs/review_responses/G1-round1-protocol.md`: protocol-author, protocol v1.4.
- `docs/review_responses/G1-round1-spec.md`: sim-engineer, the env spec.
- `docs/review_responses/G1-round1-related-work.md`: literature-scout, `docs/related_work.md`.

The lead's own answers are below.

## Blocking findings and who answers them

| Reviewer | Finding | Owner | Lead's answer or route |
|---|---|---|---|
| prof-or B1 | The predict-then-optimise arm is certainty-equivalent, with no safety stock | protocol-author (§4.1) | In v1.4. T3.2's text is covered by D-0081 and Q-024 |
| prof-stats B1 | The task list breaks the protocol's order (T3.8 after T3.7; T3.8's test; tuning before the pilot; T3.5's "seed rule") | lead | D-0081: the protocol governs where a task's text differs. New task T3.7a freezes the analysis code before T3.7. The order is enforced at dispatch. Q-024 asks Hari for `./h task amend` |
| prof-rl B1 | An official run declared on dev worlds could evaluate on test worlds | sim-engineer (loader, T2.2 test), protocol-author (audit) | Both sides are in this round |
| prof-rl B2 | Uncapped dev-world scoring before attempt 0 | protocol-author (§4.2) | In v1.4 |
| prof-advisor B1 | The joint pricing-and-inventory perishable literature is missing; the heuristic class may be weak | literature-scout, then protocol-author | The survey comes first. Its heuristic class goes to protocol-author for §4.1 |
| prof-advisor B2 | The gym-invmgmt prior was misread (and StoreBench's model is a language model, not PPO) | literature-scout (related work), protocol-author, lead | D-0079 restates D-0071 with the reasoning corrected. The G1 package's weakness 3 is corrected in round 2's package. The misreading was also in prof-advisor's own T1.2 review and T1.7 memo (seq 410), which that report records |
| integrity-auditor B1 | T0.7, T0.8 and T0.9 are open; T0.8 (the SSH-key signature) was Hari's condition before G1 | Hari | G1 cannot pass until Hari completes T0.8 and answers Q-011 (T0.7) and T0.9. The lead does not route around this |
| integrity-auditor B2 | The freeze cannot come before Hari signs (T1.9 needs G1); configs/protocol does not exist | lead | D-0080: Hari signs a named commit; T1.9 freezes exactly that commit right after; the auditor checks an empty diff. configs/protocol is not created. T1.9's text goes under Q-024 |

## Majors with lead-side answers

- **integrity-auditor M1 and prof-or M2 (pilot timing).** D-0081: T3.3a runs after T2.12 (the
  simulator freeze) and before T3.5 and T3.6, enforced at dispatch.
- **integrity-auditor M2 (Hari's acceptance).** D-0071, restated as D-0079, and D-0072 are flagged
  needs-hari. Hari accepts or overrules them with the new signature once T0.8 lands.
- **prof-advisor M3 (Q-020 open).** It is open with Hari. D-0026 holds meanwhile, and the T1.7 memo's
  advice on Q-020 is in a lead note for him.

## What Hari must do before he can sign G1

- T0.8 (passphrase-protected SSH-key signatures), Q-011 (T0.7) and T0.9.
- Q-020 (M5) and Q-021 (title).
- Accept or overrule D-0079 and D-0072.
- The models for the prompted arms.
- Q-019, Q-022, Q-023 and Q-024.

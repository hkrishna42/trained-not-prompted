<!-- task:T1.11 | reviewer: prof-stats | verdict: pass | 2026-12-25T14:21:17Z | S-0445 -->
## Evidence checked
Scope: the 22 drafted items of the amendment draft at e8abf18 (docs/review_responses/T1.11-amendment-1-draft.md), round 2. B2 and D5 are stubs and are not covered by this verdict.

Read in full: the draft, the round 2 package, docs/review_responses/T1.11-round1.md, D-0289, and my own round 1 report. Read in the scratch copies with every block applied (t111-amended/protocol.md and env_spec.md): protocol 1 (H4), 4.1, 5.1, 5.4, 7.1, 7.5, 8.4 to 8.6, 8.8, 9.4, 10.4, 10.5, 10.8, 13.5, and the diff of env_spec against the current document. The rest of the copies was searched, not read. Events 2440 (integrity-auditor) and 2442 (prof-or) were read because the draft takes its text from them.

Run by me, read-only:
- ./h check: 16 lines PASS, none other. git diff --stat be73a69 HEAD on docs/RESEARCH_PROTOCOL.md and docs/env_spec.md: empty, so nothing has entered the signed documents.
- Recomputed from results/R-20261225-113544-67ea15/checks.jsonl, section lead_time, d_L = 0, 50 SKUs: D = 9,533; share of D on SKUs where naive lost money 0.643 (five SKUs: 0, 10, 20, 21, 22); naive's losses alone 0.496 of D. The 0.643 agrees with the figure A4 rests on.
- tools/harness.py: run kinds are smoke, dev, tune, official, analysis. There is no kind for a reproduction. Test worlds are refused to every kind but official and analysis, and protocol 4.1's loader admits official only.
- experiments/evaluate.py lines 280 to 297: official trajectories hold price, order, sales, lost, spoiled and end stock per SKU-day, for every arm, so profit by SKU can be rebuilt for ppo and pto with the world's costs.
- A search of the draft, the answers, the package and D-0289 for 10.8, T3.10 and reproduction: none of them says how a reproduction run is counted under 7.1.

Not checked: I ran no simulation, no test and not the quote script (128 of 128 is the author's report). Items read lightly, for clashes with the statistics only: B1 (class H* itself), B4, B5, C1, C3, C7, D1 to D3, and env_spec 14.2's reply form. While listing docs/reviews I saw that a round 2 report by prof-rl exists. I did not open it.

## Findings
Round 1 findings: all three blocking findings and all eight majors are met by the text.
- A1: one rejection is no longer worded as a disagreement between scales; both tests must reject; the intersection-union argument is right, and k and alpha do not change; one set of pairs serves the curve, the slopes, the outermost level and the bootstrap.
- A2: the profit scales are limited to tests against zero and slopes, since delta is in NS units; "a conclusion that differs" is defined; the ceiling is compared across levels only on the fixed SKU set.
- A3: a test against zero is stated unchanged only for a common factor, and otherwise as able to move either way. That is correct.
- A5: the unsupported lean is gone and the disclosure stays.
- A6: the interval and the unit are named. C4 and C5 no longer contradict each other, and an attempt can be read from the recorded command and the episode file.
- D-0289's settlements meet my findings. Nothing needs to go to prof-advisor from me.

Remaining points. None holds up an item. Each can be fixed at the merge with the words given.
- [major] C5.1 against 10.8 (T3.10). The analysis reads every official run in the ledger, and accepts only notes that begin RETRY 10.4, REPLAY 10.5 or REPLAY 9.4. T3.10 reruns a sample of finished official runs, and the loader makes those reruns official. If they are recorded in this ledger, each is an unnoted further attempt and stop 1 fires on every one; 10.4 also says that a run that finished is never rerun. If they are recorded only in the clean clone's ledger, the analysis cannot see them, and nothing says so. The fault is loud and cannot change a number, so I do not call it blocking. Add to 7.1, after the list of notes: "A reproduction run under 10.8 is not an attempt and is never used as a result. Its note, made before it starts, begins REPRODUCTION 10.8 and names the run it repeats, which must be in the sample that 10.8's seed draws. The analysis lists these runs apart. A run so noted that is not in the sample is an attempt." And in 10.4 replace "A run that finished is never rerun" by "Outside 10.8's sample and the replays above, a run that finished is never rerun".
- [minor] C5.1, stop 9. An official run that trains an arm would trip it. The protocol does not fix the kind of the final training runs. Replace "an official run whose command is not" by "an official run on test, shift or variant worlds whose command is not".
- [minor] D4.3. It gives by_sku.jsonl as the source for figures by SKU, but ppo and pto do not write it, and S10 and S14 need theirs. 5.1 also says trajectories serve the audits and the failure taxonomy only. Add to the last bullet of 5.1: "For S10, S12 and S14 it also reads the official trajectories, from which each arm's profit by SKU is rebuilt with the world's true costs. The rebuilt values must add up to the episode's profit." In the trajectory bullet, "not the confirmatory analysis" becomes "and S10, S12 and S14, not the confirmatory tests".
- [minor] C4.3. "Identical" leaves out a file the analysis reads. After "every array of the trajectory file" add "and, where the arm writes it, every value of by_sku.jsonl except run_id".
- [minor] A2.1. On a profit scale H4 has one slope test, while H4a needs two to reject. "The classification differs" is then not defined. Add: "For H4, the one slope test on a profit scale is compared with H4a's classification: declines, rises, or neither."
- [minor] A5.5b and A5.7c state as certain what was not measured, while 8.6 says "may". In H4, "therefore partly reflects how the two targets were set" becomes "may therefore partly reflect how the two targets were set". In S4, "so a decline here is partly built into the design" becomes "so part of a decline here may be built into the design".

My rows in the draft's round 2 table: 4 (A5.7c) accept with the wording above; 7 (A5.7) accept; 8 (C4.5) accept; 9 (A4.1) accept.

By item: A1, A3, A4, A6, A7 accept as written. A2, A5, C4, C5, D4 accept with the named change. The other drafted items: no objection from the statistics, at the depth stated above.

## Questions
1. Will T3.10's reruns be recorded in this ledger or only in the clean clone's? The words above work for the first. If it is the second, say so in 10.8 and have the auditor copy the clone's run IDs into a note here. An answer in writing before the merge is enough.

## Verdict
pass, for the 22 drafted items and not for B2 or D5. The round 1 blocking findings were errors in what the text claimed about its own tests and in rules that contradicted each other, and both are repaired. The one major point left is a missing sentence about reproduction runs. It would stop the analysis by mistake and could not let a wrong number through, so it can go in at the merge. This pass assumes that the major is taken with the words above or answered in writing, and that any other change to the wording of A1 to A7, C4 or C5 comes back to me. It is not permission to enter anything in the documents before Hari has signed G1 and approved the items reserved to him.

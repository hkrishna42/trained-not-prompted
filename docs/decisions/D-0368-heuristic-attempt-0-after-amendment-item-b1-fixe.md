# D-0368: heuristic attempt 0 after amendment item B1, fixed by hash: experiments/arms/heuristic.py sha256 53b56218697719ce9df558a08c36fa0360813f714c4114558c60a3719482fb12

- Date: 2026-12-28T05:46:57Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0254

## Context

Protocol 4.2 fixes attempt 0 by the SHA-256 of its committed file, recorded before the arm's first dev-world run that writes a score (the pilot, T3.3a). D-0254 recorded 79144994711c2ba9e7e0738b9287cffcca471ea64de80f5eb8c4bdb63d1db24f for the class as 4.10 then stood. Amendment items B1 and A7 (docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad) replace that class by D-0268's, and say in H4 what its fixed book elasticity can do to a result. Hari approved both in ledger event 3465, without exception. After round 2 of T3.1's review prof-or asked for no change to the class (event 2213). The file is at c065f84 on branch worktree-agent-a6d9a4c787b7284b6, unchanged since 74e111f, and the lead merges that branch together with the amended text. The arm has played no train, dev, test or shift world: none exists yet, and all its registered runs so far are of kind smoke. Round 3 of T3.1's review follows the runs from main.

## Options considered

(a) Record the arm's file alone. (b) The arm's file and experiments/arms/basestock.py, as D-0254 did. (c) Both, and experiments/tests/plain_hstar.py, which B1 asks for because the count of e_c reads it. When: after the merge, or now, so that the runs from main can carry this decision.

## Decision

(c), now. ATTEMPT 0 is experiments/arms/heuristic.py with sha256 53b56218697719ce9df558a08c36fa0360813f714c4114558c60a3719482fb12. It holds theta = 4.10's last column after B1: dz (0, 0, 0), m_cap 1, m_Q 0 for perishables and 1 for non-perishables, D (2, 1, 0), m_psi 1, m_O and D_O off, b 0, weekday on, w = H. It imports critical_ratio, the normal quantile, the list index and the 7-day minimum from experiments/arms/basestock.py, sha256 2e6a908102b033418a8099ae776e9dbf86cf02a797858ec774f1fc003db49b1c, and the longest book life of the short class from storegym.assign, which belongs to the simulator. A tuning attempt changes only THETA. The freeze arm:heuristic (T3.6) names both arm files.

D-0268 and D-0273 stand. A7's bullet rests on D-0268 and is recorded by this decision too. D-0273'S CONDITION BINDS THIS HASH: after T2.4, once T2.6's train and dev nominal worlds exist and before attempt 0 plays a dev world, calibration-analyst or run-operator, not the tuning author, makes a registered run of experiments/tests/dispersion_t31.py on those worlds. It plays no episode. If in either perishable class the share of SKUs bought at a loss because the count is Poisson is above 10%, or the median long-run reading (SKUs at 1 a day or more, on a shelf that sells out on at most 20% of days) is below 0.80, attempt 0 waits for a new decision that prof-or reviews. The share of SKUs reading under 0.80 is printed beside the median. With fewer than 20 SKUs in a class the counts are reported and prof-or rules. No world's true or fitted value may enter the arm, and the author receives only the figures. If neither limit fires, the count stays and the figures are written beside the class's limits in 4.10.

THE SECOND VERSION of the class is experiments/tests/plain_hstar.py with sha256 5976a88038b966b6c53c36c70feca9732e583fe8af905b95421993965f064036. The count of e_c (10.1, block B1.9) uses the file with that hash, and a later change to it needs a decision. B1 asks for the hash of the file as T3.1's review passed it. That review has not passed yet. This is the file that prof-or and the integrity-auditor read at d5ac461 for T1.11's round 5 (events 2802 and 2805), and it has not changed since. If round 3 changes it, a new decision records the new hash before e_c is counted.

D-0300 stands on how the runner reads unstocked_sku_days_by_class, as event 2792 corrects it. Two of its sentences give way to prof-or's words in event 2769: that 13.5's clause goes if T3.1's test fails, and that T3.3a checks the clause only where a department is small. What e_c counts, and what is printed with it and without it, follow T1.11's round 5: docs/reviews/task-T1.11__prof-stats__r5.md, event 2802 for 13.5's example, and event 2805 for the replay, which 10.4 then allows (C4.3).

## Why

The protocol's hash is of the arm's one editable file. The second hash closes the gap that part of H* lives in basestock.py. The third fixes the file that decides what e_c is before anyone has counted it. D-0273 requires this decision to cite it, so that nobody reads the hash as leave to play dev worlds before the check. The hashes are of committed files that the merge does not change, so the decision can stand before it.

## How we would know it was wrong

The SHA-256 of heuristic.py or basestock.py on main differs from these values when attempt 0 first plays a dev world, or that of plain_hstar.py when e_c is counted, and no later decision records it. Or a run of heuristic on a dev world is registered before D-0273's check. Or the reason in 13.5's clause is printed for a class before its e_c is counted. Or a replayed row differs from attempt 0's, or the two versions of the class differ on any SKU-day. Or e_c is more than half of a class's unstocked SKU-days, so that the case rule is not the usual reason. Or B1's text changes the correction that A7's bullet describes. Or D-0268's or D-0273's own conditions are met.

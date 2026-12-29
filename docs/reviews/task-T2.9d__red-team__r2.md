<!-- task:T2.9d | reviewer: red-team | verdict: pass | 2026-12-29T18:14:02Z | S-0445 -->
**My own part in this work.** I did not write these programs or their tests. The first set of end-games, N1 to N3, the milder stock-up, the 54 policies and the search are mine (T2.9a), and so is the prototype of the capacity and demand checks (round 1, plant2.py). The three faults now planted in test_t29d_attack.py are my code. So I am no independent judge of whether the end-games are the right ones, nor of the idea behind the two checks. I judged whether the programs carry them out.

All figures are scratch, on made-up stores, and none may reach the paper. No world file was opened. I did not open the task's tracker entry or prof-stats's report of this round.

## Evidence checked
**Read:** the package; docs/review_responses/T2.9d-round1.md; section 12 of T2.9d-expected.md; D-0584; the brief of T2.9; the whole diff of endgame.py and attack.py, of the attack tests and of breaks_t29d.py, and the new tests of the input runs; storegym's reset() and step(); refmodel.demand_table, lifts and quantile; the ledger records of R-20261229-170130-6977a2 and R-20261229-164936-2c9e2d.

**The order of work.** The tests were committed first (ccb5a93a), then the programs (df3b0edd, 784bfe71). git diff from 784bfe71 to the present checkout is empty for src/storegym, naive.py, oracle.py, refdp.py, refmodel.py, evaluate.py, uv.lock and tests/redteam. No line of an end-game, a probe policy or a policy of attack changed since round 1, so my comparison of round 1 (408 pairs of episodes and 94 policies, none different) still stands. I did not repeat it.

**Runs.** R-20261229-170130-6977a2: 187 passed. R-20261229-171502-d7c6c0: 179 lines "noticed", and the unchanged copy passes all 63 selections.

**Tried by me,** in /private/tmp/claude-501/s/266707906230/scratchpad/red-team-T2.9d-r2, on a git archive of main at d06f6df3:
1. plant3.py: faults in a copy of env.py, against the 54 policies and a search of 25, on one store.

   | Planted | Named by attack, episodes |
   |---|---|
   | nothing | nothing |
   | half the elasticity above list (round 1, not planted by the author) | demand 50, bound 12 |
   | goods keep one day longer (round 1, not planted by the author) | shelf life 96 |
   | yesterday's shock in place of today's | demand 105 |
   | one unit more demand, on the last day only | demand 105 |
   | one case beyond the room | room 90 |
   | half of what is too old stays | shelf life 90 |
   | the room ignores what is on its way | nothing at a lead time of 1, where nothing is on its way in the morning; room 90 on a store with lead times of 2 and 3 |
   | capacity itself twice as large | nothing |
   | shocks lifted at reset | nothing, as the page says |

2. false.py: no false alarm. 12 stores of 50 SKUs with dispersion from 0.01 to 1e6, zero shares up to 0.9, elasticities from -0.1 to -12.6 and demand up to 64,537 units a day; 84 episodes, none with an alarm.
3. closure.py: naive.py and oracle.py load refdp.py and refmodel.py and nothing else of experiments/. The list PLAYED is complete for the lab's own files.
4. The real ledger records have the fields that unfit() asks for (status, mock, kind, dirty, commit), and the stopped run stands there as failed.
5. 61 of the tests on the archive: passed. Among them the hand cases, the input runs, few pairs, figures that are no number, the room, and the comparison with my code on random mornings.

**Round 1's findings**
- [major] demand and room: closed. Both checks are in, right at every lead time, and find what I planted.
- [minor] D from any run: closed for the simulator and the two arms. The rest is the first finding below.
- [minor] findings written only at the end: closed. Each kind is printed when it is first found.
- [minor] information leaks: closed by the brief's section 6.

## Findings
- [minor] The comparison that the brief gives me by hand between steps 2 and 3 should name uv.lock beside experiments/evaluate.py. D comes from the oracle's planner and scipy's quantiles, and neither the program nor the brief compares the package versions of the two steps. The brief asks for an environment from uv.lock at the start only. One more path in the same git diff is enough.
- [minor] The page and the brief say that a fault in the shocks is not seen. The same holds for the capacity: attack takes it from the simulator's first morning. With capacity twice as large it found nothing. tests/sim/test_stock.py (test_initial_state) works the capacity out by itself on random made-up worlds, so the rule is held elsewhere. The sentence on what "found nothing" means should name the capacity beside the shocks.
- [minor] A kind of fault can show one episode more than `episodes` in result.json (105 of 104 above), since naive's episode counts in the one and not in the other. A half sentence in the output or the report avoids a puzzled reader.

**The lead's question: is the rule enough for evaluate.py?** Yes, with uv.lock added. The program need not refuse. The check is one exact git diff between two commits that are both on record, it is made once, and I make it myself. It has to be made and noted before step 3 is started, not after its verdict is known; the brief says only that it stands in the note. If the diff is not empty, step 2 is played again, as for the other five paths. D-0584's reason against a refusal holds: other tasks still change the runner's parts for model arms.

**Not checked:** the statistics of the new figure by world beyond its hand case (prof-stats has them); the 179 planted faults one by one; the timing; a whole probe on 30 pairs with real D; the end-games against my code once more over whole episodes.

## Questions
None that must be answered before this pass.

## Verdict
pass. The major finding of round 1 is closed by code that finds my faults, those that the author did not plant included, and that raises no alarm on sound code at the ends of the parameter range. The probe can no longer take D from a failed, mock or uncommitted run or from another simulator. What is left are three sentences for the brief, the page or the report, and none of them can change the gate's verdict if the comparison by hand is made before step 3.

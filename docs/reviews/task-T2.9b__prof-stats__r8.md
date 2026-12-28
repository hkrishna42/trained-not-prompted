<!-- task:T2.9b | reviewer: prof-stats | verdict: revise | 2026-12-28T10:28:05Z | S-0445 -->
## Evidence checked
- Text judged: `docs/review_responses/T2.9b-supplement.md` at 930caa020f8dd83a1db7eb246bd4366835e26e1a. Read: Round 8 of the package, the whole answers page `T2.9b-supplement-round4.md`, the whole diff from a187f263a463936411df7501fcc7ba0af067607d, D-0389, and the lead's rulings (event 3888).
- In place, in `t29b-sup7/after/protocol.md`: the changed points of 7.1 and 10.4, and 5.1. 8.6 on condition 1. `diff` with the placed protocol of round 7: it differs only where the changed blocks stand; env_spec is the same.
- `git diff --stat 930caa0` on the supplement and the protocol: empty, so main has the same text.
- `./h check`: every line PASS, C0 to C15, at 3,887 events.
- Every cell of the three tables held against the sentence that it names. The p-values below are exact sign-flip counts by hand on made-up differences; no world, score or sales value is behind them.
- While I looked up events on this task I saw that prof-rl had filed (event 3890, no verdict seen) and the first words of the integrity-auditor's note 3891, which say that its confirmation stands. I opened neither.
- Not checked: the package's hashes (the guard refuses the command to board members) and any code (none follows these rules yet). No test suite and no registered run was started.

## Findings
- [major] M1, Y5.1, the point on a run that is set aside, and the last sentence under table 1. For an arm that plays anew, take a finished episode whose record is whole but whose answers are gone. If somebody removed them, its old result still counts for the lowest and the highest NS. If the search shows another cause, such as a disk, the episode is only missing and "its pair only stays out". Then a result that is on file with its hash, and may have been read, leaves the analysis at no cost. Made-up case, H1, 12 pairs at 0.025: `ppo` is ahead by 0.10 on 10 pairs, behind by 0.10 on 1, and behind by 0.60 on the twelfth. H1 is refused, p = 1,828/4,096 = 0.45. A disk then loses the model's call log on the twelfth pair. The record is whole, but the pair is out, p = 12/2,048 = 0.006, and H1 holds. Nobody did anything wrong, and a known result is gone all the same. It works in either direction. D-0389 does not want a claim barred because a disk failed. Here it would be barred by the episode's own result, which was observed, and not by the disk. This is the one case that the tables leave out. Words in Z1.
- [minor] M2, Y5.1, the same point: "an official run that ended ok" also takes in the runs of 7.1's campaigns outside the test and shift worlds, training runs among them. For those, "its episodes are played again" says nothing of a training run, and 7.1 has its own rule on a second campaign. Words in Z2.
- [minor] M3, table 3, first column: it holds for the interval of a difference. The interval of a slope (S2, S4) has no arm in front; by the sentence "file 3" it needs every combination of low and high at each level. T3.7f's tests are written from the table, so it should say so. Words in Z3, for the answers page only.
- X1 to X6 are placed as I gave them, X4 with point 4's addition, which fits.
- prof-rl's words on slopes: I agree, and they are better than mine. The hardest case for a slope is low at one end of the curve and high at the other. My "one after the other, at every level" could be read as all low and then all high, which misses it.
- The seven points:
  - 1: right, and a real gap that I had missed. An own error on a pair where the arm leads even at its lowest result can cancel what the removed file takes away, so the removed file has to be tried alone too. For the title the extra way can only bar.
  - 2: right.
  - 3: right. The three printed sentences would have been untrue.
  - 4: right for the statistics, apart from M1 and M2. An episode played from file to its last day is no new draw. One missing file no longer costs a whole training seed.
  - 5: right. It keeps a value that somebody may have seen, and nobody types a number.
  - 6: right. The number of runs that could not be rerun is printed, so a loss after the draw stays visible.
  - 7: right.
- The tables: every cell follows from the sentence that it names, M3 apart. I looked hardest at the cells that say "nothing more" where both arms failed on one pair (rows 5, 7 and 8). In each of them the pair was already out before the file was removed, so the removal gains nothing.

WORDS, to be placed as they stand.

Z1, in Y5.1, in the point on a run that is set aside, after "unless the search above shows another cause.":
"If it does, and a result of the episode is still in a file that has its hash, the decision quotes that result in the way that 7.1 says for a removed file. Every yes that involves the arm then also has to hold with the pair back in the set and the episode at that result, beside whatever 7.1 asks for other episodes. For the title (13.4) a model also counts as ahead if the test that favours it rejects in this way."
And on the answers page, in the sentence under table 1, after "and its pair only stays out": ", unless a result of it is still on file with its hash: then every yes also has to hold with the episode at that result, and for the title it is one more way".

Z2, in Y5.1, in place of "If a file of an official run that ended ok is gone or changed":
"If a file of an official run that ended ok and holds an episode of a block (10.3) is gone or changed"

Z3, on the answers page, before table 3:
"The first column speaks of the interval of a difference. The interval of a slope needs what the last column of table 2 asks for a removed file, and nothing more for an own error."

## Questions
1. M1: if Z1 is not taken, why may a finished result that is on file with its hash be left out of a claim, in the results and the abstract, because another file of its run was lost?

## Verdict
revise, on the supplement as a whole at 930caa020f8dd83a1db7eb246bd4366835e26e1a. My findings of round 7 are all placed, the seven new points are right in substance, and the tables hold. One case is left out: a finished, known and intact result drops out at no cost when a disk loses another file of its run, and a refused claim can come back by that. I would not sign a rule that lets observed data go in this way. With Z1 placed, or the question answered in writing with a reason that holds, I would pass, and I need to read only that sentence. M2 and M3 are at the author's discretion.

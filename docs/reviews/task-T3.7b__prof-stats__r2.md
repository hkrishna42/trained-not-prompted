<!-- task:T3.7b | reviewer: prof-stats | verdict: pass | 2026-12-28T05:03:16Z | S-0445 -->
## Evidence checked
- Text: t29b-check6-ab/protocol.md in the lab scratch, sha256 7414136281b5... confirmed. Read there: section 1 on H4, all that is new against 5fd9ab90..., 7.1's stops and X8, 7.5 up to S15, 7.6, 7.8, 8.4, 10.3 to 10.5. It is not in force: Hari's approval is open.
- Code: git diff 8c74152 56b94f6 of analysis/confirm.py and analysis/records.py, read whole. Nothing under analysis/, experiments/ or src/ has changed between 56b94f6 and main (2f6ddf0).
- Tests: the changes of second_implementation.py, constructed.py and test_condition.py, most of those of test_confirm.py, and the first 330 changed lines each of test_results.py and test_records.py. The rest of those two I did not read.
- Answers: T3.7b-round1.md, and section 12 of T3.7b-expected.md. git log has the answers first (5e75870 at 20:55, 4f563f1 at 22:15), then the tests (d16057b at 22:35), then the code (3b0bb4b at 22:53), all on 27 December, UTC-5. The cases of 12.12 came after the code, and the file says so.
- Runs from main, by their logs and ledger entries (56b94f6, clean, kind smoke, exit 0, simulated or constructed data only):
  - R-20261228-044631-59e583: 352 passed, 1 skipped.
  - R-20261228-044730-5f1f6b: 165,420 compared, 0 differ.
  - R-20261228-045109-f61adb: 115,308 compared, 0 differ.
  - R-20261228-045317-ba7d92: 18 planted faults, all noticed; the new one by 7 cases, the least noticed by 5.
  These equal 12.8. Runs 2 to 4's counts were committed at 23:06, before the runs.
- My own recounts, by hand or in awk: 12.3's 12/16384, 13/16384 and 15/16384; S2's 537/1024 (2148 of 4096 vectors); R1's 11/27; R2's 386/1024; 12.11's 2/256, 2/128, 2/1024 and 2/512. All agree.
- ./h check: no FAIL.
- Not run: the test suite and the second implementation. In round 1 the guard refused my one attempt at Python, and I did not try again. I rely on run-operator's logs for them.

## Findings
Round 1:
- B1 is answered. standing gives H3 one verdict for each comparison, at 0.025/k with the k of the list, and a comparison without a pair is not supported. The configuration's h3 and h1 now have to equal the frozen lists, so nobody can shorten k or drop a model.
- M1 is answered. fills_both bars a lost slope only where a rerun fills in an episode of each arm, on the pairs that the rerun takes. That is events 3010 and 3011 and 7.6's words. The reruns that fill in nothing are never barred.
- m1 is answered: one rule (D-0341) for the estimates, the seeds' values and each resample. m2 is answered in the text.
- N2 and N3 go beyond my findings. I accept both. A descriptive H3 needs its decision, and a table that says ahead for a descriptive family would claim what the family may not.
- A4 to A11 and the count of planned pairs follow the rulings that they name.

New, none of them in the way of this pass:
- [minor] Row 32 of 12.9 says less than X8. For training the text makes a second completed run of one version and training seed a second look, reported and never used. The code only adds it to the number of runs started, where a restart after a lost machine looks the same. Which of two finished runs became the checkpoint is a choice that H1 to H5 all rest on, so the table has to mark it. Owner: T3.7a, before the freeze, with an expected answer first.
- [minor] Row 31 is provisional: the name of the training-seed argument waits for T3.5a. A wrong name makes the checks stop and cannot give a wrong number. It has to be settled before the freeze.
- [minor] second_implementation exits 0 also when cases differ. Before T3.7a cites it for the freeze it should exit with another code if a case differs or a planted fault goes unnoticed.
- [minor] A later closing note filed without its after= field keeps the block open for good, because every note after the first needs one. The code follows 10.3's words and errs on the safe side. The integrity-auditor should file such notes from a template: a slip there could be mended only by an amendment after results exist.

RULING ON ROW 66: the code is right, and I sign the row. The text does not leave this open. 7.1 applies its stops to official runs with those outside the test and shift worlds apart, and X8 says that the stops do not apply to those. Stop 9's clause is read inside that limit. No confirmatory test reads such a run. For 7.8's figures a listing is enough: the records are held against the ledger's hashes, their world family has to be dev, and the final run's table names the variable. No refusal and no new words are needed. I will ask for the commands when I review the decision that lists dev-v1.

ROWS OF 12.9 THAT I WOULD NOT SIGN BEFORE THE FREEZE: 31 and 32, for the reasons above. I would sign the other 64 as they stand. I looked hardest at 9, 10, 14 to 16, 21, 22, 25, 26, 34, 37 to 39, 44, 46, 64 and 65 against the claim that no reading settles a confirmatory statistic, its pairs or its test. Row 21 comes closest, since it decides which episodes 7.1's second test fills in. 10.3 settles it: the condition reads the cause in the closing note, and row 22 keeps the block open where that cause differs from what the runs show. The signature on the whole list comes in T3.7a, on the file's final sha256, with the points of T3.7d and T3.7e in it.

The brief and the package do not hint at a verdict.

## Questions
None that has to be answered before this pass.

## Verdict
pass. Both findings that held round 1 back are repaired in the code, with expected answers and tests that came first, and the four runs from main show what was written down before them. The acceptance is met for constructed inputs, which is all that this task claims. What the evidence does not show: one author wrote both implementations, so a misreading in both would not appear. The second one does not cover drawn sign vectors, intervals, 8.5's categories, the bootstrap, the words of the sentences or condition 1 near the smallest difference of interest. The pass holds for the text with sha256 74141362.... If Hari changes or refuses an item of it, the code that follows that item comes back to me. This pass is no freeze: T3.7a has the open parts, rows 31 and 32, and the signature on the list.

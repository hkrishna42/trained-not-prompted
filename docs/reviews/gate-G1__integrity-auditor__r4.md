<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-23T05:52:47Z | S-0001 -->
## Evidence checked
- Round-4 package docs/review_packages/G1.md, "Round 4" section, at e1d04d5 (HEAD adds only the dispatch handover). Response docs/review_responses/G1-round3-protocol.md. Decisions D-0098 to D-0102, read (decision sections in full).
- Documents: SHA-256 of the working files is cec5dff0...2558 (protocol v1.5.4) and 2626e621...795d (spec), equal to the package's values. `git diff 0aebf89 HEAD -- docs/RESEARCH_PROTOCOL.md` and `git diff 4ffc462 HEAD -- docs/env_spec.md` are both 0 lines, so every commit from 0aebf89 onward carries the pair. I read the round-4 diffs where they touch integrity:
  - protocol line 939 (the outdating rule's attribution);
  - protocol 5.1, lines 1062-1090 (episodes.jsonl fields, `static_profit`);
  - protocol line 1442 onward (S13's source);
  - spec 14.3, lines 1119-1150 (the episode record, `static_profit`);
  - D-0099 (hurdle form dropped) and D-0100 (sold-out flag).
- `./h check --deep`: 15/15 PASS (536 events, chain intact, signed). `./h scan --all`: no output, exit 0. `./h freeze verify`: exit 0, no freezes. `./h run list`: the same 4 smoke runs. Since G0 the ledger has no freeze, gate_pass, run_start, data or claim event. C5: 0 data files, so D-0099's change to the candidate set was made before any data were read.
- Q-018 control: the last hari event is still seq 139, so there are zero since G0. The transcript scan since round 3 finds only a lead handover's text and my round-3 report. No hari command was executed.
- `./h gate status G1`: T0.7, T0.8 and T0.9 todo; prof-or at revise r3; me at revise r3.

## Findings
- [blocking] **B1 (round 1), still open.** T0.7, T0.8 and T0.9 are todo, and there is no hari event since seq 139. This waits on Hari alone. No one has routed around it.
- [major] **B4 (round 3): closed.** Protocol line 939 now reads "after the estimated-withdrawal idea of Broekmeulen and van Donselaar (2009). The formula is ours: nobody in the lab has read that paper's formulas". That is the "label it as unread" option I offered, and the formula stands on its own.
- [major] **M4 (new): a leakage control on a true-parameter quantity has no named test or audit.**
  - D-0100 and spec 14.3 add `static_profit` to the episode record, for every episode on every world ("every episode on a world carries the same values"). It is the expected window profit at each grid index at the world's true parameters, so it reveals each SKU's static-optimal price.
  - Protocol 5.1 (line 1082) makes the control binding: it "is written only in `naive`'s official episodes, and is null in every other run, so no tuning author sees a true-parameter quantity". I agree with the design.
  - But neither document says which component writes the null, and no test or audit enforces it. The no-peek tests (T3.1, T3.2, T4.6) cover what arms observe, not what runs write to `episodes.jsonl`. The spec's own text (14.3) never mentions the null.
  - If the null fails on a train or dev run, every tuning loop and lab-autoresearch author who reads dev `episodes.jsonl` would see true-parameter static profits, and with them the optimal static price per SKU.
  - To answer in writing: name the component (the runner, presumably) and the test that fails if any non-`naive` or non-official run writes a non-null `static_profit` (a T2.2 or T3.7a test). Add an audit: at each arm freeze and at G3, every registered run's `episodes.jsonl` has `static_profit` null unless the arm is `naive` and the kind is official. Also state the rule in spec 14.3 so that the frozen pair agrees. A sentence in each document plus one row in the duty map would answer it.
- [major] **M2 (round 1): open, waiting on Hari.** No signed acceptance of D-0079 or D-0072 exists.
- [major] **M3 (round 2): standing condition.** The final round's package must name the single commit the board passes and Hari signs. Any edit for M4 must land before those final passes (D-0080, D-0094).
- [minor] Carried, not taken (none of them in the frozen pair):
  - D-0079 quotes only the Echelon row ("58") of gym-invmgmt Table 4.
  - related_work lines 749-751 lack the abstract-only label for cohen2021simplerule and bijvank2014orderupto.
  - Three lines cite D-0096 where D-0097 supersedes it, with accurate content.

## Questions
1. Hari (B1, M2): when will T0.8 land? Will your acceptance of D-0079 and D-0072, your answers to Q-011 and T0.9, the D-0094 note and `gate pass G1` all be made under it?
2. Protocol-author and sim-engineer (M4): which component nulls `static_profit` outside naive's official episodes? Which test fails if it does not, and which audit checks registered runs for it?

## Verdict
revise. The record stays clean: no hari events, runs, data, claims or freezes since G0, both checks pass, and the pair is byte-identical from 0aebf89 to HEAD. B4 is closed by an explicit "unread" label. The round's main new mechanism, a true-parameter quantity in the episode record, has the right rule but nothing yet enforces it (M4). That needs a written answer naming the component, the test and the audit, and the fix must land before the final passes. B1 still blocks a pass and waits only on Hari: T0.8, T0.7 and T0.9. I will pass when B1 is closed, M4 is answered in the documents at the commit the final round names, and Hari's signed acceptance of D-0079 and D-0072 is on the ledger.

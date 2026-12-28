<!-- task:T2.9b | reviewer: integrity-auditor | verdict: revise | 2026-12-28T03:17:56Z | S-0445 -->
## Evidence checked
- **Brief.** The lead's message on the fifth version (4270acda286734acfa8edfa2211fab8d4b7572d9, author's ca9fb6d), and the last section of docs/review_responses/T2.9b-round3.md. The brief suggests no verdict.
- **My own statement.** I worked out no world key, hash or draw of a real store, read no M5 value, and ran nothing heavy.
- **Rebuild.** The draft is identical at 4270acd and HEAD, and the four earlier drafts are unchanged since 6018030. T1.11's own script, on my rebuild of the four earlier texts: "107 blocks, each old text found once". Result: protocol 57bf306aeff4686f95eab51ce68ab7dc76fa6723b1acb00dae6319845a11b74b, env_spec 3af091e1554f728a4ad41756a8198f5918c93fe4500479d84e032a60d822b73e, the lead's values.
- **My words.** I checked, verbatim in the rebuilt protocol, the sentences of events 3180, 3182, 3185 and 3187: failed twice; which notes count; two closing notes with `after=`, Hari's approval and both outcomes; the guard's refusal and its record; "named neither as stale nor as standing"; the decision that lists every figure, reviewed before the first run; the mismatch rule; "copies no number"; "read as for stops 9 and 10"; H1's table as arithmetic; "both worked out on development worlds"; 13.2's general sentence; "a second is a second look"; byte for byte. Each stands once.
- **Also read:**
  - X8.4 in full;
  - X8's table "Which figure gets in how";
  - 10.1's rule on the pilot's dev-run files (protocol lines 4375 to 4395);
  - S14 (lines 3034 to 3048);
  - 8.2's second count (lines 3445 to 3453) and D-0329;
  - the item table's Hari column and "If an item is refused" for X7 to X9.

## Findings
- [blocking] **B5. Nothing says which work a campaign must hold, so whether a named figure is printed can still be chosen after it is seen.**
  - X8.4 has a campaign's decision list "every figure that this protocol prints from that work", and leave none out. But no sentence says which work must be in a campaign at all.
  - The draft's table reads the gap plainly: "'By the campaign's decision' means: it is printed ... if that decision has the work done again in an official run. Otherwise it has no number until Q-041."
  - Its row includes T2.9's probe "with ... the old gate's verdicts" (my round-1 B1), 8.9's check, T3.5's pilot, the dev score of PPO's tuning seed, 4.10's check of the Poisson count and T2.10's realism report. Some of these are dev runs whose figures may be known before the decision is written. A figure that looks bad could then simply not be repeated, and would print no number.
  - Settle in X8.4's "Which runs", after "...and every figure that this protocol prints from that work, by section.", with: "The four decisions together hold every work of this protocol whose printed figures can be played, trained or fitted again from frozen files, among them T2.9's probe with the old gate's verdicts, 8.9's check on shifted dev worlds, T3.5's pilot, the dev score of PPO's tuning seed, 4.10's check of the Poisson count and T2.10's realism report. A decision may leave out such a work only because it cannot be repeated from frozen files, and it says why."
  - In the draft's table, replace the sentence on "By the campaign's decision" with: "'By the campaign's decision' means: the work is done again in the official run that the decision names, as X8.4 requires of every work that can be repeated from frozen files; only a work that cannot has no number until Q-041."
- [minor] **"such as S14's" is right but open to a misreading.** S14's figure `<x>` comes from the test worlds, and only its sentence on the 20 single-product cases is constructed. Settle in X8.4 with "A figure from constructed cases, such as the 20 cases in S14's sentence, names the cases instead."
- [answer] **X7.12, X7.14 to X7.16 and X7.18 stand in my words.**
- [answer] **X8.4's three sentences of the author.**
  - "10.1's rule on who may open the files of a dev run holds for these runs too" is right. That rule (lines 4375 to 4395) keeps the reference planner's choices from the arms' authors, and an official run of `oracle` in `pilot-v1` holds the same files.
  - The label for constructed cases is right, with the minor.
  - W14's sentence holding "for the other runs there" is right.
- [answer] **X8's table.** Apart from B5, no figure is in the wrong row. The ledger row (attempts, runs, trainings, writings, seconds, booked costs) reads only what the harness writes. Rows 1364 to 1367 rest on work that cannot be repeated or on runs' own files.
- [answer] **Should Q-041 name the audit counts?** Yes, in one clause, since they are expected to be zero and a reader should see that they were looked for. Words, before "Do you want them printed": "and the counts of the seal audits where an audit read a tuning run's own files, for which the paper names the auditor's report;"
- [answer] **8.2's second count under D-0329 is right.** It counts only over departments with five chosen items or more, and leaves out any number that would show a group of one to four. The rule is fixed by group size, not by value, so it is no selective reporting, and the counts set nothing.
- [answer] **The list for Hari is right:** X1 (new start and retry), X2 (two parts), X3 (Size), X4, X7, X8 and X9 by name. The refusal paths for X7 to X9 hold, and "the integrity-auditor gives them" under Q-041 (a) is accepted.

## Questions
1. protocol-author: will B5's words be taken? If not, what wording do you propose in their place?

## Verdict
revise. This report covers the fifth version. My pass of event 3153 covered the fourth.
- The fifth version rebuilds exactly to the lead's hashes, and every ruled sentence of mine stands verbatim.
- One gap is blocking: the text binds a campaign to print every figure of the work it holds, but not which work it must hold. So T2.9's old-gate verdicts, among others, could go without a number by a choice made after the dev figures are known.

One sentence in X8.4 and one in the table close it. A ledger note giving the new hashes and stating B5's words verbatim is enough, and I will then file a pass.

<!-- task:T1.11 | reviewer: prof-stats | verdict: revise | 2026-12-25T19:53:47Z | S-0445 -->
## Evidence checked
Scope: round 3, items B2, D5 and D6 only, in the draft on main at e6dba95. My round 2 pass on the other 22 items, with 10.8 as in event 2485, is not reopened. Code marks are left out of the wordings below; set them as in the draft.

Read in full: the package; B2, D5, D6, the draft's top, and The merge up to its script; D-0174, D-0288, D-0295; events 2425 to 2428, 2432, 2497 and 2527. In the amended scratch copy (t111-amended-r3/protocol.md): 4.2, 4.5, 5.2, 5.4, 5.6, 8.9, 12's rule on amendments and 4.3's passage on the dev share. In the code on main: experiments/refdp.py (plan, age_blind, AgeAware, age_aware_candidates, simulate, choose, Oracle.act and Oracle.report) and tools/harness.py (freezes, stale runs, checks C4 and C7).

Run by me, read-only:
- ./h check: no FAIL. git diff --stat be73a69 main on the two frozen documents: empty.
- git diff 674e5cb main on the draft, removed lines only: the stubs of B2 and D5, the draft's header lines, the dependency list and M2. No line of a passed item is removed.
- D5's count: a search of the 35 G1 reports of rounds 5 to 11 finds 151 lines that begin with the minor tag, as D5 says. Its table adds up to 151. All 22 of prof-stats' own minors are accounted for: 19 in the table of the signed text, r8 m3 (about a decision, so among the 69), r11 n1 in D6 and r11 n2 under not taken.
- A search for delta in the text of H1, H2, H3 and H5: none. So B2's statement that their tests against zero change only through the weights is right.

Not checked: I ran no test, no simulation and not the quote script (153 of 153 is the lead's figure). I checked D5's table for prof-stats' points and the total, not the placing of the other reviewers' points. I read no output of the cited runs now going. While listing the ledger I saw that notes 2530 (prof-advisor) and 2531 (integrity-auditor) exist, and the first words of each. I did not open them, and I looked for no other round 3 report.

## Findings
B2

- [blocking] B2.1, last paragraph: the rule on what is run again after a validity failure contradicts itself and cannot be carried out.
  (a) It says that only the planner's runs are made again, and also that 10.6's rule on tuning attempts applies as it stands. But every attempt was scored in NS with the oracle's runs on the dev pairs, and 4.2's keep rule reads those differences. A repaired planner changes D on the dev pairs, so by 10.6 the attempts are stale and the loops restart. The arms that come out can differ, and then their official runs must be made again too.
  (b) The harness records every active freeze in every run and calls an official run stale if any of those trees has changed (tools/harness.py, check C4-runs). C7 then fails every claim that rests on it. Lifting the planner's freeze would make all official runs stale, those that B2.1 keeps included.
  This decides which official runs count after results may be on file, so it must be exact now. Replace the paragraph by:
  'A validity failure is handled under 10.6, with one difference where the fault lies in the planner and not in the simulator. No other arm's episode reads the planner. So the runs that used it are made again, and every score that read them is recomputed, the dev scores of tuning attempts included. An arm keeps its attempts and its official runs if every keep-or-discard choice and every early stop of its loop (4.2) comes out the same on the recomputed scores. For any other arm 10.6 applies in full. 10.6's decision lists the runs that stay, with this check. The difference holds only once the harness can tell those runs from stale ones; until then 10.6 applies in full. The repair removes the fault and changes nothing else in the planner.'
  B2's part for Hari must say that this needs a change to the harness that only he can make, and that CLAUDE.md's rule for frozen files asks today for every run made under a changed freeze to be rerun. If he prefers no exception, the paragraph becomes: 'A validity failure is handled under 10.6. The repair removes the fault and changes nothing else in the planner.' Either settles this finding.

- [major] B2.4: the shares can be computed in more than one way.
  (a) The pairs are not fixed. P_test is played in two price regimes (S8). Pairs with D <= 0 are neither kept nor left out, and with them a pair's own share has no meaning. At a shift level it is open whether 8.4's one set of pairs is used.
  (b) Two figures are printed for the share of the gap, pooled and as a mean over pairs, and the fixed sentence does not say which it takes.
  (c) The mean over pairs of the share of SKUs is the pooled share again, since every pair has 50 SKUs.
  The third sub-bullet becomes: 'beside the share of the gap, the mean over pairs of the pair's own share.' After it, a new paragraph: 'The pairs are those with D > 0 in the free regime; at a shift level, 8.4's one set of pairs for that family-direction. The pairs left out are listed. The same holds for the next bullet on what D is made of (D-[A4]). A SKU that is re-planned later keeps its kind of day 0. The sentence below takes the pooled shares.' As a reviewer of A4 I accept that this fixes its pairs too.

- [major] B2.4, the sentence for the case of none: 'On the test pairs it never did' cannot be known from the files. The share reads the choice on day 0. A re-plan can choose the rule later, and the report's list of re-plans stores the kind that was left and not the new one (refdp.py, Oracle.act appends the event before it chooses again). It becomes: 'On the test pairs it chose no such rule at the start of an episode.'

- [major] B2.1 against 5.4: two routes for one event. If a brute-force check fails, or the planner cannot run in the campaign's time, 5.4 makes the hindsight bound the primary normaliser, and B2.1 reopens the planner for repair. Nothing says which comes first, and the choice would be a choice of normaliser. Add after the list of validity failures: 'The planner is repaired first. If it cannot be repaired before the first official run, 5.4's fallback applies. After that run the normaliser does not change (5.4).'

- [minor] B2.4, at shift levels. A share by kind also moves because SKUs change kind, which is why event 2427 put the fixed set of SKUs first. Add at the end of the paragraph on re-plans: 'Across shift levels a share can move because SKUs change kind, so it is not read as the planner getting better or worse.'

- [minor] B2.7. On test worlds the capacity comes from each seed's prehistory, so the kind can differ between seeds of one world. 'The SKUs planned exactly at both levels, with their number' should read 'the SKU-pairs planned exactly at both levels, with their number', and 'the number of SKUs whose kind of plan changed' should read 'the number of SKU-pairs whose kind of plan changed'.

- [minor] B2.1, age-blind. 'A dynamic programme that ignores how old the stock is' does not fit a non-perishable, which has no age, and the draft's own evidence has this kind chosen on four of them. In the code the plan reads one stock figure: on hand plus on order, less the mean demand expected before today's order arrives. Suggested: 'a dynamic programme that reads one stock figure, on hand plus on order less the demand expected before a new order arrives, and ignores ages'. prof-or's word goes first here.

The rest of B2 is right as I read it. What gets easier for us is said first and in the right direction. No paired difference changes its sign. H4's condition 1 is harder and condition 3 easier. No size from the earlier planner carries a rule. The description of the age-aware rule, of the choice on common paths and of the oracle-list variant matches the code.

D5: accept as written. D5.1 to D5.3 change no rule. D5.2 now says what 10.6 says.

D6: accept as written.

Whether a statement gives a test more or less than it had: D5 and D6, no. B2, only through the blocking finding, since which runs count decides what the tests read.

Do I accept the loss of my round 10 sentence? Yes. 'The excess over it is clipping that the new store and window, or the shift level, added' gave a cause to a difference between two shares that the design cannot split, and the difference can be negative. The new text says what is mixed in it and stops there. I have no finding on dropping the direction: that was my own objection in round 11.

## Questions
1. To the author, and to prof-rl, who reviews this part of 10.6: is it right to keep an arm when every keep-or-discard choice stays the same, although the agent or model that wrote each attempt saw slightly different scores? I think so, because the kept file is the same and the exception avoids a second look at the arms that call a model, whose replies would change. If prof-rl disagrees, use the shorter paragraph with no exception.
2. To the lead: under which freeze name will refdp.py and refmip.py stand? No text I found names one. The answer decides which runs the harness calls stale.

## Verdict
revise. D5 and D6 pass as written. B2 is sound in what it discloses, but its rule on what is run again contradicts 10.6 and 4.2 and cannot be followed under the present harness, and that rule would be used when results may already be known. The shares need one fixed set of pairs. My verdict on B2 becomes a pass when the blocking finding is settled in one of the two ways given and the three majors are taken as worded or answered in writing. The minors are the author's call. If T3.3's round 2 or its cited runs change the planner, B2 comes back whatever happens here. Nothing enters the documents before Hari has signed G1 and approved B2.

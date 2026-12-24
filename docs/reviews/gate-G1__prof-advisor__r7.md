<!-- gate:G1 | reviewer: prof-advisor | verdict: pass | 2026-12-24T04:18:33Z | S-0001 -->
## Evidence checked
- **State.** HEAD is 7ab16ad, which changes only the package and the round-7 cover note.
  - `git diff --stat 7d5ac99 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md docs/related_work.md PLAN.md docs/H3_practice_feedback_comparison.md` is empty. So the documents at the commit the package names, 7d5ac99, are the ones I read.
  - related_work.md, PLAN.md and the scout's memo are unchanged from 9536045 to 7d5ac99. Related work is still as I passed it at T1.2.
- **`./h check`:** 16/16 PASS (C1 825 events, chain intact; C2 163 decisions; C3 73 reviews; C4 40 runs).
- **`./h gate status G1`:** open. T0.7 and T0.9 are todo, T0.8 is in review, and all five board members are at r6 revise.
- **Read in full:**
  - my r6 report;
  - `G1-round6-protocol.md`;
  - `G1-round7-lead.md`;
  - the package's "Rounds 5 to 7" section;
  - D-0159, D-0160, D-0161 and D-0162;
  - `docs/H3_practice_feedback_comparison.md`.
- **The whole protocol diff, `git diff 9536045 7d5ac99 -- docs/RESEARCH_PROTOCOL.md`.** I read every hunk:
  - header and changelog;
  - H3 (lines 349-385) and H4's lean (447-455);
  - 4.3, lines 893-970;
  - 5.1;
  - 7.3, 7.5's S8 and S9;
  - 8.3 (2103-2112) and 8.6 (2223-2265);
  - 8.9;
  - 10.10's T2.4, T2.6, T2.8, T3.4 and T3.6 rows;
  - 11.1 and 11.2, 13.1, 13.5 (3150-3170), and the 15 and 16.1 rows.
- **The whole env_spec diff.** It covers the header, the decision table, the changelog, 5.1's "which k" and L20. No simulator rule changes.
- **Against the sources:**
  - **The Lerner tie,** env_spec 5.2 lines 419-426 and 477-501, P27 (1675), and test 20 (1794): book |b_hat| = 1/g for every SKU, and edge and wrong-sign SKUs have r = 1, so data and weak SKUs draw their true elasticity around b_hat.
  - **Age bins,** env_spec section 4, lines 316-319: A = 61, and bin 60 "60 or older" is reached only by non-perishables. So no age bin is fixed at every SKU position, which supports 4.3's claim that longer shelf lives move no input in `C`.
  - **H3's new wording** against the memo's table, row by row. Who reads the feedback, how often, comparability, selection, experiment, and same-seed testing all match. The "stronger model" phrase follows the memo's "stronger authors".
- **Hashes.** The full sha256 values are identical, character for character, in the package (lines 226-227) and the response's table (lines 11-12). The cover note gives the matching prefixes. Commit 7d5ac99's message carries the same prefixes.
- **Not verified by me:** that those values are the actual sha256 of the two files at 7d5ac99. The guard blocked `shasum` for board members this round as in r6. The integrity-auditor checks the values under D-0094.
- **Not read:** other reviewers' round-7 reports.

## Findings
- **r6 B1 is closed.**
  - Both of 13.5's tails now state no sign, and a "Why no direction" bullet gives both mechanisms: clearance is worth less at a higher margin, and rationing by price is worth more.
  - D-0160 supersedes D-0158 and withdraws its signed reason. It keeps P30 on unsigned grounds.
  - Its wrong-if now covers the sign (my r6 m4): the paper may not state a direction without a registered analysis that signs it.
  - This is option (a) of what I asked for.
- **r6 M-A is closed.**
  - 8.6's summary gives every count twice, over the nine and over the family-directions whose levels move no input in the frozen `C`, and names the ones left out (D-0161).
  - The exclusion follows mechanically from the frozen held set, so it is fixed before data and not chosen after.
  - Lead time up is marked in 8.3's day-0 group.
- **r6 M-B is closed.**
  - H3 now says it replicates Shen's question, not his conditions, and names the weaker practice signal and the harder transfer. Its null reading puts the practice conditions first (D-0162).
  - D-0162's wrong-if bars the paper from calling it a replication of Shen's conditions.
  - The package now points Hari to the memo beside D-0072, before he accepts it (package lines 239-241).
- **r6 m1 to m3 are closed.**
  - m1: both full hashes are on the package page.
  - m2: the round-5 overstatement is corrected in writing.
  - m3: no document cites gym-invmgmt's lead times.
- **r6 Q4 is answered.** The commit is 7d5ac99, named in the package's last section with both full hashes.
- **The brief does not lean.** The lead's message points to the artefacts. The cover note lists the weaknesses first, without a summary or a hoped-for verdict.
- [minor] **m1. 4.3 line 919 overclaims.** It says the hold "never hides stock or a price that a world actually shows".
  - At the lead-time levels the hold does hide real stock on order (`pipeline`), by design, as the "Where it acts" bullet ten lines below says. D-0159's Why repeats the sentence.
  - Add "on any unshifted, unvaried world", so that a methods paragraph paraphrased from it does not print a claim a reviewer can refute from our own text.
  - Cheap now, an amendment after the freeze.
- [minor] **m2. 8.3 (2109) and 8.6 (2259) read "T3.4's record", which covers attempt 0's feature map.**
  - A kept tuning attempt may change the feature map (line 960).
  - The nominal dev keep rule cannot tell an inventory-position feature from on-hand, because `pipeline` is always empty at a 1-day lead time. So such a change would be kept or dropped by noise.
  - The count is safe: D-0161 uses the frozen `C`. But the exception sentence should read the frozen feature map's record, for example by adding the stock-on-order record to T3.6's freeze check.
- [minor] **m3. 13.5's parenthetical "each SKU's elasticity is the inverse of its margin" holds for the book elasticity b_hat.**
  - The true elasticity of `data` and `weak` SKUs is drawn around b_hat per world (env_spec test 20).
  - "a SKU's margin also sets its price response" also reverses the causation for `data` SKUs, whose margin follows from the elasticity (env_spec 5.2, line 501).
  - "each SKU's book elasticity is tied to its margin" is accurate. The unsigned conclusion is unaffected.
- [minor] **m4. The hash check is the integrity-auditor's, not mine.** My pass covers the documents at 7d5ac99 as git shows them. Whether the full values printed for Hari are their sha256 is the integrity-auditor's check under D-0094.

## Questions
No open question conditions this verdict. For the author's discretion, before T1.9 freezes the documents:
1. (m1, m2, m3) Will these three wording fixes go in before the freeze? If they do, the package's last section must name the new commit and both new full hashes before anyone signs, and every board member re-checks that diff.

## Verdict
pass. Each of my round-6 findings is answered by an edit with a superseding or new decision, and I checked each edit against its source.
- 13.5 no longer asserts a direction that the team's own record contradicted.
- H4's headline count can no longer hide a by-construction decline.
- H3 no longer claims more of Shen than the memo supports.
- The new held-input rule passes the checks within my remit: it is fixed by rule, not by run; it is a no-op at nominal by construction and has a registered bug check; and it is honest about what S8, S9 and the lead-time levels measure for a policy that cannot see those inputs. Its technical soundness is prof-rl's, prof-stats's and prof-or's to confirm.

The three remaining minors are sentence-level and cheap before the freeze. None of them changes a test, an alpha or a claim that could come out the other way.

This pass is the advisor's part of G1 only. Hari's items stay open: T0.7, T0.8, T0.9, Q-020 on the M5 licence, his acceptance of D-0079 and D-0072 after reading the memo, and the models. The integrity-auditor's hash check also stays open. If any document changes after 7d5ac99, this pass does not carry over to the new commit.

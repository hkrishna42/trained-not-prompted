<!-- gate:G1 | reviewer: prof-advisor | verdict: revise | 2026-12-24T03:58:22Z | S-0001 -->
## Evidence checked
- **State.** HEAD c8baab4. Two commits (671fd91, c8baab4, literature-scout's H3 memo) landed after the package's 4307383 while I was reviewing.
  - `git diff --stat 9536045 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md docs/related_work.md PLAN.md` is empty.
  - `git diff --stat c91e845 9536045` touches neither document. So the documents at the named commit are those answered in round 5.
  - related_work.md and PLAN.md are unchanged from 69ec3d9 to 9536045, so related work is still as I passed it.
- **`./h check`:** 16/16 PASS (C1 801 events, C4 40 runs, C5 6 data files).
  - `git status` shows untracked `results/R-20261224-035336-5dd7cd/`. That is test-engineer's T2.3 `make-test` smoke run: registered, status failed, exit 2. It is not G1 evidence.
- **`./h gate status G1`:** open. T0.7 and T0.9 are todo and T0.8 is in review. prof-advisor, prof-rl, prof-stats and integrity-auditor are at r5 revise.
- **Read in full:**
  - the package's rounds 5 and 6 section;
  - `G1-round6-lead.md`;
  - `G1-round5-protocol.md`, all 503 lines;
  - D-0158;
  - protocol section 1 H2's prior (245-279), H3 (306-345), H4 (347-411), 8.3 to 8.6 (1979-2149), 13.1's limitations (2822-2841) and 13.5's store-realism rule (2984-3061);
  - env_spec L20 (line 1864) and 5.2's Lerner table (lines 411, 462-486);
  - `docs/H3_practice_feedback_comparison.md` (671fd91).
- **M2 run, R-20261224-034930-1bd26a.**
  - `./h run show`: kind dev, task T1.8, stats-analyst, commit febda4b, not dirty, exit 0, status ok.
  - `stdout.log` and `result.json` match the response's table cell for cell. P37 is short 0.3, medium 0.3 and non-perishable 0.4, so the perishable share is 0.6.
  - I checked the spoilage formula by hand. With received = sold + spoiled, RGM_c = (g - WR)/(1 - WR), which equals the script's g - WR/(1-WR)(1-g). For g = 0.25 and WR = 0.04 it gives 0.2188, as printed.
- **Not verified by me:** the full sha256 values of the two documents at 9536045. The guard does not allow `shasum` or `openssl` for board members, and `./h` has no hash command. The integrity-auditor checks them under D-0094.
- **Not read:** other reviewers' round-6 reports.

## Findings
- **Round-5 M1 is closed.**
  - H2's prior now says it is tilted towards H* on the order side (protocol 245-259). It names Fadda's lead-time-1 setting as the closest evidence.
  - It withdraws gym-invmgmt and DeepStock as evidence about a 1-day store instead of stating their lead times from memory. That is the honest answer to my question 1.
  - The scope (line 210), 13.1's limitations (2832) and env_spec L20 all say that no world has books showing a lead time above 1 day.
- **Round-5 M3 is closed in substance.** The package names 9536045. The full sha256 values are in the committed `G1-round5-protocol.md` table, and the documents are byte-identical from 9536045 to HEAD. See minor m1.
- **Round-5 m1, m2 and m3 are answered in the documents.** m4 is answered by the scout's memo, and that memo raises M-B below.
- **The brief does not lean.** The cover note lists weaknesses first and points to the artefacts.
- [blocking] **B1. 13.5's "above" sentence states a sign that D-0158's own reasoning contradicts, and D-0158 now makes that sentence the likely one.**
  - The sentence (protocol 3026-3029) ends: "Markdowns and clearance are worth more at higher margins, so the pricing results may overstate what they would earn at a US grocer's margins."
  - D-0158's "Why" argues the opposite. Lowering P30 "would raise every edge SKU's elasticity ... That makes active pricing worth more."
  - In this simulator margin and elasticity are tied (env_spec 5.2: |beta| = 1/g, with edge SKUs set at 1/g_hi or 1/g_lo). A store at a grocer's lower margins is therefore a store with more elastic demand. On D-0158's argument, pricing would then be worth more, and our results would understate it.
  - The two decisions point in opposite directions, and neither direction comes from an experiment.
  - The "below" sentence (3030-3033) has the mirror problem.
  - D-0158 also says the comparison set is not like-for-like (item-level at list against store-wide realised, over departments we do not stock). That weakens any signed inference from "above" further.
  - I missed this in round 5: the sentence dates from v1.5.5. It becomes material now because D-0158 predicts that this sentence will be printed.
  - It is cheap to fix before the freeze and needs an amendment after it.
  - Wanted, one of:
    - (a) the tails of both sentences state no sign, and say instead that the band and the Lerner tie move margin and elasticity together, so the direction of the effect on the pricing results is not known;
    - (b) a written argument, under the Lerner tie, for one sign, with D-0158's "Why" corrected by a superseding decision.
- [major] **M-A. H4's fixed summary counts a direction that is partly built in, beside directions that are not.**
  - 8.6's summary prints n_down (H4a) and n_H4 (H4b) over all nine family-directions, then by the three visibility groups of 8.3.
  - Under D-0152 and D-0153, the lead-time-up decline is partly true by construction. Longer shelf lives may be too, which T2.6 and the frozen C settle.
  - The lean is stated per family-direction, but not in the count. A hostile reviewer will write first: "at least one of the n directions supported is a design artefact, and the headline count includes it".
  - Wanted: the summary sentence also gives the counts over the family-directions to which 8.6's held-input sentence does not apply, or marks those directions in the count. This is fixed before the freeze and changes no test or alpha. Or a written argument why the count needs no split.
- [major] **M-B. The scout's memo shows that H3 is not a replication of Shen's conditions, while the protocol still frames it as one.**
  - `docs/H3_practice_feedback_comparison.md` records what each practising agent received:
    - In Shen, the practising agent is a stronger author with coding tools. It gets dozens of scored runs on fixed seeds of one business, can experiment, and freezes the best-scoring candidate.
    - Ours is one reflection call of the same model. It gets six one-shot summaries from six different stores, with no score, no experiment and no keep rule.
  - Its own conclusion is that the paragraph should describe H3 as "a replication of Shen's question under a weaker practice signal and a harder transfer, not of Shen's conditions".
  - Protocol H3 (317-323) still says "H3 replicates that in a different business". Its contrast names "the change of business" first, as though that were the main difference.
  - The cover note routes the memo into the paper, not the protocol, "unless it changes 9.7". It does not change 9.7, but it changes what "reported as a replication" (D-0072) can honestly mean.
  - Hari has not yet accepted D-0072. He should see this table before he does.
  - Wanted: H3's replication wording qualified before the freeze to match the memo, or a written reason why it stands. The package should also point Hari to the memo next to D-0072.
- [minor] **m1.** The package section Hari reads gives truncated hashes (3579f6de...e816, e59efdb3...a59b). Put the full values there, as I asked in r5 M3, so the note Hari signs and T1.9's evidence can be checked against one page.
- [minor] **m2.** The response says the run's "record shows that its only input was that file". The record's `inputs` is `[]`; the file appears only in `cmd`. Provenance holds because the commit is clean, but the sentence overstates what the record shows.
- [minor] **m3.** The scout's handover says gym-invmgmt's lead times were found in its repository, which was pushed after paper v1. If they are cited anywhere, they are cited as repository values, not paper values.
- [minor] **m4.** D-0158's wrong-if covers the band, not the sign of the consequence. Whatever B1's answer is, its decision should say what observation would show the sign wrong.

## Questions
1. (B1) Under env_spec 5.2's Lerner tie, which way does lowering P30 move the value of markdowns and the pricing share: the way 13.5 says or the way D-0158 says? Point to the argument, or to the edited sentences that drop the sign. Which decision records the resolution?
2. (M-A) Will 8.6's summary give counts that exclude, or mark, the family-directions under the held-input sentence? Point to the edited line, or to the written argument against it.
3. (M-B) Will H3's replication wording be qualified to "Shen's question under a weaker practice signal and a harder transfer"? If not, why not, with reference to the memo's table. Where in the package is Hari pointed to the memo beside D-0072?
4. After any edit, which commit does Hari sign, and where on the package page are both full sha256 values?

## Verdict
revise. Round 5's three majors are answered with evidence. The 1-day tilt and the scope limit are now in the documents, the margin estimate is a clean registered run whose numbers I reproduced by hand, and the package names a commit. I am not passing for one reason that is new to me this round and two that are new to everyone. The pre-registered "above" sentence asserts the direction of a bias that the team's own D-0158 argues runs the other way, and D-0158 predicts that this very sentence will be printed. A fixed sentence that the authors' own record contradicts should not be frozen. Separately, H4's headline count mixes a by-construction decline with tested ones, and the scout's memo shows H3 replicates Shen's question but not his practice conditions. All three are sentence-level edits before the freeze, and none needs a run. Written answers to questions 1 to 4, with B1 resolved by an edit or a superseding decision, would change my verdict to pass.

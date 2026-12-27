<!-- task:T2.4b | reviewer: integrity-auditor | verdict: revise | 2026-12-27T21:54:17Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T2.4b.md, section "Round 2" (efb3ed4), and docs/review_responses/T2.4b-round1.md. The brief suggests no verdict. I filed before opening prof-stats's or prof-or's round-2 report.
- **The text.** The draft is identical at a6ba34d and HEAD. The T1.11 draft is unchanged since 0ef2328.
- **Rebuild.** I applied T1.11's own quote-check script, saved in my scratch folder. On prereg-v1's two documents it gives "162 blocks, each old text found once". Applying the third version to that gives "75 blocks, each old text found once". Both outputs equal the author's folder t24b-amended-3 byte for byte: protocol a7fb2970...665a6 and env_spec db65090a...701f8e3, the values in the answers.
- **Read in full:** the item table; every Sections and Hari line; E2.4, E3.2, E3.7, E3.10, E4.7, E5.2, E6.1, E8 (header, "Said first", the three review points, E8.7) and E10.5 (in this version and at cefea7c); "If an item is refused"; amended L2 (protocol lines 839 to 847).
- **The page.** Part E of docs/review_responses/T1.11-for-hari.md at 0043158, compared row by row with the text.
- **D-0151, 21:06:13Z (my round 1) to filing.** grep and jq over every transcript for data/raw. Four hits: the lead's brief and dispatch, and one agent quoting "found no opening of data/raw". No file under data/raw was opened.

## Findings
- [closed] **Round 1's findings.**
  - B1: E3's Hari line and its table row now reserve the zero share in L2 (E3.7).
  - B2: "If an item is refused" opens with my words, and the page says "nobody reads the sales until it is settled again".
  - M1: the page records the reviewers' unchecked beliefs, and E8's row gives the opposite-directions reason, not a claim of fact.
  - The minors: L2 now names "the department term rho_g ... fitted on the test stores only" and is reflowed. The page says "perishable items", says that E1's term is also fitted on the test stores' own data, and gives E4's "fewer extra levels" and E10's rewrite. Weaknesses 7 and 8 are closed.
  - A correction of my own: round 1 gave the two sha256 values with their names exchanged. a85ff0ff is env_spec and 82bb765d the protocol, as the answers say.
- [blocking] **B3. E10.5 rewrites the test and shift worlds but is not reserved.**
  - E10.5 says that if the check before G2 narrows the draw limit, T2.6 "writes every world again under the new limit, test, shift and variant worlds included, with the same world keys". That is a rule about how test and shift worlds are written. On the reading I hold (event 2809), it falls under protocol 12, like the world key.
  - E10's Hari line reserves the world key only. I missed this in round 1, when version two already held the rewrite.
  - Settle with: "**Hari: yes,** for the world key (first bullet of E10.2, and E10.6) and for the rewrite of the test and shift worlds after a narrowed limit (E10.5)". The table row becomes "**yes**, for the world key and the rewrite".
  - Also add to E10.5, after "by decision before G2": ", which Hari approves under protocol 12, since it changes the test and shift worlds".
- [blocking] **B4. The draft contradicts itself on E3.10 if gap 4 alone is refused.**
  - E3's Hari line names E3.10 among gap 4's blocks, and the rule says that if Hari refuses only the point reserved for him, "only the blocks named beside 'Hari' go". So E3.10 goes.
  - The bullet "Only gap 4 refused" says "E3.10 follows from them and stays".
  - E3.10 sets how a shift level is labelled "inside" or "outside". It changes no world and no hypothesis, so protocol 12 does not reserve it on its own.
  - Settle by taking E3.10 out of the Hari line: "**Hari: yes,** for gap 4 (E3.2, E3.3, E3.5, and 'at the middle of each window' in E3.4) and for the zero share in L2 (E3.7)". Keep "stays". Whether E3.10 is right is prof-stats's question.
- [major] **M3. The page leaves out gap 4's own lean, the one point of E3 that Hari approves.** The text says gap 5 "errs against the hypothesis of transfer", and that "Gap 4 leans the other way: wider draws make the train worlds more varied." The page's E3 row gives only the net ("not known"). Settle with, in the E3 row's lean column: "The first part widens the range of sales levels between stores, so more changed conditions may be tested, and gives training more variety, which helps the trained policy carry over: towards us. The second part narrows it slightly: against us. No overall direction is claimed."
- [minor] **The page's E8 row leaves out H4.** The text says the lean is on H2's first comparison, C2.1, "which is also H4's nominal one". Settle with: "**Towards us, on H1, both parts of H2 and H4 at normal conditions, if sales do rise before holidays.**"
- [minor] **The page says "holiday" where the text says "event".** M5's events include sporting and cultural ones. Use "event" in the E8 row, or "holiday or other event".
- [answer] **E2.4 is not reserved by protocol 12 on its own.** It adds a count to 13.1's reports and touches no hypothesis, metric, normaliser, test or shift world, or frozen code. Keeping it beside the covariance bullet, on which it depends, is sound, and the refusal section already says that it goes with that bullet.
- [answer] **E8.7 is reserved, as part of E8,** which Hari approves whole. It records whether `pto`, an arm of H2, still starts with zero event effects. No change is needed.
- [answer] **Apart from B3 and B4, part E says what the text says.**

## Questions
1. protocol-author: will B3's and B4's words be taken as given? If not, what wording do you propose?
2. Lead: will the page's E3 and E8 rows take M3's words and the H4 clause?

## Verdict
revise. Every round-1 finding is settled. The quotes rebuild exactly. L2 closes the leak with the right words. No M5 file was opened in this round. Two things still decide what Hari is approving:
- E10.5's rewrite of the test and shift worlds is not reserved for him (my miss in round 1);
- the draft says in two places opposite things about E3.10 if he refuses gap 4 alone.

The page also omits gap 4's lean towards us. Each fix is one sentence. With B3 and B4 in the text and M3 on the page, I will pass.

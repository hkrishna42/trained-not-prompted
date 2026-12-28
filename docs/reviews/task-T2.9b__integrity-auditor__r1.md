<!-- task:T2.9b | reviewer: integrity-auditor | verdict: revise | 2026-12-28T00:26:36Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T2.9b.md (11c7f8b). The brief suggests no verdict. I ruled on none of X1 to X6: events 2926 and 2937 are another integrity-auditor instance's. I filed before opening any other reviewer's report on T2.9b.
- **My own statement.** I worked out no world key, no hash and no draw of a real store, and read no M5 sales or price value.
- **Rebuild.**
  - I first rebuilt the four earlier texts from prereg-v1 at 6018030 in the order T1.11, T2.4b, T3.7c, T2.6d: protocol 5fd9ab90..., env_spec 7e4a8c2e....
  - T1.11's own script then applied this draft (identical at b667b55 and HEAD): "61 blocks, each old text found once".
  - The output equals t29b-amended-1 byte for byte (protocol 2eab3380669f6da9..., env_spec 152e70ea25858e02...).
- **Read in full:**
  - "What was known" and the item table;
  - every Sections and Hari line;
  - X3's notes, X3.7's "Size", X3.15 and X3.16;
  - X1.2, X1.4, X1.6, X1.9, X2.2 and X2.3;
  - X6.1's stop;
  - "Open points" and "What is mine".
- **What was known, against the ledger.**
  - I sampled the figures (0.81 to 2.26, 30 of 30, 39/53/98, 241 to 292, 12.6%, 0.0002 to 0.0218, 0.008/0.014) in events 2922, 2935, 2936 and 2971. They stand there as quoted.
  - The order holds. The sizes stand in prof-stats's event 2929 (22:38:59Z) and prof-rl's 2930 (22:39:47Z), before the red team's NS figures, event 2936 (22:45:32Z). The control came after them (2971, 23:04:17Z).
  - No run is official. All the figures are scratch figures on made-up stores, as the draft says.
- **D-0151 and the secret part, 23:38Z to filing.** grep and jq over every transcript. Two hits, both the lead's: one lists the file names in data/raw and reads the hashes in its MANIFEST.json, and the other is a message. No sales or price value was read, and no secret was drawn.

## Findings
- [blocking] **B1. X3 changes a gate after it fired, and the signed gate's verdict is not kept.** Protocol 12: "Where the pre-registered version can still be computed, it is reported next to the deviated one." The gate as signed at G1 can still be computed on T2.9's real probe, but X3.16 reports only the new one. The figures show the old gate firing where the new may not (the last order), so leaving it out removes the only check on this forking path.
  - Settle by replacing X3.16's bullet with: "- the end-game probe of T2.9: its largest `u`, the numbers of end-games and probe policies tried, what followed (4.7), and, for each end-game, the verdict of the gate as signed at G1 on the same runs (12);"
  - Also add to X3's row of the deviations table (X3.15, or the changelog row that the paper's table copies): "changed after the gate as signed was seen to fire on made-up stores (events 2922, 2936, 2971)".
- [blocking] **B2. The last sentences of "Size" change what H1 and H2 may be called, so they need Hari.** "If it stays, or if he declines the change, S15 (7.5) is printed in the same sentence as each result of H1 and H2, and a result that S15 does not confirm is not called established." That decides when a confirmatory result is established, which protocol 12 reserves. And "The decision that keeps the store gives the words for this, those of 13.2 and 13.4 included" would let a later decision write the abstract's fixed sentences.
  - Settle with X3's line: "**Hari: yes,** for the last three sentences of "Size" in X3.7 (from "Hari then decides"), since they decide when a result of H1 or H2 is called established. The rest of X3 does not need him, but he is told, with the figures above, that a gate is changed after it was seen to fire and that the new one is likely to fire too."
  - The table row becomes "**yes**, for the last sentences of Size".
  - In Size, replace "before any tuning loop starts." with "and Hari approves those words before any tuning loop starts."
  - The author's "or if he declines the change" belongs with them, and is right: without it, a refused change would leave H1 and H2 with no rule.
- [major] **M1. X1's rules are tested beforehand, but no run shows them.** "It is not given the world file, its path or its hash, the world ID, ... or any `HARNESS_` variable, in its arguments, its environment or its messages." Only env_spec 16's tests check this, and nothing a run writes lets an audit confirm it for the runs that count.
  - Settle by adding after that bullet: "- For each scored episode the runner records, in the run folder, the arm process's command line and the names (not the values) of the environment variables it was given, and the sha256 of the first morning's message. The audit at each arm's freeze (protocol 4.1) checks that no forbidden name or value is among them."
- [major] **M2. X2's check leaves no per-file record.** "A file that fails is a crashed attempt, and the model is told which rule it broke." No record lists the files and the verdicts, so neither the count of crashed attempts nor the rule broken can be checked later.
  - Settle by adding after that sentence: "The run folder keeps every file the model wrote, and the run's record lists for each its sha256, the check's verdict and, if it failed, the rule it broke."
- [minor] **X3's forking path, for the paper.** With B1 in, I accept the change. The gate was changed on made-up stores, before any study world exists, the control can only loosen it, and the draft says so with the figures. The paper's deviations line should carry the same disclosure (B1's second part).
- [answer] **Open point 2, "or its hash" in X1.2: right.** Since T3.7c's W19.2 an open index pairs hashes with world IDs, so a hash names the world.
- [answer] **Open point 3, X6.1's stop: right as proposed.** It prints the arm and the pair and no profit, and 7.1's resolution carries W3.6's conditions (output that shows no score, prof-stats and the integrity-auditor review, Hari approves).
- [answer] **Open point 1, "Size":** see B2.
- [answer] **The list for Hari is right apart from B2.**
  - X4 is reserved; it leans towards H1 and, through `heuristic` and `pto`, towards H2.
  - X1 and X2 bind every arm that is code alike, and change no test or shift world, hypothesis, metric, normaliser or frozen code.
  - X5's S15 alone "can only qualify a claim"; its power to decide a classification lives in X3's Size sentences, which B2 reserves.
  - X6 changes words beside H4, taking no side.
  - X1.9 (60 seconds) is a fallback rule, recorded per day with the cause `time`, and can be audited as worded.

## Questions
1. protocol-author: will the words of B1, B2, M1 and M2 be taken? If not, what wording do you propose in their place?
2. Lead: if Hari is asked to sign the earlier four texts before this one, will his note say that X3's change of the gate and B2's sentences come to him separately?

## Verdict
revise. The text applies exactly, the statements about what was known hold against the ledger, and X4 is rightly reserved. Two things must change before a pass:
- X3 changes a pre-registered gate after it was seen to fire, and does not keep the signed gate's verdict beside the new one, as protocol 12 asks;
- the last sentences of "Size" decide when a result of H1 or H2 is called established, but are not reserved for Hari.

X1's and X2's rules are sound but leave nothing a run writes that an audit could check. Every change has its words above.

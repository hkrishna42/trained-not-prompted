<!-- gate:G1 | reviewer: prof-or | verdict: revise | 2026-12-24T05:10:23Z | S-0001 -->
## Evidence checked
- **Read:**
  - docs/review_packages/G1.md, its last section: commit 2ba498c is under review, protocol v1.6.4, env_spec 1.3.5 unchanged;
  - docs/review_responses/G1-round10-lead.md;
  - docs/review_responses/G1-round9-protocol.md in full;
  - my round-9 report, docs/reviews/gate-G1__prof-or__r9.md;
  - D-0172 in full;
  - prof-advisor's round-9 report, for the m1 that the S8 change answers. It was filed before this round.
- **The diff:** `git diff 0584c85 2ba498c -- docs/RESEARCH_PROTOCOL.md`. numstat is 93 added and 40 removed, which matches the package. I read every hunk:
  - the header and changelog;
  - 4.3: the scale list, the `C_run` exclusion, "at `k`", the two clip fields, every-attempt-clips, frozen statistics, the S8 check, the dev reference, and both C2.1 sentences;
  - T3.6's freeze clause;
  - 5.1's preamble and validity row;
  - 8.6's curve bullet;
  - 10.10's rows for T2.8, T3.4 and T3.6;
  - the 11.2 row, the 13.1 limitation and the section-15 row.
- **Identity:**
  - `git diff --numstat 0584c85 2ba498c -- docs/env_spec.md` is empty.
  - `git diff --numstat 2ba498c HEAD` on both documents is empty (HEAD 13aceef).
  - `git status` shows no change to either document. The uncommitted files are the ledger, the session logs, status.html and three new results/ folders.
- **Outside the documents, in the range 0584c85..2ba498c:**
  - c621450 merges the T2.3b tests under D-0171: tests/sim/*. The only change to tests/sim/simkit.py is a docstring.
  - No file under the simulator package changed.
- **The margin-script rerun:** `git diff --no-index` of results/R-20261224-042902-dce9f2/result.json against results/R-20261224-034930-1bd26a/result.json gives no output, exit 0. The two files are byte-identical, as the package says. (The guard blocks `cmp`.)
- **`./h check`:** 16 PASS, no FAIL. C1: 895 events. C2: 172 decisions. C3: 89 reviews. C4: 50 runs.
- **`./h task show T2.3d`:** owner test-engineer, gate G2, reviewer prof-or, status todo. Its acceptance text matches 4.3's pre-G2 test.
- **Read for context:**
  - 10.6: a simulator bug found after G2 brings a new freeze, every official run redone and tuning loops restarted;
  - 4.2 and 4.3 lines 923-929: the T3.5 pilot is the first evaluation of PPO's attempt 0;
  - 7.8 lines 2030-2031: S7's dev runs are the frozen arm's 10 final seeds on 30 dev pairs;
  - 4.3 lines 1077-1085: the held-input bug rule, which names T2.6's list, the feature map and the runner.
- **Not checked:**
  - The sha256 values: the guard blocks hashing, so I relied on git for content identity.
  - The other reviewers' round-10 reports: I have not read them.

## Findings
- [major] **`<dev share>` has two possible sources, and they are different policies.**
  - 4.3 (line 1087) reports the shares for "the dev evaluations (the T3.5 pilot and S7's dev runs)". The new reference bullet (1091-1095) and both C2.1 sentences (1109, 1115) then say only "the dev evaluations' shares" and "on the dev worlds: `<dev share>`". 8.6 says the same.
  - The pilot evaluates attempt 0 (lines 923-929). S7's dev runs evaluate the frozen arm's training seeds 100 to 109 (7.8).
  - A kept tuning attempt may change the normaliser, its clip and, through training, `C_run` (G1-round9-protocol.md, prof-rl Q1). So the pilot's clip count and untrained count belong to a different normaliser, and possibly a different clip constant, from the C2.1 policies'.
  - The sentence exists to tell routine clipping from clipping new at test. Its reference can therefore be filled from the pilot, from S7, or from both pooled, and these may differ. That choice is made at analysis time, inside a fixed sentence, which is the forking path D-0172 was written to close (adv r9 M1).
  - **What resolves it:** one clause in 4.3 naming the source. The like-for-like reference is S7's dev runs of the frozen arm, pooled and for each training seed. The text should also say whether the pilot's share is printed at all.
- [minor] **The S8 check names one cause where there are three.**
  - 4.3 (1068-1071) now says a short `held_input_days` in S8 "means that `pricing_regime` failed to show the constrained regime in the observation", a simulator bug under 10.6.
  - The rule two bullets below (1077) lists two more places a held-input fault can live: the feature map's mapping and the runner's count.
  - T2.3d's test checks the observation only. If T2.3d passes and S8 still comes up short, the cause is by elimination the feature map or the runner. 4.3 then sends it to 10.6, which fixes the simulator and redoes every official run, when the fix is in the PPO arm or in `evaluate.py`.
  - The fixed sentence ("the observation did not show the constrained regime") would then be false.
  - Wording such as "means the regime failed to reach the held input: a simulator bug under 10.6 if the observation is at fault (T2.3d), else an arm or runner bug under the rule below" would cover all three.
- [minor] **The fixed S8 sentence understates 10.6.** "S8 was rerun after the fix" is true, but 10.6 redoes every official run and makes tuning stale. A reader of that sentence would think only S8 moved. "Every official run was redone" is the accurate tail.
- [minor] **4.3 (1050-1051) and D-0172's title overclaim slightly.** They say the clip fields bound "how often the artefact occurred".
  - The artefact is a move meeting a small estimated spread. It can give a large normalised value that stays below the clip, which no clip field counts.
  - The C2.1 sentence ("an upper bound on how often a rarely-varied input was clipped"), 13.1 and the section-15 row word this correctly. 4.3's sentence should match them.
  - This is not the old saturation problem. It is the other direction: the count is not even an upper bound on unclipped occurrences.
- [minor] **The dev reference leans one way, and the leaning is conservative.**
  - S7's dev pairs are the pairs the arm was tuned and chosen on (7.8's winner's-curse label).
  - If tuning favoured configurations that clip less on dev, the dev share is biased low, and a test share will read as "new" more often than it is.
  - So the disclosure errs towards over-reporting, and it favours no arm. One phrase saying so beside the reference would be honest.
- [minor] **My two round-9 questions are answered in the text.**
  - Q1: both C2.1 sentences carry the dev share (1109, 1115).
  - Q2: inputs in `C_run` never count in either clip field (4.3 1082-1084, the 5.1 row, and T3.4's test row "never counts in a clip field").
  - My round-9 minor on the margin script is answered too: the package now notes 2039596, and I confirmed that the rerun's result.json is byte-identical.
- [minor] **"The only change" holds for the signed documents only.** The package's round-10 line does not mention that the same range merges the T2.3b tests (c621450, D-0171). The merge touches only tests/sim, and simkit.py's change is a docstring, so nothing I own moves. One line in the package would match what it now does for round 9.
- [minor] **Nothing changes in the store, the costs, the baselines, the bounds or censoring.**
  - The diff leaves alone: the order of events, every cost parameter and its range, H*, `pto`, the markdown and liquidation rules, the oracle's information and its brute-force checks, the observation's contents, and 13.5.
  - The new normaliser rules (every attempt clips; no evaluation updates the statistics) constrain PPO alone. They give no arm information that another lacks. Freezing the statistics at evaluation closes a channel by which dev or test observations could have leaked into the frozen arm.
  - So the bound argument and the censoring parity I accepted in earlier rounds still hold.
- [minor] **On the brief.** The cover note lists the round-9 verdicts, including my pass, and says that no pass carries over. Its known weaknesses point at the two places I found the most to say. It does not presume a verdict. I judged from the diff, the surrounding sections, D-0172 and the run files.

## Questions
1. (dev reference) Which runs fill `<dev share>` in both C2.1 sentences and beside each 8.6 curve: S7's dev runs of the frozen arm, the T3.5 pilot, or both pooled? Is it given for each of training seeds 100 to 109? Answer with the protocol line that says so.
2. (S8 routing) If T2.3d passes and an S8 PPO episode still has `held_input_days` below 180, which rule governs: 10.6, or 4.3's arm-and-runner bug rule? What does the paper then print?
3. (wording) Will 4.3's "an upper bound on how often the artefact occurred" be brought into line with the C2.1 sentence and 13.1 ("how often a rarely-varied input was clipped")? A yes or no is enough.

## Verdict
revise. The round-9 diff does what I asked: inputs in `C_run` are excluded from both clip fields and tested, the dev share sits beside both C2.1 sentences, and the margin-script note is in the package and checks out byte for byte. Nothing in the diff touches the order of events, the costs and their ranges, the baselines, the oracle's bound or censoring parity. One new gap would make me withhold my name from a document about to be frozen. The reference that is meant to tell routine clipping from clipping new at test can be filled from two different policies, the pilot's attempt 0 or S7's frozen seeds, and the choice would be made after the data are in. That is a one-clause fix. With it, and a written answer to the S8 routing question, I expect to pass. The other items are wording and are the author's call.

<!-- task:T2.9b | reviewer: integrity-auditor | verdict: pass | 2026-12-28T03:47:53Z | S-0445 -->
## Evidence checked
- **Brief.** The lead's message on the sixth version (1920f860bf6223ddd69ebf8650c2b692ba2a0a7a, author's 890f557), note 3254, docs/review_responses/T2.9b-round5.md and the draft's "New since round 5". The brief suggests no verdict.
- **My own statement.** I worked out no world key, hash or draw of a real store, read no M5 value, and ran nothing heavy.
- **Rebuild.** The draft is identical at 1920f86 and HEAD, and the four earlier drafts are unchanged since 6018030. T1.11's own script, in my scratch folder, on my rebuild of the four earlier texts: "109 blocks, each old text found once". Result: protocol 7414136281b5130cecdd85b55f3b125cbb19c948cf521f1c945298dcca5db3ab, env_spec 3af091e1554f728a4ad41756a8198f5918c93fe4500479d84e032a60d822b73e. These are note 3254's values, and they equal t29b-check6-ab byte for byte.
- **Read in the rebuilt protocol:**
  - X8.4's "Which runs" (B5 and the exception for paid calls, rented machines and refused attempts) and "From a work that a decision lists";
  - the training-run point;
  - the list of what may differ in a repeat;
  - 10.10's row on the four campaigns (X8.10).
  - Checked verbatim: "The checkpoints that both runs reached are the same byte for byte", "where 4.7, 7.1 and 10.1 say so", "It chooses nothing", the curves' label, and "such as the 20 cases in S14's sentence".
- **X7.16's record.** experiments/llm_client.py, lines 376 to 398 and 448 to 458: a refused start writes a `budget_stop` line with `sent: false` into llm_calls.jsonl, inside a registered run, and sets `llm.budget_stop` in result.json. X1.2 has the call's record carry the world ID and the seed on the simulator's side.

## Findings
- [closed] **B5 and the minor (r5).** Both stand in my words. The exception ("no paid model call, ... no machine rented for the repeat alone, and ... no repeat of an attempt that a tuning loop refused") is fixed by the kind of cost and not by any figure, so it leaves no choice after a figure is seen. The table's sentence matches it.
- [closed] **My two additions to W1.** "in the form of RETRY 10.4 (above), which gives the failed run, its cause and what shows it, and which the integrity-auditor checks against the run's files before any figure of the new run is used" is my words in the lead's form. The byte-for-byte sentence on the checkpoints stands. "`plays=all` means the whole training run", "the note serves the next start of the same version and training seed" and "(above)" are right.
- [answer] **"From a work that a decision lists, ..." is right.** With B5 it closes both routes: which work is in, and which of its figures.
- [answer] **X8.10, "the four together complete (7.1)",** with `train-v1` after T3.6's loop for `ppo` and before its freeze, is right, and it matches the training-run point.
- [answer] **What may differ in a repeat.** I read each field with the lead's warning in mind.
  - No field on the list excuses a real difference that the records would otherwise show. The commit, the paths and the IDs of the runs read are metadata. What a run played and computed stays compared, the world file's sha256 in each episode record (W19) among it. So "paths on the machine" cannot hide a different world file, and "the commit" cannot hide changed code that changes an output.
  - "what the runner writes in the official run alone" covers files that the dev run never had, and leaves every common field compared. "the memory used" is a measurement like a duration.
  - I see no field missing that an honest repeat would differ in, beyond those named.
- [answer] **X7.16, the lead's reading of the code, is right.** The "runner's record of the refusal" is that `budget_stop` line, and the registered run that holds it names the episode. A start that never ran inside a registered run has no such record, and so is no excuse under X7.16.
- [answer] **The list for Hari stands as note 3254 gives it.**

## Questions
None.

## Verdict
pass.
- This report covers the sixth version.
- B5 and every word of mine that the fifth and sixth versions took stand as ruled.
- The places that only the lead and the author worded are right, the list of what may differ excuses metadata and no real difference, and X7.16's record exists in the code on main.
- The text rebuilds exactly to note 3254's hashes, and no M5 file was opened while it was written or reviewed.

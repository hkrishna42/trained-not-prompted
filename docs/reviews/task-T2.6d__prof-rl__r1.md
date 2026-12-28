<!-- task:T2.6d | reviewer: prof-rl | verdict: revise | 2026-12-27T22:41:23Z | S-0445 -->
## Evidence checked
My part is V4, V6, V7, V12 and V17: does any of them touch an arm, a seed or `ppo-ref` in a way that is not named? I did not review the other items as such.

**My statement on looking ahead.** I have opened no M5 sales or price value and looked up no published M5 figure. I have worked out no world key, no hash of a world ID, no random number from a key, and not which worlds a format of the ID would pick. My earlier work in this context was on T3.3. I did not rule on any of V1 to V17.

**Read.**
- `docs/review_packages/T2.6d.md`; the draft `docs/review_responses/T2.6c-amendment-draft.md` in full (no change since eaebb89); `T2.6c-words.md` in full; D-0307 and D-0308; ledger events 2875, 2886 to 2888, 2890, 2897, 2898 and 2922; `T2.9a-questions.md`; part V of `T1.11-for-hari.md`; sections 2.5 to 2.7 of `T2.6c-gaps.md` as context.
- Both documents after three amendments, in `t26c-amended-1/`. Protocol 3.2 to 3.5, 4.1 to 4.3, 4.7, 4.8, 5.1, 6, 7.1, 7.5 (S8, S9), 8.1, 8.2, 8.7 to 8.9, 9.8, 10.1 to 10.10 and 11.2; env_spec 12, 12.1, 13, 14.5 to 14.7.
- `src/storegym/world.py` (loader and seal), the head of `experiments/evaluate.py`, and the task records of T2.4, T2.6, T2.6b, T2.8, T2.12, T3.3a and T3.5.

**Ran.** `git diff prereg-v1 HEAD` on both frozen documents: no difference. `./h check`: no line other than PASS. I did not rerun the block script or recompute the sha256 of the amended pair (the guard refuses it); I rely on the lead's check for both.

**Asked, and found in order.**
- **V12 and V11 against the tuning budgets.** T2.12 needs gate G2, and the pilot, T3.5 and T3.6 come after T2.12. So no tuning attempt can exist when the worlds are written again before G2. After T2.12 only 10.6 allows a rewrite, and 10.6 already restarts every affected loop with its full budget. The freeze of the open worlds protects tuning parity: attempts 1 and 30 play the same files.
- **V4 against H1 and H2.** `P_test`, `P_LLM`, C2.1's input-day shares and S13 all stay on the twelve free-regime worlds. PPO's held set `C` still holds `pricing_regime`, because "unshifted, unvaried" excludes S8 (V4.8 keeps this). S8's worlds keep the key, so their pairs keep the test pairs' shocks. The uniqueness key already has the regime.
- **V7 against `ppo-ref`.** Training seeds 200 to 202, the 36 worlds, the base key and the outermost level are unchanged. One function for training and test is right.
- **V6 against `ppo-ref`.** It plays shift worlds, so V6 also waits for its freeze. That only delays an opening and touches no result.
- **V17.** No arm, tuning metric, normaliser or test reads `static_profit`. It stays null in every dev run. 10.2 keeps the official file from the author of an arm that is not frozen, and 10.4's and 10.8's comparisons cover the new field.

## Findings
- [major] **V1.4, V6 and V12 call files "open" that no arm's author may open, and nobody looks for it.** Protocol 4.8 says that a designer may know "no world's true parameter values". V1.4 and V12.1 now name an "open record" and "open worlds" beside a sealed set, and V6.7 describes what an arm's author may know of the test stores only.
  - *What the open files hold.* The train and dev world files hold every item's true elasticity, level and dispersion. The open record, as `T2.6c-gaps.md` plans it, holds `log_r` by SKU for every train and dev world. The same record holds the list of fixed inputs that `experiments/ppo/train.py` needs, so PPO's author is led to open it.
  - *Why it matters for the test.* The train-and-dev parameter file holds the chain-wide elasticities, which apply to the test worlds too (L2). For band-edge and wrong-sign SKUs `r = 1` in every world, so that file gives their true test elasticity exactly.
  - *Why the present audit misses it.* 10.1 closes `by_sku.jsonl` of dev runs to these authors because it uses true parameters, and V6.2 searches for L3's files only. The parameters themselves lie in files that no search names.
  - *Direction:* for us, on H1 and H2, since the arms with the most tuning freedom are ours.
  - *Words,* protocol 4.8, "Designer knowledge". Old: "shift worlds. The authors of `heuristic` and `pto` build". New: "shift worlds. So until an arm is frozen, its author opens no world file, neither of T2.6's two records and neither of T2.4's parameter files. Programs that the author runs may load train and dev worlds as env_spec 14.7 allows. "Open" in 10.10 means outside the seal, and not free to that author. run-operator or calibration-analyst gives the author T2.6's list of fixed inputs (10.10), the event names and the shift levels in a file of their own, without a draw or any fitted value. An opening is a deviation (12), and 4.1's audit looks for it. The authors of `heuristic` and `pto` build".
  - The search in V6.2 has to follow (next finding). The integrity-auditor should say whether this goes to Hari. His page would need one sentence.
- [major] **V6 closes a test world's draw and leaves its shocks open.** V6.1 forbids anybody to work out "a test world's draw from its key". In both documents "draw" is the parameter draw, and the demand shocks are a second stream from the same key (env_spec 13). The keys are left open and the test seeds are printed in protocol 6. So a person could work out all shocks of the 120 test pairs without opening a file, and the text would not forbid it. The search in V6.1 and V6.2 looks for paths and openings, and such a computation leaves neither. This is about people, and holds whatever the board rules on a secret part of the key; with a secret part the words do no harm.
  - *Words,* V6.1, second bullet, in both wordings: "or works out a test world's draw or its shocks (env_spec 13) from its key".
  - *Words,* V6.1, last bullet: "searches the session logs of that arm's author for these paths, and for commands that work out such a draw or such shocks."
  - *Words,* V6.2: "at each arm's freeze, from the session logs of that arm's author: every opening of a file that 3.5 (L3) or 4.8 keeps closed, and every command that works out a test world's draw or shocks."
- [minor] **V7.1, "at a level of T2.6's record", no longer says which record.** V1.4 makes two, and by the first finding `ppo-ref`'s author may open neither. *Words:* "at a level that T2.6's extension-rule decision records (8.2)". That decision is open, and it has the added levels, lead time +6 among them.
- [minor] **S8's episodes have no count, and V4 makes this visible (the package's weakness 7).** With V4.1, the 120 and 1,200 of 4.1's table mean the free regime only. 7.1's row-count check would then list every S8 record as extra. It touches PPO's ten training seeds. If prof-stats wants it settled here, *words* for 7.1, a bullet before "For `shift-v1`": "**For `tier1-v1`,** 4.1's counts are of the free regime. Each of S8's eight arms (7.5) has 120 further episodes in the constrained regime, and `ppo` has 1,200, 120 for each of its 10 training seeds." prof-stats decides.
- [minor] **Two task texts contradict V12.** T2.6b's acceptance asks for its count "before any test world is sealed", yet it depends on T2.6, which now seals on writing. T2.12's acceptance still has it freeze `test-worlds`. The protocol governs (D-0081), and V11 covers a change that T2.6b might cause. The lead should record how both texts are read, so that no reviewer fails them later.

The brief hinted at no verdict. The package points to the evidence and names its weaknesses.

## Questions
1. Is there a rule I have missed that keeps an arm's author from opening a train or dev world file, the open record or the train-and-dev parameter file, and a search that would find it? If so, quote it, and the first finding becomes a pointer.
2. How does PPO's author receive the list of fixed inputs without seeing the draws in the same record?
3. Does "draw" in V6.1 mean the shocks too? If so, the text should say it.

## Verdict
revise. V4, V7, V12 and V17 touch no arm, seed or `ppo-ref` in a way that changes a result, apart from two small wordings. V6 does its work for the test stores' files, but it leaves two gaps that bear on H1 and H2: the word "open" on files with true parameters that 4.8 already denies to every designer, and test shocks that can be worked out from an open key. Both are repaired by the sentences above, with no change to a world, a seed or a budget. I ask for them now because the text goes into frozen documents and a later repair would be another amendment. With these words in, or an answer that shows why they are not needed, I expect to need only the changed blocks.

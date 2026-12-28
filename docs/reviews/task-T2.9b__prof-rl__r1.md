<!-- task:T2.9b | reviewer: prof-rl | verdict: revise | 2026-12-28T00:29:13Z | S-0445 -->
## Evidence checked
- Read in full: `docs/review_responses/T2.9b-amendment-draft.md` (first version, commit b667b55, merged at 11c7f8b), the package `docs/review_packages/T2.9b.md`, and X1 and X2 (and, before this, X3 to X6) of `docs/review_responses/T2.9a-words.md`.
- Read in place, in the pair after all five texts (`scratchpad/t29b-amended-1/protocol.md` and `env_spec.md`): protocol 4.1, 4.2, 4.3, 4.6, 4.7, 4.8, 5.1, 5.4 (first half), S15 and the count in 7.5, 7.6, 9.4, 9.5, 9.7, 9.8, 10.4, 10.8, the 10.10 rows T3.6 to T4.8; env_spec 11, 14.4, 14.5, 16 item 14, and the fallback lines of 14.2.
- Rulings compared with the text: events 2938, 2940, 2941, 2971, 2974, 2975, 2976 and D-0310.
- Code, to see what the words will meet: `experiments/evaluate.py` on this checkout (`load_arm`, `play`, `summarize`, `model_call`, `converse`, `episode`) and on T3.1's branch (d5ac461), `src/storegym/access.py`, `experiments/arms/pto.py` and `random.py` (use of the seed). `grep -rn PYTHONHASHSEED experiments src tools` finds nothing.
- `./h task show` for T3.9, T4.2d, T4.6 and T4.8.
- `./h check | grep -v PASS`: empty. `./h run list --kind official`: empty. `git diff --stat prereg-v1 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`: empty, so neither frozen document is edited.
- I have worked out no world key, no hash and no draw of a real store, and read no M5 value and no score of any arm on a study world. I did not open another reviewer's report on T2.9b; I saw one file name in a listing.
- Not checked: that each old block is found exactly once (I did not run the block script) and the sha256 values in the header. X5 and X6 I read for their effect on arms only; their statistics and economics are for prof-stats and prof-or.
- The package hints at no verdict. Its list of weaknesses is candid, and I judged the draft itself.

## Findings

- [blocking] **X1.2 leaves out the arm's own files, and so forbids `ppo` and `llm-A-practice` to play as written.** "It is given" is a closed list: spaces, seed, "its own configuration if it calls a model", observation, `info`. A trained arm also needs a checkpoint, and somebody must say which of the ten. The practice arm needs its playbook. In a `tune` run the checkpoint lies in the run's folder, so its path holds the run ID, which the next bullet forbids. And today `train_seed` in the record is read from the arm (`act.train_seed`), although it is an identity field that the analysis keys on. Words:
  - In X1.2, "the arm's seed, its own configuration if it calls a model and, each morning, the observation" becomes "the arm's seed, its own files and, each morning, the observation".
  - New sub-bullet after "It is not given ...": "**Its own files** are its code and what that code reads: fitted parameters, a checkpoint with its normaliser, and for an arm that calls a model its configuration, prompt and playbook. The runner puts what the code reads into the arm's temporary directory under fixed names, so that no path or file name that the arm is given names the run, the world or the pair. Which checkpoint of a trained arm plays is the runner's choice, and `train_seed` in the record comes from the runner and not from the arm."
  - Direction: none on honest arms.

- [major] **X1.9: one stall costs a whole episode, and that is too harsh.** A fallback day orders nothing (env_spec 14.2), so after the process is ended the store runs empty and the episode's NS collapses. One stall of 60 seconds on a busy machine, in an official episode, would do this to `pac-A`, with no retry. A prompted model that times out loses one day. C3.2 is confirmatory, and `pac` is a rival of `ppo` in S1, so the rule must not lean against it by accident. Restarting without limit is no answer either: a file that hangs every day would cost three hours an episode. So: one new start, then ended. The extra fallback day below keeps 10.8 working as it stands: if one run was ended and the other was only slow on the same day, the next day has the cause `time` in exactly one of them. (Left over: the other run is slow on that next day too. I accept that.) Words, for the first two parts of X1.9:
  - "**The policy's process** (env_spec 14.5). The runner keeps the clock, from sending the morning to receiving the answer. An answer that comes after the 5 seconds is thrown away, and the next morning is sent once it has come. If none has come after 60 seconds, the runner ends the process. Loading the file belongs to no day and has the same 60 seconds."
  - "The first time in an episode that the process ends, by the runner or by its own doing, or sends back what is no JSON, that day and the next get a whole-day fallback, and on the morning after them a new process plays on, with an empty state and the same seed. The second time, that day and every later day get one, and no new process is started. A file that cannot be loaded is tried once more, at once and in a new process. If that fails too, every day left gets a whole-day fallback, and in the loop of 9.8 the attempt is a crashed one."
  - "The cause is `time` on a day whose 5 seconds ran out and on every fallback day that follows because the runner ended the process. Where the process ended by its own doing or sent what is no JSON, the cause of that day and of the fallback days that follow from it is `exception`."
  - Direction: slightly towards `pac`, so against `ppo` in S1 and towards `pac-A` in C3.2. Not measured.

- [major] **X1.9: a policy that uses up the memory loses its episode from the analysis instead of being scored.** "If the system ends the process, for want of memory for instance, 10.4 holds" makes it an infrastructure failure: one retry, then "not completed" and missing. A file whose memory grows each day would do this on the hardest pairs, and missing is kinder than a bad score. 10.4 itself says that a crash in a policy's own code is no infrastructure failure. Words, in place of that sentence: "If the system ends the process, for want of memory for instance, 10.4 holds the first time. If the system ends it in the retry as well, that is the policy's own doing: the retry goes on under the rule above and its episode is scored. In the loop of 9.8 the rule above applies at once."
  - Direction: against `pac` where its file is at fault, none otherwise.

- [major] **X1.9 covers `pac` only. For `heuristic`, `pto`, `ppo` and the wrappers of the language-model arms, nothing says what an ended process is.** 10.4 lists "loss of the machine or process", so a bug that ends an arm's process could be read as infrastructure and retried, while the same bug raised as an exception fails the run for good. Words, protocol 9.4, "Arms without model-written code": "An exception, or an action outside the action space, is the programming error" becomes "An exception, an action outside the action space, an answer that is no JSON or has the wrong shape or type, or the end of the arm's process by its own doing, is the programming error". And at the end of that bullet: "These arms have no time limit. If the system ends the process, 10.4 holds. The code of a language-model arm, as distinct from the model's reply, falls under this bullet too."
  - Direction: none known.

- [major] **X1.2: with a new process for each episode, Python's string hashing is drawn anew each time.** The order of a set of strings can then differ from one process to the next, and with it an arm's actions. Nothing in the repository fixes it. This would break 4.7's order test, 10.8's exact reproduction and X6.1's identity check, whose failure message is "an arm saw the shift, or a run is wrong". The files that a model writes are the likely place. Words, at the end of X1.2's first paragraph: "It is started with Python's string hashing fixed (`PYTHONHASHSEED=0`), the same for every arm, so that the order of a set does not change from one process to the next."
  - Direction: none.

- [major] **9.8, random numbers (my open point 5): yes, put it in, and as a rule that is checked.** `numpy` is allowed, so `numpy.random.default_rng()` without a seed passes today's list. Words, in X2.2 after "no assignment to an attribute of an imported module": "; of `numpy.random` only `default_rng`, and never without an argument or with `None`. A file draws random numbers only from a generator made with the arm's seed, alone or together with constants or the number of days it has played."
  - Direction: none; it spares `pac` a failed order test that nobody had warned the model of.

- [major] **9.8, three crashes "for the same reason": define it, narrowly.** The loop is a script, so it needs a rule. A wide reading ends `pac`'s tuning early. Words, new bullet after X2.2's second: "Two crashed attempts have the same reason (4.2) only if the check refused both files under the same clause of the list above, or both could not be loaded and raised the same type of error, or both passed the 60 seconds while loading, or neither reply was a complete file. A file refused under several clauses has the first of them, in the order of the list, as its reason."
  - Direction: towards a fuller budget for `pac`.

- [major] **9.8: the model must be told the rules it is judged by, and not only the allow-list.** An author of `heuristic` knows 9.4's clock, the keep rule with its new condition and the rule against end-games. The model in the loop knows only what the script tells it. An attempt with a higher score that X4 refuses would look to it like an error. Words:
  - In X2.2, after "gives the model this list in full before iteration 0": ", together with 9.4's rules for its file (the 5 and the 60 seconds, the one new start, and what is played on a fallback day), the keep rule of 4.2 with both its conditions, and 4.7's rule against end-games".
  - In 9.8's loop, "the last attempt's diff and its results." becomes "the last attempt's diff and its results: whether it was kept, and if not, which condition of 4.2 it failed; if it crashed, the clause it broke or the type and message of the error, without paths; and for each episode the number of fallback days by cause."
  - T4.6's row (X2.3): "the whole list of 9.8 in `prompts/pac.md`" becomes "all that 9.8 asks the instruction prompt to give, in `prompts/pac.md`".
  - Direction: towards `pac`, which is the side that needs it.

- [major] **X4's lean is stated without H3, and Hari signs on that statement.** C3.2 (`pac-A` against `llm-A`) is confirmatory. The condition bites where `c` = 0, so on `llm-A`'s prompt, and hardly at all on `pac-A`, whose `c` is two standard errors. It therefore leans towards C3.2 as it does towards H1. C3.1 has `llm-A`'s prompt on both sides, so no direct lean there. Words:
  - Table, row X4, and "Effect" under X4: "slightly **towards H1**, and in the same way towards C3.2 in H3, since `llm-A`'s prompt is refused more easily than `pac-A`'s file; and through `heuristic` and `pto` towards H2; not measured".
  - X4.4: "Refusing a better one favours H1." becomes "Refusing a better one favours H1, and C3.2 too."
  - The page for Hari needs the same words.

- [major] **X4: the count alone does not show the lean.** One refusal can stand for an attempt worth 0.001 or 0.05. Both numbers are already worked out by the keep rule. Words:
  - X4.2, last sentence: "The budgets table gives, for each arm, the number of attempts that only this second condition refused, and for each of them `m_i` and the mean of the `e_e`."
  - X4.4, last sentence: "The number it refused is printed here, with `m_i` and the mean of the `e_e` of each."
  - The paper must not call this a measure of the lean: a refusal also changes what the next attempt is compared with. Add to X4.4: "They show what was refused, not how the later attempts would have gone."

- [major] **X3.6: `pac` has no one to make its comparison.** T3.9 depends on T3.7 and closes with G3. `pac` is tuned in T4.6, under G4. So "T3.9 makes the same comparison ... for every tuned arm" cannot reach the one loop that runs 30 times unattended. T4.8's row speaks of "language-model episodes". Words: in X3.6, after "for every tuned arm": " of tier 1 but `pac-A` and `pac-B`, which are tuned later. For those two T4.8 makes it, with the checks on window-end dates." In X3.14 "for every tuned arm" becomes "for `heuristic`, `pto` and `ppo`". In 10.10's row T4.8, after "the prompt loop's kept prompts": ", and on `pac-A` and `pac-B`, with the comparison of the kept version and attempt 0". The first sub-sub-bullet's "For T3.9's comparison" becomes "For T3.9's comparison, and T4.8's of `pac-A` and `pac-B`,".

- [minor] X2.2, the first scored file: 4.2 asks for attempt 0's hash in a decision before the first scored dev run, and the draft does not say which file that is if iteration 0 is refused. Add: "4.2's rule on attempt 0's hash holds for the file of iteration 0, whether it can be scored or not, and the sha256 of the file that takes its place is recorded in that iteration's run."
- [minor] X2.2: if no file is ever scored, there is no version to freeze. Add: "If no file has been scored when the loop ends, the arm is reported as not run, with the reasons."

**Answers to the open points addressed to me**
1. X1.9: neither of the two ways, but one new start and then ended, in the words above. The causes are right.
2. X1.2, the configuration: right in aim, too narrow (first finding). X2.2, the names of the static check: yes. A file that cannot be loaded is a crashed attempt: yes. The first file scored becomes the kept version: yes, with the two minors.
3. X3.6, the replays: yes, better than trajectories in every `tune` run. They cost two versions on 30 pairs for each arm, and exact equality of the rows is a useful test in itself.
4. X4.2, "every arm of the table": yes. `sft-small` is chosen by dev score without this condition; T4.8's check on language-model episodes covers it, which is enough for a stretch arm.
5. Both gaps: closed by the two findings on 9.8.

**Answers to the package's questions**
- X1, X2 and X4 for every arm alike: X1 is right once the first, fourth and fifth findings are in. X2 is for `pac` only, and rightly: the source of the other arms is read by the integrity-auditor (X1.5). X4 is right for every arm of the table.
- X3: the gate and its control are what events 2974 and 2975 asked for, `sd` and the end days included. It is a loosening made after figures were seen, the draft says so, and it says that the gate is still likely to fire. No objection. Whether the last sentences of "Size" need Hari is the integrity-auditor's to say.
- X5: S15 as a rerun of S5 makes it qualify claims in the abstract, ours included. No objection.

## Questions
1. Where will the T4.2d runner take the checkpoint of a `tune` attempt from, and what does the arm's process see of its path? An answer in the text (first finding) is enough.
2. Does any registered check so far depend on the order of a set of strings? If the author knows of none, a sentence saying so is enough; T4.2d's two-step comparison of records will show it otherwise.

## Verdict
revise. The aim of all six items is right, and the ruled words arrived intact. But X1.2 as written gives a trained arm no checkpoint. X1.9, which had no ruling, is too harsh on a single stall, too kind to a policy that eats the memory, and silent on every arm but `pac`. The loop of 9.8 judges its model by rules it is not told. And X4's lean reaches a confirmatory comparison (C3.2) that the text put before Hari does not name. All of it is wording, and the words are above. If they are taken as given, a second round can be a short check of those blocks.

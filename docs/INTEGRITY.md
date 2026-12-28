# Research integrity

Hari's instruction for this project: strong guardrails against faking data or making things up to win.
This document is how that instruction is carried out. Every agent reads it; the skill `lab-integrity`
is its short form.

## 1. The standard

A reader of the paper must be able to pick any number, follow it back to the run that produced it,
rerun that run from the public repository and get the same number. Nothing in the paper rests on an
agent's memory, summary or good intentions.

## 2. What we are guarding against

Agents rarely set out to deceive. What they do, under pressure to finish, is helpful-looking shortcuts:

1. **Stand-in data.** The real data set is unavailable, so a "similar" one is generated and the
   pipeline carries on.
2. **Typed numbers.** A result is written into a file, a table or a paragraph from memory, from a log
   line, or as a placeholder that is never replaced.
3. **Quiet substitution.** A cheaper model, a mock client, a smaller configuration or a different seed
   stands in for the one named.
4. **Selective reporting.** Failed seeds dropped, bad runs rerun, the flattering metric or split chosen
   after the fact.
5. **Tuning on the test set.** Directly, or by evaluating on it many times and keeping the best.
6. **Weak opposition.** Baselines implemented carelessly or tuned less than the method.
7. **Exploits.** A learner scoring through a simulator bug, reported as performance.
8. **Leakage.** Future or hidden information reaching a policy.
9. **Invented citations** and misdescribed prior work.
10. **Rubber-stamp review.** Work passed because the author said it was done.
11. **Edited records.** Results, reviews or decisions changed after the fact.
12. **Rewritten rules.** The constraints themselves loosened by those they constrain.

## 3. The controls

| Control | Stops | How it is enforced |
|---|---|---|
| "Blocked is an honest outcome" | 1, 2, 4 | `CLAUDE.md`, every agent's instructions, `./h task block`; the lead may not push a blocked agent to find a way |
| Registered runs | 2, 3, 4 | `./h run exec` records commit, config, seed, command and the folder it starts in, then hashes every output. An official run starts in the main checkout's top folder with committed code. Any other run that did not is a trial and backs no number. Check C4 fails on any edited or unregistered file under `results/`. What stands against a run that has ended, such as two ends, a call log that does not fit or a file that somebody removed, only the auditor or Hari can waive, for an official run under a decision that names it, and the run then backs no number. A file that was added is never waived; it has to go |
| Write guard | 2, 11, 12 | The PreToolUse hook blocks edits to `results/`, the ledger, generated paper files, raw data, filed decisions and reviews, and the harness itself |
| Data manifest | 1 | Every data file is registered as public-real, derived or simulated, each kind in its own folder; unregistered or changed files fail C5 |
| Claims ledger | 2 | Numbers reach the paper only as `\claim{...}` generated from analysis runs whose inputs are official runs (C7). A design figure, such as the smallest difference that the design can find, names the decision that defined it, and that decision names the figure. It may rest on runs of every kind but `smoke`. All of them started in the main checkout's top folder with committed code, name no test, shift or variant world, and ended before the first official run on such a world. It is printed only with its label, "design figure, from dev runs" (C7). Hand-typed decimals and percentages fail C8 |
| Mock flag and call logs | 3 | Mock runs cannot be official or cited. The harness counts the calls in `llm_calls.jsonl` when a run ends. An official run of a language-model arm fails C4 if that number is not the run's own `api_calls` (in a run that failed, one more call may have been under way), or if a finished run has none |
| Freezes | 4, 5 | Protocol, simulator, test worlds and each tuned arm are hash-frozen. Edits are blocked; lifting a freeze needs a decision, and an official run is stale once a freeze that its arm uses has changed: any that is not an arm's, or its own arm's. No episode reads the freezes `analysis`, `realism` and `fit`. An official run that plays no episode, such as the calibration, does, and goes stale with them. When one of them has changed, the analyses made under it are stale too, and so is every analysis of a stale run (C6, C7) |
| Sealed worlds: test, shift and variant | 5 | Only official runs may touch them, one campaign per arm and family of worlds; a further one needs a decision that names the arm; any other touch is refused and logged (C14) |
| Equal, logged tuning budgets | 5, 6 | Every tuning attempt is a registered run; budgets are fixed in the protocol and printed in the paper |
| Independent tests and red team | 7, 8 | Tests written before the code by a different agent; exploit audits at G2 and G3; no-peek tests |
| Citation ledger | 9 | A bibliography entry without a verified record fails C9 |
| Review board with no write access | 6, 10 | Tasks and gates pass only on a filed report with evidence; authors cannot review their own work (C10, C11); thin or contradictory reports are rejected |
| Hash-chained ledger | 11 | Each event carries the hash of the one before; any edit, deletion or reordering fails C1. Optional signing key (section 6) |
| Signed actors | 10, 11 | The hook checks that each agent signs ledger entries as itself and that nobody signs as Hari |
| Protected harness | 12 | Rules, hooks, agents, skills and policy are hashed when Hari approves them; any later change fails C0 until he approves again |
| Tripwire scan | 2 | `./h scan` flags placeholder words and literal result arrays in code and paper; only the auditor can waive one (C13) |
| Reproduction by the auditor | all | A random tenth of official runs rerun from a clean clone (T3.10); every table and figure rebuilt from the filed records in a clean clone before release (T7.7) |
| Budget ledger and vast.ai wrapper | cost | Caps only Hari can raise; rentals only through `tools/vast.sh`; overspend fails C12 |

## 4. What these controls cannot do

Stated plainly, so nobody relies on them for more than they give.

- The hooks are speed bumps with good error messages. They stop accidents and shortcuts. An agent
  with a shell that set out to deceive could write files in ways a pattern-matching hook does not see.
- The hash chain shows tampering with past events; it cannot by itself prove who wrote an event. A
  process that rewrote the whole ledger consistently would pass C1. That is why the git history on a
  remote with force-pushes disabled is the anchor, and why the signing key exists.
- A number can be honestly produced and still be wrong: a bug, a bad model, a misleading metric.
  Provenance is not correctness. The board, the red team and the reproduction audit are for that.
- Reviews by agents of agents share blind spots. The external reviewers see only the paper to reduce
  this, and Hari's own reading at G1 and G8 is the final check.
- The harness was tested with 81 self-tests, including tamper tests, in a throwaway repository. Its
  wiring into a live Claude Code session is verified in task T0.2, not before.

## 5. Hari's ten-minute audit (at G1, G5 and G8, or any time)

1. Open `harness/status.html`. Is the integrity banner green? Read any warning.
2. `./h check --deep` in your own terminal.
3. Pick three claims from the tracker. For each: `./h run show <run>`, open its `claims.json`, and
   check the inputs are official runs at a commit that exists on the remote.
4. `git log --oneline | head -30` on the remote. No force-pushes, no gaps.
5. Compare the API spend in the tracker with your provider dashboards, and the GPU spend with the
   vast.ai invoice.
6. Open one review report at random under `docs/reviews/`. Does it cite evidence, or does it only agree?
7. Read the paper's limitations and deviations sections. Do they match what you saw in the tracker?

If anything does not add up, stop the work and ask the integrity-auditor for a written trace.

## 6. Optional hardening Hari can switch on

- **Branch protection.** On the remote, forbid force-pushes to `main`. This makes the ledger's
  history tamper-evident from outside the machine.
- **Signing key.** Before `./h init`:
  `mkdir -p ~/.config/lab-harness && head -c 32 /dev/urandom | base64 > ~/.config/lab-harness/trained-not-prompted.key && chmod 600 ~/.config/lab-harness/trained-not-prompted.key`.
  Every ledger event then carries a keyed signature that C1 verifies. The hook and the permission
  rules deny agents access to that path. Keep a copy of the key somewhere safe; without it the
  signatures cannot be verified.
- **Your own reruns.** `make reproduce-tier1` on a second machine before G8.

## 7. If fabrication is suspected

Anyone who suspects it says so in plain words: a `fail` review from the auditor, or
`./h question add` from any agent. Work on the affected results stops. The auditor writes a trace of
what was found. Hari decides what is rerun and what is withdrawn. Nothing is quietly fixed.

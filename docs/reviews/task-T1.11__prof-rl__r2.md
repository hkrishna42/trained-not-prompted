<!-- task:T1.11 | reviewer: prof-rl | verdict: pass | 2026-12-25T14:19:37Z | S-0445 -->
## Evidence checked
**Read:** the round 2 package; `docs/review_responses/T1.11-round1.md` in full; D-0289; events 2440 and 2442 in full; T3.3b's acceptance; the revised draft's blocks A1 to A7, B3, B4, B5, C1 to C6, D1 to D4, the round 2 table, the merge rules and the changelog rows. In the scratch copies of the amended documents I read these places in context: protocol 1 (H4), 4.1, 5.1, 7.1, 7.5 (S4, S5), 8.6, 10.1, 10.4 to 10.8; env_spec 8 and L20.

**Commands and code**
- `git diff --stat be73a69 HEAD` on the two frozen documents: empty. `./h check`: no line other than PASS. `./h run list --kind official`: prints no run.
- `grep` for "lean" and "built into the design" in the amended protocol: no claim that lead time leans towards a decline against H* is left outside changelog history. 8.6's general sentence stays for the other held inputs, and is replaced for lead time.
- `experiments/evaluate.py`, `main`: `episodes.jsonl` is opened before the first episode, each record is flushed before the next starts, and the order is worlds, then seeds. So the failed episode can be derived from the recorded command, as W6 says.
- `experiments/refmip.py` and scipy's status table (`_linprog_highs.py`): a time limit gives status 1; the node limit is not in the table and falls to 4. So the exception for `hindsight` can be recognised from the status by SKU that 5.1 now records.
- `grep` for clock reads and random draws in `experiments/arms/*.py`, `refdp.py`, `refmip.py`, `refmodel.py`: the only time limit is `refmip`'s, and the generators I saw take fixed keys.

This is reading and searching. I ran no simulation, no replay and no test.

**Independence.** The package does not hint at a verdict. I did not look for any round 2 report. I had read the integrity-auditor's event 2440 and prof-or's event 2442, because the package names them.

## Findings

**Round 1's blocking findings: both met.**

| Finding | Where it is met |
|---|---|
| C4/C5, a second failure | C4.3: limits belong to an episode, others go into a further run. Stop 3 counts only unfinished attempts for these arms |
| C4/C5, a field the runner does not write | C5.1 derives the episode from the ledger's command. This meets the finding without new code |
| C4/C5, "identical in every field" | `run_id` is excepted in C4.3 and C4.4 |
| C4/C5, clock limits | `pac-A` and `pac-B` play one episode in each run; `hindsight` has D-0289's rule |
| A3.1, a weaker naive rule | 13.5's two triggers have their own bullet, by cause, with the right directions |

**Round 1's major findings: all met.** A3 names "flat" and "converged". A4 and B3 have `by_sku.jsonl` and T3.3b. A5 claims no sign against H*, in the title, the bullet, 8.6, the summary clause, 11.2, 15 and L20, and S4 states the lean against `pto`. C6 lists five things. My round 1 minors are taken.

**D3 and event 2442: this answers my finding.** The opening position is cut to `Q_max` cases, and `cap_i` includes the opening position after the cut, so no store opens above its capacity. The simulator's clip keeps it so afterwards. The rows in `refmip.py` and the negative order in `pto.py`'s `reorder` then cannot occur, and neither file needs a change. It rests on T2.3e building the rule as written; its proposed test "in all three the position on day 0 is at most the capacity" is the right guard.

**The points in the round 2 table that name me**

| Row | Ruling |
|---|---|
| 2, no author opens `by_sku.jsonl` of any dev run | accept. Profit by SKU on dev is feedback that no prompted arm gets, so closing an author's own file too is right |
| 3, run-operator or calibration-analyst runs the reference planners on dev | accept. The hand-over costs less than an exception for one author |
| 4, S4 leaves out 8.6's sentences on the heuristic | accept, with the clearer wording below |
| 5, T2.6b's count as a third use of shifted worlds | accept. It plays no arm and writes no episode record, so nothing reaches tuning |
| 7, 8.6's last sentence for lead time | accept as written |

Row 1 names others; I also accept `heuristic` in the file, since the headroom trigger's second figure needs it.

**What remains is minor. None holds up an item.** The merge rule allows no change but decision numbers, so these go into the draft before the merge. They need no further round from me if taken as worded.

- [minor] **C4.2 against C4.3.** C4.2 still says "such a run or episode is retried once", while C4.3 sends a group of episodes into further runs as often as needed. Replace the first words of C4.2 by: "the episode that was being played is retried once, with the same seed, inside the same campaign (4.1); what happens to the run's other episodes is said below."
- [minor] **C4.3, what is compared.** `by_sku.jsonl` is outside the identity check, though `hindsight`'s exception is read from it. In "every field of the episode record except `run_id` and every array of the trajectory file", replace the last part by: "every field of the episode record and of its `by_sku.jsonl` object, except `run_id`, and every array of the trajectory file". In the sub-bullet on a run with no recorded end, add `by_sku.jsonl` to the files whose sha256 the note gives. In D4.3, after "one JSON object per episode", add: "written when that episode's record is written".
- [minor] **A5.7c.** The replaced sentence of 8.6 says two things at once: how the trained arm meets the shift, and that the heuristic does the same. Only the second should go. After "are left out here" add: "; in the lead-time sentence only the words `, as the tuned heuristic does` are left out".
- [minor] **The merge, dependencies.** C6.1 says that `heuristic` has the lift cap in its formula, which is true only with B1. Add to the list of dependent blocks: "C6.1's words `and heuristic` on B1".

**For the lead, not the text:** T3.3b's recorded acceptance must gain `heuristic` as an arm that writes `by_sku.jsonl`, and T2.3e's and T2.6b's acceptances must be replaced, before any of the three is dispatched.

**By item:** A1 to A5, B1 (my part), B3 to B5, C1 to C7 as numbered in the draft, D1, D3 and D4 are fit to enter the protocol after Hari has signed G1 and approved the items reserved for him. No settled point of D-0289 needs to go to prof-advisor on my account.

## Questions
None that must be answered before this pass.

## Verdict
pass. Both blocking findings and all major ones are met in the text itself, and I checked the main ones against the amended documents and the code they describe. The replay rule can now be followed, the direction of a weaker naive rule is right, and the lead-time bullet claims only what is known. The four minors are exact changes of wording.

This pass does not cover B2 or D5, which are stubs. **Not checked:** the draft's script and whether all 128 old texts stand once (the lead reports that they do); B1's blocks B1.18 to B1.29 against their source; B1's and A7's run figures; the determinism of `pto`, `ppo` and the oracles by an actual replay; the amended documents outside the places named above.

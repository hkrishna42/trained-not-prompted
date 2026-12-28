# After Hari has signed the patch and the supplement: what the lead does, in order

`S` is the event number of Hari's signed `kit approve`. Nothing below is done before it stands in the ledger with a valid signature.

1. **The patch.** Hari's own command has applied it. The lead commits the changed harness files by name, then runs `make test-harness-pinned`, `./h check` and
   `./h freeze verify`. If one of them fails, stop and tell Hari; nothing else on this page goes on.
   Then `git check-ignore -v` on a `by_sku.jsonl`, an `llm_calls.jsonl` and a file under `trajectories/` in a run folder: each must be matched (part E4). **T2.6 does not start
   before that** (integrity-auditor, event 3385 and its third report on T3.3b).
   Every agent's worktree merges main before its next `./h`: an old `tools/harness.py` would write to the same ledger by the old rules. No official run starts while
   `git -C <worktree> hash-object tools/harness.py` differs from main's in any worktree that is still in use.
2. **The supplement** (`docs/review_responses/T2.9b-supplement.md`, at the commit that the signature names; `git diff --quiet <commit> HEAD -- <page>` must hold):
   - `./h freeze lift protocol --actor lead --decision D-0389` (the reasons stand in D-0376, D-0381, D-0387 and D-0389, with events 3750 and 3756)
   - `am_apply.py` and `am_place.py` (docs/ops/merge_day) on the two texts; both sha256 must be those of the page: protocol v1.10.0
     b54a01e56b8b59e3b1ac6a09929ebbf447524980fc5024cf90159a27ddceddb2, env_spec 1.7.0 9dc983dc9ef92ebb11a268f5ed4c52ac9460a5634255829659a267c78dd24811
   - commit, `./h freeze add protocol --actor lead --paths docs/RESEARCH_PROTOCOL.md docs/env_spec.md` (version 3), `./h freeze verify`, a ledger note with the hashes
   - protocol-author closes T2.9b, after a look at every clause of its acceptance. T7.1 owes the lines of the deviations table: D-0372, D-0376, D-0379,
     D-0380, D-0381, D-0387, D-0389.
3. **The 22 questions:** `./h question answer <ID> "..." --actor lead --signed S`, each with the row of `docs/review_responses/hari-22-2026-12-28.md`.
4. **T0.10:** it is started (event 3701) and in review. Once the integrity-auditor's verdict is a pass, `./h task done` by the lead, with event S as evidence.
5. **`./h task amend`,** each with a decision. Until then the ledger notes hold.

   | Task | What its acceptance or its dependencies lack | Source |
   |---|---|---|
   | T2.4 | depends on T2.4a, T2.4b, T2.4c, T2.6c, T2.3e and T2.10a too | `docs/ops/merge_day/brief_T2.4.md`, section 1 |
   | T2.6 | depends on T0.10 too: the signed patch seals the test worlds and keeps single-item files out of git | Q-023, Q-035, event 3385 |
   | T2.6b | the acceptance that D-0291 replaced; the full text in force | event 3911 |
   | T3.3a | depends on T3.5a, T3.3b, T4.2d and T3.5b too | events 3648, 3649, 3853 |
   | T3.5, T4.3 | depend on T3.5b too | D-0400, event 3883 |
   | T3.5a | the refusal of stale compiled files; the thread variable | D-0371, D-0377, events 3579, 3648 |
   | T3.5b | the counts that an arm's process hands back; two repaired tests; `llm.mock` in a retry from file; an episode that goes on from its file in more than one further run; a lost file and the days asked anew; an official run of any arm starts from the main checkout; what the reviews of T3.5a and T3.3b left | events 3638, 3647, 3750, 3776, D-0381, D-0389, D-0400, D-0406 |
   | T3.7f | 7.6, H4's condition 1 and 13.4's title under more than one closing note; which failures count; a file that somebody removed; a model that its own errors put behind; a run under a waiver of the harness does not count and is printed with its reason | events 3618, 3750, 3756, D-0381, D-0389, protocol 10.10 |
   | T4.6 | the fallback days and the ends of the process on file | event 3619, protocol 10.10 |
   | T5.6 | the integrity-auditor's recount of the fallback days in `sft-v1`, on file before the run that is cited | event 3705 |

6. **`docs/HARNESS.md`** follows the new commands: `git apply docs/ops/harness_patch/harness_doc.patch` (the lead makes it once the patch is final), then commit.
7. **What opens:** T3.7f and T3.5b (tests first); T5.2, once `tools/vast.sh` is repaired by the patch (its brief first looks whether the rented machine has `curl`);
   files of small groups in the public repository, after the integrity-auditor's look at the first of them; Q-039 (3), for T4.3.
8. **The bucket of Q-028,** by run-operator. Until it exists there is one copy of the files that git ignores, on Hari's Mac. So the first official run of an arm that calls a
   model, and the first with files by item, waits until the bucket exists and a copy has been compared by hash.
9. **T3.12 to T3.15,** the decisions before the four campaigns, name for each arm its freeze or, where it has none yet, the commit of its code.

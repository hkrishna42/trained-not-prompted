# After Hari has signed the patch and the supplement: what the lead does, in order

`S` is the event number of Hari's signed `kit approve`. Nothing below is done before it stands in the ledger with a valid signature.

1. **The patch.** Hari's own command has applied it. First the lead compares the approval: it names tree 2689fd627abc over 254 files and the words of
   `signed_words.txt` (red-team, event 4004). Another tree means that something else was signed. Then the lead commits the changed harness files by name, at once, because a run
   that starts before that counts as changed code, and runs `make test-harness-pinned`, `./h check` and `./h freeze verify`. If one of these four fails, stop and tell Hari;
   nothing else on this page goes on.
   Then `git check-ignore -v` on a `by_sku.jsonl`, an `llm_calls.jsonl` and a file under `trajectories/` in a run folder: each must be matched (part E4). **T2.6 does not start
   before that** (integrity-auditor, event 3385 and its third report on T3.3b).
   Every agent's worktree merges main before its next `./h`: an old `tools/harness.py` would write to the same ledger by the old rules. No official run starts while
   `git -C <worktree> hash-object tools/harness.py` differs from main's in any worktree that is still in use.
2. **The supplement** (`docs/review_responses/T2.9b-supplement.md`, at the commit that the signature names; `git diff --quiet <commit> HEAD -- <page>` must hold):
   - `./h freeze lift protocol --actor lead --decision D-0389` (the reasons stand in D-0376, D-0381, D-0387 and D-0389, with events 3750 and 3756)
   - `am_apply.py` and `am_place.py` (docs/ops/merge_day) on the two texts; both sha256 must be those of the page: protocol v1.10.0
     b54a01e56b8b59e3b1ac6a09929ebbf447524980fc5024cf90159a27ddceddb2, env_spec 1.7.0 9dc983dc9ef92ebb11a268f5ed4c52ac9460a5634255829659a267c78dd24811
   - commit, `./h freeze add protocol --actor lead --paths docs/RESEARCH_PROTOCOL.md docs/env_spec.md` (version 3), `./h freeze verify`, a ledger note with the hashes
   - protocol-author closes T2.9b, after a look at every clause of its acceptance. T7.1a owes the lines of the deviations table: D-0372, D-0376, D-0379,
     D-0380, D-0381, D-0387, D-0389, D-0419 (3) if fewer than ten items stand behind the count of plans without a markdown, and D-0409 for each number that T2.4 leaves out.
3. **The 22 questions:** `./h question answer <ID> "..." --actor lead --signed S`, each with the row of `docs/review_responses/hari-22-2026-12-28.md`.
4. **T0.10:** it is started (event 3701) and in review. Once the integrity-auditor's verdict is a pass, `./h task done` by the lead, with event S as evidence.
5. **`./h task amend`,** each with a decision. Until then the ledger notes hold.

   | Task | What its acceptance or its dependencies lack | Source |
   |---|---|---|
   | T2.4 | depends on T2.4a, T2.4b, T2.4c, T2.6c, T2.3e and T2.10a too | `docs/ops/merge_day/brief_T2.4.md`, section 1 |
   | T2.6 | depends on T0.10 too: the signed patch seals the test worlds and keeps single-item files out of git | Q-023, Q-035, event 3385 |
   | T2.6b | the acceptance that D-0291 replaced; the full text in force | event 3911 |
   | T3.3a | depends on T3.5a, T3.3b, T4.2d, T3.5b and T3.3e too | events 3648, 3649, 3853; T3.3e's reason |
   | T3.5, T4.3 | depend on T3.5b too; T3.5 also on T3.5c, which has its code | D-0400, event 3883; T3.5c's reason |
   | T3.6, T4.4 | depend on T3.3e too: the keep rule of protocol 4.2 is one program for every loop | T3.3e's reason |
   | T2.12, T4.4 | depend on T2.9c too: the text's gaps on tuning attempts are settled before the first official run and before the prompts are tuned | event 3972, T2.9c's reason |
   | T3.5b | the counts that an arm's process hands back; two repaired tests; `llm.mock` in a retry from file; an episode that goes on from its file in more than one further run; a lost file and the days asked anew; an official run of any arm starts from the main checkout; what the reviews of T3.5a and T3.3b left | events 3638, 3647, 3750, 3776, D-0381, D-0389, D-0400, D-0406 |
   | T3.7f | 7.6, H4's condition 1 and 13.4's title under more than one closing note; which failures count; a file that somebody removed; a model that its own errors put behind; a run under a waiver of the harness does not count and is printed with its reason; the code stops at a waived run of a block that no decision of 10.4 names, reviewed by prof-stats and the integrity-auditor and approved by Hari | events 3618, 3750, 3756, D-0381, D-0389, protocol 10.10; red-team, event 4004, finding 3 |
   | T4.6 | depends on T4.6a, which has its code; the fallback days and the ends of the process on file | T4.6a's reason; event 3619, protocol 10.10 |
   | T5.6 | the integrity-auditor's recount of the fallback days in `sft-v1`, on file before the run that is cited | event 3705 |

6. **`docs/HARNESS.md`** follows the new commands: `git apply docs/ops/harness_patch/harness_doc.patch` (the lead makes it once the patch is final), then commit.
7. **What opens:** T3.7f and T3.5b (tests first); T5.2, once `tools/vast.sh` is repaired by the patch (its brief first looks whether the rented machine has `curl`);
   files of small groups in the public repository, after the integrity-auditor's look at the first of them; Q-039 (3), for T4.3.
   A run can back a design figure (Q-041) only if it started after the signature, in the main checkout's top folder, with committed code, and ended before the first official run on
   a test, shift or variant world. So H1's detectable difference (protocol 7.8) can be printed only if T4.4's attempts and the analysis of them are over before T3.7 starts; if not, 7.8's
   way without a number holds. The lead decides on that order before T4.4 begins. T4.4's loop runs in the main checkout, with a commit for each attempt: in a
   worktree every attempt would be a trial (event 3971).
   The decision behind a design figure lists the worlds of every run under it, and the integrity-auditor looks at them before the figure is printed: the label says "from dev runs", and
   the harness does not check that part (its third report on T0.10, finding 3).
8. **The bucket of Q-028,** by run-operator. Until it exists there is one copy of the files that git ignores, on Hari's Mac. So the first official run of an arm that calls a
   model, and the first with files by item, waits until the bucket exists and a copy has been compared by hash.
9. **T3.12 to T3.15,** the decisions before the four campaigns, name for each arm its freeze or, where it has none yet, the commit of its code.
   T3.12's brief repeats the campaign's name of protocol 7.1, `calibration-v1`: by that name the harness knows that its runs go stale with `fit`, `realism` and `analysis` (the same report,
   finding 4).

## For the next change of the harness (no reason for a signature of its own)

- A run's record names or refuses variables that begin with `UV_` or `PYTHON` (D-0414 (c); red-team, event 4004, finding 2). Until then the commands clear the two that matter themselves.
- A waiver is refused if the one who waives has filed the decision that names the run, and the README's sentence at N1 says what the code does (the same report, finding 3).
- B12's sign of a test lab does not follow `TMPDIR` (the same report, finding 6).
- The skill lab-autoresearch says "Fix a typo and rerun if it is trivial", which contradicts protocol 4.2: such a rerun is an attempt (T2.9c's author, the lead's note of 28 December). Until then the briefs of T3.6 and T4.4 say that the protocol governs.

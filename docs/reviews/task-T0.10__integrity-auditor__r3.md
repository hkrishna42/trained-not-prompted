<!-- task:T0.10 | reviewer: integrity-auditor | verdict: pass | 2026-12-28T12:16:06Z | S-0445 -->
Round 3 of T0.10: the difference between the second and the third version of the harness patch, and the words that Hari signs. Main at 6f1ab51f957b135ed72494154df7dca23b67709c.

## Evidence checked
- **Both hashes, worked out by me.** The patch, `docs/ops/harness_patch/harness.patch`: sha256 d839b00c343379d3a17a174ce75a0f4b838728dba579b59fa448d8e2a48f57e1. The words, `docs/ops/harness_patch/signed_words.txt`: sha256 7411736b900fa45612566c4a38bbdb443ab410d3c05bc1ebde779e401e795c9f.
- **The patch applied** to a fresh clone of main at 6f1ab51 in my scratch folder. The sixteen files are byte for byte those of the lead's `patch-lead3`, on which the lead's log shows 27 + 27 + 27 self-tests and the plan walk OK. I read that log and did not run the tests.
- **Read in full, version 2 against version 3:** the harness, the guard, the policy file, CLAUDE.md, docs/INTEGRITY.md and the tracker template. `h`, `.gitignore`, `.claude/settings.json` and `tools/vast.sh` did not change. The four skills against today's text. The self-tests of B3 (three), B13 (no episode), N1 (decision) and B15 (two).
- **In the README:** Hari's line, the author's points, "What stays open" and the row of B15. The rest of its difference only in part.
- **`./h check --deep` in the patched clone:** only C0 fails, which is meant until the signature. C16 passes with 578 versions of the ledger. **`./h check` in the lab:** no FAIL. **`./h scan --all`:** one HIGH, waived earlier; C13 passes.
- **The words against what they name.** The three commits exist and are on main: a5ffb348d43cf46a3b9d9c42000930ac9aa5f703, 4d3a0bf575306c419cc5aeb9f5b934e48fcf6e61, 1a8f6d01550013c5cce6fc62e43d4dd94c20b8f9. The README, the page of the 22 and the supplement are unchanged since then. By the patch's own pattern for a named ID, typed as a jq filter, the words name 22 questions: Q-012, Q-021 to Q-030 and Q-032 to Q-042. Those are the 22 of event 3506.
- **The supplement's reviews.** prof-stats passed 1a8f6d0 as a whole (event 3915) and I confirmed it (event 3916). prof-rl passed 930caa0 and said that the pass holds if findings 1 and 2 are placed as given, and finding 3 with prof-stats' agreement; the difference shows all of that. prof-or passed 60e03bc for Y7.1, Y9 and Y11.12; I hashed sections Y7 and Y9 and block Y11.12 at both commits and they are equal.
- **Protocol 7.8 as in force,** for the design figures.

## Findings
- [closed] **B1 of round 2 (calibration runs did not go stale with `fit` and `realism`).** An official run is now spared only if it names worlds and its campaign does not begin with `calibration-`. That is the repair I had proposed, and wider on the safe side. The new self-test covers a fit without worlds, a calibration run on dev worlds, a run without a campaign, and an arm's run.
- [closed] **M1 of round 2 (the signed words were not on file).** They are on file, reviewed by hash, and the line checks that hash before it applies anything. All that I had asked for is in them: full commits, every ID written out, N1 to N5 as points that no answer named, the readings of Q-039 (3), Q-041, Q-021 and Q-022, and the rule for where the README is stricter.
- [closed] **m1 of round 2 (a waiver on an official run).** It needs a decision that exists and names the run. That an added file is never waived is stricter than I had asked, and right.
- [minor] **1. The words say what holds where the README is stricter than the page of the 22, and nothing on where it is wider.** There is one such place: B15. The page and Q-041 speak of "dev runs" and "practice runs"; the README lets a design figure rest on every kind but `smoke`, PPO's official runs on dev worlds included. I find the widening right: protocol 7.8 needs the tuning attempts for H1 and those official runs for H2, and all of them play dev worlds. The signature covers it, because the words approve the patch as the README describes it. But Hari should not have to find it in a table row. Settle it in the lead's message to Hari, in one sentence; the words need not change.
- [minor] **2. The commit that the words name for the README, a5ffb34, is not in the lab's record of GitHub yet.** By `origin/main` as this checkout last saw it, a5ffb34 and 6f1ab51 are still to be pushed. Push them before Hari signs, so that a copy outside this Mac shows what was signed.
- [minor] **3. The label "from dev runs" can be untrue.** A run on train worlds, or one that names no worlds, passes the check. The README says so under "What stays open". No change of the patch is needed: I will look at the worlds of every run behind a design figure before it is printed, and the decision behind the figure should list them.
- [minor] **4. The spared campaign is known by its name.** An official calibration run that names worlds under a campaign that is not called `calibration-...` would not go stale with `fit`. Protocol 7.1 fixes the name `calibration-v1`; T3.12's brief should repeat it.
- [note] **The guard refused one command of mine in this round.** It held a new probe script, a copy of the clone's `tools/harness.py` under another name inside my scratch folder, and a rerun of my probes of round 2. I did not repeat any of it by another route (event 3900). So the three closures above rest on reading the code and its tests and on the lead's test log, and not on probes of my own on the third version.

**The package's points.**
- Point 1: see finding 1.
- Point 2 (T4.4's loop in the main checkout) is not enforced, but it fails on the safe side: an attempt from a worktree backs no figure, and 7.8's way without a number holds.
- Point 3: the two settings and `.git/logs/` are guarded against typed commands only. The README says that, and names the copy on GitHub as the remaining witness, which is one more reason for finding 2.
- Point 4: I accept what stays open. None of it lets a number into the paper that the present harness would keep out, apart from what Q-041 allows on purpose.

**The package's question: is one signature under these words a valid record, and would I let Hari sign?** Yes to both, as far as my review goes.
- For the patch: by its hash, with the README that describes it at a full commit.
- For the page of the 22: at a full commit, with every ID written out.
- For Y1, Y2, Y3, Y5, Y9 and Y12: those are the six items that the supplement marks as Hari's under protocol 12, at the commit that its reviewers' passes cover. Q-042 is answered in the same words, which is what Y8 waits for.
- It holds under three conditions. red-team's report leaves nothing blocking. The two hashes in the line that Hari gets are the two named above; the README cannot show the second, so it has to be compared in the message. Neither file changes before the signature.

## Questions
None that has to be answered before the signature. Findings 1 and 2 are for the lead's message to Hari and the push before it.

## Verdict
pass, for the patch with sha256 d839b00c343379d3a17a174ce75a0f4b838728dba579b59fa448d8e2a48f57e1 and the words with sha256 7411736b900fa45612566c4a38bbdb443ab410d3c05bc1ebde779e401e795c9f, and for no other version of either. My blocking finding and my major of round 2 are closed, and I found no way that the third version opens and the second had closed. The one rule that became wider is disclosed and is what protocol 7.8 needs. T0.10 itself is done only with Hari's own signature, which its acceptance asks for.

Not checked: no self-test, plan walk or probe was run by me on the third version; Hari's line was read and not rehearsed; Hari's own key was not looked at; the rest of the README's difference, the other self-tests that changed, and the guard's new patterns against real commands. red-team's report was not read before this one was filed.

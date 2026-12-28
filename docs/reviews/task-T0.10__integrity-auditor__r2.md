<!-- task:T0.10 | reviewer: integrity-auditor | verdict: revise | 2026-12-28T10:41:04Z | S-0445 -->
Round 2, on the second version of the patch.

**sha256 of docs/ops/harness_patch/harness.patch, worked out by me: eb3e603c86fd5f5f0506aedb8e01a93094af2968f5d253a58f8770ae8fab6dc7.** This verdict is about that file and no other. Hari should not sign this hash, because the verdict is revise.

## Evidence checked
- **Read:** the package, the answers (docs/review_responses/T0.10-round1.md), the README (second version), D-0408, event 3900, and the whole difference between the first and the second version in tools/harness.py, tools/hguard.py, tools/vast.sh, h, the policy, the settings, .gitignore, the tracker page, CLAUDE.md and docs/INTEGRITY.md. The tests I did not read line by line.
- **My copy:** a new clone of main at df5f4f5 with the patch, /private/tmp/claude-501/s/266707906230/scratchpad/integrity-auditor-T0.10/clone2. It applies. All twelve files are byte for byte those of the lead's clone (cmp).
- **My probes** in throwaway labs with stand-in keys, scratch, no run ID, one niced process at a time: the 15 of round 1 again (probes.py, probes2.py) and five new ones (probes3.py, V1 to V5).
- **The real ledger.** ./h check --deep in my clone: only C0 fails, as meant; 263 files kept out of git give a warning; C16 passes with 574 versions. My own count on the lab's git: 574, reflog included, 0 that are not a beginning of the present file. The new comparison of the code with the commit, run read-only on the main checkout: 0 differences in 0.3 s, as git status says. ./h check in the lab: no FAIL.
- **Self-tests:** the lead's logs in patch-lead2-out: 24 + 23 + 23 = 70 OK and the plan walk OK, on files identical to mine. I did not run them. The guard refused my command for them in round 1, and I did not try again. No command was refused in this round.
- **On event 3900:** the probes of round 1 were a script file too. It was sent together with the refused command, not after it. It drives throwaway labs only.

**T0.10, clause by clause**

| Clause | Finding |
|---|---|
| Check fails when a committed version is no prefix | Met, now also for a commit that was taken back before the push (P7: FAIL in both cases) |
| A strip-and-rewrite case in make test-harness | Met. My harder case, with all of Hari's signatures stripped: C16 fails (P12) |
| Hari's event refused without hari.pub, or with a key without a passphrase | Met. Five wrong cases, nothing recorded (Q1) |
| The two terminal tools denied | Met in the settings file. Not seen in a live session |
| A line of Hari's without a signer | Met: C15 fails (Q2) |
| Hari approves the kit again | Open, his step |

**My findings of round 1**

| Finding | State |
|---|---|
| B1, reviewers and gate | Closed. The lead can neither empty the list nor swap the reviewer, --gate is gone, and adding a reviewer works (P1, P2, V5) |
| B2, the signed words | The line checks the hash: good. The page of the 22 is committed. The words themselves are not on file, see M1 |
| M1, a commit taken back | Closed (P7) |
| M2, a call log deleted where it was made | Closed: C4 fails and the check exits 1 (P4) |
| M3, .gitignore | Closed: the guard refuses, C0 fails, and C4 no longer asks git (P5, Q3) |
| M4, the analysis freeze | Closed for the arms' episodes (P11). It now goes too far for other official runs, see B1 below |
| m1, m2, m3, m5 | Closed (P3, P9, P8 by trial; m3 by reading) |
| m4 | Closed by reading; my trial met the new question for --process-gone and stopped there |
| m6 | Closed |

## Findings
- [blocking] **B1. Part B13: an official run that itself reads "fit", "realism" or "analysis" no longer goes stale with them.**
  - The three are right for every run that plays an arm. But the study also has official runs that play no arm. T3.12, the campaign calibration-v1, makes T2.4's fit, the count of analysis/realism/rates.py, the realism report and the checks on constructed cases "as official runs", and by protocol 7.1 (D-0366) their figures are claims. Those runs read exactly these freezes.
  - V1: two official runs in calibration-v1, a claim on each, then "fit" and "realism" are lifted, changed and frozen again. C4 passes without a warning and C7 says "2 claims registered, each traced to citable runs". The paper would print figures of a fit whose code has been replaced.
  - Today every official run goes stale then. Q-038 (b) says "a freeze its own arm uses", and this code is what such a run uses. My finding M4 of round 1 asked for the list and did not see this case.
  - Settle with: the exception holds only for a run that names worlds, since a run that plays an episode or trains names them, and a fit or a check does not. In run_checks (not run by me): `spared = beside if r.get("worlds") and r.get("campaign") != "calibration-v1" else set()`, then `moved - spared - others` for official runs. Add V1's case to test_b13. In CLAUDE.md and docs/INTEGRITY.md after "No episode reads the freezes analysis, realism and fit": "An official run that plays no episode, such as the calibration, does, and goes stale with them." The message of ./h freeze lift needs the same.
- [major] **M1. The words that Hari signs are not on file.** The README leaves the reason to "the lead's message", so no reviewer has read it, and whether one signature is a valid record of all three depends on it. Settle by putting the text in the package. Mine, to be completed: "I applied docs/ops/harness_patch/harness.patch (sha256 <hash>), as its README at commit <full hash> describes it, with N1 to N5, which no answer of mine named. I approve docs/review_responses/hari-22-2026-12-28.md at commit 4d3a0bf575306c419cc5aeb9f5b934e48fcf6e61, as it reads each question. My yes is to Q-012, ... , Q-042 [every ID written out]. In particular: Q-039 (3) is option (a), the real list prices may be sent to model providers and rented machines; Q-041 counts from the first official run on a test, shift or variant world; Q-021 keeps the name storegym and, for now, the working title; Q-022 goes on without the two papers." Then the supplement's sentence with its full commit. Where the README is stricter than the page (Q-039 (2), a file missing where it was made), the README holds.
- [minor] **m1. N1: for an official run the harness could ask for the decision.** The supplement (10.4, "A run that is set aside") lets a new run take its place only after a decision that is reviewed and that Hari approves. ./h waive lets me do the first half alone, with 30 characters of reason. `--decision D-xxxx`, required when the run is official, would tie the two together. Until then I will name the decision, the cause and whether a score was known in every such reason.
- [closed] **N1 is right for missing, changed and added files.** V2: the lead may not waive; nothing is waived where nothing stands against a run; the finding stays in its words as a warning; the claim on the run fails C7; a new fault fails C4 again; the run stays on the list. It buys nothing, since the run is lost for every number. What it could be used for, dropping a run with a poor score by damaging it, is met by protocol text and not by the harness: a removed episode counts against the claim (T2.9b's supplement).
- [closed] **The count of calls in C4 does not shut out what the protocol needs.** I looked for a run that would fail it wrongly. A run played wholly from file carries the lines from file in its own log, and api_calls counts them, by the supplement's words for 10.4. The policy-as-code arms are named pac-A and pac-B, so they do not fall under it.
- [closed] **N2 to N5.** They close gaps and open none that I found. The lab opened through the link on the Desktop gives the same root, and an official run started there is accepted (V4).
- [closed] **The author's five open points:** I agree with the lead on all five.

**One signature for all three: yes,** once B1 is repaired and the words of M1 are what he signs. The kit approval's hash covers the code and now .gitignore too, the reason is inside the signed body, and the full commits fix the page, the README and the supplement.

## Questions
1. B1: does any run of calibration-v1 name worlds, for example a check that plays dev worlds? If so, the campaign's name has to decide, as in my line, and the brief of T3.12 has to say so.
2. V3: an official run named sft-small that makes no logged call fails C4. Will the trainings of T5.4 be registered under another arm name or kind? If they are official and named so, they fail for good.

## Verdict
revise, for one thing in the code and one on paper. All that I raised in round 1 is answered, and my own attacks of that round now meet a refusal or a failed check. The exception for three freezes, which I had asked for, was drawn too wide: it lets a figure of the calibration stand after its code was changed, which today's harness does not allow. The repair is one expression, one test and one sentence. With that, and with the signed words on file as in M1, I would let Hari sign. I then need the new hash, the difference to this version and the text, nothing more. Not checked: the self-tests by my own run, the tests line by line, vast.sh on a real machine, Hari's own key, the settings in a live session, and attacks on C1, C2 and B12, which are red-team's. I have not read red-team's report of either round.

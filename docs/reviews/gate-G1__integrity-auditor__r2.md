<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-23T05:01:20Z | S-0001 -->
## Evidence checked
- Round-2 package docs/review_packages/G1.md, "Round 2" section, at dfe28ad (HEAD 94bdf9e adds only the dispatch handover). Index docs/review_responses/G1-round1.md. Protocol-author's answers to me: docs/review_responses/G1-round1-protocol.md, section "integrity-auditor".
- `git diff --stat b011d10 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is empty, so I reviewed both documents as committed together at b011d10 (protocol header: v1.4.2).
- `./h check --deep`: 15/15 PASS (490 events, chain intact, signed; 93 decisions; 35 reviews; 4 runs; 0 freezes; 0 data; 0 claims). `./h scan --all`: no output, exit 0, so there was nothing to triage. `./h freeze verify`: exit 0, no freezes. `./h run list`: the same 4 smoke runs as in round 1, with no new run of any kind.
- Q-018 control, repeated. The ledger's last hari event is still seq 139, so there are zero hari events since G0 (seq 172). I rescanned every tool_use in all transcript files under ~/.claude/projects/-Users-hari-Desktop-retail-sim/ (one project directory; `git worktree list` shows main only). Since my round-1 filing the only `actor hari` matches are the phrase inside the lead's `task add T3.7a` text and my own report. No agent signed as hari.
- `./h gate status G1`: T0.7, T0.8 and T0.9 still todo; all five reviewers at revise r1.
- Decisions D-0079, D-0080 and D-0081, read in full. tools/harness.py: `gate pass` takes only `id`, and its event data is `{"id": ...}` (line 581). The `freeze` event records name, paths, tree, files and version, and no commit (line 759).
- Protocol: header lines 14-20 (D-0080 text); 10.1, lines 1984-1991 (pilot "only after" T2.12, the T2.9 probe, T3.1 and T3.3); the duty-map row at line 2165; the register row at line 2493; D-0062 citations at lines 92, 1171, 1350 and 2389.
- Spec: header lines 10-22 and the decision table at lines 54-55.
- docs/related_work.md lines 745-756.
- D-0079's corrected reading, checked against arXiv 2605.11355v1 (HTML), Table 4. MSSP-I 95 +- 5 ("informed": receives the scenario's demand parameters); blind MSSP 66 +- 22; PPO-Transformer 75 +- 12; blind heuristics Newsvendor 56, (s,S) 61, Echelon 58; Echelon-I 72; the +- figures are cross-scenario SDs.

## Findings
- [blocking] **B1 (round 1), still open.** T0.7, T0.8 and T0.9 are todo, and the gate lists them as blockers. The lead has not routed around this, and I confirm that from the ledger and the transcripts. It closes when T0.8 is done and passed by me, and T0.7 (Q-011) and T0.9 are done and reviewed.
- [blocking] **B2 (round 1) is answered in substance by D-0080. One residual still must be fixed before the freeze text is final.**
  - The sequence (the final passes, then Hari signs a named commit, then T1.9 freezes and tags that commit, then I check an empty diff) is one the harness permits. I accept it. Dropping configs/protocol is acceptable while the constants live only in the protocol.
  - But no harness record carries "the commit Hari signs". The `gate pass` event holds only the gate ID, and the `freeze` event holds no commit.
  - The protocol header, which will itself be frozen, says "the freeze record names the commit hash". The harness does not do that.
  - To resolve: (a) D-0080, or a decision superseding it, names the carriers, for example a hari-signed `./h note` (made under T0.8) immediately before `./h gate pass G1` that gives the commit and the SHA-256 of both documents, plus T1.9's done evidence giving the same commit and the freeze event's seq and tree hash. (b) The protocol header sentence is corrected to describe those carriers.
  - My check after the freeze will be: tag = signed commit; empty `git diff`; the SHA-256 values equal the note's; and, in a scratch clone at that commit, the freeze tree hash equals the ledger's.
- [major] **M1 (round 1): answered and closed.** Protocol 10.1 (lines 1986-1991) and the register (line 2493) bind the pilot to after T2.12 and the T2.9 probe, and D-0081 enforces that at dispatch. Because the protocol will be frozen, this is binding. I am a named reviewer on T3.3a (line 2165) and will check that order against the ledger timestamps.
- [major] **M2 (round 1): answered in writing, evidence pending.** G1-round1-protocol.md makes Hari's signed acceptance of D-0079 (superseding D-0071) and D-0072, under T0.8's signature, a condition of the freeze. It stays open until those signed events exist.
- [major] **M3 (new): the package plans edits that conflict with D-0080.** The round-2 package says three known wording items (§13.1 line 2301; §4.9's P05 restatement; the register row title) "are fixed with whatever round 2 requires, before the freeze". D-0080 says nothing changes between the five passes and the signature. Those edits, B2(b) and the spec items below must therefore all land before the final review round. The final passes must name the commit Hari signs. Please say so in the round-3 package.
- [minor] Spec header line 19 still says the calibration rules changed under D-0083, which D-0093 supersedes (the table at lines 54-55 is right). Line 21 says it is "frozen with protocol v1.4"; the protocol is v1.4.2.
- [minor] D-0079 gives "base-stock arms score ... 58". That is the Echelon row only. Blind (s,S) is 61 and Newsvendor 56; the informed variants are 70 to 72, against PPO-Transformer's 75 +- 12 (cross-scenario SD). The conclusion, that the prior is open, holds. A full summary would quote the range and the informed rows.
- [minor] Round-1 minor not taken: related_work.md lines 749-751 still build "a real prior" on cohen2021simplerule and bijvank2014orderupto, both read from the abstract only, without the label. The response routed it to the scout ("The scout's", "none"). It matters only if the sentence reaches the paper.
- [minor] The brief I was given said "Your B2 is answered by D-0080". That is a summary of the work, not a pointer to it. I judged from D-0080, the harness code and the protocol text, which is how I found the B2 residual.

## Questions
1. Hari (B1): when will T0.8 land? Will every G1-related answer, your acceptance of D-0079 and D-0072, the commit-naming note and `gate pass G1` all be made under it?
2. Lead (B2 residual): which ledger event will carry the signed commit hash and the documents' SHA-256 values? Will the protocol header's sentence about the freeze record be corrected in the final pre-freeze edit?
3. Lead (M3): will the three wording items, the B2(b) sentence and the spec header fixes land before the final review round, so that the commit the five reviewers pass is the commit Hari signs?

## Verdict
revise. Integrity remains clean: no hari events and no new runs, data or claims since round 1, and both checks pass. M1 is closed. B2's sequence is sound, but the carrier for the signed commit needs naming, and a sentence in the frozen text must stop describing a record the harness does not write. B1 stays blocking until Hari completes T0.8, T0.7 and T0.9. I will pass when B1 is closed, the B2 residual is fixed, M2's signed events exist, and the final passes name the commit Hari signs.

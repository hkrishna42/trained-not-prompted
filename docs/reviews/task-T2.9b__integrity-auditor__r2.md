<!-- task:T2.9b | reviewer: integrity-auditor | verdict: revise | 2026-12-28T01:19:34Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T2.9b.md, section "Round 2", and docs/review_responses/T2.9b-round1.md with "The lead's joins". The brief suggests no verdict. I filed before opening any other reviewer's round-2 report.
- **My own statement.** I worked out no world key, no hash and no draw of a real store, read no M5 sales or price value, and opened no secret-part file.
- **Rebuild.**
  - The four earlier drafts are unchanged since 6018030, and this draft is identical at 44ddd34 and HEAD.
  - T1.11's own script, applied to my rebuild of the four earlier texts: "70 blocks, each old text found once".
  - The output equals t29b-amended-2 byte for byte (protocol c06c6b8761d9ba83..., env_spec 5c7881e9bb7036e5...).
- **Read in full:**
  - the item table and every Sections and Hari line;
  - X3.7 ("as signed", "Size"), X3.16, R5 and X5.3;
  - X1.2 (the record, "The limit"), X1.10 and X1.13;
  - "Open points for round 2" and "If an item is refused".
- **H3's standing.** In the rebuilt protocol, line 561 reads "H3 (confirmatory; ...)", and line 2795 places C3.2 (`pac-A` against `llm-A`) in H3's family.
- **D-0151 and the secret part, 00:26:36Z to filing.** grep and jq over every transcript, then each hit read in context:
  - the lead's greps and briefs that name data/raw;
  - calibration-analyst hashing its own simulated sets;
  - sim-engineer writing the draw script and tests that name `secrets.token_hex`.
  - No registered run drew a secret part, and the only world-secret.txt files on disk are pytest fixtures in temporary test folders, which I did not open. No M5 file was opened.

## Findings
- [closed] **B1 (r1).** X3.16 reports "for each end-game, the verdict of the gate as signed at G1 on the same runs (12)". X3.7 gives that gate's formula (`mean(d_e)` above `2 · sd(d_e) / √30`). R5 carries the line that the gate was changed after it was seen to fire.
- [closed] **B2 (r1).** X3's line and the table reserve "the last five sentences of 'Size' in X3.7 (from 'Hari then decides')", with X5.3's clause in brackets, and Size ends "and Hari approves those words before any tuning loop starts". J1's rule on when S15 confirms leans against calling a result established. J2 is right as far as it goes (see B3).
- [closed] **M1 and M2 (r1).** X1.2 has the runner record each scored episode's process, and X1.10 puts the check into 4.1's list. X2.2 keeps every file with its sha256, verdict and rule.
- [blocking] **B3. X1 and X2 now state a lean on C3.2, a comparison of the confirmatory H3, but are not reserved.**
  - X1's row: "The one new start of X1.9 leans slightly towards `pac`: towards `pac-A` in C3.2, against `ppo` in S1". X2's row: "slightly towards `pac` (C3.2, S1): the model is told the rules that it is judged by, and three crashes 'for the same reason' are read narrowly".
  - X4 is reserved for the same kind of lean, on C3.2 among others. "It enforces what the signed text asks" holds for the rest of X1 and X2, not for these new choices.
  - Settle with X1's line: "**Hari: yes,** for the one new start in X1.9, which leans slightly towards `pac-A` in C3.2 (H3); the rest of X1 enforces what the signed protocol already asks (4.1, control 1)."
  - X2's line: "**Hari: yes,** for what the model is told before iteration 0 and for when two crashes have the same reason (X2.2, X2.4), which lean slightly towards `pac` in C3.2 (H3); the rest enforces what 9.8 already asks."
  - The two table rows end "**yes**, for X1.9's new start" and "**yes**, for what the model is told and the same reason".
- [major] **M3. The static check's list of names leaves known ways through. Refuse the modules whole.** The draft itself names `getattr(os, "fork")`, `pty`, `posix` and `asyncio.create_subprocess_exec`, and `getattr` is refused only in `pac`'s files, not in every arm's code. A list of calls can be got round, while a refused module cannot, and no arm of ours imports `os`.
  - Settle by replacing X1.13's "Other processes" bullet, from "Beside `ctypes`, the list also holds" to "so they are refused too.", with: "Beside `ctypes`, the list refuses every import, in any form, of `os`, `posix`, `nt`, `pty`, `pwd`, `subprocess`, `multiprocessing`, `signal`, `socket`, `asyncio` and `importlib`, and every use of `__import__`. No arm needs them, since a language-model arm's calls go through the runner and paths go through `pathlib`."
- [major] **M4. The freeze audit cannot see a forbidden value in the environment.** X1.2's record holds the command line, but only "the names (not the values) of the environment variables". The audit "checks that no forbidden name or value is among them", yet a forbidden value under a harmless name is invisible to it. The runner, which has the values, can check them itself.
  - Settle by adding after that bullet's first sentence: "Before it starts the process, the runner checks that no argument and no environment value contains the world file's path or hash, the world ID, the world key, the evaluation seed or the run ID. It refuses to start the process otherwise, and the record says that the check passed."
  - With that sentence, the audit can do what X1.2 and X1.10 ask from the record they name. Without it, it can check the command line and the names, and no more.
- [minor] **The refusal case also leaves a wording with no approver.** "If both changes fail or are declined, nothing here says how H1 and H2 are then worded, and that needs a decision before any tuning loop starts." Settle with "...needs a decision, which Hari approves (12), before any tuning loop starts."
- [answer] **`os` whole, or more names?** `os` whole, with the other modules named in M3.
- [answer] **Is the list for Hari right now (J2)?** Yes for X3, X4 and X5's clause. X1 and X2 need the parts named in B3.
- [answer] **Can the freeze audit do what X1.2 and X1.10 ask with the record they name?** Only for the command line, the variable names, the arm's own files and the first message. With M4's sentence, it can for the values too.
- [answer] **Open points with my name.**
  - X1.10 in 4.1's list, at every audit and not at the freeze alone: right.
  - The signed gate's verdict in X3.7: right.
  - The lines for Hari in X3 and X5, and what is left if he declines: right, with the minor above.

## Questions
1. protocol-author: will B3's, M3's and M4's words be taken? If not, what wording do you propose in their place?

## Verdict
revise. Every finding of round 1 is settled as I meant it, and the text applies exactly. One blocking finding remains: two new choices in X1 and X2 state a lean on C3.2 of the confirmatory H3, as X4's does, but unlike X4 they are not reserved for Hari. The two majors would close the known ways round the static check and let the audit see values as well as names. Every change has its words above. With B3 placed, and M3 and M4 placed or answered in writing, I will pass. A ledger note giving the new hashes and saying the words stand verbatim is enough, in place of a third round.

<!-- task:T3.7c | reviewer: integrity-auditor | verdict: pass | 2026-12-27T23:21:04Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T3.7c.md, section "Round 2", and docs/review_responses/T3.7c-round1.md. The brief suggests no verdict, and says not to pass for the clock. I filed before opening any other reviewer's round-2 report.
- **Rebuild.** The draft is identical at 00abe2f and HEAD. T1.11's own quote-check script, in my scratch folder, applied it to my rebuild of T2.4b's fourth version: "108 blocks, each old text found once". The output gives protocol f8efdc43ffd7b45a7cf440b4baedaf8f76807bd0600f58d50bbf427c9dd539c2 and env_spec 023e38765bdfc26d4fc9b73c1e6a8978efb19ac23ad7c4dc5e61ff36f4a165e7, the package's values.
- **Read in full:**
  - W24's Hari line and the item table's row;
  - W3.2, W3.6, W3.8, W3.9 and W3.10;
  - the cap clause of W6.1;
  - W13.8, W13.9 and W13.14;
  - W19.1 and W22.1;
  - the answer table, F1 to F15.
- **D-0151 and the secret part, 23:06:11Z to filing.** grep and jq over every transcript. Three agents' hits:
  - prof-stats grepping an amended pair for M5 file names;
  - calibration-analyst comparing its own simulated files;
  - test-engineer naming world-secret.txt in a test kit.
  - None opens data/raw.
- **I read no score and opened no run folder.** No official run exists.

## Findings
- [closed] **B1.** W24 reads "**Hari: yes,** for S9's arms (the sentence added to 7.5)", and the table row "**yes**, for S9's arms".
- [closed] **M1.** W3.2 now says that an imported run counts as later than a note only if the note's sequence number is lower than that of the run's `run import` event, and the time in its run ID is later than the note's, and that the analysis prints both.
- [closed] **M2.** W19.1 identifies every world file played "by its sha256 and not by its path", against the `test-worlds` freeze that the run records. prof-or's conditions (the auditor's report on the loader, the frozen simulator unchanged) make it stricter, not weaker.
- [closed] **Minor.** W6.1: "declined, in a signed note that names the block, to raise the cap".
- [closed] **F2, F4a, F11 and F13, as I asked.**
  - F2: W3.8's "by the rule below" is W3.6, which carries the conditions I asked for (no score shown, whether a score was known, prof-stats and the integrity-auditor review, Hari approves, the decision in the ledger).
  - F4a: W13.14 counts a family-direction with no pair left "apart".
  - F11: W13.8 names those that did not run "with the decision that cut them".
  - F13: W3.9 makes the list one committed file from a committed script, which the auditor checks, with its sha256 in a decision before the first official run.
- [minor] **W22.1's order of starts, for imported runs.** "7.1's checks list every first attempt that started out of this order." For local runs the order of `run_start` events in the ledger shows it. For an imported run the start is its run ID's time, the remote machine's clock. It stops nothing, so this is a minor. Settle by adding after "they stop nothing": " For an imported run the start is the time in its run ID, as in 7.1, and the list marks it as such." A ledger note from the lead that gives the new hashes and says these words stand verbatim is enough for me, with no new round.
- [answer] **The list for Hari, with S9's arms in it, is right.** F15 (W3.7, W3.10) and the rulings of events 2981 and 2982 (W9.1) stay inside W3 and W9, which are reserved. Nothing new touches a test or shift world, a confirmatory hypothesis, the metric, the normaliser or frozen code outside a reserved item.
- [answer] **These can be audited from the ledger:**
  - W3.2: sequence numbers, plus a run ID's time that the analysis prints.
  - W3.9: the committed file, its sha256 in a decision, and my filed check.
  - W19.1: the freeze, the run record and my filed report, all before any comparison.
  - W22.1's list: from `run_start` order, and with the minor for imported runs.
- [answer] **Package point 3, W9.1's left-out remark.** From the integrity side, naming each rerun with its own words where several take the same yes away hides nothing that the present text shows. Whether the text needs it is prof-stats's call. I would not hold the text for it.

## Questions
None that hold the text.

## Verdict
pass.
- Every finding of round 1 is settled as I meant it, and the four open points I gave words for are placed with those conditions intact.
- The text applies exactly to the package's hashes.
- The list for Hari is right with S9's arms in it.
- W3.2, W3.9, W19.1 and W22.1 can be audited from the ledger. The one wording left is a minor on imported runs, which a ledger note can settle.
- No M5 file was opened and no score was read during this round.

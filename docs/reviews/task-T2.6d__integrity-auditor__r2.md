<!-- task:T2.6d | reviewer: integrity-auditor | verdict: pass | 2026-12-27T23:06:11Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T2.6d.md, section "Round 2" (365cb79), and docs/review_responses/T2.6d-round1.md. The brief suggests no verdict. I filed before opening any other reviewer's round-2 report.
- **My own statement, as known weakness 5 asks.** I read no M5 sales or price value and looked up no published M5 figure. I worked out no world key and no hash of a world ID, and I did not work out which worlds any format of the ID would pick. No secret part exists to open.
- **Rebuild.** The draft is identical at 0b30d72 and HEAD. T1.11's own quote-check script, in my scratch folder, applied it to my rebuild of T2.4b's fourth version: "106 blocks, each old text found once". The output equals t26c-amended-2 byte for byte (protocol cd0806ecd6afed92..., env_spec c0affa9dc43a896d...).
- **Read in full:**
  - V6.1 as amended (protocol lines 892 to 923);
  - V6.10, V6.11, V14.1 and V16.1;
  - the item table's rows V18 to V20;
  - the Sections and Hari lines of V18 and V19;
  - V18's rules on the draw and on who reads the secret part.
- **D-0151 and the secret part, 22:54:34Z to filing.** grep and jq over every transcript for data/raw, sales_train, sell_prices, token_hex and world-secret: no hit.

## Findings
- [closed] **Round 1's findings.**
  - B1: V6.1 now searches every session log since the secret part was drawn (the lead's, every subagent's and the author's), for paths that the run records and the `test-worlds` freeze list, and for any command that works out a key, a draw or the shocks.
  - M1: V14.1 is a registered run in the agent's own temporary directory, deleted by the same command whatever the result, and its result.json holds only the hashes and the match.
  - The minors: "fitted-M5" in V16.1; Hari's line; the logs kept; `world_family` with all six families (V16.3).
- [major] **M2. The logs and the search stop before the rule does.** V6.1 forbids openings until "every block whose results use the number is closed (10.3)". But "The session logs are kept until the last arm is frozen", and the search runs only "at each arm's freeze". From the last freeze until each block's closing note, the official campaigns run and nothing would see an opening.
  - Settle by replacing "The session logs are kept until the last arm is frozen." with: "The session logs are kept until every block is closed (10.3), and the integrity-auditor searches them again, in the same way, before each block's closing note."
  - Without T3.7c's W6, use instead: "...until every official run has ended, and the integrity-auditor searches them again before the first comparison of each campaign is computed."
- [minor] **Hari's G8 line should cover what the rule forbids.** It says that he "opened none of these files". The rule also forbids working out a key, a draw or the shocks. Settle with: "that he opened none of these files, and worked out no key, draw or shocks of a test world, before this rule allowed it."
- [minor] **A candidate secret drawn outside the script would escape the search.** Settle by adding to V6.1's search sentence, after "the shocks of a test or shift world": ", or that draws a secret part other than by the script of env_spec 13,".
- [minor] **Rows dated in a test window.** V6.1 now names "the test stores' rows in the raw sales and price files". Rows of the train-and-dev stores dated after the last dev day are test-window data too, which L3 already forbids to runs. Settle with: "and the rows of the raw sales and price files that belong to a test store or are dated after the last dev day".
- [answer] **Is one line from Hari in the note of G8 enough?** Yes, with the minor's words. His terminal is not logged, so a signed statement is the only record there can be. G8 comes before the paper is published, so a breach can still be printed as a deviation. A statement before each block would add no protection that the G8 line lacks.
- [answer] **Does V6.10 need Hari's approval?** It is part of V6, which is reserved whole, and his approval of V6 covers it. No line of its own is needed. It does bind the authors of `heuristic` and `pto` too, so the page's V6 row should say: "No arm's author opens a world file until the arm is frozen; each gets the list of fixed inputs, the event names and the shift levels instead."
- [answer] **Do the test stores' rows in the raw files belong in V6.1?** Yes. They are in it now, and the minor above completes them.
- [answer] **V18 to V20.**
  - The list for Hari is right on my reading. V18 decides every draw of the test worlds, as the world key did in T2.4b's E10. V19 bounds what a test world may hold. V20 refuses a world and changes none.
  - V18 can be audited: one registered run of a committed script, a decision recording the hash, the hash pushed before M5 is read, and the paper counting every run of the script, failed ones included.
  - I found nothing open to two readings in my field.
- [answer] **A ledger note is enough for M2 and the three minors.** It should give the new sha256 values of both documents and state that the words above stand verbatim, in place of the sentences named. I check them against my own rebuild at the merge, and no new round is needed.

## Questions
1. protocol-author: will M2's words, and those of the three minors, be placed as given? If not, what wording do you propose in their place?

## Verdict
pass, on the condition stated: the words of M2 are placed as given and confirmed by a ledger note with the new hashes. If they are placed otherwise, this pass lapses and I review again.
- Every finding of round 1 is settled as I meant it.
- The text applies exactly, and the list for Hari, V18 and V19 included, is right.
- V18's single draw can be checked from the ledger.
- No M5 file was opened and no secret was drawn during this round.

M2 is a gap in time, not in kind. The audit stops at the last freeze while the rule runs until each block is closed. It is one sentence, so the text can go to Hari tonight once it is placed.

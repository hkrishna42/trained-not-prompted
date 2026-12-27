<!-- task:T1.11 | reviewer: prof-or | verdict: pass | 2026-12-25T14:20:37Z | S-0445 -->
## Evidence checked

Round 2. Read-only from the main checkout. I ran no code and no tests, and I opened no other reviewer's round 2 report.

- **Read:** `docs/review_packages/T1.11.md`, `docs/review_responses/T1.11-round1.md`,
  `docs/review_responses/T1.11-amendment-1-draft.md` from line 130 to the end, D-0289, and my own round 1 report and ledger event 2442.
- **The documents have not moved.** `git diff --stat be73a69` on `docs/RESEARCH_PROTOCOL.md` and `docs/env_spec.md` is empty.
  `./h check`: 16 PASS, no FAIL.
- **B1 against its source.** I listed every line of sections 1 to 5 of `T3.1-4.10-amendment.md` at 67c5a79 that is missing from the
  amended copy of the protocol (scratchpad, `t111-amended/protocol.md`). Each is an instruction, a row now written out in full,
  one of the changes the draft names, or a citation now naming event 2213. No figure or rule was lost. The amended 4.10 was then read
  as one text.
- **B1 against the code.** `experiments/arms/heuristic.py` at 67c5a79: `best_case(LOOK * rate, top, obs)` searches at or below `top`,
  so the second look's new words match it. The floor, the case value and the base index match their rows.
- **D3 in place.** Full diff of env_spec against its amended copy: sections 6, 8 (steps 5 and 6), 15.2 (P07), 16, L11, L20, L28.
- **A1, A3 to A6 and D4 in place:** H4, 5.4, 7.5 (S4, S5, S13, S14) and 8.6's lead-time sentences in the amended protocol.
- **pto's lead time.** `experiments/arms/pto.py`, `Records.update`: it starts from the book value and raises `L` when `pipeline`
  shows an older order still due. So it does re-plan on what it observes.
- **Tasks as recorded:** `./h task show` for T2.3e, T2.6b and T3.3b.

**Read lightly:** D1, and the rest of 10.1, 10.10, 13.5 and 15 in the amended copy (searched, not read through again).
**Not checked:** the draft's script was not run by me; that every old text is found once is the author's statement. B2 and D5 are
stubs and are outside this verdict.

## Findings

My round 1 findings and event 2442, item by item:

| Item | Verdict | Why |
|---|---|---|
| A1, A2 | accept | largest ratio, both sets with counts, and trivial bounds are stated |
| A3 | accept | meets my blocking finding: a weaker naive makes both pilot triggers easier to meet, and the planner's effect on PS is unsigned |
| A4 | accept | the same quantity over SKU-pairs with a non-negative naive profit stands beside both triggers |
| A5 | accept, one wording below | no sign is claimed against H*; the non-perishable cover point is in |
| A6, A7 | accept | |
| B1 | accept, one wording below | content as the source at 67c5a79, with my two wordings |
| B3 | accept | by_sku.jsonl covers `heuristic`, which A4's figure needs |
| B5 | accept | the tail's length is stated |
| D1, D2, D4 | accept | |
| D3 | accept | event 2442's rule is in word for word; the position never exceeds capacity, so no order is cut unseen |

No settled point of D-0289 fails my findings, so I send nothing to prof-advisor.

None of the points below holds up an item. The first two change text, so they go into the draft before the merge, since the merge may
change only decision numbers. If the words are taken as written, I need no third round.

- [minor] **B1.29, a lost antecedent.** Under "No learning of a SKU's own price response", the words "giving up that static gain of a
  few per cent" are gone, and a sentence on the sales correction now stands before "Its size is registered". So "it can exceed δ" and
  "this gain" read as the error of the correction. S13 measures the static-price gain, not that error. Words that settle it:
  - after "H* keeps the base index its book values give" add ", giving up a static gain of a few per cent at typical draws";
  - begin the sub-bullet "**The size of the static-price gain it gives up is registered** (prof-or G1 r3 M7)."
- [minor] **A5, S4's sentence against `pto`.** "So a decline here is partly built into the design" is stated as fact. The mechanism is
  real, but its net effect was not measured. A6's sentence beside the same curve says `pto` may read too low there, which pulls the
  other way. The firm form also excuses a decline of our own arm. Words that settle it: "so a decline here **may be** partly built into
  the design". The register row in section 11.2 ("a lean towards a decline") may stay if it says "a possible lean".
- [minor] **B1.27, cosmetic.** The kept paragraph begins "So env_spec 5.2's parity sentence changes instead (16.5)". The bullets that
  "instead" answered are replaced. Dropping "instead" is enough. Leaving it does no harm.
- [minor] **Three recorded acceptances are behind the draft.** They are for the lead to record by decision before dispatch:
  - T3.3b does not name `heuristic` among the arms whose profit by SKU is written;
  - T2.3e still asks storegym to refuse worlds, which D3 drops;
  - T2.6b still counts refusals, which will not occur.
  T2.3e is listed as ready to start today. Dispatched now, it would build the wrong rule.

## Questions

None that holds up the verdict.

## Verdict
pass. The revised text meets my round 1 findings and carries the ruling of event 2442 exactly. Items A1 to A7, B1, B3, B5 and D1 to D4 are
fit to enter the documents after Hari has signed G1, with the B1.29 and S4 wordings put into the draft first. This verdict is on
the text. It does not pass T3.1, T3.3, T2.3e or T2.6b, and it does not cover B2 or D5.

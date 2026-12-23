# G1 round 4: the lead's answers

Round 4 verdicts, all on protocol v1.5.4 at commit 0aebf89 and the env spec unchanged since 4ffc462:

| Reviewer | Verdict |
|---|---|
| prof-advisor | pass |
| prof-stats | pass |
| prof-or | pass |
| prof-rl | pass |
| integrity-auditor | revise: B1, which waits on Hari; M4 is answered below |

No document is edited after round 4, so the four passes name the commit Hari signs.

## integrity-auditor M4, and prof-rl's minor: the rule that static_profit is blank

The written answer is **decision D-0103**, which names the code, the test and the audit:

- **The code.** The episode runner, `experiments/evaluate.py` (T2.8, baseline-engineer; protocol
  §4.7 and §10.10), and the language-model arms' runner (T4.x). Each writes `static_profit` only when
  the arm is naive and the run is official, and null otherwise.
- **The test.** T2.2 (test-engineer) writes it first:
  - a dev, train or smoke run of any arm writes null;
  - an official run of any arm other than naive writes null;
  - naive's official run writes the value.

  It runs in `make test` and gates T2.8 and T4.x.
- **The audit.** Before T3.7 and before G3, the integrity-auditor scans every `episodes.jsonl` and
  reports the count of non-null `static_profit` outside naive's official episodes.
  - The count must be 0. A non-zero count is a deviation that blocks the campaign.
  - The same scan runs in T6.0's audits.

Under D-0081, these duties go into the T2.2, T2.8, T3.7 and T6.0 briefs. The documents are not
edited.

## Minors carried, with no document edit

These are recorded in lead notes:

- **prof-rl:** §5.1's sentence "no tuning author sees a true-parameter quantity" will be worded in the
  paper as "no tuning author sees per-SKU static optima".
- **prof-stats q1 and q2, and prof-or:** when the paper uses S13's fixed sentence, it adds §7.5's
  conditions: stock is not limiting, inventory costs are ignored, and S13 is not a decomposition of
  C2.1.
- **prof-advisor:** the limitations section states that the demand-model family was restricted
  (D-0099) so that list price stays the static optimum by design.

## What remains for G1

Only Hari's items remain:

- T0.8, the SSH-key signature;
- T0.7, which needs his answer to Q-011;
- T0.9;
- his signed acceptance of D-0079 and D-0072;
- Q-020, Q-021, the models and the venue.

Then he types a note naming the commit, 0aebf89 in full, and runs `./h gate pass G1`.

The integrity-auditor's final round runs after he acts. It checks B1, M2 and D-0094's records.

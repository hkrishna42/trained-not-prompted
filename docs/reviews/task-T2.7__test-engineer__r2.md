<!-- task:T2.7 | reviewer: test-engineer | verdict: pass | 2026-12-24T06:20:11Z | S-0001 -->
## Evidence checked

I ran all of this myself in round 2 and edited no repository file. My code ran from a `git archive f8b5bf4` copy in my scratchpad, installed with `uv sync --locked --no-editable`. storegym imported from that copy's .venv site-packages. text.py, env.py, world.py, test_text_wrapper.py, text_tokens.py and bench.py in the copy have f8b5bf4's blobs. My runs record main's commit, not the copy (Q-026), so they confirm the cited runs and cannot be cited themselves.

- **Commits.**
  - 034db7c is an ancestor of d0ae296, and d0ae296 of f8b5bf4.
  - `git diff --stat 8c9612a d0ae296` (first parent to merge) lists only scripts/text_tokens.py (+66) and src/storegym/text.py (+257/-4), as round 1 predicted.
  - d0ae296 to f8b5bf4 and f8b5bf4 to HEAD change no code, test or document, only harness files, reviews and results/.
  - `git diff HEAD -- src scripts tests` is empty.
- **Round 1's fixed conditions hold at f8b5bf4 (also d0ae296 and HEAD):**
  - src ff3c6284;
  - bench.py 78751d50, text_tokens.py 08782c48;
  - test_text_wrapper.py ac4624f4, simkit.py f5d1dd0d, tests/sim/conftest.py 3893d056;
  - pyproject.toml a840d172, uv.lock 27a29b46.
- **G1 documents:** `git diff be73a69 f8b5bf4 -- docs/env_spec.md docs/RESEARCH_PROTOCOL.md` is empty.
- **Order of events in the ledger:**
  - my r1, seq 1004, 06:03:23Z;
  - the lead's expected-outcome note, seq 1005, 06:04:08Z;
  - run-operator's runs, seq 1006 (06:05:36Z) and seq 1008 (06:05:49Z), with no other run between them;
  - the reopen, seq 1011; the resubmission, seq 1013.

  The expectations were fixed before the runs.
- **R-20261224-060536-0f5d87** (`./h run show`):
  - run-operator, commit f8b5bf4, dirty false, status ok, exit 0;
  - `uv run --locked --no-editable pytest -q -p no:cacheprovider tests/sim/test_text_wrapper.py`;
  - stdout.log's sha256 84b22c30 matches the record. It reads "24 passed in 2.29s" and shows no skipped, xfailed or deselected count.
- **R-20261224-060549-7d0d50:**
  - run-operator, commit f8b5bf4, dirty false, ok, exit 0, seed 0, `python -m scripts.text_tokens`;
  - the metrics are as the submission states;
  - result.json (sha256 87a86ca0...) is byte-identical (`cmp`) to my r1 scratch rerun R-20261224-060039-af7964, so all 180 by_day rows match. It holds "synthetic": true.
- **My reruns on f8b5bf4 (src ff3c6284):**
  - R-20261224-061316-408c92:
    - `--collect-only` lists 24 tests, T2.2's 9 parity tests and T2.3b's 15 summary tests;
    - `-ra` gives 24 passed, exit 0, with no skip or xfail;
    - HYPOTHESIS_PROFILE=deep gives 24 passed, exit 0;
    - the full suite `pytest -q -ra tests` gives 331 passed and 13 failed. All 13 failures are in tests/runner/test_runner.py (T2.8 is not built). This is r1's prediction for main after T2.3c's merge.
  - R-20261224-061516-a270aa: text_tokens with seed 0. result.json is byte-identical to the cited run's.
  - R-20261224-061527-e482ee: r1's 23 deliberate breaks of text.py, rerun on this tree.
    - The unbroken baseline passes 24.
    - All 23 breaks are caught, each by the check meant to catch it.
    - The two consistent mislabels stay green, as in r1: the pipeline offset changed from 1 to 0, and history rows printed newest first.
  - R-20261224-061754-01a578: r1's 63 probes. 62 are as expected, and every probe has r1's outcome (a diff of the ok/DIFF lines is empty).
    - The miss is still C4.
    - A1 to A3 still hold: history rows are oldest first, the pipeline counts "days since ordered", and an order arrives at age 0.
- **The submission (seq 1013), claim by claim:**
  - The merge chain, run IDs, metrics and synthetic label are as stated.
  - The mapping is in text.py's module docstring, from "Field by field (section 10 -> text)" on.
  - There is no env_spec change.
  - D-0177 to D-0180 exist and say what is cited. In D-0178, the runner counts the set-down as order_qmax_setdowns, and text.py reports it per SKU as order_set_down (lines 53 to 58).
  - The submission states that the parse_reply, fallback_action, RULES and count_tokens tests are T2.7a's.

  r1 major 4 is answered.
- **T2.7a** (`./h task show T2.7a`):
  - owner test-engineer, reviewer prof-rl, gate G2, in progress;
  - its acceptance text names parse_reply, fallback_action, RULES and count_tokens, checked against 14.2, D-0179 and D-0180, with each test shown by a deliberate break in registered runs from main.

  `./h gate status` lists T2.7a under G2. So r1 major 2 is held by T2.7a's acceptance text and by a G2 entry.
- `./h check`: every check PASS (C0 to C15).

## Findings

- [major] **r1 major 3 (label semantics) is not held anywhere in T2.7a's record.**
  - T2.7a's acceptance text (seq 963) and its notes (seq 964, 985) cover the parser, fallback, rules text and token count, plus prof-or's test that the regime word and the parser are not swapped together.
  - Nothing in the ledger puts these into T2.7a: history rows oldest first against the record, the pipeline's "days since ordered" offset against an order's path, and age 0 meaning "arrived this morning".
  - prof-rl will review T2.7a against its acceptance text. The dispatch says major 3 is held in T2.7a, but the ledger does not say so.
  - The labels are correct on ff3c6284 (probes A1 to A3, R-20261224-061754-01a578), and the gap is in my own T2.2 tests, so T2.7 can close.
  - Before T2.7a's review request, the lead should record that T2.7a includes these tests. A decision fits, since it adds scope. The record should also say the tests must turn both mislabel breaks red (pipeline offset 1 to 0; history newest first). I will build them as T2.7a's owner either way.
- [minor] **Correction to my round 1: the tree my runs tested is not the tree I named.**
  - r1 says "merged src tree ff3c6284 (034db7c on the merge tree bd21215b)", but bd21215b:src is c74669e0. That is the merge with main at f27e6fb, before T2.3c merged, and every r1 run ran on it: the scratch copy's env.py is f4799d10 and its world.py is 10ca1b16.
  - ff3c6284 is the merge with main from 3d2c44f on.
  - The two trees differ only in T2.3c's env.py (8 lines) and world.py (3 lines). text.py, the scripts and the tests are the same.
  - r1's major 1 therefore made its condition a tree that r1 had not tested. The reruns above repeat every r1 check on ff3c6284 with identical outcomes, so this is closed. Nothing is needed from anyone.
- [minor] **The task's structured commit field is null.** At `./h task done`, pass `--commit d0ae296` and name src ff3c6284 in the evidence. That tree hash is the one the cited runs and this review were checked against.
- [minor] **A text.py change from T2.7a voids the cited runs.** C4 still deviates from 14.2 on ff3c6284: a 5001-digit JSON order makes the whole reply unparseable instead of being set down to Q_max. If T2.7a pins 14.2's behaviour, text.py will change.
  - r1 asked for any such change to rerun test_text_wrapper.py and text_tokens from main. That request is not in the ledger yet.
  - Record it with T2.7a, or make sure the G2 freeze run includes both.
- [minor] **The cited runs' "dirty: false" does not cover tests/.** code_dirty() checks only policy.json's code_paths (Q-012, open). For this task, my rerun from the committed f8b5bf4 test file gives the same 24 passed, so nothing changes. Other pytest evidence should be read the same way until Q-012 is settled.
- r1's other minors (fence variants, exponent strings, the unstated Q_max, "allowed prices" under the constrained regime, order_set_down on a SKU that falls back) are unchanged on ff3c6284. They are T2.7a's input, not T2.7's.

## Questions

1. Lead: will you record T2.7a's label-test scope (the major above) before T2.7a's review request? Or would you rather I record it as T2.7a's owner?
2. r1 questions 2 to 4 are still open and are now T2.7a's:
   - the shift-world wording in RULES;
   - whether fallback_sku_fields counts fields or SKUs (also in sim-engineer's handover, seq 1014);
   - how count_tokens is checked against cl100k_base without a download. This one may need Hari.

## Verdict

pass. Round 1's request is met. The cited runs exist, come from main at f8b5bf4 (src ff3c6284, the tree my round 2 checks ran on), and match the outcomes fixed before them: 24 passed, and token metrics byte-identical.

The resubmitted evidence describes the code under review. My independent reruns of every r1 check on that tree give the same results.

T2.7 can close with r1 major 2 held in T2.7a, whose acceptance text names it and which G2 requires. r1 major 3 is held only once the lead records it (the major above). That record is needed before T2.7a's review, not before T2.7 is marked done.

This pass covers the observation mapping, the Recorder and the token report on src ff3c6284. It does not cover parse_reply, fallback_action, RULES or count_tokens.

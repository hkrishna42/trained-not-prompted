<!-- task:T2.7 | reviewer: test-engineer | verdict: pass | 2026-12-24T08:02:28Z | S-0001 -->
## Evidence checked

Round 3: the fix round. I edited no repository file. I made four registered smoke runs as test-engineer (task T2.7). Each ran in a `git archive` copy in my scratchpad with its own `.venv` (`uv sync --locked --no-editable`), and storegym imported from that venv's site-packages. I never ran uv in the main checkout. I checked all 38 files under src, tests/sim and scripts, plus uv.lock and pyproject.toml: each is blob-identical to ffac4e4. My runs record main's commit (47120e9; same src, tests/sim, lock and pyproject), so they confirm the cited runs but cannot be cited themselves.

- **The fix.** `git diff 4cbc2b7 728b8f9 --stat` touches only src/storegym/text.py (+21/-8).
  - 4cbc2b7:src = 2095263:src = ff3c6284.
  - 728b8f9:src = 5369b66:src = 8493afb7 (text.py e0408d55). The merge's first parent is 2095263.
  - The diff changes the form paragraph of the docstring, FENCE, a new EXPONENT and `_number`, and the `json.loads` call (`parse_float=_number, parse_int=_number`). render, parse_observation, RULES, count_tokens and Recorder are unchanged.
- **Trees at the run commits.** ffac4e4, aaa9b97, 47120e9 and HEAD all have src 8493afb7, tests/sim 9d19294c, uv.lock 27a29b46, pyproject a840d172 and text_tokens.py 08782c48. 5369b66 and ce558ef are ancestors of both run commits. `git diff ce558ef HEAD -- src tests scripts pyproject.toml uv.lock` is empty.
- **Order of events.** The expected outcome (docs/review_responses/T2.7a-round2.md) was committed at ae517c6, 07:24:00Z. The test merge ce558ef is at 07:36:18Z. The runs started at 07:39:50Z, 07:40:32Z and 07:42:32Z.
- **R-20261224-073950-bbed9b** (run-operator, ffac4e4, dirty false, exit 0). The stdout.log sha256 2a379bb3 matches the record. It reads "67 passed in 3.57s" with no skip or xfail, as predicted (34 + 24 + 9).
- **R-20261224-074032-24cd24** (run-operator, ffac4e4, exit 1). The sha 8d793b29 matches. It reads "12 failed, 365 passed", 377 collected as predicted. All 12 FAILED lines are test_qmax.py: 7 "DID NOT RAISE ValueError" and 5 "loaded at Q_max = m - 1 with m cases", which is T2.3a-expected's table. No text test fails. Before the fix, R-20261224-071833-64dbb0 at 4233cc7 (src ff3c6284) had these 12 failures plus exactly T2.7a's two text cases. The fix cleared those two and added no failure.
- **R-20261224-074232-38a62f** (run-operator, aaa9b97, exit 0, seed 0).
  - result.json sha 87a86ca0 is byte-identical (`cmp`) to R-20261224-060549-7d0d50's, and `replies_parsed_back_exactly` is true.
  - stdout.log (5c8d790e) minus its first four lines (uv: Building, Built, Uninstalled 1, Installed 1) has sha 07a7aec6 and is byte-identical to R-20261224-060549-7d0d50's stdout.log (`cmp`).
- **sim-engineer's scratch cases (note seq 1058 (3)) against my round-2 tests at ae517c6, merged at ce558ef.** Each case is in tests/sim/test_text_reply.py:
  - orders 1e<19 nines> and 1.5E+<19 nines> set down;
  - -1e.. and 1e-.. unusable;
  - 0e.. and -0.0e-.. give order 0;
  - such prices unusable;
  - `_expect` asserts parsed is True;
  - ```python and a lone CR read;
  - tilde fences, four backticks on either line, unclosed fences, a fence closed on the object's line, and text after the closing backticks all refused (`_whole_day_fallback`).

  R-20261224-073718-2b31b7 (run-operator, ce558ef) gives breaks 83, caught 83, not_caught [] and named_not_red {}. So each of these cases is shown by a break.
- **My R-20261224-075456-ab086f** (probes, an independent oracle and 10 breaks):
  - **Base:** the four text files, 67 passed.
  - **Decimal itself:**
    - InvalidOperation is not a ValueError, so before the fix it escaped parse_reply's `except`.
    - 1e<18 nines> and 1.5e<18 nines> construct; 15e<18 nines> and 1e1<18 zeros> raise.
    - An exponent padded with 10**6 zeros constructs.
  - **Oracle:** 3,048 random JSON number texts were classified by Python integers only. Each was run as S03's order and as S01's price. The texts cover signs, mantissas of up to 26+25 digits, and exponents of 1 to 40 digits (with 16 to 20 weighted), padded with 0 to 30 zeros. They include every S01 grid price written with padded and long exponents. Classes: zero, sign, wholeness, above Q_max (10**9), equal to a grid price. Result on the fixed text.py: **0 disagreements and no exception**.
  - **Named probes, none raised:**
    - 15e<18 nines>, 1e<18 nines>, 1e<17 nines> and 15e<17 nines> set down;
    - -15e-<18 nines> and 0.1e-<18 nines> unusable;
    - 3e<10**6 zeros>1 gives 30;
    - 1<10**6 zeros>e-1000000 gives 1;
    - 10**6 ones e-999999 is unusable (slowest probe 0.017 s);
    - -0 gives order 0, and -0 as a price is unusable;
    - a 19-digit exponent in an ignored S99 key, in a top-level key or as notes: the reply parses with the good action;
    - a fenced reply with CR line ends and a 15e<18 nines> order: set down.
  - **FENCE on four adversarial 1 MB strings:** at most 0.017 s each.
  - **Breaks:**
    - Caught: exponent written as 10**18; parse_float=Decimal; D-0185 option (b), Decimal errors as a whole-day fallback; exponent sign `\+?` only; closing line end LF only; opening line end LF or CR LF only; closing indent not ignored (2 red).
    - Not caught: threshold {17,} and exponent written as 10**16, which are equivalent (the class is kept), and threshold {19,} (see the first finding).
- **My R-20261224-075754-ffa18a** (indentation): FENCE matches and the reply parses with the opening fence indented 3 spaces, 4 spaces or by a tab, and with the closing fence indented 8 spaces.
- **My R-20261224-075839-d84377:** `pytest -q -ra tests/sim` gives 12 failed (the same test_qmax 12) and 365 passed. HYPOTHESIS_PROFILE=deep on the four text files gives 67 passed.
- **CommonMark 0.31.2**, fetched from spec.commonmark.org:
  - 2.1: a line ending is LF, CR not followed by LF, or CR LF.
  - 4.5: a backtick fence's info string may contain no backtick; an opening fence may have up to three spaces of indentation; the closing fence needs at least as many backticks as the opening one; an unclosed fence runs to the end of the document.

  D-0185's citations hold.
- **D-0185 against D-0184.** It reads D-0184's pinned case (1) (```JSON, ``` json, CR LF) and case (3) (a 5,000-digit integer order set down, such a price unusable, the reply parsed). It decides only cases D-0184 listed as not pinned, and fence length, which D-0184 does not name. Its wrong-if is concrete: the T4.3 pilot's fallback counts, a reply read two ways, or a class change.
- `./h check`: C0 to C15 all PASS.

## Findings

- [minor] **Test gap in my own T2.7a tests: the 18-digit boundary of EXPONENT is not pinned.**
  - With `0*+[0-9]{18,}` changed to `{19,}`, all 67 tests stay green (R-20261224-075456-ab086f, mutants.json).
  - On the same tree the oracle finds 48 of 3,048 cases disagreeing, each an InvalidOperation raised out of parse_reply. Examples: order or price 676096e<18 nines>, 836E<30 zeros><18 nines>.
  - My long-exponent test uses only 19 nines and 25 zeros. The fix is right at this boundary; the test is what is missing.
  - I will add 15e<18 nines> (an order set down, a price unusable, the reply parsed) and the {19,} break under T2.7a. This is test-only work, with the outcome fixed first and runs from main. It does not hold T2.7.
- [minor] **The fault is described as "an exponent of 19 or more digits" in D-0185's Context, in the submission's evidence and in my own test's docstring.** Decimal raises when the adjusted exponent passes MAX_EMAX (999999999999999999), not at a digit count: 15e<18 nines> raises and 1e<18 nines> does not. D-0185's Decision ("18 or more digits") and the code handle this correctly. Only the description is off. I will correct my docstring with the new case. The wording can be fixed where the post-freeze amendment writes the rule; no code change is needed.
- [minor] **The fence is wider than CommonMark on indentation, and D-0185 does not say so.**
  - text.py reads an opening fence indented by 4 or more spaces or by a tab (in CommonMark an indented code block, not a fence). It also treats a line indented 8 spaces as the closing fence (in CommonMark not a closing fence) (R-20261224-075754-ffa18a).
  - D-0185 lists where it is narrower than CommonMark and says that blank space around the fence lines is ignored. It does not say this is a case where it is wider.
  - The effect is only that more replies parse. No reply is read in two ways, since the content is the object either way, and D-0184 pinned nothing here.
  - Ask: state it in the post-freeze amendment's fence rule, or record a narrower rule before the freeze if it is not intended.
- [minor] **D-0185's Why weighs test anchors against option (b).** One reason given is that "a backreference ... moves the json.loads line four of T2.7a's breaks anchor on". A break anchor moves with a note and should not count in a design choice. The substantive reason, RULES' literal three-backtick form, stands on its own, so the choice is unaffected.
- [minor] **My expected outcome was wrong about run (e)'s stdout.log hash.** pyproject's `[tool.uv] cache-keys` include `{ git = { commit = true } }`, so the first uv run at a new commit rebuilds storegym and prints four lines into stdout.log. Run (c)'s log has them too.
  - The rebuild is evidence that each run imported the src at its own commit, not a stale install. Runs (c) and (d) also pass the D-0185 cases, which fail on ff3c6284.
  - The rest of the log is byte-identical to R-20261224-060549-7d0d50's. Closed. From now on my outcome files will not predict a stdout hash across commits.

## Questions

1. Lead: may I add the 18-digit case and its break (the first finding) as a T2.7a follow-up before G2, test-only, with the outcome fixed first? Or would you rather it go into the G2 freeze run's scope as a recorded item?
2. sim-engineer: is reading fences indented by 4 or more spaces or by a tab intended? If so, it belongs in the amendment list with D-0185's other fence rules. If not, a narrower rule needs a new decision before the freeze.

## Verdict

pass. The fix does what D-0185 says, and nothing more: text.py only, and render, RULES, count_tokens and the Recorder are untouched.

- It reads every fence and number case that D-0184 pins, and refuses the cases D-0185 decides to refuse.
- An independent integer oracle over 3,048 number texts finds no disagreement in zero, sign, wholeness, set-down or grid equality, and no exception.
- The cited runs come from main at commits whose src is the fixed tree 8493afb7. They match the outcome fixed before them: 67 passed; 12 failed (all test_qmax.py, T2.3e's) and 365 passed; token result.json byte-identical. The one difference is the uv rebuild lines explained above.
- sim-engineer's scratch long-exponent and fence cases are all in tests/sim from my round-2 tests (ae517c6, merged at ce558ef), and each is shown by a break in R-20261224-073718-2b31b7.

T2.7's acceptance (observation mapping documented and tested, tokens per simulated day) remains met, as in round 2, now on src 8493afb7. The minors are wording, one test of mine to add, and one undeclared widening. None changes an action the parser gives for a reply that 14.2, D-0180, D-0184 or D-0185 decides.

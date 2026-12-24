<!-- task:T4.1 | reviewer: test-engineer | verdict: pass | 2026-12-24T20:19:40Z | S-0445 -->
## Evidence checked

Round 2 of my review. Round 1: docs/reviews/task-T4.1__test-engineer__r1.md (revise). I ran everything below myself.
- Scratch: /private/tmp/claude-501/s/266707906230/scratchpad/test-engineer-T4.1-r2/, a git archive of 9f7f576 with its own .venv (`uv sync --locked --no-editable --offline`).
- Every Python run was under `sandbox-exec` with outbound IP denied and OPENROUTER_API_KEY unset.
- No live call, no key read, nothing run in the main checkout but `./h` and read-only Python.

**What I read.**
- The response docs/review_responses/T4.1-round1.md; decisions D-0207 to D-0210; the expected file docs/review_responses/T4.1-round1-expected.md.
- The merge diff `git diff 72a7c3d^1 72a7c3d`: experiments/llm_client.py, test_llm_client.py and breaks_t41.py, read in full.
- Blob hashes: experiments/llm_client.py dde5ac49 and experiments/tests 3713e914 at 72a7c3d, 9f7f576 and HEAD. src 8493afb7, uv.lock 27a29b46 and pyproject.toml a840d172 are unchanged.

**The runs from main, against the expected file.**
- Run 1, R-20261224-195809-e06fa3 (commit 9f7f576, clean): "120 passed in 4.48s", exit 0, stdout.log only.
- Run 2, R-20261224-195822-15f125 (MOCK):
  - stdout line identical to the expected line;
  - llm_calls.jsonl: 8 lines of 40 keys each, `counted_as` between `event` and `sent`, values ok ×7 then null;
  - checked in Python, field for field equal to round 0's R-20261224-085011-2afabd except ts, latency_s, run_id and counted_as;
  - result.json equal to round 0's;
  - the folder holds only llm_calls.jsonl, result.json and stdout.log.
- Run 4, R-20261224-195830-99c7c7 (cmd `uv run --locked --no-editable python experiments/tests/breaks_t41.py`, kind smoke):
  - base "120 passed in 4.05s"; breaks 76, caught 75, errors [];
  - survived only "M2: merge_result with a fixed temporary name", as expected; code_status [];
  - stdout.log is 78 JSON lines and nothing else.
  - The arm label breaks-t41, where the expected file says smoke, does not change any outcome.
- Run 3 was not repeated, as the expected file says. Scripted.__init__ is unchanged, and the new gate is covered by run 1's tests.

**Fail-first.** Round 1's test_llm_client.py run against 5bfda7a's client (sha256 809e2b80..., the file I reviewed in round 1) gives "60 failed, 60 passed", as the response says.

**Suite stability.** The 120-case suite ran 10 times in a row in my scratch copy: 120 passed each time (4.6 to 7.0 s).

**The break set, rerun independently.**
- I ran breaks_t41.py's 76 breaks in my scratch copy, 4 at a time, three times, the last two keeping pytest's reason (`--tb=line`).
- Each time: 75 caught, the same single survivor, base 120 passed. Verdicts and failed-test sets equal run 4's for 76 of 76 breaks.
- **Caught for the right reason?** Of the 235 test failures across the 75 caught breaks, 210 are assertion failures in the test file (`assert`, AssertionError, or pytest's `DID NOT RAISE`). The other 25 each surface the break itself:
  - the two "timeout becomes transport" breaks raise TransportError where TimeoutError is expected;
  - "no in-flight booking": result.json is missing during the request;
  - "timeouts retried too": "the double's script is used up", i.e. a second attempt;
  - the "line not written" breaks: an empty log fails `[line] = lines(run)`;
  - "m2: no Unicode check": round 1's UnicodeEncodeError;
  - "raw response dropped": `None["choices"]`;
  - "cap not checked" [None]: TypeError instead of ValueError, and 7 more cases of the same break fail on DID NOT RAISE;
  - "no socket timeout": the fake urlopen requires `timeout` (the posts test asserts 600.0 too).
- **All 35 of my round-1 breaks are in the set.** "params may set stream" is now "M4: params not checked", since the denylist is gone. Each is caught by the test named for it, for example:
  - the reserve's completion term: the dearer-output test, 3 cases;
  - negative cost: the [-5.0] case;
  - drop while reading: the two drop-while-read cases.
- **The lock breaks.** "M2: no turn lock" and "M2: merge_result without the folder lock" were each rerun 10 times (4-way parallel, `-k` on their tests), and the unbroken race and merge tests 10 times: caught 10 of 10, 10 of 10, and passed 10 of 10.

**The expected survivor.** The reason given holds for what it claims. merge_result takes the folder lock around its read, write and rename, so two writers never hold the temporary name at once, and the 4-thread merge test passes with the fixed name. The unique name is a second guard. See m2 for the one way the two versions differ, which is not the way the reason addresses.

**Round-1 probes rerun against 9f7f576 (probes2.py, probes2.out).**
- P1 to P4 are now refused at construction: cap NaN or inf, price 'nan', max_tokens -100000.
- P5: a NaN reported cost is booked at the reserve.
- P6, P6b: a fake that does not declare `mock` is refused in a non-mock run and in an official run. P6d: one declaring mock False is refused too.
- P7: `"error": null` gives ok, sent once.
- P8: 429 then timeout gives event timeout, counted_as transport. P8b: drop then refusal gives counted_as refusal.
- P9: a lone surrogate is logged as no reply, one line, no crash.
- P10: models, n, max_completion_tokens and plugins are refused.
- P12: a drop while reading counts as sent and is booked at the reserve.

**Race.** My round-1 race (race.py, two clients of one run at once, reserve 0.6, cap 1.0): one sent and one stopped, 0.6 booked, in 30 of 30 thread trials and 30 of 30 process trials. Round 1 had 1.2 booked in 29 of 30 process trials.

**Protocol 9.4 (D-0209).** The reading is stated as a reading, the other reading is named, and the counting is fixed before T4.4. Each attempt's own `event` stays on its line, so the other reading can be recomputed from the log, as protocol 12 asks for a deviated count. The lead's ledger note (seq 1244) puts the sentence on the amendment list as item 7, for protocol-author.

**Other checks.**
- TLS on this host, checked without a connection: the uv-managed CPython 3.12.13 loads 128 CA certificates from /private/etc/ssl/cert.pem, so the live sender's certificate check should work here. Remote hosts are unchecked; T4.3's first call is the live test, as D-0210 says.
- `./h check`: 16 PASS, no FAIL, no WARN.
- Q-029: still unanswered in the ledger. It is a harness defect for Hari (confirmed in round 1) and still blocks C4 for official llm- runs, so T4.7. It is not a T4.1 defect.

## Findings

- [major] **Addressed to the lead, not to T4.1's code: the T4.2 carry-over drops the part of D-0207's cap rule that now matters most.**
  - D-0207 says the launcher sets cap_usd "to at most the lab's remaining API cap as ./h budget show prints it, less the caps of any language-model run in flight", and the round-1 answer (Q2) adds "and it records the figure it read".
  - The lead's note at seq 1244, item (2), says only "the runner refuses to start unless its cap is at most the lab's remaining API budget".
  - D-0207's own trade-off sends parallel episodes to separate runs, each with its own cap. So the sum over runs in flight is now the only guard on the lab cap before C12 notices afterwards. With the note as written, N concurrent runs can each pass and together commit N times the remaining budget.
  - There is also no route yet for a launcher to learn the caps of runs in flight: the cap is not in a run record unless it is in the command line or a `--config`, whose hash the harness records.
  - This does not affect T4.1's acceptance, which the per-run stop meets. It must be answered in writing before T4.2 is dispatched: the note corrected, and T4.2's brief or acceptance stating the rule and how in-flight caps are read.
- [minor] m1. `self.send = send or openrouter` treats a falsy sender as no sender. In a non-mock run, a sender object that is empty (for example a list subclass holding a script) is silently replaced by the live sender, and a real request is attempted. Probe P6c: `send is openrouter` was True, and the call reached the network, where my sandbox refused it ("not sent: Operation not permitted"). The record stays truthful, but the spend was not intended. `send if send is not None else openrouter` closes it.
- [minor] m2. A merge_result that cannot be written leaves its temporary file in the run folder. Probe N1: `merge_result(d, metrics={"days": np.int64(2)})` raises TypeError, and the folder then holds `result.json` and `result.json.x5ii2f33.tmp`. ./h run exec hashes every file in the folder as a run output, so the stray file becomes part of the run's record. This is also where the expected survivor differs: the fixed-name version leaves at most one such file and its next successful merge renames it away. Serialising before mkstemp, or removing the file on failure, closes it. A runner passing numpy integers (T4.2) is the likely way in.
- [minor] m3. A call made while the same run's lock is held hangs for ever with no error. Probe N2: an outcome hook that calls the client again was still waiting after 5 s. No planned caller does this (9.3: one call per day; 9.7's reflection comes after the episode). A line in the docstring, or a refusal when this client already holds the lock, would turn a silent hang into an error.

## Questions

1. G1 is not yet signed, and the protocol is at be73a69 awaiting it. Could protocol-author settle 9.4's "if that fails" before Hari signs, instead of through a post-freeze amendment, which under section 12 needs a decision record, reviews, Hari's approval if a confirmatory hypothesis is touched, and a line in the deviations table? Either way, D-0209's log keeps what both readings need.
2. For T4.2: where will a launcher read the caps of language-model runs in flight? The answer decides how the major above is closed.

## Verdict

pass. Every round-1 finding is closed, and I checked each one by running it, not by reading the answer:
- **B1:** the stop's inputs are refused when not finite or out of range, and the cap check fails closed on a NaN.
- **B2:** the gate is by identity, and an undeclared, False or official-run fake is refused.
- **M1:** each survivor is pinned, and the 76-break set is registered (run 4). My independent reruns give the same 75 of 76, for the right reasons.
- **M2:** a run's calls take turns: 60 of 60 race trials are correct, and the lock breaks are caught 10 of 10.
- **M3:** decided by D-0209 with counted_as, stated as a reading, and on the amendment list.
- **M4:** an allowlist of 9.5's call parameters.
- **m1 to m3 and the questions:** answered.

The runs match the expected file, and the fail-first claim (60 of 120) reproduces. The acceptance text is met: each call records request ID, model ID, tokens, cost and hashes of prompt and reply; a hard per-run budget stop exists and holds against bad inputs and concurrent callers; and the test double's runs are mock and cannot be cited. I would put my name to it.

What stays open is outside T4.1: the major above, for the lead before T4.2 is dispatched, and Q-029, for Hari before T4.7. The three minors are at the author's discretion.

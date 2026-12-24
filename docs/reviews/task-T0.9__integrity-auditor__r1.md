<!-- task:T0.9 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T20:23:32Z | S-0445 -->
## Evidence checked
- **Brief.** It names docs/HARNESS.md lines 87 to 91, tools/harness.py line 753 and Hari's signed events, and states its own weak point (the form of the record). It suggests no verdict.
- **Acceptance** (`./h task show T0.9`), in three parts:
  - (1) Hari decides, in a signed answer or decision, which interpreter the python field records;
  - (2) tools/harness.py and docs/HARNESS.md say the same;
  - (3) "until then every registered-run script prints sys.version and sys.executable at start."
- **Hari's events.** T0.9 start (seq 1705) and submission (seq 1706) are signed by the key in harness/hari.pub (C15 PASS).
  - Start: the lead's terminal read at 20:09:58Z shows `./h task start T0.9 --actor hari` typed, with the passphrase prompt.
  - Submission: the first `task done` is not in any read, and the shell history for tab c1 is not yet flushed. Its repeat, with identical evidence text, is visible at 20:11:59Z. The reply, "awaiting a passing review", fits a task already submitted.
  - No transcript holds a `run_in_terminal` call after 03:12Z.
- **Code.** tools/harness.py line 753 sets `"python": platform.python_version()` in the run_start record, inside the interpreter that runs ./h.
- **Doc.** docs/HARNESS.md lines 87 to 91 say the same, and add: "every registered-run script prints `sys.version` and `sys.executable` at start, and the command's own interpreter is read from its `stdout.log`."
  - The text was committed at 6dda355 (2026-12-24T03:27Z), with the message "Hari's choice in chat". Hari signed his decision at 20:10Z.
- **The practice the decision rests on.** I read the first 8 lines of the stdout.log of all 121 run folders.
  - Only 11 contain anything like a Python version or interpreter path, and some of those may only name a path.
  - 110 do not, among them every T4.1 run from main today (R-20261224-195809-e06fa3, -195822-15f125, -195830-99c7c7) and R-20261224-201406-647579. The last runs a scratchpad venv's python, exactly the case the field cannot show.
  - No check or test enforces the print.

## Findings
- [blocking] **The decision says the command's interpreter is in stdout.log, but for about nine runs in ten it is not.** Hari's signed evidence and HARNESS.md lines 89 to 91 say it is read from stdout.log, "where every registered-run script prints sys.version and sys.executable at start". That holds for at most 11 of 121 registered runs, and for none of today's.
  - Part (3) of the acceptance is not met.
  - With the python field fixed to ./h's interpreter, nothing in the record shows which Python ran a command such as a scratchpad venv.
  - Either of these resolves it:
    - (a) the scripts really do print both values, with a test or check that fails when one does not, and the record names the runs from before that point as lacking it;
    - (b) Hari restates the decision so that it claims nothing the record lacks, and HARNESS.md is corrected to match.
  - Either way, Hari re-signs.
- [minor] **The form of the record is acceptable.** A signed task submission whose text begins "My decision:" is a signed record of Hari's choice, and meets "a signed answer or decision" in substance.
  - It is not a `./h decision add` record, so it has no options or wrong-if and is not in docs/decisions.
  - Any later reference should cite it by seq 1706.
- [minor] **The doc stated Hari's decision 17 hours before he signed it.** HARNESS.md said "(T0.9, Hari's decision)" from 6dda355 onward. The signed decision now matches the doc, but the same pattern was behind round 1's M2: a choice made in chat written up as Hari's before he signed it.
- [minor] Hari's events 1700, 1704 and 1705 match commands visible in his terminal. 1706 is inferred, as above.

## Questions
1. Hari: which of (a) or (b) do you choose? If (a), which check enforces the print, and from which run is it in force? If (b), what is the corrected sentence for HARNESS.md?

## Verdict
revise. Parts (1) and (2) are met. The decision is signed, and the code and the doc agree on what the python field records. But the decision and the doc both say the command's own interpreter can be read from every run's stdout.log, and the record contradicts that for 110 of 121 runs. A provenance gap described as covered is a statement the lab's record cannot back. I will pass once it is either true and enforced, or no longer claimed, under Hari's signature.

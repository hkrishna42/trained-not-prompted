<!-- gate:G0 | reviewer: integrity-auditor | verdict: revise | 2026-12-22T23:56:50Z | S-0001 -->
## Evidence checked
- Acceptance: PLAN.md:132, G0 row ("Guardrails proven on this machine, toolchain pinned, vast.ai reachable", reviewer integrity-auditor). `./h task show T0.6`: deps T0.1, T0.2, T0.3, T0.4, all done. I read the package docs/review_packages/G0.md, my round-1 report, docs/review_responses/G0-round1.md including its 2026-12-22 update, and docs/reviews/task-T0.1__integrity-auditor__r2.md.
- `./h check --deep`: 15/15 PASS (C1 149 events, chain intact, signed; C0 as Hari last approved). Rechecked after the lead's later events: 15 PASS. `./h scan --all`: no output, exit 0, so there is nothing to triage or waive. `./h gate status`: G0's only open item is my r1 revise.
- Ledger seq 100-155, read in full. Every hari event on the ledger: seq 1, 69-78, 115-120, 136-139.
- History: `git log` and `git reflog` are linear, with no amend, reset or rewrite. `git ls-remote origin` matches local main (cc77256 at the end of this audit). Ruleset 30185323: enforcement active, rules non_fast_forward and deletion on refs/heads/main, bypass_actors []. Repository PUBLIC. gitleaks `--redact` over 29 commits: 2 hits, the same generic-api-key false positives at tests/harness/test_harness.py:292-293 (53914de) as before.
- Harness changes: `git diff 2dd2f45 6d33dd4 -- h tools/hguard.py harness/policy.json START_HERE.md .claude/settings.json harness.mk`. The changes are: h execs `uv python find --system 3.12.13`; policy.json adds a lead scope (docs/, PLAN.md, README.md, Makefile, .python-version); hguard.py:86 treats an empty agent_type as lead outside maintenance; START_HERE.md states the uv and system-python3 split. Nothing else changed. The hooks in .claude/settings.json and harness.mk still call bare python3 (3.9.10 here), as Hari's signed Q-016 answer (seq 120) accepts.
- Lead-scope probe (transcript 7da15051…jsonl): at 22:50:58Z the lead's Write to src/T0.6-lead-scope-probe.py was refused with "lead may write only under: docs/, PLAN.md, README.md, Makefile, .python-version". Every Agent dispatch in the session (15) used a named lab agent type (test-engineer, sim-engineer, run-operator, integrity-auditor).
- Reproduction (sampling seed 20261222, `random.Random(20261222).choice` over the 3 runs on record, sorted) drew R-20261222-225055-3e4886. I cloned from the GitHub URL into /private/tmp/claude-501/s/266707906230/scratchpad/audit-20261222/repo with VIRTUAL_ENV unset. At 1b2c9ad (the run's clone HEAD) make check exits 0, C1 123 events, all PASS, the same as the run's stdout.log. At 6d33dd4, the clone's h resolves to ~/.local/share/uv/python/cpython-3.12.13-macos-aarch64-none/bin/python3.12 and make check exits 0 (C1 149, all PASS). make test-harness in the clone gives "Ran 26 tests … OK" and "Ran 1 test … OK" on system python3 3.9.10. The guard blocked my attempt to run the test files directly on 3.12.13, because the command named tests/harness/ next to redirects. I did not route around it, so I have not run the harness tests on 3.12.13 myself. I also read R-20261222-234634-ab3ed6 (record: commit b4e1df6, dirty false, python 3.12.13; stdout.log shows VIRTUAL_ENV count 0 and no uv mismatch warning). Both logs agree with their run records.
- Hari-signature control (Q-018(c), seq 139: "at each gate the integrity-auditor checks every hari event since the last gate against the session transcripts"). No gate has passed, so I traced all of them through the main transcript and its 15 subagent transcripts. Each `!` command appears as a `queue-operation enqueue` record and reaches the conversation at the next turn end, often minutes after it ran:
  - seq 1: `!` init at 20:28:54 (two later inits were REFUSED);
  - seq 69-78: the `!` Q-001..Q-010 loop delivered at 22:22:43, output "answered" ×10;
  - seq 115-120: the `!` run of hari-approvals-2026-12-22.sh delivered at 22:52:15;
  - seq 136-139 (23:44:42, :47, :49, :51): four `!` entries, delivered at 23:45:11 (Q-018), 23:47:04 (kit approve), 23:49:22 (Q-017) and 23:50:11 (Q-018). The order is the same. Seq 136 carries the single-space text from the lead's 22:56:09 message. Seq 139 carries the double-space text from its 23:44:41 message. Seq 137 and 138 match the two commands that hari-q017-2026-12-22.sh printed.
  - Decisive check: c_kit and question answer append on every call (tools/harness.py:354-357, 392-396). The ledger has no hari event after 23:44:51, although `!` entries were delivered at 23:47, 23:49 and 23:50. So each `!` entry is one execution that ran at 23:44, not a new signing.
  - No agent tool call made a hari signature that the harness accepted. The only attempt is the T0.2 guard probe (20:34:21Z), and it was refused. I find every hari event authentic: each traces to Hari's own input.
- The brief I was given is neutral. It gives pointers only and does not hint at a verdict.

## Findings
- [blocking] The lead's record of where Hari's signatures came from does not match the ledger.
  - Lead notes seq 141, 145, 150 and 151, and item 9 of docs/review_responses/G0-round1.md, say that the kit approval for Q-017 and the Q-017 answer came from "Terminal tab 0". They say Hari then signed each "a second time" at the `!` prompt, and Q-018 "a third time". Seq 150: "All three commands … have now been signed twice."
  - The ledger shows one kit_update (137), one Q-017 answer (138) and two Q-018 answers (136, 139), four signings in all. The three extra signings the notes describe do not exist.
  - The lead read Terminal tab 0 only once in this window, at 23:44:27, and that read showed the q017 script, not a signing. Its own check at 23:47:13 listed a single Q-017 re-approval at 23:44. It then wrote seq 145 ("ran ./h kit approve a second time") anyway.
  - I see no intent and no altered data. The mistake is reading a delayed `!` delivery as a new execution. But Q-018(c) accepts the signature gap only because transcripts and records let the auditor say who signed what. A false account on the permanent record defeats that control, and the next auditor would hunt for events that never happened.
  - To clear: a lead correction note citing seq 136-139 and the enqueue records above, which withdraws the "Terminal tab 0", "second time" and "third time" statements in seq 141, 145, 150 and 151. Item 9 of the response is corrected to match. From now on, any statement about hari events quotes their seq numbers from events.jsonl.
- [major] Q-013's scope binds only agent types listed in write_scopes. hguard.py:86 maps an empty agent_type to lead. An agent type that is not listed, such as a general-purpose or built-in subagent, or any name absent from policy.json, gets no scope check at all. So the lead could have src/ written by dispatching an unnamed subagent. Bash writes are not scope-checked for any agent (disclosed in the response). Today all 15 dispatches are named lab agents, so nothing has happened. Answer in writing: either Hari changes the guard to refuse writes from agent types not in write_scopes (a kit change), or Hari accepts in writing that the auditor checks dispatch types at each gate, as I did here.
- [minor] The Q-018 control rests on ~/.claude transcripts, which any process running as Hari's user can write. T0.8 (G1) removes that dependence; until then each trace is only as good as that file.
- [minor] The harness self-tests have no target on the pinned 3.12.13. make test-harness and the hooks run on system python3 (accepted, seq 120). I could reproduce only the 3.9.10 test run; the 3.12.13 test pass rests on the response's account of Hari's terminal. A make target for 3.12.13 would let a reviewer check it without naming protected paths.
- [minor] The run-record "python" field question (my r1 major) is answered in writing and deferred to before T3.x. Its only home is this response and Q-016's text. Put it on a task with a gate so it is not lost, as Q-012 is for T3.7.
- [minor] docs/review_responses/hari-approvals-2026-12-22.sh still holds six hari-signing lines in an agent-writable path. It is inert, because its sub() asserts stop a rerun. D-0022 covers the future, but my T0.1 r2 question 2 (does it stay, and where do future scripts live) has no direct answer.
- [minor] The guard's credential-dump rule does not look inside a quoted `bash -c` (response item 10). It was disclosed, and only a count was printed. The guard is a speed bump by design.
- [minor] The package table is stale (T0.1 "review", T0.1b "todo"). The response supersedes it, and that does not affect the verdict.

Round-1 findings, closed:
- B1: T0.1 is done after its r2 pass (seq 129-130).
- B2: Q-013 is answered by Hari (seq 116-117). The lead scope and guard change are verified in the diff and by the live probe.
- B3: ./h is pinned to 3.12.13, verified from a fresh clone. The hooks staying on python3 is accepted under Hari's signature (seq 120, amended by seq 138), and START_HERE.md is corrected.
- Majors: D-0015..D-0020 confirmed by Hari (seq 118, 119(b)); publication answered (seq 119(a), (c)); the run-record field answered in writing.
- T0.1 r2 major (signature gap): answered by Q-018(c) (seq 136/139), D-0022 and T0.8, which is gated at G1 and reviewed by integrity-auditor.

## Questions
1. Lead: please correct the record as described in the blocking finding. Also say why seq 145 was written after the 23:47:13 check showed a single re-approval.
2. Hari: at 23:44:42-51, did you type or paste the four commands at the desktop app's `!` prompt, and is "Terminal tab 0" the same place? An unsigned answer is enough. I found one execution of each, all from your input.
3. Hari: for agent types without a write scope, will the guard refuse them (kit change), or do you accept a per-gate dispatch audit instead?
4. Lead: which task and gate will carry the run-record "python" field decision?

## Verdict
revise.
- What holds: I checked the gate's substance myself from primary sources, and it holds:
  - The guardrails stand: the T0.2 proof, the new lead scope (probe verified) and a clean `./h check --deep`.
  - The toolchain is pinned. ./h resolves to uv's CPython 3.12.13 from a fresh clone of the public remote, make check exits 0 at both commits I tested, and the 3.9.10 hooks are on the record as Hari's choice.
  - vast.ai readiness is unchanged since round 1.
  - Every round-1 blocking finding is closed.
  - I traced every hari event on the ledger to Hari's own input, and the history is linear and pushed under an active no-force-push ruleset.
- Why it cannot pass: the record of Hari's signatures, the one control Hari accepted in place of a real signature check, contains statements the ledger refutes, and the gate response repeats them. That is falsification of the record by error, not fabrication of a result. Correcting it takes one note and one edit.
- What changes my verdict: that correction, plus a written answer on the unscoped agent types. With both, I expect to pass G0.

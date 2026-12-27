<!-- task:T0.9 | reviewer: integrity-auditor | verdict: pass | 2026-12-27T19:45:30Z | S-0445 -->
## Evidence checked
- **Brief.** G1.md section "Round 13" and the lead's message ask whether round 1's blocking finding is resolved. They suggest no verdict.
- **The signed note.** Seq 2776 (2026-12-27T19:40:48Z) is actor hari, type note, task T0.9, with the signer field. C15 PASS.
  - Its text is word for word the text I checked before signing: "My decision on T0.9, replacing my words in event 1706: a run record's python field is the interpreter that ran ./h, and docs/HARNESS.md labels it so. The record does not show which Python the command itself ran. A run's stdout.log shows it only when the script prints it, most scripts do not, and no check asks for it."
  - Hari typed it. The lead's transcript holds it as a user `bash-input` from the chat's command line (record at 19:40:55Z). It ran in pane c1, where the passphrase prompt and "noted" appear (terminal reads at 19:41:02Z and 19:41:08Z).
  - No `--actor hari` Bash call by any agent ran (the lead's test at 18:57:52Z was blocked by the guard, event 2733). There is no terminal write or open call by any agent since 2026-12-24.
- **The doc.** docs/HARNESS.md lines 87 to 91 are identical at 4b6e68e and HEAD (1c5e1c5). They say the python field is ./h's interpreter, that the record keeps `cmd` and not the command's interpreter, and that stdout.log shows it only when the script prints it, that most do not, and that no check asks for it.
  - No other live .md still says scripts print their interpreter. I grepped every .md outside reviews, review_responses, sessions and decisions.
- **The code.** tools/harness.py is unchanged in this respect: `"python": platform.python_version()` in run_start.
- **The response.** docs/review_responses/T0.9-round1.md withdraws the "until then" print promised in G0-round1.md and G0-round2.md, and says it was not kept.

## Findings
- [closed] **Round 1's blocking finding is resolved.** The decision and HARNESS.md now claim only what the record holds, and they agree with tools/harness.py.
  - Part (3) of the acceptance, the interim print, was never met and cannot be met after the fact. Disclosing that, in both the signed decision and the response file, is the honest way to close it.
- [minor] **Cite the decision by seq 2776, not 1706.** The note says it replaces 1706's words, and 1706 stays in the ledger as the earlier text.
- [minor] **The gap now disclosed is real.** Nothing in a run's record shows which Python ran its command, for example a scratchpad venv (R-20261224-203022-bdb987, R-20261224-201406-647579). Q-026 covers a run's code; nothing yet covers its interpreter. It is uncitable at G1, and from G2 a cited run needs its interpreter shown some other way.

## Questions
None.

## Verdict
pass. Hari's decision is signed by his own key, from a command he typed, and is tied to T0.9. docs/HARNESS.md and tools/harness.py say the same thing about the python field. Neither now claims that the record shows the command's own interpreter. Hari may type T0.9's `task done`.

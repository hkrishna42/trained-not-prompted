<!-- task:T0.1 | reviewer: integrity-auditor | verdict: pass | 2026-12-22T22:53:43Z | S-0001 -->
## Evidence checked
- Acceptance text and resubmitted evidence (`./h task show T0.1`, task_submit seq 122); package docs/review_packages/T0.1.md including its update section; my round-1 report; docs/review_responses/T0.1-round1.md including the 2026-12-22 update; D-0020, D-0021; ledger events seq 96-123 read in full from harness/ledger/events.jsonl.
- `./h check --deep`: 15/15 PASS, C0 "as Hari last approved them", C1 "123 events, chain intact, signed". `./h scan --all`: no output, exit 0. `./h brief`: only Q-011 and Q-012 open; Q-013..Q-016 answered.
- Clause 1 (plugins): `claude plugin list` run by me: superpowers@superpowers-marketplace 7.1.0 (project, enabled), ponytail@ponytail 4.9.0 (project, enabled); user scope superpowers 6.3.0, ponytail 4.9.0, superpowers@claude-plugins-official 7.0.2 (failed to load), double-shot-latte 1.2.0. These match D-0002 and the resubmitted evidence. The drift is now T0.7 (D-0021, seq 106-107).
- Clause 2 (lock vs SKILLS.md): for each of the 17 VENDOR.lock rows I recomputed the folder tree hash on disk with the tools/install_skills.sh `tree_sha` recipe and compared it with the lock and with the SKILLS.md table (tree hash and commit prefix). 17/17 ok. The table has 17 rows. `git log -- .claude/skills docs/SKILLS.md` shows only 53914de (bootstrap), and neither path has uncommitted changes. (The guard blocked my first attempt, an inline Python script that named that path. I did not route around it; I used plain read-only shell commands.)
- Clause 3 (remote): `gh repo view`: PUBLIC, not empty, default branch main. Ruleset 30185323: enforcement active, `non_fast_forward` and `deletion` on refs/heads/main, `bypass_actors: []`. `gh api .../activity`: branch_creation 03:53:46Z (6c98c95), then fast-forward pushes only, through 1b2c9ad..77b02c8 at 22:51:35Z. `git reflog refs/remotes/origin/main` agrees, 7 entries, all "update by push". `git ls-remote` matched local HEAD (1b2c9ad) when I first checked. History is linear, 21 commits, and `git fsck` is clean.
- Clause 3, who did it (the core of my round-1 blocking findings). Hari's signed answer to Q-014 is seq 118 (with Q-013, Q-015, Q-016 and kit_update at seq 115-120, 22:49:11-12Z). The `hari` actor is protected only by the guard matching `--actor hari` in agent Bash text (tools/hguard.py:120-122). The signing calls sit inside docs/review_responses/hari-approvals-2026-12-22.sh, where the guard cannot see them. So I traced who ran the script through the lead's session transcript (~/.claude/projects/-Users-hari-Desktop-retail-sim/7da15051-....jsonl) and its 13 subagent transcripts:
  - the lead wrote the script at 13:20:11Z;
  - the lead tested steps 1-2 only, in a scratch clone, after grepping that excerpt for signing lines (0 found). That clone's ledger ends at seq 112 with no `hari` events;
  - the lead asked "Will you run the approvals script now?"; the user replied "Ran it" at 22:47:17Z;
  - `mcp__terminal__list_terminal_tabs` shows tab 0 `opened_by: user`. The lead's only terminal calls in the whole session are 1 list and 10 `read_terminal`, with no write, send or run tool. The scrollback shows `bash .../hari-approvals-2026-12-22.sh` typed at Hari's prompt, after his earlier `gh repo edit ... --visibility public` and `git push -u origin main` in the same tab;
  - no agent Bash call in any transcript runs the script or signs as hari, apart from the T0.2 guard probe, which was refused.
  I conclude Hari ran it himself.
- The harness edits Hari approved: `git diff 2dd2f45 086fe21 -- h harness/policy.json tools/hguard.py START_HERE.md` is exactly the four substitutions in the script, nothing more. The script is now inert: each `sub()` asserts that its old text appears once, so a rerun stops under `set -e` before signing.
- Clause 4: `./h check` 15/15 PASS (above).
- gitleaks 8.30.1 `git --redact` on all history: 21 commits, 2 hits, the same generic-api-key false positives at tests/harness/test_harness.py:292-293 in 53914de as in round 1.
- The brief I was given lists pointers only and does not hint at a verdict.

## Findings
- [major] (for G0 and Hari, not a condition of T0.1's acceptance) Hari's signature is protected by text matching alone. The guard looks for `--actor hari` in an agent's Bash command. Any agent can write a script under docs/ (the lead's new write scope includes docs/) that runs `./h ... --actor hari`, and launch it with `bash docs/...sh`. The HMAC key that makes C1 say "signed" sits on this machine, where every agent can use it, so C1 cannot tell Hari's events from an agent's. This time I could trace provenance only because a session transcript exists and the lead used read-only terminal tools. The lead's own handover (seq 114) calls the mechanism "honour-system". Answer in the G0 response: either a harness change that makes `--actor hari` require something agents cannot do, or Hari's signed acceptance of the gap, plus a rule that signing scripts are never committed to agent-writable paths.
- [minor] The answer text Hari signed at seq 115-120 was written by the lead. Hari's own words are only "Let the auditor know I approve them all" (seq 113). Running the script makes it his signature, and the script told him to read it first. But Q-015(c), "I have that authority; the ComplyChip identifiers stay public", is a statement about a third party's information, and its wording came from the lead. Hari should know he signed it as written.
- [minor] D-0020 is marked "Reversible: yes". Making history public cannot be undone, and D-0020's own context says so. The flag is wrong on the record. Decisions are immutable; note it when D-0020 is next superseded.
- [minor] Q-015(a) ratifies the push of 885e02b by name. It does not name 654612b (lead push at 03:55:45Z, before any go-ahead; recorded in seq 108/110) or 2dd2f45 (pushed on the chat approval before the signature). The blanket "may push" covers future pushes. Belongs to G0.
- [minor] The task record's acceptance text still reads "a private git remote exists". It is amended only by Hari's answer at seq 118. When T0.1 is closed, cite seq 118 in the done evidence so a reader of the tracker can follow it.
- [minor] task_submit seq 122 again has `commit: null`. The evidence text names 086fe21, which satisfies my round-1 minor point, but the harness field is not being filled.

Round-1 findings, closed:
- B1: who pushed and who flipped visibility is now recorded in the lead's note (seq 104) and confirmed by Hari (seq 118). The transcript corroborates it.
- B2: the exposure is recorded in D-0020 and accepted by Hari in seq 118 and seq 119(c).
- Major (force push): ruleset 30185323 is verified active with no bypass actors.
- Major (Q-011): D-0021 moves Q-011 to T0.7, gated at G1.
- Minors: the commit is named, and the commit count is agreed.

## Questions
1. (Hari, via G0) Will `--actor hari` be made something an agent cannot produce, for example a key kept off the agents' reach or a hardware/OS prompt? Or do you accept the honour-system gap in writing?
2. (Lead) Will docs/review_responses/hari-approvals-2026-12-22.sh stay in the repository? It is inert now, but it shows a pattern of signing scripts in an agent-writable path. Say where future scripts for Hari to sign will live.

## Verdict
pass. Each clause of the acceptance text holds on evidence I checked myself:
- the plugin versions are recorded in D-0002 and match `claude plugin list`;
- VENDOR.lock, docs/SKILLS.md and the skill folders on disk agree 17/17;
- the remote exists. It is public by Hari's own signed choice (seq 118), which replaces the "private" clause. The remote holds main, and the host refuses force pushes;
- `./h check` is 15/15 PASS.
My round-1 blocking findings asked for a record of who pushed and who changed the visibility, and for Hari's own position. Both are now on the ledger. I traced the signature to Hari's own terminal through the session transcript rather than taking the response's word for it. The weakness of the `hari` signature in general is real, and it is a gate-level matter. It does not change what happened here, so I raise it for G0 rather than holding T0.1.

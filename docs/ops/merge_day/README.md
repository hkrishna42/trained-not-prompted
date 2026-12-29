# The day Hari signs the changes to the plan: what the lead does, in order

Written by the lead on 28 December 2026 (UTC). **Nothing below is done before Hari's signed notes stand in the ledger.** The scripts in this
folder only read and write files that they are given, but for `filedec.sh`, which files decisions, and `addtasks.sh`, which adds tasks. They were in the lead's
temporary folder before, which a restart can empty.

amendment-v1.12-words.txt is the text put before Hari for a signature. protocol-author wrote it. It is no approval until the ledger holds Hari's signature on it.

`OUT` is an empty folder outside the repository. `V` and `W` are the event numbers of Hari's two notes.

## 1. The approval

- `jq -c 'select(.actor=="hari" and .seq>2791)|[.seq,.data.text]' harness/ledger/events.jsonl`. The first note names
  `6018030204e41222850e602466619db53bd88bad`, the second `1920f860bf6223ddd69ebf8650c2b692ba2a0a7a`. The drafts on main must still be those:
  `git diff --quiet <commit> HEAD -- docs/review_responses/<draft>`.
- If Hari names an exception, stop here. The draft's paragraph "If an item is refused" says what goes with it, and the check of step 3 is made again
  on the new pair. If V18 is refused, E10.2's first new bullet is left out (event 2937).
- If only the first note is there, everything of the fifth text (T2.9b) waits. Then nobody reads a sale (X9).
- If Q-042 has a "no" to one of its parts, the words "always printed" of that part (5.4, S10 or S14) change first, by protocol-author and with prof-stats' yes.

## 2. The decisions

```bash
python3 -I docs/ops/merge_day/am_decisions.py docs/review_responses/T1.11-amendment-1-draft.md 6018030204e41222850e602466619db53bd88bad V OUT/items A1,A2,A3,A4,A5,A6,B2,B3,B5,C4,C5,C6,D3,D4,D5,D6
bash docs/ops/merge_day/filedec.sh OUT/items T1.11 A1 A2 A3 A4 A5 A6 B2 B3 B5 C4 C5 C6 D3 D4 D5 D6
```

Then copy `decisions/` to `OUT/dec`, put `V` in the place of `@APPROVAL@` in `GROUP/context.txt` and `W` in those of X8 and X9, and file them:

```bash
bash docs/ops/merge_day/filedec.sh OUT/dec T1.11 GROUP
bash docs/ops/merge_day/filedec.sh OUT/dec T2.9b X8 X9
```

`GROUP` also lifts the freeze. Its text names four drafts. If the fifth goes in at the same time, a ledger note says so and names `W`. A1 to D6, X8 and X9
print `ITEM=D-xxxx`, which step 3 needs. The other items stand by decisions that exist: T2.4b's by D-0304, T3.7c's by D-0306, T2.6d's by D-0308 and
D-0309, T2.9b's X1 to X7 by D-0309, D-0310, D-0318, D-0327 and D-0328. B1's own decision, with attempt 0's new hash, is baseline-engineer's (step 5).

## 3. The text

```bash
git show prereg-v1:docs/RESEARCH_PROTOCOL.md > OUT/0/protocol.md
git show prereg-v1:docs/env_spec.md > OUT/0/env_spec.md
```

Then `python3 -I docs/ops/merge_day/am_apply.py docs/review_responses/<draft> OUT/<n-1>/protocol.md OUT/<n-1>/env_spec.md OUT/<n>` for each draft, in this
order. Each line is what came out on 28 December from the drafts on main:

| n | Draft | Blocks | sha256 of the protocol | sha256 of env_spec |
|---|---|---|---|---|
| 0 | (the signed text) | | `1ba0b880...` | `b37e95c0...` |
| 1 | `T1.11-amendment-1-draft.md` | 162 | `ad31f4c7...` | `29742b5d...` |
| 2 | `T2.4b-amendment-draft.md` | 75 | `025db158...` | `aad2d811...` |
| 3 | `T3.7b-amendment-draft.md` | 109 | `c0c403f2...` | `023e3876...` |
| 4 | `T2.6c-amendment-draft.md` | 108 | `5fd9ab90b0ea941f3c61eb4072183abb44d4e667963820f9e6d18e69407e8e84` | `7e4a8c2e8572f3faa38758e5979a9238bf77b92e51bddd4bfff0b457d1ad8902` |
| 5 | `T2.9b-amendment-draft.md` | 109 | `7414136281b5130cecdd85b55f3b125cbb19c948cf521f1c945298dcca5db3ab` | `3af091e1554f728a4ad41756a8198f5918c93fe4500479d84e032a60d822b73e` |

- `python3 -I docs/ops/merge_day/am_place.py OUT/5 OUT/placed A1=D-... ... X8=D-... X9=D-...` puts the numbers in, 73 in the protocol and 18 in env_spec.
- The merge note gives both hashes before and after V18, so the numbers go into `OUT/3` as well (that is the pair before V18).
- `./h freeze lift protocol --actor lead --decision D-<GROUP>`, copy the two files over `docs/RESEARCH_PROTOCOL.md` and `docs/env_spec.md`, commit together with
  step 4, then `./h freeze add protocol --actor lead --paths docs/RESEARCH_PROTOCOL.md docs/env_spec.md` (version 2) and `./h freeze verify`.
- A ledger note: both hashes, and before and after V18.
- `git diff prereg-v1 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` goes to the reviewers of the five texts and to the integrity-auditor. Then T1.11, T2.4b, T2.6d,
  T3.7c and T2.9b are closed. T7.1a owes the deviations table, one line for each item.

## 4. The code, one branch at a time

State on 28 December, 07:25 UTC. Sections 1 to 3 are done (events 3465, 3466 and 3509). Before each merge: all tests on a scratch copy of the merged tree. `--no-ff`,
never squashed. Take each commit from the worktree when the day comes, since some still move.

| | Branch | State |
|---|---|---|
| 1 | T3.7b, T3.1, T3.3b, T2.6c, T4.2d and the analysis tests' kits | on main |
| 2 | T3.5a (`t35a`, with test-engineer's `cddae0cf6face7893cea0e7fbbcdd1445b4ebcde`) | last test runs; nobody starts a run with `--train-seed` before it is on main |
| 3 | T2.4a's answers to the last notes, `570ad019236d7f8039494ab0d55c3dede5867bed`: tests and pages only | ready |
| 4 | T2.3e (test-engineer's `c1c5f61b6048dabe4588d58fdd6239a7ae09db1d`, then sim-engineer's lines in env.py) | the rule is being written. It lands before the generator is frozen |
| 5 | T2.10a, after its second round. It has to be in before T2.4 reads a sale | tests and code |
| 6 | T3.7d and T3.7e, then T3.7f; T3.5b after T3.5a. None of them holds up T2.4 | in work |

## 5. The runs, by run-operator from main

- T3.1 and T3.3b: run 1 of each, the tests; all others are in. Then round 3 with prof-or, and round 2 with test-engineer and the integrity-auditor.
- T3.5a and T2.3e: their own pages, after their merges.
- T2.4a's ten commands and the generator's test run: once, at the hashes that get frozen, so after T2.3e. Every command gets a new, empty `PYTHONPYCACHEPREFIX` (event 3606).

## 6. What opens then

- The freeze of the fitting code, the generator and the realism report (events 2888, 3533 and 3576), then the secret part of the world key: run-operator draws it with
  `scripts/draw_secret.py`, its hash is pushed, and nobody opens the file (V18, D-0309). Then T2.4.
- `brief_T2.4.md` and `brief_T2.6.md` hold the briefs of the next two large tasks, each with what the lead has to show before it starts.
- After Hari has signed the harness patch and the supplement: `docs/ops/harness_patch/after_the_signature.md`.

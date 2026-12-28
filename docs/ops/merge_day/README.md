# The day Hari signs the changes to the plan: what the lead does, in order

Written by the lead on 28 December 2026 (UTC). **Nothing below is done before Hari's signed notes stand in the ledger.** The scripts in this
folder only read and write files that they are given, but for `filedec.sh`, which files decisions, and `addtasks.sh`, which adds tasks. They were in the lead's
temporary folder before, which a restart can empty.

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
  T3.7c and T2.9b are closed. T7.1 owes the deviations table, one line for each decision.

## 4. The code, one branch at a time

A rehearsal on 28 December merged all of them in this order without a conflict, the amended texts first, and T2.10a's branch after them. All 3,221 tests ran on the
result: 3,209 passed, 12 are expected failures (T2.3e's), none failed, none skipped. Before each merge: all tests on a scratch copy of the merged tree. `--no-ff`,
never squashed. Take each commit from the worktree when the day comes, since some still move.

1. T3.7b: in since 56b94f6.
2. T3.1 at `c065f84` with test-engineer's `cf54dfd`, in one push with the text (B1).
3. T3.3b (`t3.3b-by-sku`; `dd24c54` in the rehearsal, more tests follow from its first review), then its comparison, run 2 of `T3.3b-expected.md`, **before** T4.2d (event 3210).
4. T4.2d (`t42d`; `3666716` in the rehearsal, repairs follow from its first review), only if T2.9b's text is in.
5. T2.6c: sim-engineer's `81ac710cb48be6e0e52dee7dd2018a87e643cd66` (`worktree-agent-a5346290afb018d94`). It holds `9907dbb` and `4180741`, which both reviewers read,
   test-engineer's three tests of `f652c24` and the repairs that `T2.6c-round2.md` lists. Both reviewers get that diff with the run from main (event 3404).
6. T3.5a (`t35a`; `f7104b3` in the rehearsal), after it has taken over T4.2d's last commit.
7. T2.10a, if it is not in yet. It needs no signature, but its report reads `storegym.world.K_MAX`, which comes with T2.6c. It has to be in before T2.4 reads a sale.

**One test is red from the text's commit until T4.2d is in:** `test_the_summary_carries_exactly_protocol_5_1s_fields` (event 3451). The fifth text lists
`profit_before_tail`, which only T4.2d's runner writes. Before that merge the scratch copies show this one failure and no other.

The test kit in `analysis/tests` takes one commit with each of three merges, from stats-analyst's branch `t3.7b-kit-merge-day` and in its order: `7617371` with T3.1,
`5ddca3b` with T3.3b, `cefb9c6` with T4.2d. No test fails without them. They end what the format test lets pass until then, and `T4.2d-expected.md` (section 2, point 6)
counts on the last one. After T3.1's merge the push check stops
seven `llm_calls.jsonl` files of 25 December: look at them, then add their run IDs to `docs/ops/looked_at_runs.txt`.

## 5. The runs, by run-operator from main

- T3.1: `T3.1-round3-expected.md`, sections 2 and 5, before T2.3e. Before them baseline-engineer files the decision on attempt 0's new hash
  (`--supersedes D-0254`). Its run 1, the tests, waits for T4.2d's merge because of the red test above; the others are made right after T3.1's own merge. Then round 3 with prof-or.
- T3.3b: `T3.3b-expected.md`. Run 2 right after its merge, the others after T4.2d's. T4.2d: the four of `T4.2d-expected.md`. T2.6c: the command of event 3383, 868 tests expected
  (event 3446). T3.5a: its own page.

## 6. What opens then

- run-operator draws the secret part of the world key once `scripts/draw_secret.py` is on main and reviewed (V18, D-0309), and its hash is pushed. Nobody opens the file.
- T2.3e and T2.6b, with D3's texts (D-0291). T2.3e lands before the generator is frozen.
- New tasks: `bash docs/ops/merge_day/addtasks.sh V W` adds T4.7a and T6.1a (C5, D-0293), T2.6e, env_spec 5.2's check before G2 (E10), and T3.12 to T3.15, one for
  each of X8's four campaigns. It stops unless both notes are Hari's and name the approved commits. Tried in a throwaway clone.
- The freeze of the fitting code and the generator before T2.4 (event 2888, point 7), after their runs are made once more at the frozen hashes. Then T2.4.
- `brief_T2.4.md` and `brief_T2.6.md` hold the briefs of the next two large tasks, each with what the lead has to show before it starts.

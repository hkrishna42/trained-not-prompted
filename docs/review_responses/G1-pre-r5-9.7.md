# Before G1 round 5: the practice arm's end-of-episode summary, and the loader's registration check (protocol-author)

Written 2026-12-24 (UTC), under T1.8 (G1 has not passed). It answers two pre-freeze items from the
lead. The first is the lead's ledger note at seq 675, raised in protocol-author's T2.2 spec round 1
doubts (`docs/review_responses/T2.2-spec-round1.md`, "Doubts"). The second is a citation fix.

- **Base.** Protocol v1.5.8 (commit 87ba328), sha256
  `35874cd9e013626a971e59f20d8e1f8892cd2121bf3ce38d423af086405f1e65`. env_spec 1.3.2
  (commit 2936cd2), sha256 `99f5e3f33d9e91f8bfdfe6501261ad113b402f818aa51d691f7dbe6edd31e3e1`.
- **Result.** Protocol **v1.5.9**, sha256
  `f969160429fb6bd8f3ce6cdcb69d3ff1f93f63f68dae2d41342bd77a53edddff`. env_spec **1.3.3**, sha256
  `fdbbaff15164b285dd1fd1dd400828554eeb77c15e476025c14b0b6d77c6ec13`. Each document carries a
  changelog row for every edit.
- **Not touched.** No parameter value, range, label, shape, arm, budget, seed, metric or test
  changed. No test was edited: the tests are test-engineer's. No run was made and no M5 data were
  read.

## Decisions

| Record | Settles | Item |
|---|---|---|
| D-0149 (protocol-author) | What the end-of-episode summary contains, who sees it and when, and how it relates to the reward | 1 |
| D-0145 (lead, already filed) | The parameter-file check, not the loader, checks a DATA row's registration | 2 |

## 1. The practice arm's end-of-episode summary (D-0149)

**What was silent.** Protocol 9.7 said that the reflection call's input is "the wrapper's
end-of-episode summary and the current playbook". No document defined the summary. What it shows
decides what the practice arm can learn, so it bears on H3's C3.1 (`llm-A-practice` against
`llm-A`, on `P_LLM`). Left open, T4.5 could choose its contents after seeing which playbook helps,
which is a forking path. 9.7 also did not say whether a practice episode is played with the playbook
so far, so a summary might not reflect the playbook it is meant to judge.

**The setting.** Practice episodes run on dev worlds through the evaluation view,
`ArmView(train=False)`. Under D-0134 the view therefore returns `None` for the reward on every day,
and the summary is the practice arm's only outcome signal.

### Options, and how each would bias H3

| Option | What it shows | Bias on C3.1 | Verdict |
|---|---|---|---|
| (a) | units sold, write-offs, sold-out days; no money term | **Against practice.** With no outcome measure, the reflection cannot tell a better playbook from a worse one, so a failure would be partly built in. Section 1's contrast with shen2026vendingprograms would then wrongly blame the change of business | rejected |
| (b) | the episode record's totals: J (the sum of the rewards) and its terms at true values, with demand and lost units | **For practice, through leakage.** Demand and lost units are hidden from every arm (env_spec 11, item 1). SKU positions are stable across worlds (D-0047), so a playbook could carry each SKU's uncensored demand level into the test worlds, where `heuristic`, `pto` and `ppo` only ever see censored sales. J from the record would also carry pi_L times lost units and v_T at their sensitivity values, and the true cost under a shift. Those leaks would be closed by parameter settings, not by construction. Arm-facing code would also read the record, which env_spec 14.5 forbids | rejected |
| (c) | NS per practice episode | **Unclear in direction, and not needed.** It needs naive and oracle runs on six practice pairs that are not otherwise planned. It gives the reflection a number computed from the oracle, which is a function of the dev world's true parameters. Practice has no keep rule, so it needs no score that compares across worlds. `pac`'s 9.8 inputs, which include NS, are unchanged | rejected |
| (d) | a per-day trace of profit or reward | States the day count, which no playbook may carry (9.2, 4.7). It replays the per-day reward that D-0134 withholds | rejected |
| (e) | the book-value accounting of the arm's own observations and actions, as means per day, store and per SKU, with profit and 9.4's counts | **Neutral by construction.** It gives practice the outcome that every keep rule scores through NS, which is profit. It gives nothing an arm could not compute from its own observations (env_spec 11, item 6). A practice gain then measures learning from experience, not access to hidden information | **chosen** |

### What the summary contains, field by field

The fields are listed in env_spec 14.2, with their formulas and print precision. All money and units
are means per day over days 0 to T-1, at the book values the observation carries.

- **Store:** `revenue`, `cogs`, `writeoff_cost` (with disposal), `holding_cost`, `order_fees`,
  `profit`.
- **Per SKU, S01 to S50:** `units_sold`, `units_written_off`, `soldout_share`, `price_multiplier`,
  `profit`.
- **Counts for the episode:** `fallback_days` (9.4's four whole-day kinds summed),
  `fallback_sku_fields`, `price_clips`, `order_clips`, `notes_truncations`.
- **Never:** demand or lost units, any true value, NS or any other normalised score, a day count, a
  date, day of year or weekday, or any world, store, window or split identity.

**Source.** The wrapper computes every value from o_0 to o_T, the `info` returned and the actions it
sent. It never reads the reward, the episode record, a privileged channel or the world
configuration.

### Who sees it, and when

- **Only `llm-A-practice`'s reflection call**, once after each of its six practice episodes, on that
  episode's summary.
- **Never:**
  - a daily call, including those of practice episodes, whose user message stays exactly 9.3's;
  - `llm-A`, `llm-B`, `llm-C`, `pac` (its inputs stay 9.8's), `heuristic`, `pto` or `ppo`;
  - any evaluation: the LLM dev evaluator, the guard of 9.5, the cost pilot, the official test and
    shift campaigns, and the LLM transfer set.
- **After the freeze**, the frozen `llm-A-practice` makes no reflection call and its playbook does
  not change.
- **Playbook e - 1** is in the system message of practice episode e, empty for e = 1, so each summary
  reflects the playbook it judges.

This keeps D-0134's rule intact. The view's reward is `None` on every day of every practice episode,
and reward is never received at evaluation, because no evaluation builds a summary.

### How it relates to the reward the training view returns

- The summary's `profit` times the number of days equals J = sum_t r_t (env_spec 7) when three
  things hold: true values equal book values (no unit-cost shift), pi_L = 0, and v_T = 1. Every
  practice world is an unshifted dev world at the defaults, so on every practice episode the summary
  shows exactly the reward's sum, as a mean per day.
- Elsewhere it leaves out exactly what the reward knows and the observation does not: the true cost,
  the lost-sale penalty and the terminal adjustment.
- It is not computed from the reward, and it has no per-day value, so it gives no per-step reward.

### What T2.7's tests must check (env_spec 14.2; protocol 10.10)

test-engineer writes these first, in `tests/sim/test_text_wrapper.py`:

1. **Agreement.** On an unshifted small configuration with perishables, orders, clips and
   write-offs, at pi_L = 0 and v_T = 1, run once with d = 0 and once with d > 0. Each store value
   before rounding, times the days, equals the record's `revenue`, `cogs`,
   `spoilage_cost + disposal_cost`, `holding_cost`, `order_cost` and `profit` to within 1e-6. The
   SKU profits sum to the store's.
2. **Invariance.** Take the same world, seed and fixed action sequence, with only s_c, pi_L or v_T
   changed. The summary text is byte-identical, and the record's `profit` differs, so the test can
   fail.
3. **Content.** The text parses back to exactly the listed fields, in order and at the stated
   precision, and to nothing else. It has no day count, date, day of year, weekday or identity.
4. **Timing.** Building the summary before truncation raises.
5. **Source.** The summary code passes env_spec 14.5's static check, and its inputs are the
   observations, `info`, actions and 9.4's counts alone.

**What T4.5 must check** (protocol 10.10; reviewer prof-rl):

- the reflection prompt's hash is recorded before the first practice episode;
- episode e is played with playbook e - 1;
- practice views are built with `train=False`;
- each reflection call's input is the episode's summary and the current playbook, and nothing else;
- no other logged call contains a summary, checked in the API logs.

### Edits

- **Protocol v1.5.9:**
  - 9.7: the playbook in practice episodes; the reflection's input; what the summary shows; who sees
    it; why;
  - 10.10: rows for T2.7 and T4.5;
  - 11.1: one row, "what the practice reflection learns from";
  - 16.1: one row for env_spec 14.2's summary;
  - the header and changelog.
- **env_spec 1.3.3:**
  - 14.2: a new bullet with the summary's source, its fields, its relation to the reward, and the
    five tests;
  - the header, the decision table and the changelog.

## 2. Section 0: the loader's registration check (D-0145)

**What was wrong.** Section 0's loader list said that the simulator refuses a parameter file in
which "a DATA parameter has no registered data file and field". Under D-0145 the loader has no
access to the ledger and checks format only. Registration is checked by the registered
parameter-file check, `scripts/check_param_file.py`, under `./h run exec`.

**Edit.** That bullet now says that the loader checks only that a DATA parameter names a data file
and field. Whether the file is registered and unchanged is the parameter-file check's (D-0145).
Section 16 item 15 already said "lacks its data file and field", so it is unchanged. D-0145 gets a
row in the decision table.

## Doubts

- **Episode e played with playbook e - 1 goes slightly beyond the ask.** 9.7 did not say it before.
  The alternative is to play every practice episode with no playbook. Then no summary would reflect
  play under a playbook, and the reflection could not judge its own advice. The lead may strike this
  clause, but the question must then be settled before T4.5, not by T4.5.
- **The day count is hidden from the summary, not from the arm.** Per-day means print no day count,
  but the dates the arm sees and section 3.3's published windows reveal it anyway (protocol 4.7).
  The summary adds nothing to that. What guards against an end-game is 4.7's rule and T4.8's checks,
  not the summary.
- **Recovering the day count from rounded means** is possible in principle by number theory, and
  impractical for a reflection call. If a frozen playbook states an episode length, D-0149's wrong-if
  applies.
- **Cost.** Each summary has one line per SKU, and there are six summaries. Their tokens fall under
  9.6's projection ("practice and reflection"), which T4.3 measures.
- **Ownership.** `notes_truncations` and the whole-day fallback counts come from the runner, not the
  wrapper's parser. T2.7 takes them as inputs, as test 5 says. T4.5 passes them.

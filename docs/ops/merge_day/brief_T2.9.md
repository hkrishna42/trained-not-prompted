# Brief for T2.9: break the simulator before a learner does

Written by the lead on 2026-12-28, before any dev or train world exists. Owner: red-team. Reviewer: prof-or; prof-rl and prof-stats too for the
end-game probe (protocol 10.10). Gate: G2.

Acceptance, word for word: "Scripted extreme policies and random search look for unbounded or implausible profit, free stock, negative stock and price
exploits; every exploit found becomes a failing test and then a fix; the audit is rerun clean."

The text behind it is protocol 4.7 ("The end-game probe before G2") and 10.10, row T2.9, as T2.9b's supplement leaves them; D-0309, D-0310 (event 3143
says where the text is stricter), D-0361; events 2888, 2922, 2942, 2971, 3054. The programs and what they must show are T2.9d's:
`docs/review_responses/T2.9d-expected.md`, decisions D-0455 to D-0458.

## 1. Before the first command

Each point is shown in a ledger note, one by one.

1. T2.6, T2.8, T2.9a and T2.9d are closed, and T2.9b's supplement is in force.
2. The harness patch is in force. `tests/` belongs to the code paths only since then, and the attack's programs lie there: before it, a run from a
   changed file would not be marked.
3. `./h freeze verify` is clean, and the world files are the ones that the index names.
4. The environment is a new one, filled from `uv.lock`, and every command carries D-0414's variables, since a choice rests on these runs.
5. **Hari has answered on U1 and U4 of T2.9c, or step 2 below waits.** Step 2 puts `D` of the 30 dev pairs on file, and the probe lists the pairs with
   `D` at or below 0. After that everybody knows whether U1 and U4 change anything (events 4181, 4184).
6. The time per pair is known from `tests/redteam/time_t29d.py`, and a note fixes how many seeds `attack` gets (section 2) before it sees a world of the
   study.

## 2. What is played, named here before any dev world is played

**The probe.** Nothing is added to this list and nothing dropped once a dev world has been played.

| | |
|---|---|
| Probe policies | "3/5/14 days, list", "2.5/5/14 days, markdown", `basestock`: on the 30 dev pairs, where they decide, and on the 30 train pairs, where they are reported. `heuristic` at attempt 0: on the 30 train pairs only, where it decides |
| End-games, 19 | skip last order; stock up; stock up + skip; no markdown; all three; run down; N1; N2; N3; mild 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9 and 1.0; N4; N5. T2.9d's page, section 3, has each in words |
| Ends | the true one, 180, and three pretended ones: 68, 96 and 124 |
| Dev pairs | the 6 dev worlds at the seeds 1000 to 1004 |
| Train pairs | 30 worlds at seed 1000, in the order of `h(endgame, world_id)` (D-0455). The program names them in step 1 |

The 30 train pairs are 30 worlds of 6 stores and 6 windows. They are not 30 independent stores, and the report says "30 worlds of 6 stores". The first
seed on the command line names the train pairs. It is 1000; the program does not hold it, so the command is checked against this line.

"All three" is in although event 2942 does not list it, because p3 played it and 4.7 lets nothing of the first set go. It can only make the largest `u`
higher.

**The other attacks.** p1's 54 extreme policies and p2's two searches (288 and 249 policies), the books counted again from units, the hindsight bound by
SKU, and P07's check that no capacity lets in more than `Q_max` cases. They get all 36 train and all 6 dev worlds, because P07's check is asked of both
families. One seed, 1000, unless the note of section 1, point 6, names more. The search may play dev worlds since it shows no parameter and no share and
tunes no arm (D-0457).

No test, shift or variant world is opened, and the programs refuse them.

## 3. The runs, in this order

All from main, kind `dev`, under `./h run exec`, with the variables of section 1. The programs' own page has the commands.

1. red-team: `endgame` on all dev and train worlds without `--inputs`. It names the pairs and plays nothing.
2. **run-operator:** `naive` and `oracle` with `experiments/evaluate.py`, on the dev pairs and on the 30 train pairs of step 1: four runs. They are
   not the first runs of the pilot (10.1), and nobody reads them for the pilot. Nobody but the program opens their folders: `D` and the oracle's
   profits by pair stand in them, and an author of a tuned arm may open no dev run of `oracle` at all (D-0289, D-0356). An oracle episode took 233 CPU
   seconds on a constructed store of the study's size, so this is about four CPU hours.
   **Between step 2 and step 3 nothing is merged that changes `src/storegym`, `experiments/arms/naive.py`, `experiments/arms/oracle.py`,
   `experiments/refdp.py`, `experiments/refmodel.py` or `experiments/evaluate.py`,** not even a comment. For the first five the program refuses the input
   runs, and step 2 has to be played again. `evaluate.py`, which adds up the profit, it does not check (D-0584), and neither does it check
   `uv.lock`. **Before step 3 starts** red-team compares both by `git diff` between the commit of step 2 and main, sees that `git status` shows nothing
   for all seven paths (a new file that is not tracked escapes `git diff`), and files a note on it. If anything differs, step 2 is played again.
3. red-team: the command of step 1 with those four runs as `--inputs`. It gives the verdict.
4. red-team: `attack` in three runs at seed 1000, by the note that the lead filed on T2.9 before the first run: the 42 dev and train worlds in the
   order of `worlds/index.json`; the first run takes the 1st, 4th, 7th and so on, the second the 2nd, 5th, 8th, the third the 3rd, 6th, 9th.

No run folder of T2.9 goes into git before the integrity-auditor's look (event 5146), and those of step 2 stay closed for everybody until then.

If one of them fails, it is reported with `./h task block` and its exact error. Nothing is started a second time without a note that says why.

**How episodes are counted,** if a campaign's decision has to list them (prof-or): "In T2.9's probe each probe policy with each edit and each end day counts
as an arm of its own, and so does each probe policy without an edit."

## 4. What the verdict means

`u` is the smaller of the two upper ends, at the true end and with the gain at the pretended ends taken off. The largest `u` decides. Its two limits are not
raised once a figure has been seen.

| Largest `u` | What follows |
|---|---|
| at or below 0.01 | The probe passes |
| above 0.01, at or below 0.025 | The store stays as it is only by a decision with the sizes, reviewed by prof-or, prof-rl and prof-stats |
| above 0.025 | A finding on the simulator. The change tried first is D-0310's (end value 0.50 for what can no longer be sold), by decision, board review and Hari's approval. Then `naive`, `oracle` and the whole probe again, with that rule in `attack`'s recount |
| above 0.025 again | No other end value is tried. Hari decides on the board's advice whether the store keeps today's |

S15 then stands in the same sentence as each result of H1 and H2 in three cases (event 3143): the store keeps today's value after a repeated probe above
0.025; Hari declines the change; or the store takes the changed value although the repeated probe found more than 0.025 with it.

**No tuning loop and no pilot starts** before the probe has passed, or the decision is reviewed, or the repeated probe is in.

D-0310's change touches `src/storegym/env.py`, one of the files that D-0429 names. T2.4 has read the sales by then, so event 2888, point 7, holds: a
decision first, then the fit's tests and the generator again on the same constructed inputs. Equal bytes are recorded and the change stands; other bytes go
to prof-stats and prof-or and are a deviation.

## 5. If an exploit is found

1. red-team files a note: the policy, the world, the seed, the kind of fault. No figure of a single product, and no value of a group of fewer than five.
2. test-engineer writes a test on a constructed store that fails for exactly this reason. It goes onto main together with the repair.
3. sim-engineer repairs it, by the rule of section 4's last paragraph, and prof-or reviews.
4. Everything is run again from step 1, on new runs. "Rerun clean" means that whole second pass, and the first one stays on file.

An implausible profit with books that agree is a finding too. It is traced before anybody calls it skill.

## 6. What is reported

For every end-game and probe policy: the mean gain at the true end and at each pretended end, both upper ends, `u`, the number tried, the verdict of the gate
as signed at G1, the pairs left out because `D` was at or below 0, the edits that gain in both places, and each edit whose upper end at the true end is above 0.01
while its `u` is not. The ends by world stand beside them, for description. If the largest `u` is at or below a limit while the smaller of the two ends by
world of a row that decides is above it, one plain sentence says so; 4.7's gate decides all the same. For the other attacks: what was tried, how many episodes, and what was found.

**Never:** a profit, `D`, a level of a score, a value of one pair, the number of orders on the last day (its fee times that number over `D` would give a typical
`D`), a product.

The 30 dev pairs are 6 worlds at 5 seeds, so 4.7's upper ends are narrower than for 30 independent pairs. `descriptive_upper_ends_by_world` shows the
figure from the world means. It is descriptive and decides nothing. On the train rows it equals 4.7's end by construction, since each world has one pair there. That
is no sign that the pairs are independent.

If a family has only two pairs with `D` above 0, mean and upper end give both pairs' gains away. Then nothing of that row is reported or committed before
the board has been asked. So step 3's output on the screen goes to `/dev/null`, and red-team first reads the one field `pairs_left` of `result.json`
with `jq`. Only if every family has three or more is anything else of that folder opened. The count of episodes with a kind of fault can be one above `episodes`, because `naive`'s episode counts in the one figure alone.

`attack` does not look for information that an observation should not give. That was tried on made-up stores only. "Found nothing" means that no episode
played broke a rule that is checked: the books, shelf life, price range, demand at the day's price, room under capacity, the hindsight bound, the line for
implausible profit, and `Q_max`. It does not mean that no exploit exists. Policies that were not played were not checked, and a fault in the shocks that the
simulator hands to the planners is not seen, nor one in the capacity below `Q_max` cases, which `attack` takes from the simulator's first morning (`tests/sim/test_stock.py` works it
out by itself).

The probe bounds the end-games that were tried and not the best one possible. The report says so, in 4.7's words.

red-team writes no file in the repository. The report is the runs' own records and a ledger note that points to them; figures are not retyped.

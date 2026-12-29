# The red team's attack scripts (T2.9a)

With these scripts the red team attacked `storegym` on 27 December 2026, before its rules and code were frozen. They are
kept so that T2.9 can run them again on T2.6's stores.

- **The stores are made up.** `store()` in `rtkit.py` invents them; `p9_fuzz.py` and the check in `p14_endvalue.py` invent
  their own. No value comes from M5 and no store is one of the study's.
- **No figure from these scripts may reach the paper.** What they print is scratch. Send it to `out/`, which git ignores.
- **They are no tests.** pytest does not collect them, and `make test` does not run them.
- **T2.9 has programs of its own** (T2.9d): `endgame.py` and `attack.py` in this folder, not in `scripts/`. They take the study's
  stores and run under `./h run exec`. `docs/review_responses/T2.9d-expected.md` says what they do and how T2.9 runs them.

## What each script tries

| Script | What it tries | Ledger event |
|---|---|---|
| `p1_extremes.py` | Extreme policies: every price held all episode with no order, one case or the largest order; daily alternation; moves on the last days; the largest order before events. It counts the books again each time | 2922 |
| `p2_search.py` | A random search over simple policies for the highest profit | 2922 |
| `p3_endgame.py` | End-games: skip the last order, stock up while nothing can spoil, stop marking down | 2922 |
| `p3b_control.py` | Control for p3: the same stocking up around pretended ends in mid-episode | 2922 |
| `p4_shocks.py` | Rebuilds the future demand shocks from the first observation, by trying 2,000 world keys | 2922 |
| `p4b_amended_key.py` | The same when the key is a public hash of store, window and draw | 2922 |
| `p5_static_check.py`, `rt_arms/` | Arm files that pass the static check and still read or change the simulator. It shows nothing any more (below) | 2922 |
| `p5b_names.py` | Spellings that the static check lets through | 2922 |
| `p6_draw.py` | The demand draw at extreme values, and what the loader accepts | 2922 |
| `p7_order_nothing.py` | The shifts under which ordering nothing, or always charging the top price, beats running the store | 2922 |
| `p8_leaks.py` | Information that an observation should not give, and state that an arm should not move | 2922 |
| `p9_fuzz.py` | Small random stores over the whole range of the mechanics, against the hindsight bound | 2922 |
| `p10_memory.py` | Whether price cycles pay, since demand has no memory | 2922 |
| `p11_qmax.py` | Whether Q_max binds before the capacity does | 2922 |
| `p12_close_endgame.py` | Whether other books at the end of the episode close p3's gains | 2922 |
| `p13_ns.py` | p3's gains as a score | 2936 |
| `p13_time.py` | The wall time of one oracle episode | 2936 |
| `p14_endvalue.py` | A changed end value for leftover stock, against the end-games of p3 and p12 and three new ones, N1 to N3 | 2942 (the plan), 2971 |
| `p14b_control.py` | Control for p14: the heuristic's end-games around pretended ends in mid-episode | 2971 |
| `p14c_mild.py` | A milder N1, with its control | 2971 |
| `ref_time.py` | Profit and wall time of `naive`, `oracle-list`, `oracle` and `hindsight` on one store | none |

p3, p13, p14 and p14c print the label "2/4/14 days, markdown" for a policy that orders up to 2.5/5/14 days (event 2936).

- **p5 shows nothing any more.** All five arms fail in it, the honest one too. What shows today that an arm cannot reach the simulator is
  `tests/runner/test_arm_process.py`.
- **p3, p13 and p14 import `heuristic` from the working tree,** and so do p1, p2, p7, p14b and p14c. Their figures change with that arm. It has
  been amended since the attack (D-0261, D-0268), so its figures there are no longer those of event 2922 and the later ones.

## How to run them

Not under `./h run exec`: `rtkit.py` refuses to start in a registered run. The Python is the project's own
(`uv sync --locked --no-editable`), or set `PY` to another one that has its packages.

```sh
cd tests/redteam/scripts
. ./env.sh
$PY p6_draw.py > ../out/p6.txt
```

`zsh run_all.sh` runs p1 to p12, three at a time. p13 and p14 need an oracle episode for each of ten stores, at about two
minutes each: `$PY p13_ns.py run 100 101 102 103 104 105 106 107 108 109`, then `$PY p13_ns.py table`.

## The changed store of p14

`p14_endvalue.py`, `p14b_control.py` and `p14c_mild.py` need a copy of the repository with another end value.
`clone_endvalue.patch` holds that change. The copy lies outside the repository, and its folder has to be called
`clone_endvalue`:

```sh
cd tests/redteam/scripts
C=${TMPDIR:-/tmp}/clone_endvalue
git clone -q "$(git rev-parse --show-toplevel)" "$C"
git -C "$C" checkout -q eda322f                      # the commit that the red team attacked
git -C "$C" apply "$PWD/clone_endvalue.patch"
. ./env_endvalue.sh
$PY p14_endvalue.py profit > ../out/p14_profit.txt   # then: oracle 100 101 ... 109, and table, which reads p13's files too
```

## What differs from what the red team ran

Everything else is as they ran it, so that "the same code" in the plan's text stays true.

| File | Change |
|---|---|
| `env.sh` | The paths: this repository in place of a scratch clone, and `PY` can be set from outside |
| `env_endvalue.sh` | The path of the changed copy |
| `p2_search.py` | It stopped after a number of seconds and now stops after a number of policies, so that two runs give the same output. Five lines: the usage, `import time` (gone), the arguments, the generator and the `while` |
| `run_all.sh` | The line that starts p2 gives the numbers of policies that the first run reached: 288, 249 and 247 |
| `ruff.toml` (new) | Switches off, for this folder, the ten rules that the scripts break by style alone |

<!-- task:T3.3c | reviewer: test-engineer | verdict: pass | 2026-12-26T03:37:01Z | S-0445 -->
Reviewed on main at cb1afc7. All my runs are kind smoke, arm t3.3c-review-scratch: scratch, not to be cited. Python was
the shared venv (numpy 2.5.5, scipy 1.18.1, as in uv.lock), not `uv run`.

## Evidence checked

**The change.** I read `git diff abf64e4 86cec51 -- experiments/refmip.py`: `_exact`, four helpers and one constant. GAP, NODES,
SAFETY_SECONDS and DP_WORK are untouched, and so are `bound`, `_successors`, `_program` and `_line`. `refmip_t33._exact` is
line for line `_exact` at abf64e4 (diff). `refdp.py` changed in the same span only in `AgeAware`, which this route does not use.
No official run exists (`./h run list`), so it is merged before T3.7's first. `./h check`: no FAIL.

**The cited runs, opened.** Each pair of `skus.json` has the same SHA-256 at d_L 0, +2, +4 and +6. Footprints in the logs are
0.344, 0.402, 0.790 and 0.743 GB. The four episodes overlapped in time (all started within 16 s of 01:56:27Z; the first ended at
02:02:49Z), so four side by side was done, not only inferred. Their maximum resident sizes, a harsher measure, are 1.32
to 2.36 GB. R-20261226-025918-7281be: bound and incumbent equal T3.3's own run R-20261225-204937-dc24ec on 200 of 200 rows.

**Random comparison, `==` on the whole output** (R-20261226-025528-6a1893, R-20261226-025530-94f864; script of my own).
8,000 random SKUs, 86,010 comparisons, 0 differences.
- Shapes: L 1 to 5, S 0 to 5, T 1 to 11, phi 0 to 1, no fee, equal prices, days without demand. 1,360 held SKUs, 279 of
  them with a held index outside the allowed range. 2,691 first mornings above capacity.
- Pieces from 1 row to 200,000; the largest layer had 41,204 states.
- The switch was tested at exactly the needed work and one below, with the same count in TooBig.
- Storage: capacities at the edges of each type (126 to 129, 32766 to 32769, 2^31 - 1 to 2^31 + 5). Types chosen: int8 4,613,
  int16 1,488, int32 1,319, int64 580. No state exceeded the bound the type is chosen from; 870 SKUs reached it exactly.

**Full-size SKUs, old against new, with the work limit lowered so the old route stays small.** 0 differences in all three.

| run | regime, seeds, levels | limit | compared | solved by both | TooBig in both, same count |
|---|---|---|---|---|---|
| R-20261226-025534-1c278c | constrained, 0 and 1, all four | 3M | 360 | 92 (44 held) | 268 |
| R-20261226-030301-4bd86b | free, 1 and 2, all four | 3M | 360 | 92 | 268 |
| R-20261226-031943-b610e2 | constrained, 0, +2 to +6 | 8M | 150 | 49 (27 held) | 101 |

The equal counts in the first two rows are a coincidence: I checked, and the solved SKUs differ.

**Full-size episodes never measured before, new code at the real limit** (two or more other jobs beside each).

| run | regime, seed, d_L | footprint | max resident | CPU |
|---|---|---|---|---|
| R-20261226-025454-5e7574 | constrained, 0, 0 | 0.50 GB | 1.85 GB | 371 s |
| R-20261226-030257-8ea480 | constrained, 0, +2 | 0.90 GB | 1.98 GB | 574 s |
| R-20261226-030255-05e4e5 | constrained, 0, +4 | 1.35 GB | 2.69 GB | 672 s |
| R-20261226-025457-28c021 | constrained, 0, +6 | 1.34 GB | 2.92 GB | 867 s |
| R-20261226-030259-21cff7 | free, 1, +4 | 1.04 GB | 2.26 GB | 691 s |

**Other seeds, by arithmetic** (R-20261226-033612-f4e9f1). Every stored state after day 0 comes from a counted transition, so
all layers together hold at most 30,000,001 rows whatever the seed. At this world's widest row (19 columns of int16 and a key,
46 bytes) that is 1.38 GB, before the working arrays of one piece and one layer's copy.

**The tests, and breaking the code on purpose** in a scratch copy. `test_exact_lean.py` unbroken: 14 passed. Each
broken copy ran the author's tests up to the first failure. For merging, key order, the switch and the index I ran only a
named few of them; for the three green rows, all 14.

| break | author's 14 tests | my random comparison (300 SKUs) | run |
|---|---|---|---|
| ties go to the last action | red | red | R-20261226-025855-7c8bff |
| no merging of equal states across pieces | red | red | R-20261226-031955-08028a |
| merged states appended, not in key order | red | red | R-20261226-033308-ebacbf |
| switch at >= the limit | red | red | R-20261226-033307-ca85b4 |
| next-state index cut to int8 | red | red | R-20261226-033307-ca85b4 |
| states always stored as int8 | **green** | red | R-20261226-025855-7c8bff |
| the same, with `_merge`'s type assertion removed | **green** | red | R-20261226-025855-7c8bff |
| type bound ignores the first morning's stock | **green** | red | R-20261226-025857-185761 |

I stopped two runs of slow breaks by hand: R-20261226-025857-185761 (recorded as failed) and R-20261226-031953-e97e17 (left as
"running" because I also killed its wrapper). The breaks they had left were rerun in the runs above.

## Findings

- [minor] The choice of storage type is untested. Three breaks of it leave all 14 tests green, because every state in them fits
  int8. This is not a risk of silent corruption today. With the type assertion removed, the other one still fired in my
  run: `_merge` and `_find` compare stored states with the int64 rows of the same key. So the package's third weakness is guarded twice. A
  test that closes the gap is below; on the real code 12 pass in under a second, and the three breaks give 10, 10 and 4 failures
  (R-20261226-033614-d3929a). I ask the author to add it to `test_exact_lean.py`.
- [minor] "0.34 to 0.79 GB" should not be the planning figure. Constrained prices need up to 1.35 GB and free prices on
  seed 1 at +4 need 1.04 GB. Four side by side still fit. `T3.3c-expected.md` and the note in `T3.3-pass-D0288.md` say the
  constrained regime was never measured; they should point to registered figures once somebody makes them.
- [minor] The constrained episode at +6 took 867 s of CPU with other jobs running, above the 770 s of the slowest cited one.
  It matters only for the campaign's time estimate.
- [minor] The memory test is relative, as the package says. A count of stored rows against `dp_work` would catch a creep
  exactly, at no cost in time.

```python
@pytest.mark.parametrize("cap,first", [(127, 0), (128, 0), (32767, 0), (32768, 0), (100, 300), (127, 40000)])
@pytest.mark.parametrize("shelf,regime", [(3, "free"), (0, "constrained")])
def test_the_storage_type_holds_every_state(monkeypatch, cap, first, shelf, regime):
    sku, D = case(2, shelf, regime, t=8)
    sku = dataclasses.replace(sku, cap=cap, pack=cap, on_hand=(first,) + (0,) * (max(shelf, 1) - 1), pipeline=(0,))
    D = D * (max(cap, first) // 40)
    ref = t33(sku, D)
    assert first or any(ref["orders"])                                   # an entry of cap units is reached
    for piece in (1, 10**12):
        assert lean(monkeypatch, sku, D, piece) == ref
```

## Questions

- Does any campaign world have a SKU with a capacity above 32,767 units? Its states would need int32 and twice the memory per
  column. The largest in this world is 1,180.

**Not checked.**
- Old against new on the largest SKUs outside the cited cases (free prices, seed 0). Under constrained prices on seed 0 I
  compared SKUs up to 8M transitions at +2 to +6 and 3M at 0; on other seeds, up to 3M. Between those and 30M, only the new
  code ran.
- Any world but the constructed full-size one, and phi > 0 at full size (the random SKUs cover phi > 0).
- I did not replay the old route's full episodes, nor rerun the full suite.

## Verdict

pass. The acceptance text asks for 3 GB or less and exact equality at four levels on a full-size world, by registered runs, with
no setting changed, before T3.7. The cited runs show it, and I confirmed it from their files. I looked for a SKU, a regime or
a piece size where the outputs differ, and for a state the storage type cannot hold, and found none.

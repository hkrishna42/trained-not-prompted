<!-- task:T2.6a | reviewer: prof-or | verdict: pass | 2026-12-29T00:08:07Z | S-0445 -->
## Evidence checked
- Acceptance text (`./h task show T2.6a`), the package, docs/review_responses/T2.6a-expected.md, D-0531, env_spec section 16 items 19 and 20.
- The whole change, `git diff 44e5bec7^1 44e5bec7`: four files, 192 insertions, no deletion. No existing test line was changed or removed, so no test was weakened by this merge.
- The draw in scripts/worlds.py (base_worlds), the loader's rule in src/storegym/world.py (draw_r must be 1 for an edge SKU), the older test R, the new test, tests/worlds/breaks_t26a.py, and the runner in tests/calibration/breaks_t24a.py (it demands exactly one text match per fault, a green base, and every named test red).
- Order of events: the expected-outcome page was committed in b8b52bad at 2026-12-29 00:01:53Z; the first run started at 00:03:21Z.
- R-20261229-000320-cce6f8 (`./h run show`, result.json, stdout.log): commit 44e5bec7, clean, exit 0, 17 breaks, 17 caught, 0 red without a break; both named tests are listed red for each fault. This is what the page expected.
- R-20261229-000430-ad92ee: same commit, clean, exit 0, 496 passed. This is what the page expected.
- My own check, outside the ledger, in a scratch copy of 44e5bec7 (folder prof-or-T2.6a). I applied each of the 17 replacements in memory, called the new test directly on both constructed shapes and printed the reason for each failure. The unchanged code was green before and after. All 17 faults failed on both shapes with an AssertionError at the new test's own comparison of r and the elasticity (line 156 or 158 of test_gen_worlds.py), at a SKU of the expected source. Examples: r = -1.0 for edge_elastic; r = 0.963 for edge_inelastic when only that source is drawn. None was red for an unrelated reason. This closes known weakness 2 for the new test.
- Five faults of my own in the same way. Caught by the new test: only the second draw of a test window moves an edge r; only the last edge SKU moves; an edge r off by 1e-6; drawn SKUs limited at twice the limit. Not caught by the new test: the sign of ln r flipped for the drawn SKUs (see the second minor).
- Both constructed shapes hold all five sources (worldkit.py), so no edge branch of the new test is empty.
- worlds/index.json, compared by my own code: 474 entries, 42 distinct contents under open, 24 under sealed, 0 shared, no entry outside the two folders. The new index test asserts this, refuses an empty side, and has a constructed case that shows it can fail.
- `./h check`: no FAIL.

## Findings
- [minor] The registered record names the red tests and not the reason. The page and the package say so. For the older test R, 14 of the 17 are red because the generator refuses the inputs first, so the new test is the one that carries the acceptance. If the kit is touched again, let it store the first assertion line of each red test.
- [minor] The new test holds the range of a drawn r and not its value: with the sign of ln r flipped for data and weak SKUs it stays green. By reading, the older test R holds this, since it works r out from the world key; I did not run R on that fault. It concerns drawn SKUs and not edge SKUs, so it is outside this acceptance, and section 4 of the page already lists the formula as not planted.
- [minor] The index test finds only worlds equal in every hashed field, as known weakness 4 says. Whoever cites it should not call it a general test of leakage between open and sealed worlds.

## Questions
None that must be answered before the pass.

## Verdict
pass. A generator that draws r for an edge SKU outside its allowed value of 1, or with the wrong sign, is caught by a named test in a registered run from main; the expected outcome was committed before the run; the change only adds lines; and the index test of D-0531 is there, passes and can fail. I repeated the 17 faults and saw each fail for the right reason. This matters in practice because an edge SKU's elasticity is set by its margin and not by an estimate, and a silent draw there would move its best price. The pass covers the draw on constructed inputs. It says nothing about the values in the sealed worlds, which I did not open.

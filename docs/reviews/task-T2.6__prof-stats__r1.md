<!-- task:T2.6 | reviewer: prof-stats | verdict: pass | 2026-12-28T22:21:44Z | S-0445 -->
## Evidence checked

Scope: whether the worlds of R-20261228-220945-e7697a meet the acceptance, and whether D-0530 records what protocol 8.2 gives. The list of fixed inputs is prof-rl's. I have not read prof-rl's report on this task. I opened nothing under worlds/sealed and no blobs. My calculations are jq queries on worlds/index.json, worlds/open, the public result.json files of the fit and of the writing, and configs/params/operating_t25.json. Unless a run is named, the figures below are my own queries, for this review only, and are not citable.

1. **Read.** The package; the acceptance; protocol 3.1 to 3.5, 8.1 to 8.3 and the T2.6 row of 10.10; env_spec 5.2 on the truncated masses; D-0529 and D-0530; events 4843, 4851, 4852, 4859, 4860, 4863, 4867; all of scripts/worlds.py; the draw rules in analysis/calibration/rules.py; tests/worlds/test_study_index.py and `failed_points`.
2. **State.** `./h check`: no FAIL. `./h freeze verify`: six freezes intact, `open-worlds` and `test-worlds` among them. The index in git at b763fac9, which the test run R-20261228-221540-b98fcb used (463 passed), has the same 474 worlds and the same sealed-record hash as the present one. Between c0f18dae and b763fac9 the only change under src, analysis, scripts, configs, tests and uv.lock is the new test.
3. **Number of writings.** The ledger has four runs that name scripts.worlds: a smoke run without inputs, a simulated smoke run, the writing, and the repeat with --against. So there is one writing, and it was not refused. The repeat has 478 hashes on each side and `match` true.
4. **The split, from the index.** I built the expected set of base worlds from protocol 3.3 and 3.5 (stores by role, the six train windows, day 1,374, days 1,582 and 1,762, two draws per test store-window) and compared:
   - the 54 base worlds are exactly that set; the folders hold 36, 6, 12, 12, 360 and 48;
   - the roles follow from the order of the store hashes in the index, reserve store included;
   - open and sealed worlds share no store, no store and first day, and no first day; the last open day is 1,553 and the first sealed day 1,582;
   - each of the 12 test worlds stands at each of the 30 levels exactly once;
   - the content hashes of the 54 base worlds all differ, and no content hash is both an open and a sealed world's. Constrained, shift and P31, P32 and P45 variant worlds have their base's content hash, as "nothing else moved" requires; P42's differ, since the packs change.
5. **The draws, from the open worlds.** 42 worlds, 42 different keys, 42 different draws. 11 SKUs are drawn; the other 39 have ratio 1 everywhere. The largest |ln r| is 0.986 of its limit and the largest level draw 0.941 of its limit, so all lie strictly inside. The ratio in each file equals the record's to 1e-15, and elasticity over ratio is one chain-wide value per SKU. The 4,452 normal scores have mean 0.008 and standard deviation 0.998.
6. **The extension rule and the labels, worked out again.** From the fit's public medians and T2.5's ranges, with my own statement of 8.1 and 8.2:
   - ends in x: elasticity 0.237 up and 0.712 down; demand level 0.116 up and 0.280 down; lead time 6 days; shelf life 0.405 up and 0.357 down; unit cost 0.125 up and 0.201 down;
   - 30 levels, with d_L.up5 and d_L.up6 the only added ones;
   - values, sizes, "added" flags and labels agree with the index at all 30 levels, with no mismatch. This is the test that D-0530 names for itself.

## Findings

No finding is blocking or major.

- [minor] **What shows "no shared parameter draw" for the sealed worlds.** The committed test sees store, window and draw number. That no key or draw is shared was asserted by the generator inside the writing run, on worlds that were then read back equal, and again when the repeat built the set. The generator's tests show the property on simulated inputs. I accept this as meeting the acceptance, for three reasons. The key hashes store, first day and draw number with the secret, and the index shows that these triples all differ. A chance collision among 54 keys of 48 bits has probability about 5e-12. The content hashes of all base worlds differ. The paper should say "checked by the generator when it wrote the worlds, and by a separate test on store, window and draw number", and not that one independent test proved all of it. The test could also assert that no `content_sha256` is shared between open and sealed worlds; the index already allows it.
- [minor] **The truncated mass of the demand levels is misdescribed in the package and thinly labelled in result.json.** The mean of 0.3% and the largest value of 23.5% are over 2,100 item-store-windows of the train and dev worlds only. Weakness 4 does not say so, and result.json puts `"skus": 50` beside them. The largest value belongs to one item-store in one window, not to a SKU. 32 of the 2,100 lie above 5%. Env_spec 5.2 asks that the figure be given as one for train and dev worlds while the test stores' numbers are closed; every text that uses it has to say that.
- [minor] **The elasticity spread label will say little, although a department correlation may exist.** Only 11 of 50 SKUs are drawn, each by less than 0.366 on the log scale. So the mean of ln|beta| over SKUs can move by at most 11/50 of that, about 0.081, in any nominal world; over the 36 train worlds its range is 0.047 wide. The innermost elasticity level moves it by 0.366. Protocol 3.5 has the paper say that the label says little only for the case w = 0. The same caution is needed here because few SKUs are drawn. This follows from the public count and the limit; no sealed number was used.
- [minor] **"New parameter draw" must not be read as "new price response".** For 39 of 50 SKUs the elasticity is the same number in every train, dev and test world, and for the other 11 only the ratio around one chain-wide estimate differs. The package says this (weakness 4), and protocol 1 limits the claim. The sentence in the paper that calls the test worlds disjoint should carry it.
- [minor] **"The sealed ones have not been opened by a person or an agent" is a statement of conduct, not a checked fact.** Events 4863 and 4867 each speak for their author. The search of the session logs that protocol 3.5 prescribes comes at each arm's freeze. Until then the sentence should say "by the record so far".

The brief and the package do not hint at a verdict, and the package names the weaknesses that matter.

## Questions

None that must be answered before a pass. Two for the record:

1. Will the lead note, for the paper, the population of the 0.3% and 23.5% (train and dev item-store-windows) and the caution on the elasticity spread label? A ledger note is enough.
2. If T2.6b or T2.6e leads to a second writing, my pass does not carry over: the counts, the content hashes and the labels have to be looked at again on the new index.

## Verdict

pass. The world families exist as files with the counts the protocol asks for. Test, shift, constrained and variant worlds are separate from train and dev worlds by store, by window and by calendar day, which I confirmed from the index without using the project's test. The draws of the open worlds are distinct and inside their limits. For the sealed worlds the same rests on the generator's check, made in two runs, and on the way the key is built, and the package says so openly. D-0530 records exactly what the extension rule gives: my own derivation agrees with all 30 levels and labels. What remains concerns how the paper words these facts, not the worlds.

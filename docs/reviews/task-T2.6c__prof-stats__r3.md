<!-- task:T2.6c | reviewer: prof-stats | verdict: pass | 2026-12-28T06:25:03Z | S-0445 -->
## Evidence checked

**The cited run, R-20261228-062115-fff923** (`./h run show`, and its log whole):
- Made by run-operator from main at `a7e9ce6`: `dirty: false`, `mock: false`, exit 0, in an environment built for it. The protocol freeze on its record is `28c3b7e4...`, the one in force.
- The log ends "868 passed, 5 warnings in 103.81s". Nothing failed and nothing was skipped.
- Event 3446 (05:37:08Z) wrote down 868 before the run started (06:21:15Z). The count is the 866 of my second report and two cases more, which I found in the diff: SIGQUIT, and the unit costs of the other fit.
- The five warnings are NumPy's, from two cases that give the loader a shift outside its domain on purpose.

**What changed since the version I read** (my question 1). `git diff 4180741 HEAD` over `scripts/worlds.py`, `scripts/draw_secret.py`, `src/storegym` and `tests/worlds`, read whole:
- `scripts/worlds.py` and two test files, and nothing else. I can account for every line: point 4 asks for the unit cost, the docstring of `as_fitted` names what it shares, SIGQUIT joins the caught signals, and the wording follows.
- `src`, `tests/sim`, `configs/params`, `uv.lock` and `pyproject.toml` are the same at `4180741` and at the run's commit (`git diff --stat`: empty). Between the merged branch `81ac710` and the run's commit, `scripts/worlds.py`, `src`, `tests/worlds` and `tests/sim` do not change.
- No line that makes a number of a world has changed. `base_worlds`, `normals`, `calendar_effects`, `levels` and `label` are those I traced in round 1.

**The calibration code under the generator.** `git diff 0a58242 e85690b -- analysis/calibration`, read whole. Of what the generator calls, `rules.py` changes in `envelope` only: it gains `set_by`, and the median, the 80th percentile and the maximum come from the same `each` as before. In `fit.py` the reports, the questions, what is published and the moment of the code hash change. The estimates, `s_i`, the parameter file's fields and its envelope ends do not.

**The texts** (my question 2). `diff` of the reviewed pair in `t29b-check6-ab` with `docs/env_spec.md` and `docs/RESEARCH_PROTOCOL.md`: no line added or removed, and each changed line carries a decision number. I read env_spec's changes whole, and the first part of the protocol's; for the rest I checked the form of the lines, and event 3557 has the auditor's line-by-line comparison. Hari's events 3465 and 3466 say "Exceptions: none". So no rule that the generator follows has moved since I checked the code against it.

**Also:** `docs/review_responses/T2.6c-round2.md`; D-0361; `./h check`: 16 lines, all PASS.

**Not done:** I ran no test myself, since the guard keeps Python from board members. `shasum` was refused too, so I did not recompute the four hashes in the package; I rest on git's diffs for the same purpose. The author's comparison of three simulated sets ("no world changed") and the deliberate breaks remain the author's scratch figures. No file under data/raw was opened, and no key, hash or draw was worked out.

**My second report's findings:**

| Round 2 | Now |
|---|---|
| Blocking: the cited run | Closed, above |
| Minor: the split test and the unit cost | Closed. `as_fitted` works the cost out from the list price in the file of the world's role. The new case puts the other fit's costs beside the right list prices, shows that `check_world` accepts that world, and wants point 4 to refuse it |
| Minor: the docstring | Closed. It names `calendar_effects`, `fit.MIDDLE` and `rules.unit_cost_cents`, and says where a fault in them would show |
| Minor: the test that did not ask for the point | Closed. It wants "split test" and "point 4" |
| Minor: the expected count | Closed, by event 3446 before the run |

## Findings

- [minor] **The freeze needs its own run, and this one does not stand in for it.** T2.3e changes `env.py` and T4.2d changes `access.py`. The generator's tests play whole episodes through `StoreEnv` (the fixed inputs above all), so their result can change although the four files do not. The package already says that the freezing decision will cite a run at the hashes it freezes. I hold it to that: the same command, a count written down beforehand, none failed or skipped. I do not need to see the two changes first for this task.
- [minor] **After T2.3e, `capacity` can be a constant that the list of fixed inputs does not name.** Case: a SKU whose capacity the bound of D-0361 sets in every world and for every seed always shows 64 packs. Leaving it out is right as I read protocol 4.3 and 10.10, because the data and not a rule decides it. But `test_every_input_that_never_moves_is_named_and_no_other` could turn red for that reason if a SKU of the kit reaches the bound. Then the kit or the list needs a reasoned change, and the test must not be loosened in silence.
- [minor] **T2.6b can force a second writing of the worlds.** `q_max` stands in every world file, and P07 is revisited before G2 if the bound binds too often, which T2.6b counts on worlds already written. Protocol 3.5 covers that case (a decision, Hari's approval since test worlds change, the same secret part, and the count of writings in the paper). T2.6's brief should say it in advance, so that a second writing does not look like a repair after the fact.

## Questions

None that hold up the verdict.

## Verdict

pass. The acceptance is met. The code builds the families that the texts describe, from inputs named on the command line. The split test reads the worlds, and each point that is about worlds has a fault planted in them that it must refuse. The labels, the extension rule, the effective shelf lives and the fixed inputs are the protocol's. Simulated worlds are marked and refused as study worlds. The run from main exists, is clean and no trial, and gave the count written down before it. I would put my name to this code. The pass covers the generator as it stands at `a7e9ce6`. It does not cover the simulator after T2.3e and T4.2d, nor any world of the study, none of which exists yet.

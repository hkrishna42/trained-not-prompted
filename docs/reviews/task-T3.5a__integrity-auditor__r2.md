<!-- task:T3.5a | reviewer: integrity-auditor | verdict: pass | 2026-12-28T09:45:53Z | S-0445 -->
Round 2. `experiments/evaluate.py` is still 4e5be568a8f50506..., and no commit has touched it since the merge 5b248b7. So my checks of round 1 stand, and I did not repeat them. I read the test-engineer's first report only now, after mine was filed.

## Evidence checked
- **Texts.** The package's Round 2; `T3.5a-round1.md`; the whole diff of `T3.5a-expected.md` since cde1943; D-0395, D-0400; events 3773, 3812, 3814, 3827, 3831; the test-engineer's report r1; the acceptance of T3.3a and T3.5b. In the page, sections 2, 4 and 7 are untouched, as it says, and the old wording stands beside each correction.
- **The forged instruction, repeated with a script of my own** (scratch, Python 3.12.13). In the compiled file of `two - one` I put the instruction that adds whole numbers. `f(7, 2)` gives 9 and not 5, and `other_code()` returns no refusal. `_co_code_adaptive` differs between the two, so the comparison planned in D-0400, point 1, sees it.
- **The planned repair against honest files.** I compiled all 87 sources under `src/` and `experiments/`, wrote and read them back as Python does, and compared the stored instructions in every nested code object, and the stack size and qualified name too: 0 would be refused.
- **The look of event 3831, carried out at 09:45 UTC on 28 December,** on the main checkout, with E = scratchpad/run-env-t42d and B = /Users/hari/.local/share/uv/python/cpython-3.12.13-macos-aarch64-none. First command: nothing. Second: `distutils-precedence.pth` and `_virtualenv.pth` of E, and nothing else. Third: nothing.
- **The look on a clone with six planted files.** The first command lists five: `experiments/__init__.pyc`, `experiments/evaluate/__main__.pyc`, `src/storegym/access/__init__.pyc`, `numpy/__init__.pyc` and `sitecustomize.pyc`. It does not list the sixth, `tools/argparse.pyc` (first finding).
- `./h check`: no FAIL.

## Findings
**My error in round 1.** Row 6 of my table accepted the comparison of code objects because "what `==` leaves out holds no instruction". That is wrong. I had listed some fields that `==` compares and had not tested the instructions themselves, and I wrote the reason down as if I had. I also knew that Python takes specialised instructions back to their general form, and I set that aside without trying it or saying so. The test-engineer tried it.

**Row 6, judged again.** Not acceptable as the runner stands: a compiled file with a forged instruction plays, and the record carries the source's hash. It is acceptable to close T3.5a with it, because the repair and its test, red on 4e5be568, are decided for T3.5b (D-0400, point 1), and no run on which a freeze, a choice or a claim rests goes through the runner before that. It goes on T3.5b's list, which I review. The first half of the row, the two settings changed for a moment, stays accepted.

**My findings of round 1.** The major is closed: D-0395 with event 3831 names the route, who looks, when and with which commands; D-0395, point 4, corrects D-0382's title; and the page's sentence is corrected. The minors are answered, and events 3773 and 3751 and D-0400 carry them to their tasks.

New, none of them a condition of this task:
- [minor] **The look leaves out `tools/`, and a file there plays inside the harness.** `./h` starts `tools/harness.py` as a script, so Python searches `tools/` before its own library. In my clone a planted `tools/argparse.pyc` ran in place of `argparse` at `./h run show`, and `git status` showed nothing. In the draft of the harness patch that I found in the scratchpad (`harness-patch/tmp/labwalk-j0xi_5sq`; I cannot say that it is the last one) `code_dirty()` does not cover `tools/` either. It is no fault of the runner's, so it does not hold up T3.5a. But the ledger's word on every run comes from that program, so it belongs in T0.10, before Hari signs. Until then I add `tools` to the paths of the first and the third command whenever I make the look. Today `tools/` holds one compiled file, `__pycache__/harness.cpython-39.pyc`, which the lab's Python 3.12 does not take.
- [minor] `==` also passes over the stack size. T3.5b can compare `co_stacksize` in the same place; no honest file would be refused. I have not tried whether a forged one can change a result.
- [minor] The point added to event 3773, that T6.2's review says of `ppo-ref`'s arm file that it plays `checkpoint.pt` and carries no other weights, stands in the package only. A note in the ledger should have it too.
- [minor] T3.3a's recorded dependencies are T3.1 and T3.3. That it waits for T3.5b stands in D-0400 only. I shall hold T3.3a's runs to it: a pilot run that started before T3.5b was on main does not count.

## Questions
None that has to be answered before this pass. The package's questions to me:
1. **Can T3.5a close with the repairs in T3.5b?** Yes. None has to come now, as long as D-0400's stop holds. If T3.5b is late, D-0400's own last condition applies: points (1) to (3) go in by themselves.
2. **Can I make the look at its moments?** Yes. It takes seconds and only reads. But I act only when I am called, so the briefs of T3.3a, T2.12, T3.6, T4.4, T5's arms, T6.2, of each block and of each run that reads data/raw/m5 have to call me, and name E. For the pilot that is before the first run and after the last.
3. **Does it close my major finding?** Yes, for what it promises. It does not show a file that is laid down and taken away between two looks. In the checkout the harness patch narrows that to the time of a run; in the environment it stays open. That takes intent, and I accept it.

## Verdict
pass. The acceptance is met on main, as I found in round 1, and the written answer that I asked for is on file and holds where I tried it. The sentences that were wrong are corrected in the open. The refusal of compiled files does not yet do all that D-0371 asks. This pass rests on D-0400: the forged file is refused and tested in T3.5b, and until T3.5b is on main nothing that counts goes through the runner. It does not cover T3.5b's changes, nor the real arm files and checkpoints of `ppo` and `ppo-ref`, which do not exist yet.

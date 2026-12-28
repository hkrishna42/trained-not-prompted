<!-- task:T2.4c | reviewer: test-engineer | verdict: pass | 2026-12-28T12:04:00Z | S-0445 -->
I found the gap (my second report on T3.5a, finding 1) and wrote none of the repair. My own runs are scratch, with no run ID and not to be cited: one process at a time under `nice -n 15`, in a clone of main at a6b30f6 and in an environment of its own that uv filled from `uv.lock` without the network. I planted nothing in the main checkout, in its `.venv`, in an environment of the lab's runs or in Python's own folder. The guard refused nothing.

## Evidence checked

**The change.** The merge 00be8a9 adds three files and touches no other. Both `__init__.py` are in git, hold one comment line each and have the package's sha256. No code on main has changed since a6b30f6, the commit of the seven runs.

**The test.** `tests/test_packages.py` is still the file of the red commit e4e6194. In my clone: 2 passed with both files, 2 failed without them; with only one of them gone, the case of that name fails and the other passes. It plants by `PYTHONPATH`, which Python searches before the environment's packages, so what loses to the checkout there loses in the environment too.

**My own probe, in the environment's real `site-packages`.** I planted both packages with ten modules inside. Every planted file writes its name down when Python plays it. Then I started 15 programs, one after the other, with the lab's own command line (`env ... PYTHONPATH= PYTHONSAFEPATH= ... uv run --locked --no-editable python ...`): ten of the two folders by `python -m`, one with a worker process of the kind that `fit.py` starts, one by `python -c`, three by path.

| My clone | Starts in which a planted file played |
|---|---|
| main's files, planted | 0 of 15 |
| without the two files, planted | 12 of 15; the other three import neither package |
| main's files, nothing planted | 0 of 15 |
| without the two files, nothing planted | 0 of 15 |

**Other kinds of file, other places.** A package, a module, each of them also compiled only, and an extension module: in the environment, in Python's own folder (a copy of the interpreter) and, for the modules, at the top of the checkout. That is 13 cases for each name. With the two files ours plays in all 13, without them the planted one in all 13. This includes Python's own folder, which I had left untried in my report on T3.5a.

**The programs start as before.** The outputs and exit codes of the 15 starts are the same with and without the two files, except for the two lines of mine that print `__file__`. The registered runs R-20261228-113853-15576d and R-20261228-112144-962227 did it from main, with exit 0.

**All tests of main.** The seven runs have exit 0, commit a6b30f6 and `dirty` false, and their logs show nothing skipped or failed. A bare `pytest --collect-only` in my clone finds 3,857 tests, and in each folder the number that the runs report. `tests/harness` is in neither, and it imports neither package.

**The wheel** has the same files with the same bytes when I build it with and without the two files. `ruff check .` passes on main. `./h check`: every line PASS.

```
pytest tests/test_packages.py    both files: 2 passed | neither: 2 failed | one of them: 1 failed, 1 passed (each way)
probe_t24c.py                    with planted 0 of 15 | without planted 12 of 15 | with clean 0 of 15 | without clean 0 of 15
places.py                        with: 13 of 13 ours, both names | without: 13 of 13 the planted one, both names
more.sh                          scripts.worlds --help, both variables set in the shell:
                                   the command empties them                    nothing planted played
                                   PYTHONSAFEPATH=1 and not emptied           analysis/__init__.py scripts/__init__.py played
                                 pytest tests/worlds/test_draw_secret.py      18 passed, analysis/__init__.py played
uvfile.sh                        PYTHONSAFEPATH=1 from a file that UV_ENV_FILE names, the command empties it: nothing planted played
```

The scripts and their output lie in `/private/tmp/claude-501/s/266707906230/scratchpad/te-t24c-probe/`.

## Findings

- [minor] **1. For the lead, before the secret is drawn: the draw's command is not yet written down as D-0407 wants it.** D-0407 says that the secret draw begins with `env PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH=`. The briefs of T2.4 and T2.6 have this for their own commands. The draw has no brief: its command stands in event 3576, which is older than D-0407 and lacks the two emptied variables, and in the docstring of `scripts/draw_secret.py`, which lacks all three. It matters here, because with `PYTHONSAFEPATH=1` in the shell a planted `scripts` plays in spite of the two files. It takes intent, but the draw is made once and may not be tried first. One line in `brief_T2.4.md`, where line 14 speaks of the draw, settles it.

- [minor] **2. Weakness 3, seen at work.** With my plants in the environment, `tests/worlds/test_draw_secret.py` still gives 18 passed, while the planted `analysis` plays in its throwaway copy. `repository()` in `tests/worlds/worldkit.py` copies `scripts` whole but `analysis/calibration` without the file above it. No result rests on it. Copying `analysis/__init__.py` too would close it, when that kit is next touched.

- [minor] **3. Two statements of the package are not exact.** (a) The wheel holds 10 files, not 12: `unzip -l` counts its two folders as well. The merge's message has the same number. (b) `scripts.draw_secret` is not the only program that the registered run leaves out. `analysis.calibration.simulate`, `analysis.realism.report`, `scripts.bench` and `scripts.text_tokens` are missing too. I started these four in my clone, and they print the same with and without the two files.

## Questions

To the package's question, whether a way is left: I found none for a program that is started from a checkout with the two files, by a command that empties the two variables. I went through the forms in which the ledger's commands start Python, and through every import of the two packages in git outside the test files. Of the programs in git that are started by path, those that import one of the two put the checkout in front of the environment themselves or by the command's `PYTHONPATH`. Scratch programs that are not in git I did not read.

Two conditions are in that answer. The first is finding 1. The second is the folder: a worktree from before this merge does not have the two files, and the harness still records main's commit for a run that is started there (Q-025). So a run that counts should start in the main checkout.

I have no question to the author.

## Verdict

pass. Every clause of the acceptance is met, and the gap of my finding on T3.5a is closed for `analysis` and `scripts`. None of the three minors is about the two files or their test. `experiments` stays open until T3.5b, as D-0406 has it.

Not checked: the seven runs, which I did not repeat; `scripts.draw_secret`, which I only imported; `scripts/check_m5_shape.py` (it reads the M5 folder) and `analysis/tests/breaks_t210a.py` (a long run), which import neither package; the programs on real input; Linux; and what a `.pth` file, a `sitecustomize` or further variables of the shell or of uv can do (events 3885 and 3910).

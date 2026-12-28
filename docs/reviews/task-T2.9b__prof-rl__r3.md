<!-- task:T2.9b | reviewer: prof-rl | verdict: pass | 2026-12-28T01:46:40Z | S-0445 -->
## Evidence checked
- The lead's note, event 3138, which gives the new sha256 of both documents and what became of each of my points; D-0328 and event 3129; the round 3 section of `docs/review_packages/T2.9b.md`.
- The diff of `t29b-amended-2/` against `t29b-amended-3/`, both documents, read whole.
- `grep -w` for all fifteen refused names (`signal` too) in `experiments/arms/`, `experiments/refdp.py`, `refmip.py`, `refmodel.py` and `experiments/ppo/train.py` on this checkout: no hit. That closes the file I had left unsearched in round 2.
- `./h check | grep -v PASS`: empty. `./h run list --kind official`: empty. `git diff --stat prereg-v1 HEAD` on both frozen documents: empty.
- Not checked: the block script and the sha256 values, which I take from the note. X7, the clause in N4 and the fallback rule in X5.1 are for prof-stats and prof-or. I opened no other reviewer's report. I worked out no world key, no hash and no draw of a real store.

## Findings
The sense of all three majors stands, and my minor point went in as given.

- **X1.9, "10.4 holds in the first attempt": right, and better than what it replaces.** After a lost machine, the old "the first time" could be read as falling in the retry, against my next sentence. Now there is one reading: first attempt, 10.4; retry, scored.
- **X1.13, `signal` refused as an import only: right.** The word is a natural variable name for a demand signal, and a refusal would cost `pac` an attempt for nothing. The module neither starts nor reads another process, so little hangs on it, and for `pac` the import list of 9.8 refuses it anyway. The three names added from the integrity-auditor's list (`nt`, `pwd`, `socket`) touch no arm of ours.
- **X3.7, "Size":** both replacements as given.
- [minor] X1.2: "They are the same in every episode but for two" can be read as the same for every arm, and an argument may have to say which arm plays. "They are the same in every episode of an arm but for two" says it. Nothing waits for this.

One reading, so that T4.6 and its tests take it: a RETRY 10.4 note with `plays=all` names every episode of the run it cites, as 7.1 says of that form. The runner therefore reads the cited run's command to see whether the note names its episode. No change of text is needed.

## Questions
None.

## Verdict
pass, for the third version (protocol 1b6e3565..., env_spec 27001bfa..., as event 3138 records them). Both departures from my words keep their sense, and the first one improves it.

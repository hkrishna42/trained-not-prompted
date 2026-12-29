# D-0584: T2.9d round 1: D comes only from runs whose simulator and arms are the present ones, and each row gets an upper end by world that decides nothing

- Date: 2026-12-29T16:46:47Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Round 1 of T2.9d. Both reviewers: the probe took D from any run on the ledger with the right rows, also a failed, smoke or mock one or one of an older simulator, which matters if D-0310's change comes and the probe is repeated. prof-stats: the 30 dev pairs are 6 worlds at 5 seeds, so 4.7's upper ends are narrow, and D-0456 lets nobody work out a wider one afterwards.

## Options considered

Source of D: (a) a step in the brief, done by hand; (b) play naive again once per pair and compare the profits, which sees nothing of the oracle; (c) read the run's record with ./h run show and compare its commit with the present files by git: src/storegym and the four files that naive and oracle load; (d) the same with experiments/evaluate.py too. Upper end by world: (e) a sentence in the brief only; (f) mean + 2 sd / root n over the world means, for d and for c, in result.json.

## Decision

(c) and (f). The program stops before it plays and names each run and each file that differs. The run has to have ended ok, be no mock run, be of kind dev and have played committed code.

## Why

(c) covers the oracle, which (b) does not, and forgets nothing, which (a) can. (d) would stop the probe at each change of the runner's parts for model arms, which other tasks still change; a change of how the runner counts profit is then not seen, and the page says so. (f) is a few lines, is taken over six worlds and no fewer unless pairs fall out, and gives no value of one.

## How we would know it was wrong

a change of evaluate.py between the input runs and the probe alters profit; or a reader takes the upper end by world for the gate's

# D-0188: Owners for T2.3a's open items: T2.3e fixes P07 after the amendment, test_qmax is strict-xfail until then, T2.6 owns the generator-side r break, and the lead proposes seed-free capacity for the amendment

- Date: 2026-12-24T07:44:30Z
- Actor: lead
- Session: S-0001
- Task: T2.3a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.3a r1: test_qmax.py's 12 cases are red on main with no owner. The generator-side break of drawing r (D-0186) is in no task's acceptance. P07 depends on the seed, because capacity comes from each episode's prehistory. The written answer must name the option that goes to the amendment, and the count of refused (world, seed) pairs at Q_max = 64.

## Options considered

(a) new task T2.3e for sim-engineer's P07 refusal after the amendment; test-engineer marks test_qmax.py xfail(strict=True) citing T2.3e, so main stays green and the marker fails loudly once the fix lands; T2.6's brief carries the r break; the lead proposes a seed-free capacity for the amendment. (b) leave test_qmax red until the fix. (c) a pre-registered skip rule instead of seed-free capacity.

## Decision

(a). For the amendment the lead proposes capacity as a deterministic function of the world's parameters (expected demand and pack), not of the seed's prehistory, so P07 can be checked at load time once per world. The count of refused (world, seed) pairs at Q_max = 64 can only be computed on calibrated worlds, so T2.6 reports it before G2.

## Why

A strict xfail keeps the suite honest: the cases still run, and they fail the moment the fix lands without the marker being removed. A seed-free capacity removes the dependence instead of choosing which seeds to drop. A skip rule changes the evaluated seed set world by world, a selection risk that would need its own analysis. T2.6 is the first task that draws r and builds calibrated worlds, so it can apply the r break and count refusals.

## How we would know it was wrong

test_qmax.py is still marked xfail at G2, or the amendment adopts a skip rule without counting how many pairs it drops, or T2.6 closes without the r break and the refusal count.

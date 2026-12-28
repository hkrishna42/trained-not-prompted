# D-0319: Figures are drawn with matplotlib, in a dependency group of its own, locked before the freeze that precedes T2.4

- Date: 2026-12-28T01:00:06Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4, T2.10, T3.8, T6.3 and T7.2 have to draw figures from registered runs, and uv.lock has no plotting library (found by calibration-analyst in T2.4a's report). The decision that freezes the fitting code and the world generator before T2.4 names the sha256 of uv.lock (event 2888, point 7), so a library added later would be a change to a frozen file. The figure rules that the paper follows (.claude/skills/figure-making) are written for matplotlib.

## Options considered

(a) matplotlib in the group dev, installed everywhere. (b) matplotlib, pinned exactly, in a dependency group of its own that is not installed by default. (c) No library: SVG files written by hand. (d) Add it only when the first figure is due, after the freeze.

## Decision

(b). A group named figures holds matplotlib, pinned exactly like the other direct dependencies, added by sim-engineer now, before uv.lock is named in the freeze that comes before T2.4. Runs that draw ask for it with uv run --group figures. No package that is locked today may change its version by this; if one would, the change stops and comes back to the lead. No interactive back end is used, and no other plotting library is added without a decision.

## Why

The environment of the simulator's and the arms' runs stays as it is, so no cited run has to be repeated for a figure. One change of uv.lock before the freeze is cheap; the same change after it needs a decision and a review. SVG by hand would mean writing and testing axes, scales and labels ourselves.

## How we would know it was wrong

Adding the group changes the version of numpy, scipy, torch or any other package that is locked now, or a figure needs something that matplotlib cannot draw to the paper's rules.

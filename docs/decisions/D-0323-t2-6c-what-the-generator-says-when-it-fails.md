# D-0323: T2.6c: what the generator says when it fails

- Date: 2026-12-28T01:16:42Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

A run's stdout.log is committed. V5 and V6 let an error name the world, the field and the rule but no value. Python's own errors can quote one, for example a level of a test store that is not a number.

## Options considered

(a) let Python's error through; (b) catch everything and print the error's text; (c) a class of its own for each foreseen refusal, whose text is written in the code, and for anything else only the error's type and the lines it came through, with an exit status of its own.

## Decision

(c). Exit status 2 for a refusal with nothing written, 1 for a refused world, a folder that fails its check or two sets that differ, 3 for an error that nobody foresaw. An input that is no JSON or holds a number that is not finite is a foreseen refusal and names the file.

## Why

With (a) or (b) one bad cell of the test stores' file would put its value into git. The type and the lines are enough to find the fault with the simulated kit.

## How we would know it was wrong

a fault at T2.6 cannot be found from the type and the lines, so that someone has to open a sealed file; or a text in the code turns out to quote a value.

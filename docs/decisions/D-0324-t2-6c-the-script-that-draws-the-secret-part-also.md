# D-0324: T2.6c: the script that draws the secret part also leaves a result.json, and runs as kind dev

- Date: 2026-12-28T01:16:45Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

V18 has the script print only the hash of world-secret.txt. The lab's rules for runs ask for a result.json with metrics. The harness refuses an analysis run without input runs, and the draw has none.

## Options considered

(a) no result.json; (b) one with the hash, the decision for a new draw if there is one, and the count 1. Kind: smoke, dev, or analysis with some run named as input.

## Decision

(b), and kind dev in the script's documentation.

## Why

The hash is public by V18, since a decision records it, and the file makes the draw readable without its log. A smoke run could be taken for a trial, and naming an input run that the draw does not read would be false.

## How we would know it was wrong

the integrity-auditor reads 'prints only the file's SHA-256' as ruling out a second place for the hash; then the line that writes result.json goes.

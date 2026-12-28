# D-0417: T3.5c: E is worked out from short timed runs that play the whole curve and keep no record of it; the slowest one decides, and the analysis writes the pilot's configuration

- Date: 2026-12-28T12:23:21Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.3: E is the largest budget for which one training run of attempt 0 finishes within 8 hours on the machine of T3.5's decision, from measured throughput only, rounded down to 10,000 store-days. Event 3386 (b): the curve's 600 episodes belong to the training run and to the 8 hours. Protocol 4.2: a run on dev worlds before attempt 0 has no score. The lead's brief: say how many runs at once the measurement assumes; T3.5's three trainings may run beside each other on ten cores.

## Options considered

The curve in a timed run: (a) played in full, with the number and the time of its episodes kept and nothing of what they gave (pick); (b) left out, with its time taken from T3.5a's cost for one episode; (c) played and recorded, and E's analysis told not to look. Length: (d) one timed run of eight hours; (e) a short one, whose training time is scaled with its store-days while all else stays (pick). Runs at once: (f) as many timed runs at once as the pilot will have, three with three episodes side by side, and the slowest decides (pick); (g) one alone on an idle machine. Into the pilot's configuration: (h) typed by the operator; (i) written by the same analysis as pilot.json (pick). To show the whole chain on constructed stores in minutes: (k) an option --hours, which the reading of a pilot refuses unless every world is of family small (pick); (l) no way to show it before T3.5.

## Decision

(a), (e), (f), (i) and (k). E = (8 h - (whole - training)) x store-days / training, rounded down to 10,000, with the whole run's seconds from the ledger and the training's from the run itself. The code takes one timed run or several; T3.5's decision says how many ran at once.

## Why

(b) leaves out what the curve costs beside other runs. With (c) a score would lie in a file before E is fixed. (d) buys nothing that a short run does not show, since the curve, the start and the hashes take the same time at any budget. (g) gives a larger E, which three trainings beside each other would then not keep within 8 hours; (f) leans against ppo and says so. Nobody types a number with (i), and the ledger ties the file to the run that gave E.

## How we would know it was wrong

A pilot training at E takes longer than 8 hours beside two others on the machine on which E was measured; the time for one store-day grows with the length of the training; or T3.5's decision reads 'one training run' as one that runs alone, and E is then measured with (g).

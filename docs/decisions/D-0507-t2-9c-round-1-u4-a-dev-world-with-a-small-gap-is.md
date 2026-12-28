# D-0507: T2.9c round 1, U4: a dev world with a small gap is passed over for the prompts too, not only one without a gap

- Date: 2026-12-28T17:50:31Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1, prof-rl (event 4568). U4 passed over a world only if D is 0 or less on its pair. With a D of a few dollars an ordinary difference in profit outweighs anything on the other pair, so one episode still decides all eight attempts, and the stop at a gain above 0.25 goes off on noise. No D is on file.

## Options considered

(a) Pass over a world whose pair has a small gap by 5.4 as well: D below 0.1 times the median of D over the seeds 1000 to 1004 of that world. (b) Keep the limit at 0 and say why.

## Decision

(a), in the words of prof-rl. The median comes from the seeds of the evaluator for the pair of the guard too. It completes D-0426 in its part on U4. prof-stats is asked for a word on it, since it passed the item without this.

## Why

5.4 defines the small gap already, so no new number is chosen. In an analysis such a pair is one of many and S5 shows its influence; here it is one of two and nothing shows it. The choice reads two reference arms only and is made before attempt 0. It leans against H1, if at all: a prompt that is tuned on two episodes and not on one is a stronger rival. It can cost the guard one of its two pairs a little more often.

## How we would know it was wrong

prof-stats finds that the rule picks worlds in a way that favours an arm, or so many of the six dev worlds have a small gap that the guard has no pair.

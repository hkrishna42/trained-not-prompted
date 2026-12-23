# D-0074: If most SKUs take an assumed elasticity, the paper says so in its main text

- Date: 2026-12-23T03:44:31Z
- Actor: lead
- Session: S-0001
- Task: T1.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Memo seq 410, E5. sim-engineer expects more than 50% of SKUs to come out weak or at the elasticity edge (env_spec 5.2).

## Options considered

Frame it in the main text and make RQ3's elasticity family the answer. Report it as a limitation only.

## Decision

If more than 50% of SKUs are weak or at the edge: the paper uses env_spec 5.2's fixed sentence in the body, not a footnote; puts the S10 split by elasticity source beside every pricing claim; never calls the simulator calibrated for price response; and presents RQ3's elasticity family as the measurement of what a wrong elasticity costs each arm, by elasticity source. If the pilot's pricing share is also small, the paper calls itself an ordering study with markdowns.

## Why

The advisor's E5: the paper survives only if it is framed as what it is.

## How we would know it was wrong

The paper calls the store calibrated for price response, or moves the assumption into a footnote.

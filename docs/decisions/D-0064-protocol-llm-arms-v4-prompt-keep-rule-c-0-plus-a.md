# D-0064: Protocol LLM arms v4: prompt keep rule c = 0 plus a fresh-dev guard against attempt 0; the bias it leaves toward H1 stated plainly

- Date: 2026-12-23T03:19:04Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0057

## Context

T1.5 r2, prof-stats N-M2: D-0057 justified c = 0 by saying it could only err in the prompted arm's favour. That is false. With 2 dev episodes c = 0 keeps a truly worse attempt close to half the time for small deficits, so after 8 steps the kept prompt can sit below attempt 0. That lowers the prompted arm's score and favours H1, the primary hypothesis. prof-rl minor: label the prompted arms' dev scores with their winner's curse.

## Options considered

(a) keep c = 0 and state the bias; (b) c = 0 plus a fresh-dev guard: freeze the kept prompt only if it beats attempt 0 on fresh dev pairs; (c) a positive threshold from 2 episodes.

## Decision

(b). Everything in D-0057 stands except its justification and this guard. Before freezing, the kept prompt and attempt 0 are compared on the next 2 dev worlds in h(llm-dev) order after the evaluator's, seed 1030, pairs never used in tuning. The kept prompt is frozen only if its mean paired difference over attempt 0 there is positive; otherwise attempt 0 is frozen. That adds 4 episodes per model to the T4.3 projection. The paper states that c = 0 can keep worse prompts and that this favours H1, and prints both prompts' guard and evaluator scores next to H1. S7 labels the kept prompt's evaluator score with the winner's curse of 8 selections.

## Why

c = 0 is still the only threshold that can pass a real improvement at 2 episodes. The guard is symmetric between the two prompts and catches systematic drift below the baseline. Stating the residual bias toward the primary hypothesis is what a reader needs to weigh H1.

## How we would know it was wrong

The guard freezes attempt 0 for most models, meaning tuning added nothing measurable; or the guard's 2 pairs disagree with the evaluator's so often that it amounts to a coin flip.

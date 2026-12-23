# D-0062: Protocol analysis plan v3: every confirmatory claim is about these ten trained policies (no procedure-level sentences); raw-mean sign-flip test with its sharp null stated; the title rule rests on that scope

- Date: 2026-12-23T03:15:10Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0054

## Context

T1.5 r2, prof-stats N-B1: v1.1 allowed a training-procedure sentence when the sign-flip test and a Student-t over the 10 per-seed values both rejected. Each test treats the other's variance component as fixed, so at equal seed and pair components the rule's size is about 0.055 against 0.025 (normal approximation). The title rule (13.4) did not name its scope. N-M1: studentising is a no-op in a sign-flip test, the sd = 0 special case contradicts the 1/2^n check, and 'exact' holds only under the sharp null. Minors n1, n2, n5, n6.

## Options considered

(a) one procedure-level test with variance s_T^2/10 + s_d^2/n and conservative df, its size checked on constructed null data in a later registered run, with a fallback if it fails; (b) drop procedure-level sentences and word every H1 and H2 sentence, and the title rule, as about these trained policies; studentised vs raw-mean statistic

## Decision

(b). Every confirmatory sentence is about these ten frozen policies. The per-seed values T_k, the count above zero and each seed's IQM are printed and described, with no interval and no claim. Title rule 13.4: the working title, or the one Hari chooses under Q-021, is kept only if H1 is supported for these trained policies and no classical arm is established ahead under H2, and the paper's first results paragraph states that scope. Statistic: the raw mean of paired differences, identical in p-value to the studentised one and with no special case. The paper states the sharp null (each pair's difference symmetric about zero, given worlds and frozen arms), says the test is approximate and conservative for the mean-zero null with world heterogeneity, and that right skew makes H1's test conservative and 'model ahead' somewhat liberal. At 6 pairs H1 rejects only if all six differences are positive. The 83% bootstrap figure is labelled an analytic approximation. MDE printed as a function of sigma_d, with the 6-pair power stated. Shift-study bootstrap intervals at 5 seeds carry a coverage warning. Pairs where a PPO seed is missing are listed, and 'all 10 seeds present' is an S5 variant.

## Why

(a) would add a second inferential scope whose size cannot be checked before G1, and would need a fallback that could still fail after results exist. (b) is exact now, and its scope is what the paper releases. The seed values let readers see training variability without a claim the design cannot support.

## How we would know it was wrong

The board or Hari judges a procedure-level claim essential for the paper's contribution (then (a) is added before the freeze, with its size check as a registered run before the analysis freeze); or the per-seed values show large disagreement that a reader cannot interpret without a test.

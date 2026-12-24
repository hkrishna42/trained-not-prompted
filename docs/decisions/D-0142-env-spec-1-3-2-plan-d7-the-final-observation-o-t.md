# D-0142: env_spec 1.3.2 (plan D7): the final observation o_T is the morning of day T, built like every o_t; day T's arrivals appear in it but are neither paid nor recorded

- Date: 2026-12-24T02:02:46Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The step of day T-1 returns o_T with truncated = True, and a learner bootstraps from it (section 9). The spec does not say what o_T shows; D-0110 (1) tests only its space membership and histories (T2.3 plan D7, reading R4).

## Options considered

(a) the morning of day T: stock aged overnight, then day T's arrivals as age-0 units, the pipeline after them, histories through day T-1, the calendar from day T; (b) the end of day T-1, aged, with day T's arrivals still in the pipeline.

## Decision

(a). o_T is the observation section 3 step 2 would emit on day T. Day T's arrivals are in on_hand and out of pipeline, but they are not paid for (cash), not in the record's arrivals, and not in I_T, which stays the stock at the end of day T-1 (section 7). The world calendar therefore covers days 0 to T+F-1, as section 10's lookahead already needs.

## Why

The value a learner bootstraps from must be computed on the same kind of observation it was trained on. Under (b), o_T alone would be built differently from every other o_t, so V(o_T) would be read off the training distribution. (a) needs no accounting change, since section 7 already says orders still in the pipeline are neither paid nor counted, and 14.3's identities read I_T.

## How we would know it was wrong

A test shows o_T's stock or pipeline differs from the day-T morning state built from the record. Or any 14.3 identity changes when day T's arrivals are added to o_T.

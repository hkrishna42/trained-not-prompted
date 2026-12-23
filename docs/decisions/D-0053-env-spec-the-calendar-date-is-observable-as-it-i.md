# D-0053: env spec: the calendar date is observable, as it is to a manager; the train-window end dates it reveals are audited, not hidden

- Date: 2026-12-23T02:59:33Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r2 M-b. The weekday together with the day of year (the season regressors, the wrapper's 'day <doy>') fixes the date, and in 2011 to 2016 also the year; the event names in the lookahead often fix it too. Train windows are fixed 180-day blocks (protocol 3.3), so on train worlds a learner can infer the day index and days remaining, which D-0046 keeps from arms. It could learn an end-game (through L12, or v_T < 1) keyed to train-window end dates, which would fire mid-episode in the test windows.

## Options considered

(a) state that the date is observable and audit for date-keyed behaviour; (b) coarsen the calendar (month instead of day of year, event types instead of names): the event lookahead still pins the date on most days and the demand model loses information; (c) randomise world start dates: a protocol change to fixed, non-overlapping windows

## Decision

(a). env_spec 11 item 5 now says the date is observable and that, on train worlds, it reveals the window's day index and days remaining. The end-game gain available is bounded by L12 (and by v_T at sensitivity values). Two checks: T2.9 measures the end-game gain of scripted stock-up and run-down policies; T3.9 compares each trained arm's actions on the calendar dates that end train windows (the last 14 days of each train window) with its actions on the same dates in other years and on other dates, in dev and test-window runs, and reports any difference as a finding.

## Why

A manager knows the date and the holidays ahead, and the demand model needs them; hiding them would distort the store. (b) does not close the channel and costs demand information. (c) is the protocol's to decide and changes the window design. The leak's payoff is small and bounded, and an audit can see it.

## How we would know it was wrong

T2.9 finds an end-game gain larger than the dev-seed noise band, or T3.9 finds date-keyed behaviour in a trained arm; then the terminal valuation (L12) must change or the windows must be randomised, by decision and board review.

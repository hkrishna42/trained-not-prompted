# D-0306: T3.7b: whose words hold for each of the 19 gaps in the analysis plan

- Date: 2026-12-27T20:54:13Z
- Actor: lead
- Session: S-0445
- Task: T3.7b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

stats-analyst's list (docs/review_responses/T3.7b-gaps.md, e9eb9bd) names 19 points that the protocol leaves open to whoever writes the confirmatory analysis. 14 of them bear on H1, H2 or H4. No arm has a score on a dev, test or shift world of the study, and nobody read a score for this. prof-or (event 2842), prof-rl (2843), integrity-auditor (2844) and prof-stats (2845) ruled on them, each before reading the others. They agree on the direction of every point and differ in words. The reviewers also named what the list misses. All three whose words had to be joined then read each other and checked the lead's join (events 2851, 2852, 2853). Protocol 12 asks for a decision record for every change of the frozen text. This is that record for all of them.

## Options considered

(a) Take the code's readings under 'For now' as they stand, and leave the protocol silent. (b) For each point the words of the reviewer whose field it is, with another reviewer's sentence where it closes a hole, each join checked by those who ruled. (c) Leave the points open until the analysis code is reviewed, before the first official run, which D-0305 allows.

## Decision

(b). The items W1 to W24, whose words hold for each, the four joined texts in full and who approves what are in docs/review_responses/T3.7b-words.md, which is part of this decision. The main rules. A model named at T4.3 stays on the list whatever happens later, and counts as not supported if it has no test (W2). No attempt counts once an episode is complete, with or without a note, and a note counts only if it cites the latest failed run (W3). No score, comparison or summary of profits is computed before every block it reads is closed by the integrity-auditor (W6). Interval ends are exact, without a grid (W7). A curve that starts at or below zero gets a category of its own (W13). A lead is claimed only if it also holds with the leading arm's own crashed episodes scored at its lowest result (W20). All arms that call a model play pair by pair (W22). A title that names prompting needs H1 supported; Hari decides on that one by itself (W23). protocol-author writes the items as amendment text; prof-stats, prof-rl, prof-or and integrity-auditor review it in contexts that did not rule. If it has not passed by the end of 28 December 2026 (UTC), it goes to Hari separately, as D-0305 says, and in any case before the first official run.

## Why

Each point is a choice that would otherwise be made by whoever writes the code, or later with results in view. Several readings that came first to hand would have favoured us: dropping a language model that did not finish, choosing between two finished tries, saying nothing when a lead is smaller than what matters, averaging over the training seeds that did not crash, and writing nine times that an advantage did not disappear when it was not there to begin with. The reviewers closed each of them against us or against whichever side leads. (a) would leave these choices in code that the reader does not see. (c) saves nothing, since the code is being written now.

## How we would know it was wrong

A constructed case in T3.7b's tests fits two of these rules or none. Or the frozen analysis code does something that the text does not say. Or one of 7.1's stops fires in a campaign in which nothing went wrong. Or a further point turns up after the first official run: that one is a deviation.

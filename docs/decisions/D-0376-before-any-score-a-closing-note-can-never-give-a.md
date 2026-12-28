# D-0376: Before any score: a closing note can never give a yes, and the days that were played stand in a retry

- Date: 2026-12-28T06:52:08Z
- Actor: lead
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

The cross-check of T2.9b's approved text (events 3561 to 3582) found places where the rules can still be read, or used, so that an outcome changes after a score is known. The main one (event 3566): an episode that ppo did not finish counts against ppo if its own error was the cause, and not if the machine was. The integrity-auditor's closing notes name the cause, a later note can correct an earlier one, and nothing says that a test already computed may not turn from no into yes by such a correction. The second (event 3565): when the operating system ends an arm's process, the whole episode is retried from day 0, so an arm that takes all memory, or a person who ends a run, gets a second draw. The others are smaller: a cause that a later stage can cover up, two printed counts, kept wordings that reviewers asked for, one lean, and one sentence of 4.5 on models that are run again. No official run exists, so no score has been seen.

## Options considered

For the closing notes: (a) leave the text and trust the notes; (b) allow no correction once a score has been read, which would also freeze an honest correction against us; (c) print every outcome, let a test, an interval or a rerun say yes only if it does under every closing note, and let a model that is ahead under any of them bar a directional title (pick, prof-stats, events 3566 and 3618). For the retry: (a) leave it; (b) a memory limit and a rule that a retry with other answers is the arm's own error (integrity-auditor, event 3565): it would refuse honest retries of policy-as-code, whose slow days become fallbacks, and would score a last digit that differs on another machine as an error; (c) the days that were played stand: a retry plays the first attempt's own answers from file and goes on from there (pick, prof-rl, event 3570). Then nobody gains by breaking off, no arm has to be deterministic, and one rule serves every arm.

## Decision

The changes of docs/review_responses/T2.9b-supplement.md, items 1 to 7 and 9, in the protocol, above all 10.3 and 10.4, and in env_spec 5 and 14.5: once a score is read, a closing note can take a yes away and never give one, and it cannot free the title; an arm's programming error stays the cause whatever came after it; the days that were played stand, for a retry and for an episode that a budget stop broke off; the thread variable of the Mac's numerical library is fixed at 1; the counts and wordings that prof-stats and prof-rl asked for; and prof-or's repair of 4.5. Item 8 is D-0372. The text takes effect only when prof-stats, prof-rl, prof-or and the integrity-auditor have confirmed it, each a context that did not write the words, and Hari has approved it, because it touches the test of confirmatory hypotheses (protocol 12). If a review changes the substance of an item, a new decision says so.

## Why

Each change can only take an advantage away from the arm that this lab trains or from an arm's writer, and none needs a number that is not known yet. Closing them now, before the first official run, costs a page. Closing them after a score is known would look like a choice made with the result in view, and would make every finished official run stale, because the protocol is one of the frozen files that each run records.

## How we would know it was wrong

In the campaigns a test is held at no only because an early closing note was plainly mistaken; then the paper says so beside the test. Or a retry's file of played days is lost in more than a few cases, so that the rule protects less than it says; the paper gives the number of such retries for each arm.

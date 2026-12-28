# D-0517: T2.9c round 3, U25 and U26: after a late raise H3 keeps the list of the old cap while H1 and C5.2 keep every prompted model, what the calculation with the old cap holds, what the abstract says of an H1 that is not tested, and a directional title needs H1's test against every model on the list

- Date: 2026-12-28T18:59:25Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0516

## Context

Round 3 of the review of T2.9c (events 4660 and 4661) and the lead's rulings (event 4664). D-0516 took a prompted model that only a late raise kept off the list of H1 and C5.2 too. Both reviewers showed a case in which the abstract would then have said that these policies beat each prompted model tested while a model that was played was ahead. prof-stats also found that 7.1 still took the planned pairs from the second decision. No world of the study exists, no arm has a score and no model has been called.

## Options considered

The list after a late raise: (a) the old cap's list for H3 only, and every prompted model stays for H1 and C5.2 (prof-rl); (b) the old cap's list for all three, with a sentence in the abstract and a condition in 13.4 for a model outside it (prof-stats' first form). The difference where H1 is not tested: (c) in the abstract only if the 95% interval lies wholly on the model's side, and in the results always (prof-stats); (d) in the abstract whatever its sign (prof-rl). The title: (e) H1's test was made against every model on the list, whatever kept one from being made (prof-stats); (f) against at least one (prof-rl).

## Decision

(a), (c) and (e), as the lead has ruled. With (a) goes a sentence beside H1 in the results for each such model, and the same pairs for all. The calculation with the old cap counts everything booked by then, and of the work still to do only that for the arms that T4.3's decision keeps; if the raise came with T4.3's decision or before it, it goes on from the step that T4.3's calculation gives with that cap and leaves out the arms that this step drops. 13.2's sentence says that six pairs no longer fitted into the old budget after what had been spent by then. 7.1 and 7.8 take the pairs of the step on which the tests are made. In (e) an empty list does not meet the condition, which is what (f) was for. 4.2 names 9.6 and 10.4 among the reasons for which a loop ends early. What stays of D-0516: the condition that the raise came with T4.3's decision or before it; U26, the promise of Hari not to lower the API cap once a test score has been computed, until llm-v1 and sft-v1 have ended or are reported as not run, which he can leave out alone; and a sentence of its own in 13.2 for an H1 that is not tested. It completes D-0511, whose choices stay true; its reason that not testing H1 can only take a claim away holds for our claim and not for the opposite test.

## Why

H1 and C5.2 need a lead over every model, so one model more cannot raise their error rate, and taking it off removes a rival. H3 has a k, so there the raise would choose alpha and a comparison. (b) needs two further rules to repair what (a) does not break. (d) would put a secondary result in our favour into the abstract. A rival that was never tested is no answer in our favour, whatever the reason. Leans: against ppo in H1 and sft-small in C5.2; for llm-A-practice in C3.1 and pac-A in C3.2, which are tested at 0.0125 and not at 0.0083 if pac-B is off the list. It is his because it touches H1, H3, H5 and the title.

## How we would know it was wrong

a model that was played is ahead of these policies and neither the abstract nor the title rule reaches it; or a place in the text is found that takes the pairs or the list of a test from another step than 9.6 does; or the sentence of 13.2 is printed where six pairs still fitted the old cap.

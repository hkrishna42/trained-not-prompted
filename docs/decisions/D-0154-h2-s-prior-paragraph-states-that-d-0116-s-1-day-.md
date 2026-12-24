# D-0154: H2's prior paragraph states that D-0116's 1-day lead times tilt the order side towards H*, citing Fadda et al. 2024's lead-time-1 setting; section 1's scope, 13.1 and env_spec L20 state that no world has books showing a lead time above 1 day (prof-advisor G1 r5 M1)

- Date: 2026-12-24T03:35:02Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-advisor G1 r5 M1. Every lead time is now 1 day (D-0116). Protocol H2's prior reads 'open in both directions' and cites Fadda et al. 2024 only as 'a perishable setting with lead time'; related_work's Fadda row (full text read) records lead time 1, shelf life 5 or 7, where base-stock with an age-threshold discount (H*'s source, 4.10) is best of six policies. That is now the nominal store. The RL-side evidence in the paragraph (gym-invmgmt Tables 4 and 5; DeepStock) comes from settings whose lead times related_work does not record: its gym-invmgmt entry gives none, and its DeepStock row says only 'review periods and lead times per SKU'. Nobody in this round read those papers for their lead times. The lead-time family lengthens the true lead time against books that keep 1 day (env_spec 12), and no S9 variant touches P38 (env_spec 4, 12.1), so no world in any campaign has a book lead time other than 1 day.

## Options considered

(a) edit the prior paragraph to state the tilt, with Fadda's setting, and state where the RL evidence's lead times are unknown; add the 1-day book scope to section 1, 13.1's limitations and L20; (b) a written argument that no edit is needed; (c) state gym-invmgmt's and DeepStock's lead times in the paragraph

## Decision

(a). The H2 prior bullet becomes 'open in both directions, tilted towards H* on the order side by the 1-day lead times'. One new bullet: with every lead time at 1 day the order side is close to a perishable newsvendor with carry-over, Fadda et al. 2024's lead-time-1 setting, where H*'s source policy is best of six; related_work does not record the lead times behind gym-invmgmt's or DeepStock's figures, so they are not evidence about a 1-day store; the trained policy's room over H* rests on perishables, pricing and capacity (env_spec L20, L23); both directions remain findings. Section 1's scope and 13.1's limitations add that every book lead time is 1 day and no world's books show a longer one; env_spec L20 says the same, with the pointers (sections 4, 12, 12.1; protocol 3.5, 13.1).

## Why

The tilt follows from the sourced value and from the closest full-text evidence, and a hostile reader would raise it first; it costs two sentences now and an amendment after the freeze. (b) has no argument that survives Fadda's setting. (c) would put facts from papers nobody read for this purpose into a frozen text; leaving them out, and saying so, is what the lab's citation rule asks. The scope sentence keeps the paper from implying that the comparison speaks to multi-day pipelines, which no world here has.

## How we would know it was wrong

A verified reading of gym-invmgmt or DeepStock shows their RL results were obtained at 1-day lead times, in which case the paragraph understates the RL-side evidence for this regime; or the paper describes the comparison as covering stores with multi-day booked lead times.

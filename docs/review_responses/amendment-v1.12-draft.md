# Draft of the sixth amendment: protocol v1.12.0 and env_spec 1.9.0

**Status: second version, not reviewed.** The first got the integrity-auditor's ruling; A6 and the Reason of A10
are changed. Written by protocol-author on 29 December 2026 against protocol v1.11.0 (sha256
`0cadaecae5ddb0ed80837c811f00f5840f6de205453b7c0a1ce103ff50d0fd08`) and env_spec 1.8.0 (sha256
`a379da07a90c3056aab7b77671795e2928762c41d41b0fe2f0e720a26d193504`). Neither document is edited here. The text goes in after the reviews
and Hari's one signature, together with whatever T2.9 may still bring.

**Nothing here changes a hypothesis, a budget, a seed count, a world, a metric or a test.** Four items need a closer look all the same:

- **A10** is more than a limitation. It changes a fixed sentence of the paper that Hari approved (D-0479), and what the texts say of the lean for
  H1 and H2. The correction takes back a caution against ourselves, after the source counts were known. It stands first below.
- **A3** limits what the paper may claim beside H2. Its rules were fixed on 28 December, before any arm had played a world, but after the
  check that led to them had fired (D-0538).
- **A6** narrows a promise. v1.11.0 has the paper print the effects that give `ppo` an advantage in H2; one pooled figure takes their place.
- **A7** says which episodes are not simply made again after an amendment. It belongs in the text before the first model plays.

## How to read an item

`old` quotes the document exactly and `new` replaces it. `docs/ops/merge_day/am_apply.py` applies the blocks. "Hari" says whether protocol 12
asks for his approval, by the measure of events 2937, 4181 and 4184: a rule that leans on a comparison of H1 to H5 is his. The words are mine
where an item does not say otherwise. D-0579, D-0580 and D-0583 have the choices that I made between readings.

| Item | Section | What it settles | Reviewers | Hari |
|---|---|---|---|---|
| A10 | env_spec 5.2, 17 (L4); 11.2 | too strong a price response favours price cuts and counts against price rises; the net has no sign | prof-or, prof-stats | yes |
| A1 | 7.1, 10.4 | a run without an `episodes.jsonl` may have played days, and then it is an attempt | prof-stats, prof-rl, integrity-auditor | yes |
| A2 | 4.2 | after a repaired fault of the lab's own, the decision stands in the place of the note | prof-stats, prof-rl | no |
| A3 | 7.5, 7.6, 10.10, 11.1, 13.1, 13.2 | the two checks beside C2.1 of the deviation D-0538 | prof-stats, prof-or | yes |
| A4 | 7.5 (S14) | the sentence on shorter lives where no product joins the class | prof-stats | no |
| A5 | 4.1 | the reading of an arm at its freeze lists every place that opens a file | prof-stats, prof-rl, integrity-auditor | no |
| A6 | 4.10 | beside H2: one pooled figure for the event and SNAP effects, with its definition, in place of the effects | integrity-auditor (rules on it), prof-stats, prof-or | yes |
| A7 | 12 | an amendment does not by itself draw a model's episode anew | prof-stats, prof-rl | yes |
| A8 | env_spec 17 (L28) | the shelf varies with the seed and grows with the lead time | prof-or, prof-stats | no |
| A9 | headers, changelogs | lines that follow | with the items | no |

## What was known when this was written

No official run exists, so no test or shift result was known for any item, and no compared arm had a score on a dev world. T2.8's sanity
ladder has played the 36 train worlds since event 5098; I have read none of its scores. For A3 the check of env_spec 5.2, runs L and M of
`T2.6e-options.md` and the number of SKUs by source were known. For A6 I have seen no fitted effect, and the figure has not been worked out. For A10 these counts and the price row of the realism report
(R-20261229-143456-038866) were known. For A8 the figures of R-20261228-224022-f85174 were known.

## A10. Which way too strong a price response leans

**Hari: yes.** It changes a fixed sentence under D-0479, and the stated lean of H1 and H2. **Decided by** nobody yet: prof-or found it (T2.10
round 1, finding 1), the lead asked for the words, and the words are mine (D-0580).

**Reason.** Edge-inelastic and wrong-sign SKUs respond to price more strongly than their estimates say. The texts conclude that active pricing is
then worth more than it is. At the same book margin that holds for price cuts and is the reverse for price rises. Arithmetic on assumed
values, static and with stock not limiting, for a margin of 0.45, as a share of the profit at list:

| Price | elasticity 2.22, as simulated | elasticity 1.0, as in M-L1's example |
|---|---|---|
| 0.90 of list | 0.98 | 0.86 |
| 1.10 of list | 0.99 | 1.11 |

These are the two steps off list that the simulator allows in the departments with five or more items (calibration report of
R-20261229-162503-6037e9, section 6.5).
Which part is larger is not known, so the net has no sign. D-0160 refuses a sign for 13.5's margin sentences in the same way. Where a price
above list is not allowed, as in S8, only the part on cuts is left.

**Effect.** No hypothesis, test, decision rule, trigger or figure changes. The elasticity-down levels and S10 stay the checks, whatever the sign. For
H1 and H2 the paper no longer says that this assumption leans towards us; it says that the direction is not known, and why.

**Every place I found.**

| Place | What becomes of it |
|---|---|
| env_spec 5.2, "Which way it leans", a fixed sentence of the paper | A10.1 |
| env_spec 5.2, M-L1 (i) | A10.2 |
| env_spec 17, L4 | A10.3 |
| protocol 11.2, the row on exaggerated elasticity | A10.4 |
| protocol 13.5, the abstract's sentence: "which may favour methods that set prices, our trained policies included" | **stays.** It claims no sign for the net, and a caution should not leave the abstract now without need. If the reviewers want both parts there: "which makes price cuts worth more and price rises worth less than those data suggest; which way this moves our comparisons is not known." |
| env_spec 5.2 (under the table on suspect days), L21; protocol 7.5 (S10), 8.6 | stay: they say that the response is stronger, and nothing on what that is worth |
| old changelog rows and D-0479 | stay, as history |

**Must follow, outside this page:** `analysis/calibration_report.py` prints the old claim in three places (lines 380, 469 and 519 on main), and
`tests/calibration/test_rep_report.py` holds one of them (line 695). After approval calibration-analyst changes them, and the report is made
again in a registered run. The page of T2.10 is corrected in its own review.

```old env_spec A10.1
      estimates say. This raises the value of active pricing, and can favour the arms that price most."
```
```new A10.1
      estimates say. At the same margins, a price cut is then worth more than those estimates say, and a
      price rise is worth less. The first can favour the arms that cut prices most, the second counts
      against arms that would gain from raising them. Which of the two is larger is not known, so we
      cannot say in which direction this moves our comparisons."
```

```old env_spec A10.2
  - This inflates the value of active pricing relative to the evidence. Every arm that prices
    actively can gain from it, the oracle included, so the gap D grows too.
  - The arms that gain most are those that price most actively. If those are the learned policies,
    the bias runs in the direction of H1 and H2.
  - Two things limit it. Wrong-sign SKUs sit at the inelastic edge, which keeps the bias as small as
    the band allows. The protocol's elasticity-down levels (8.1) show what happens if price response
```
```new A10.2
  - At the same book margin this makes a price cut worth more than the evidence says, and a price rise
    worth less. At a margin of 0.45, static and with stock not limiting, 0.90 of list earns 0.98 of the
    profit at list with 2.22 and 0.86 with 1.0; 1.10 of list earns 0.99 with 2.22 and 1.11 with 1.0.
  - So what active pricing is worth, the gap D, and with them H1 and H2 move by a net effect without a
    known sign (D-0580; prof-or T2.10 r1). Up to version 1.8.0 this point claimed that it inflates
    active pricing, in the direction of H1 and H2 if the learned policies price most. That holds for
    price cuts, and where no price above list is allowed.
  - Two things limit it. Wrong-sign SKUs sit at the inelastic edge, which keeps the difference as small as
    the band allows. The protocol's elasticity-down levels (8.1) show what happens if price response
```

```old env_spec A10.3
At the inelastic edge it is stronger than the data say (M-L1 i), which inflates the value of active pricing and favours the arms that price most, in the direction of H1 and H2 if those are the learned policies. The
```
```new A10.3
At the inelastic edge it is stronger than the data say (M-L1 i). At the same margin that makes price cuts worth more than the data say and price rises worth less, so the net effect on active pricing, and on H1 and H2, has no known sign (D-0580). The
```

```old protocol A10.4
| elasticity exaggerated beyond the data, for SKUs clipped at the band's inelastic edge (env_spec 5.2), which favours arms that price most actively |
```
```new A10.4
| elasticity exaggerated beyond the data, for SKUs clipped at the band's inelastic edge (env_spec 5.2), which favours arms that cut prices and counts against arms that raise them, with no known sign for the net (D-0580) |
```

## A1. A run that ended without its record

**Hari: yes.** It settles which episodes of H1, H3 and H5 count. **Decided by** the lead (D-0539, D-0544, D-0545, D-0547) and llm-engineer
(D-0542), after round 1 of T3.5b (events 4929, 4934).

**Reason.** An arm that calls a model plays one episode in a run. If an outage ends it, there is no `episodes.jsonl`, though its call log may
hold 100 answered days. 7.1 says that such a run "played nothing and is no attempt". So the episode could be drawn a second time without a
note. The runner already refuses this, and T3.7f counts in the same way (D-0546); the text has to say it too. A run that ended ok and has lost its
`episodes.jsonl` needs no new words: 10.4's "A run that is set aside" covers it.

**Effect.** It can only refuse a second draw. That concerns the arms that call a model (H1, H3, H5). No sign is claimed. The other arms
repeat their answers, and a further note costs them nothing.

```old protocol A1.1
    - A run that ended without an `episodes.jsonl` played nothing and is no attempt. A run that never
      ended and has none, or whose folder is missing, counts as an attempt at every episode in its
      command.
```
```new A1.1
    - A run without an `episodes.jsonl` counts as an attempt at every episode in its command if it
      never ended, if its folder is missing, or if its folder or the ledger's record of its end shows
      that a day may have been played (D-0539, D-0544, D-0547). Any of these shows it: an
      `episodes.jsonl`, a call log or a file of the days that were played (10.4) among the files on
      record; the trajectory of one of its episodes; `api_calls` above 0. A run that ended and shows
      none of them played nothing and is no attempt.
```

```old protocol A1.2
    - If the file is lost, the latest run before it, not stale, that still has one takes its place,
      and the days after the last one on that file are played anew; if none has, the retry is played
      from day 0. The note says `files=lost`, the integrity-auditor checks that they are, and the
      paper gives the number of such retries for each arm.
```
```new A1.2
    - If the file is lost, the latest run before it, not stale, that still has one takes its place,
      and the days after the last one on that file are played anew; if none has, the retry is played
      from day 0. The note says `files=lost`, the integrity-auditor checks that they are, and the
      paper gives the number of such retries for each arm. For an arm that calls a model, an earlier
      run whose call log is gone is passed over only if a note of run-operator's that cites that run
      says `files=lost`; such a note may stand without a run that it serves. If two files on record
      differ on a day that both have, the retry does not start until the cause is found (D-0539,
      D-0542, D-0544, D-0545).
```

## A2. A repaired fault of the lab's own needs no note

**Hari: no.** It leans on no comparison. **Decided by** test-engineer (D-0560), and by me for what an outage adds (D-0579).

**Reason.** 7.1's note has no cause word for such a fault (`T4.2e-tests.md` at 4bc93143, the author's second doubt). None is needed: by
4.2 the run that the fault ended is no attempt, and its decision has prof-rl's review, which a note has not. What was missing is that the
decision names the run, since the runner learns from there which file to play from. The sentence stands in 4.2 and not in 7.1, because the
rule is one on tuning; official runs stay as they are. T4.2e's tests leave open whether a note is needed as well if an outage broke off the
run that the decision names. They ask for none, and neither do these words.

**Effect.** None on any hypothesis: no run is allowed or refused that 4.2 does not already allow or refuse.

```old protocol A2.1
    their numbers. A loop that had stopped for such crashes goes on.
```
```new A2.1
    their numbers. A loop that had stopped for such crashes goes on. The new run is started with that
    decision, which names the run that it goes on from and says what ended it. This takes the place of
    a note, whose form in 7.1 has no cause for such a fault (D-0560).
```

## A3. Two checks beside C2.1

**Hari: yes.** He approved the content with event 5098 (`T2.6e-deviation.md` at bf5300e4, section 3). What is new for him is the last point
under "Mine" below. **Decided by** the lead on the advice of prof-or and prof-stats (D-0538; events 4918 to 4920).

**Reason.** Section 4 of that page asks for it: T3.7f is to code the checks from the protocol and not from a page. env_spec 5.2's remedy was not
taken, so the worlds keep a static price gain that class H* cannot learn. The checks say how far the paper may go if `ppo` leads.

**Effect.** H2: none on whether it is supported; they can only add a caution to a lead over the heuristic, or say in case 1 that it does not rest
on the drawn elasticities alone. H1, H3, H4, H5: none.

**Mine (D-0579), for prof-stats and prof-or:**
- the page says what the paper says; I made fixed sentences of it, and added "over the heuristic" and a field for the 39;
- the order in the abstract;
- what holds if closing notes disagree. The page names 10.3 and no more. By 10.3 a yes has to hold under every note, so the most cautious case
  counts.

```old protocol A3.1
  - It is secondary and decides nothing.
- **S14: C2.2 without erratic short-life products**
```
```new A3.1
  - It is secondary and decides no test.
  - **Two checks if C2.1 supports `ppo`** (D-0538), fixed before any arm had played a world. They bear on
    what the paper may claim, and never on the worlds or on whether H2 is supported. If C2.1 does not
    support `ppo`, they add no sentence. Both figures are printed whatever they show.
    - *The edge SKUs.* It reads S10's estimate of C2.1 on the edge SKUs and its unadjusted 95% interval
      (7.2, 7.4). The first case that applies gives the sentence that stands beside C2.1; `<n>` is the
      number of edge SKUs:
      1. the lower end of the interval is above zero: "The lead over the heuristic is also found on the
         `<n>` items without a drawn elasticity, and so does not rest on the drawn ones alone."
      2. the estimate is above zero, or no pair is left on these SKUs: "We cannot rule out that the lead
         over the heuristic rests on the items with a drawn elasticity."
      3. otherwise: "No advantage over the heuristic was seen on the `<n>` items without a drawn
         elasticity." This sentence stands in the abstract too (13.2), and 7.6 says what the paper then
         does not say.
    - *The static gain.* If the mean of `SG(w,s)` is at least half of C2.1's estimate, both over the pairs
      that enter C2.1, S13's sentence stands in the abstract too (13.2).
    - Both are read unrounded, with the rules of 5.4, 7.1 and 10.3 for missing pairs. If a block has more
      than one closing note, the last of the three cases that any of them gives holds, and S13's sentence
      stands in the abstract if it would under any.
  - **On the dev pairs** (D-0538). After the pilot's first runs (10.1) a registered analysis of its own, run
    by somebody who tunes no arm, works out `SG` from the worlds' true values and the pilot's `D`. It gives
    the mean, the smallest and the largest, and the number of dev pairs left out for a `D` of 0 or less
    (5.4), and no figure by world, SKU or source. It triggers nothing (10.1).
- **S14: C2.2 without erratic short-life products**
```

```old protocol A3.2
  sentence generalises from these policies to the training procedure (7.2; D-0062, as carried by D-0077).
```
```new A3.2
  sentence generalises from these policies to the training procedure (7.2; D-0062, as carried by D-0077).
  In the third case of S13's check on the edge SKUs (7.5), no sentence says that learned pricing or ordering
  beat the heuristic in general (D-0538).
```

```old protocol A3.3
; the bite check (8.9); the store realism checks of 13.5, from the pilot's own episodes;
```
```new A3.3
; S13 on the dev pairs, made by run-operator or calibration-analyst (7.5); the bite check (8.9); the store realism checks of 13.5, from the pilot's own episodes;
```

```old protocol A3.4
the numbers of pairs beside `T_k` (7.2) and beside the two p-values (7.1). Each has a test
```
```new A3.4
the numbers of pairs beside `T_k` (7.2) and beside the two p-values (7.1); S13's two checks beside C2.1 (7.5). Each has a test
```

```old protocol A3.5
| how the paper is framed if headroom, pricing value or calibrated elasticities are small | fixed rules that read only the dev pilot and the G2 counts (13.5) |
```
```new A3.5
| how the paper is framed if headroom, pricing value or calibrated elasticities are small | fixed rules that read only the dev pilot and the G2 counts (13.5) |
| what the paper says of a lead over the heuristic that may rest on the few items with a drawn elasticity, or on the static price gain | two checks with their sentences, fixed before any arm had played a world (7.5, S13; D-0538) |
```

```old protocol A3.6
    sentence in its place where one to nine SKUs have a drawn elasticity (7.5; D-0372);
```
```new A3.6
    sentence in its place where one to nine SKUs have a drawn elasticity (7.5; D-0372); and, if C2.1
    supports `ppo`, the sentence of the check on the edge SKUs (7.5; D-0538);
```

```old protocol A3.7
  outcome sentences (D-0479). The other rules of 13.5 put no sentence in the abstract.
```
```new A3.7
  outcome sentences (D-0479). The other rules of 13.5 put no sentence in the abstract.
- **If C2.1 supports `ppo`,** S13's two checks (7.5) can each add a sentence. They stand right behind the
  sentence that states the lead over the heuristic, which stays as it is: first the third case's on the
  edge SKUs, then S13's own (D-0538).
```

## A4. S14 where no product joins the class

**Hari: no.** Descriptive; it decides nothing. **Decided by** prof-stats (T3.7e round 2, minor finding, whose words these are) and the lead,
who put it on this page's list (`T3.7e-round2.md`).

**Reason.** If no erratic item's true life falls to five days or less, the fixed sentence says "bring more products" beside two equal numbers.
It has to be settled before T3.7a freezes the file, and not once the number is seen.

**Effect.** None on any hypothesis.

```old protocol A4.1
    `<n>` without shift. For them `pto`'s curve may lie too low, which leans towards the trained
    policy."
```
```new A4.1
    `<n>` without shift. For them `pto`'s curve may lie too low, which leans towards the trained
    policy." If no product joins the class, so that `<n_J>` equals `<n>`, it reads instead: "Shorter lives
    bring no further product into the class on which `pto` missed its standard: it has `<n_J>` of the
    `<N>` product-and-world combinations at the outermost level by their true life, and `<n>` without
    shift. For them `pto`'s curve may lie too low, which leans towards the trained policy." If both are 0,
    the first of these two sentences stands alone. If the class has one to four different items at the
    outermost level, D-0501's words stand in either case.
```

## A5. The reading of an arm lists what it opens

**Hari: no.** It adds a check for every arm alike. **Decided by** the lead (D-0552), after the red team (event 5082).

**Reason.** An arm on constructed stores opened the store files by path and rebuilt the demand. It held neither a world key nor `SeedSequence`,
the two things that 4.1 has the auditor look for. For an arm without model-written code only this reading stands in the way
(env_spec 14.5, "The limit"). An arm may open a file for a good reason, `ppo` its checkpoint for one, and 4.1 says that each list must be empty. So
an accepted place leaves the list, and the paper counts it.

**Effect.** None expected on any hypothesis; it can find an arm that cheats.

```old protocol A5.1
     keys of train and dev worlds stand in files that programs may load (env_spec 13; D-0309);
```
```new A5.1
     keys of train and dev worlds stand in files that programs may load (env_spec 13; D-0309);
   - at each arm's freeze, every place where the arm's files open, read or list a file or a folder, by
     whatever module. A place whose reason the integrity-auditor accepts is recorded with the reason,
     leaves this list and is counted apart (D-0552);
```

## A6. The calendar beside H2

**Hari: yes.** These are words beside H2, and they bear on an advantage of ours. **Decided by** the lead, that one pooled figure takes the place of
the effects (D-0582), and by me for its definition, its weights and the time of the run (D-0583). The integrity-auditor ruled on what stays
closed (event 5180). The place is 4.10; the brief says 4.9.

**Reason.** v1.11.0 has the paper print the event and SNAP effects "as its scale". T2.4 fitted them by department, and neither these nor the
seasonal effects nor the trends are given as numbers, because the fitted parameters are not published (D-0307; event 5180). A reader still needs a
size: it bears on an advantage of ours, so leaving it out would favour us. The paper gives one, over all SKUs and all train worlds together.

**What the figure is.** The mean size of the change that event and SNAP effects make in expected demand, on the days that have one, weighted by the
demand without them. A rise and a fall both count as a change, because an arm that ignores the calendar errs on both. With the net change they
would cancel.

**What it can hide:** the direction; an event and SNAP of opposite sign on one SKU-day, which still cancel; and a few event days with a large
effect among many SNAP days with a small one, since they share one average. Slow items hardly count in it. It is the size of the effects in
the simulator and not that of the advantage in H2, which nobody has measured. The text says the last of these beside the figure.

**When.** 4.8 has the paper say that the prompts are not told how large these effects usually are. A public figure would tell every author. So
the run waits until the last tuned arm is frozen. The definition is fixed now, so waiting leaves nothing to choose.

**Effect.** None on any test. The run comes too late to change an arm.

```old protocol A6.1
  calendar (4.9). The paper says this beside H2, with the event, run-up (if env_spec's E = 3) and SNAP effects T2.4
  fits as its scale. It also says that `pto` sees the dates, but at attempt 0 it starts every episode with an estimate
```
```new A6.1
  calendar (4.9). The paper says this beside H2, and that it is expected to favour `ppo` over H*, since `ppo` sees the
  calendar. It gives one figure (D-0582, D-0583; below): "On training worlds, expected demand at list price on days with
  an event or SNAP purchases lies on average `<x>`% above or below what it would be without these effects. This is the
  size of the effects and not of the advantage that they give." It says that the simulated demand carries event, run-up
  (if env_spec's E = 3) and SNAP effects that T2.4 fitted by department, and that, this figure apart, neither these nor
  the seasonal effects nor the trends are given as numbers, because the fitted parameters are not published (D-0307).
  It also says that `pto` sees the dates, but at attempt 0 it starts every episode with an estimate
```

```old protocol A6.2
- **Orders plan for base-price demand** (prof-or T3.1 r1 m3).
```
```new A6.2
  - **The figure** is `<x> = 100 Σ|m - m⁰| / Σ m⁰`, rounded once, at the end, to a whole number.
    - `m = (1 - π_i) λ_{i,t}` is SKU `i`'s expected demand on day `t` at its list price, from the true values of the
      world as written (env_spec 5.1). `π_i` is 0 without zero inflation.
    - `m⁰ = m exp(-c)`, with `c = Σ_e e_{g,e} event_e(t) + σ_g snap(t)`: the event, run-up and SNAP terms of the SKU's
      department `g` are set to zero, and the level, trend, season and weekday stay. The effects are those of the fit
      from which the worlds were written, and the days those of the world's own calendar.
    - Both sums run over the 36 train worlds, the 50 SKUs and those of the 180 days of the episode on which an event
      column or SNAP is 1 in that world. Each SKU-day so counts by `m⁰`, and nothing else weights a SKU or a world.
    - An analysis run works it out from the frozen worlds and parameter files (7.1), made by somebody who tunes no arm,
      once, and after the last arm that is tuned has been frozen, because 4.8 keeps such sizes from the prompts. Its
      record holds this one number and no other figure of the effects, and none by event, SNAP, state, store, window or
      department stands beside it anywhere. The integrity-auditor sees the record before its first commit.
    - If the integrity-auditor refuses the record, or the run cannot be made, a decision says which, without the number.
      In place of the sentences above from "It gives one figure" to "(D-0307)." this then holds: "It gives no size. It
      says that the simulated demand carries event, run-up (if env_spec's E = 3) and SNAP effects that T2.4 fitted by
      department, and that neither these nor the seasonal effects nor the trends are given as numbers, because the
      fitted parameters are not published (D-0307)."
- **Orders plan for base-price demand** (prof-or T3.1 r1 m3).
```

## A7. What an amendment does to a model's episodes

**Hari: yes.** It settles which episodes of H1, H3 and H5 are drawn again. **Decided by** the lead (D-0547), on prof-rl's question in round 2 of
T3.5b.

**Reason.** Lifting a freeze makes earlier runs stale in the harness, also where the change does not touch them. For an arm whose answers
repeat, a rerun gives the same episode. A model gives another one, so a change of the text during a campaign would be a second draw.

**Effect.** It closes a way to a second draw for the arms that call a model (H1, H3, H5). No sign is claimed.

```old protocol A7.1
  by the change are rerun, and claims made under the old version go stale (check C7).
```
```new A7.1
  by the change are rerun, and claims made under the old version go stale (check C7). An episode of an
  arm that calls a model is made again for this only under a decision that names its run and has the
  board's review. Until then neither its days nor its record is dropped (D-0547).
```

## A8. The shelf varies with the seed (env_spec L28)

**Hari: no.** A limitation in words; no rule of the simulator changes. **Decided by** the lead on prof-or's findings 5 and 6 (`T2.6b-round1.md`;
events 5117, 5118).

**Reason.** L28 announces a report that now exists. On the unshifted train worlds the standard deviation of the ratio over 100 seeds is 0.20, as
the median over SKUs and worlds, and the ratio's own median is 1.07. With six more days of lead time that median is 1.27
(R-20261228-224022-f85174, `metrics.train`). These figures stand here and not in L28, because env_spec says of itself that no number in it is a result.

**Effect.** None on any hypothesis. The words matter beside the lead-time curves of H4, where a longer lead time comes with more shelf.

```old env_spec A8.1
T2.6b reports the spread over seeds of `cap_i / (D_cap x true mean demand at list)` (D-0361) |
```
```new A8.1
So `cap_i / (D_cap x true mean demand at list)` varies over the seeds of one world; T2.6b's run gives by how much (D-0361; R-20261228-224022-f85174). A store with a longer lead time also gets a larger shelf, because the capacity covers the opening position, and that includes the orders under way. A lead-time level therefore moves both |
```

## A9. Lines that follow

**Hari: no.** If an item falls away in review, its row goes with it.

```old protocol A9.1
**Status: v1.11.0, the fifth amendment of the pre-registered v1.6.5 (tag `prereg-v1`); the first four
are v1.7.0, v1.8.0, v1.9.0 and v1.10.0.** Written by
```
```new A9.1
**Status: v1.12.0, the sixth amendment of the pre-registered v1.6.5 (tag `prereg-v1`); the first five
are v1.7.0, v1.8.0, v1.9.0, v1.10.0 and v1.11.0.** Written by
```

```old protocol A9.2
- Reviewed by prof-stats and prof-rl (T1.5), and next by the G1 board, which Hari signs.
```
```new A9.2
- v1.12.0, the sixth amendment (`docs/review_responses/amendment-v1.12-draft.md`; its rows in the
  changelog name the decisions). It closes ways to a second draw of a model's episode, carries the two
  checks of the deviation D-0538 into 7.5, takes back a sign that was claimed for too strong a price
  response (11.2; env_spec 5.2, L4), and corrects words. It changes no hypothesis, no metric, no
  world, no budget and no test. It was written before any official run and before any compared arm had
  a score on a dev, test or shift world.
- Reviewed by prof-stats and prof-rl (T1.5), and next by the G1 board, which Hari signs.
```

```old protocol A9.3
  - from the fifth amendment: the decisions that the v1.11.0 rows below name.
```
```new A9.3
  - from the fifth amendment: the decisions that the v1.11.0 rows below name.
  - from the sixth amendment: the decisions that the v1.12.0 rows below name.
```

```old protocol A9.4
"T2.9a X" is a later point of the same file. v1.10.0 is the fourth (T2.9b's supplement), and v1.11.0
the fifth (T2.9c).
```
```new A9.4
"T2.9a X" is a later point of the same file. v1.10.0 is the fourth (T2.9b's supplement), v1.11.0
the fifth (T2.9c), and v1.12.0 the sixth.
```

```old protocol A9.5

## 0. Notation
```
```new A9.5
| v1.12.0 | 7.1, 10.4 | a run that ended without an `episodes.jsonl` is an attempt if its files or the ledger show that a day may have been played; for a model a lost call log needs a note before it is passed over; two files that differ stop the retry | aud, rl (events 4929, 4934) | D-0539, D-0542, D-0544, D-0545, D-0547 |
| v1.12.0 | 4.2 | after a repaired fault of the lab's own, the decision that names the run stands in the place of a note | T4.2e's tests | D-0560, D-0579 |
| v1.12.0 | 7.5 (S13), 7.6, 10.10 (T3.3a, T3.7f), 11.1, 13.1, 13.2 | if C2.1 supports `ppo`: a sentence from the edge SKUs, and S13's sentence in the abstract if the static gain is at least half of the lead; S13 on the dev pairs, which triggers nothing. Written after the check of env_spec 5.2 had fired and before any arm had played a world | or, stats (events 4918 to 4920); Hari (event 5098) | D-0538, D-0579 |
| v1.12.0 | 7.5 (S14) | the sentence on shorter lives where no product joins the class | stats (T3.7e r2) | D-0501 |
| v1.12.0 | 4.1 (control 3) | the reading of an arm at its freeze lists every place that opens, reads or lists a file | red team (event 5082) | D-0552 |
| v1.12.0 | 4.10 | beside H2 the paper says that the calendar is expected to favour `ppo` over H*, and gives one figure for the event and SNAP effects together, over all SKUs and train worlds, in place of the effects; its definition, when it is made, and what stands there if it cannot be given. The fitted effects, the seasonal ones and the trends are not given, because the fitted parameters are not published (D-0307) | aud (event 5180) | D-0582, D-0583 |
| v1.12.0 | 12 | after an amendment a model's episode is made again only under a reviewed decision that names its run | rl (T3.5b r2) | D-0547 |
| v1.12.0 | 11.2 | elasticity exaggerated beyond the data favours price cuts and counts against price rises, with no known sign for the net. Written after the source counts were known and before any compared arm had a score | or (T2.10 r1) | D-0580 |
| v1.12.0 | header, this changelog | the version, the header's entry and the pointers to it | | D-0579 |

## 0. Notation
```

```old env_spec A9.6
- The fifth amendment (T2.9c; D-0465, D-0479, D-0492): **version 1.8.0**, this version. The
```
```new A9.6
- The fifth amendment (T2.9c; D-0465, D-0479, D-0492): **version 1.8.0**. The
```

```old env_spec A9.7
**Status: frozen at G1, with five amendments.** Version 1.3.6 was frozen with the protocol version
```
```new A9.7
- The sixth amendment (D-0579, D-0580): **version 1.9.0**, this version. A price response that is too
  strong makes price cuts worth more and price rises worth less, so 5.2 and L4 no longer claim a sign
  for the net. For this a fixed sentence of the paper is replaced (5.2), after the source counts were
  known and before any compared arm had a score. L28 says that the shelf varies with the seed and grows
  with the lead time. No rule of the simulator changes. The edits are in
  `docs/review_responses/amendment-v1.12-draft.md`, items A8 and A10.

**Status: frozen at G1, with six amendments.** Version 1.3.6 was frozen with the protocol version
```

```old env_spec A9.8
**Changelog.** Version 1.0 is the G1 round-4 text (commit 4ffc462). Versions 1.1 to 1.8.0 change
```
```new A9.8
**Changelog.** Version 1.0 is the G1 round-4 text (commit 4ffc462). Versions 1.1 to 1.9.0 change
```

```old env_spec A9.9

## 0. How to read the labels
```
```new A9.9
| 1.9.0 | header, this changelog | the lines and rows of the sixth amendment | | D-0579 |
| 1.9.0 | 5.2 (the fixed sentence on the lean, M-L1 i), 17 (L4) | too strong a price response favours price cuts and counts against price rises; the net has no known sign, where the text had claimed one in the direction of H1 and H2 | or (T2.10 r1) | D-0580 |
| 1.9.0 | 17 (L28) | the shelf varies over the seeds of one world, and a longer lead time brings a larger one | or (T2.6b r1; events 5117, 5118) | D-0361, D-0579 |

## 0. How to read the labels
```

## Whose approval

**Hari's: A10, A1, A3, A6 and A7,** with one signature for the page. A10 replaces a sentence that he approved, and takes back a caution
against our own hypotheses. A1 and A7 settle which episodes of a model count or are drawn again. A3 limits
what is said of H2; he has approved its content, and not yet its sentences or the rule for closing notes that disagree. A6 replaces a
promised size that bears on an advantage of ours by one pooled figure. **Not his: A2, A4, A5, A8 and A9.** Nobody who ruled on a point reviews it in the same context.

## For the deviations table (T7.1a)

For all lines: no test or shift result was known, and no compared arm had a dev score. The page is drafted by protocol-author; the event of Hari's
approval is added for A10, A1, A3, A6 and A7. A9 changes no rule.

| Item | Section | Before | Now | Expected effect | Decision |
|---|---|---|---|---|---|
| A10 | env_spec 5.2, L4; 11.2 | too strong a response inflates active pricing, in the direction of H1 and H2 | cuts worth more, rises worth less, the net without a sign | none on a test; the paper states no lean towards us any more. The source counts were known | D-0580 |
| A1 | 7.1, 10.4 | an ended run without an `episodes.jsonl` is no attempt | it is one if a day may have been played | refuses second draws of a model (H1, H3, H5); no sign claimed | D-0539, D-0542, D-0544, D-0545, D-0547 |
| A2 | 4.2 | nothing on the note after a repair | the decision takes its place | none | D-0560, D-0579 |
| A3 | 7.5, 7.6, 13 | S13 beside C2.1 only | two checks with fixed sentences, up to two of them in the abstract | none on a test; limits what is said of a lead in H2 | D-0538, D-0579 |
| A4 | 7.5 | one sentence whatever the numbers | a second one where no product joins the class | none | D-0501 |
| A5 | 4.1 | world keys and `SeedSequence` | file opens too | none expected | D-0552 |
| A6 | 4.10 | the event and SNAP effects printed as a scale | one pooled figure and the direction; the effects are not given | none on a test; the reader of H2 learns less of the size than was promised | D-0582, D-0583 |
| A7 | 12 | runs affected by an amendment are rerun | a model's episode only under a reviewed decision | refuses second draws of a model (H1, H3, H5); no sign claimed | D-0547 |
| A8 | env_spec L28 | a report is announced | what it found, in words | none | D-0579 |

## What else the ledger holds, and why it is not here

Searched: notes, decisions, task changes and handovers after event 4767 for "amendment", "next version", "next change of env_spec" and
"protocol-author", and the decisions from D-0523 to D-0578 by title, the later ones in full where they touch the text.

| Point | Why it stays out |
|---|---|
| 4.2's sentence on the sanity ladder (D-0548) | T2.8's acceptance now says train worlds, as 4.2 does. The half-sentence on its old text is stale and misleads nobody |
| D-0538 itself; D-0535 | rows of the deviations table (T7.1a); A3 has what the text needs |
| D-0547 (2) and (4), D-0573 to D-0575 | the runner refuses more than the text asks; no text allows what it refuses |
| D-0559 | a form of a decision that 9.1 already allows |
| D-0551, D-0578 (9.6), D-0553, D-0557 (4.2), D-0554, D-0576 (4.3, 7.1) | readings that the reviewers of T4.4a, T3.6a and T3.14a judge. If one of them asks for words, they join this page |
| D-0550, D-0567 to D-0572 | the readings of T3.7f, which is still being built; likewise |
| D-0549, D-0562, D-0563, D-0565 | what T3.7e holds back and how it names a group; its round 3 is open |
| D-0555, D-0566 | words for the changed end value (T2.9e). They are needed only if 4.7's gate fires, and then with T2.9's outcome. The protocol has no sentence on the lean that D-0555 withdraws |
| D-0530, D-0532, D-0533, D-0537, D-0556, D-0558, D-0561 | outcomes of rules, counts and conditions for T2.12 and T2.8, not text |
| the rest from D-0523 to D-0577 | the lab's own work: records, reviews, reports |
| events 4882, 5045, 5113, 5129 | text for the paper (T7.1), process, a corrected count, T2.4d |

**Seen, not changed.** For an official run that a fault of the runner or of its command ended, 7.1 has no cause word either, and A2 does not reach it.
There is a way through: the case stops the analysis (stop 1), and a reviewed decision settles it. Nobody has asked for more.

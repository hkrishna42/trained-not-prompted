# Draft of the sixth amendment: protocol v1.12.0 and env_spec 1.9.0

**Status: closed, for Hari's signature.** A block changes now only if a reviewer says that a condition of their own is not met.
The reviews are in the notes of events 5254, 5256, 5258, 5264 (round 1), 5282, 5285 to 5288 (round 2), 5308, 5310 to 5312 (last looks)
and 5327, 5329, 5331, 5332, 5335, 5338 (the closing version),
the answers in `amendment-v1.12-round1.md`, `amendment-v1.12-round2.md` and `amendment-v1.12-round3.md`. The last two sections list the blocks
that changed since version 3 and in the last looks.
Written by protocol-author on 29 December 2026 against protocol v1.11.0 (sha256
`0cadaecae5ddb0ed80837c811f00f5840f6de205453b7c0a1ce103ff50d0fd08`) and env_spec 1.8.0 (sha256
`a379da07a90c3056aab7b77671795e2928762c41d41b0fe2f0e720a26d193504`). Neither document is edited here. The text goes in after the reviews
and Hari's one signature, together with whatever T2.9 may still bring.

**Nothing here changes a hypothesis, a budget, a seed count, a world, a metric or a test.** Six items need a closer look all the same:

- **A10** is more than a limitation. It changes a fixed sentence of the paper that Hari approved (D-0479), and what the texts say of the lean for
  H1 and H2. The correction takes back a caution against ourselves, after the source counts and the price row of the realism report were known.
  It stands first below.
- **A3** limits what the paper may claim beside H2. Its rules were fixed on 28 December, before any arm had played a world, but after the
  check that led to them had fired (D-0538).
- **A6** narrows a promise. v1.11.0 has the paper print the effects that give `ppo` an advantage in H2; one pooled figure takes their place.
- **A7** says what an amendment does to the finished and the broken-off episodes of a model and of policy-as-code, and when none may go in.
- **A11 is a new rule,** and it lets an arm keep an episode that it loses today. v1.11.0 calls an official episode missing if our own bug
  ended its run. A11 lets it go on from its days on file. It holds a choice on whose fault an error is, and it can make a claim of any arm
  easier, `ppo` included. Both stand with the item, and so does what it could be misused for.
- **A8** names, before data, something built into H4's lead-time curves. H4 and its sentences stay as they are.

## How to read an item

`old` quotes the document exactly and `new` replaces it. `docs/ops/merge_day/am_apply.py` applies the blocks. "Hari" says whether protocol 12
asks for his approval, by the measure of events 2937, 4181 and 4184: a rule that leans on a comparison of H1 to H5 is his. The words are mine
where an item does not say otherwise. D-0579, D-0580, D-0583, D-0590 to D-0592, D-0594,
D-0595 and D-0602 have the choices that I made between readings.

| Item | Section | What it settles | Reviewers | Hari |
|---|---|---|---|---|
| A10 | env_spec 5.2, 17 (L4); 11.2 | too strong a price response favours price cuts and counts against price rises; the net has no sign | prof-or, prof-stats | yes |
| A1 | 7.1, 10.4 | a run whose `episodes.jsonl` is gone may have played days, and then it is an attempt; an earlier file that is gone needs a note, for policy-as-code too | prof-stats, prof-rl, integrity-auditor | yes |
| A2 | 4.2 | after a repaired fault of the lab's own, the decision stands in the place of the note, for one run | prof-stats, prof-rl | no |
| A3 | 7.5, 7.6, 10.10, 11.1, 13.1, 13.2 | the two checks beside C2.1 of the deviation D-0538 | prof-stats, prof-or | yes |
| A4 | 7.5 (S14) | the sentence on shorter lives where no product joins the class | prof-stats | no |
| A5 | 4.1 | the reading of an arm at its freeze lists every place that opens a file or starts a process, and what may leave the list | prof-stats, prof-rl, integrity-auditor | no |
| A6 | 4.10 | beside H2: one pooled figure for the event and SNAP effects, with its definition, in place of the effects | integrity-auditor (rules on it), prof-stats, prof-or | yes |
| A7 | 12, 7.1 (stop 10) | an amendment does not by itself draw an episode of a model or of policy-as-code anew, and none goes in while their campaign runs | prof-stats, prof-rl, integrity-auditor | yes |
| A8 | env_spec 17 (L28); 11.2 | the shelf varies with the seed and grows with the lead time, and with it the trained arm's order target | prof-or, prof-stats | yes |
| A11 | 4.2, 7.1, 9.4, 10.4, 10.10, 11.1 | an official run that a fault of the lab's own ended goes on from its days on file | prof-stats, prof-rl, integrity-auditor | yes |
| A9 | headers, changelogs | lines that follow | with the items | no |

## What was known when this was written

No official run exists, so no test or shift result was known for any item, and no compared arm had a score on a dev world. T2.8's sanity
ladder has played the 36 train worlds since event 5098; I have read none of its scores. For A3 the check of env_spec 5.2, runs L and M of
`T2.6e-options.md` and the number of SKUs by source were known. For A6 I have seen no fitted effect, and the figure has not been
worked out. For A10 these counts and the price row of the realism report (R-20261229-143456-038866) were known.
For A8 the figures of R-20261228-224022-f85174 were known.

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

**Reason.** An arm that calls a model plays one episode in a run. The runner opens `episodes.jsonl` before the first day, so a run that breaks
off leaves an empty one and is an attempt. If that file is gone when the harness records the end, 7.1 says that the run played nothing and is no
attempt, though its call log may hold 100 answered days. The episode could then be drawn a second time without a note. (Versions 1 and 2 of this
page said that an outage leaves no such file. That was wrong: the file is missing only if it was removed or lost.) The runner already refuses this,
and T3.7f counts in the same way (D-0546); the text has to say it too. A run that ended ok and has lost its `episodes.jsonl` needs no new words:
10.4's "A run that is set aside" covers it.

Policy-as-code joins A1.2 because 10.4 says of it that a replay "need not come back the same" (D-0590, which changes D-0545 (b) for `pac-A` and
`pac-B`).

**Effect.** It can only refuse a second draw. That concerns the arms that call a model (H1, H3, H5) and policy-as-code (H3). No sign is claimed.
The other arms repeat their answers, and a further note costs them nothing.

**Must follow, outside this page:** `Past.read()` in `experiments/evaluate.py` asks for the note on an earlier lost file only for the arms in
`MODEL_ARMS`, and `Past.__init__` and `Past.kept()` make the same distinction. They have to cover `pac-A` and `pac-B` before the first official
run of either.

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
      none of them is no attempt, unless the integrity-auditor finds in another record, such as a
      session log or the provider's, that a day was played.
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
      paper gives the number of such retries for each arm. For an arm that calls a model and for
      policy-as-code, an earlier run whose call log or file of the days is gone is passed over only
      if a note of run-operator's that cites that run says `files=lost`. That note is filed before
      the retry starts and may stand without a run that it serves; the search below is made for it
      as well. Two files on record are compared on the days that stand in both: those before the
      first day from which this section has the days asked or played anew. If they have different
      answers for one of them, the retry does not start until a decision that the integrity-auditor
      reviews gives the cause and says which file is wrong. A note then says from which day on that
      file counts as lost. If somebody changed it, the point below on a removed or changed file holds
      instead (D-0539, D-0542, D-0544, D-0545, D-0590).
```

## A2. A repaired fault of the lab's own needs no note

**Hari: no.** It leans on no comparison. **Decided by** test-engineer (D-0560), and by me for what an outage adds (D-0579).

**Reason.** 7.1's note has no cause word for such a fault (`T4.2e-tests.md` at 4bc93143, the author's second doubt). None is needed: by
4.2 the run that the fault ended is no attempt, and its decision has prof-rl's review, which a note has not. What was missing is that the
decision names the run, since the runner learns from there which file to play from. The sentence stands in 4.2 and not in 7.1, because the
rule is one on tuning; official runs stay as they are. T4.2e's tests leave open whether a note is needed as well if an outage broke off the
run that the decision names. They ask for none, and neither do these words. A note serves one run, so the decision that takes its place opens one
run too; and what only a note says, that a file is lost, still has to be said in one.

**Effect.** None on any hypothesis. No run is allowed that 4.2 does not already allow, and a second run under the same decision is refused.

**Must follow, outside this page:** the runner of T4.2e refuses a second run under one decision after the first has ended ok. prof-stats found no
test that asks for it.

```old protocol A2.1
    their numbers. A loop that had stopped for such crashes goes on.
```
```new A2.1
    their numbers. A loop that had stopped for such crashes goes on. The new run is started with that
    decision, which names, for each attempt, the run that it goes on from and says what ended it, if
    anything did. This takes the place of the note that would open the new run, whose form in 7.1 has
    no cause for such a fault in a loop (D-0560), and of nothing else: if a file of the earlier run is
    lost or was changed, 10.4 holds as after any other failure, the note that says `files=lost`
    included. The decision opens one run for each attempt that it names. If that run is broken off in
    its turn, 7.1 and 10.4 hold for the next one, with a note; if it ended ok, no further run is made
    under this decision.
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

      Each sentence is followed by "(`<x>`, 95% interval `<lo>` to `<hi>`; secondary, unadjusted, one of
      `<N>` secondary intervals)", in the abstract too, unless no pair is left.
    - *The static gain.* If the mean of `SG(w,s)` is at least half of C2.1's estimate, both over the pairs
      that enter C2.1, S13's sentence stands in the abstract too (13.2).
    - Both are read unrounded, with the rules of 5.4, 7.1 and 10.3 for missing pairs. If a block has more
      than one closing note, the last of the three cases that any of them that binds (10.3) gives holds,
      and S13's sentence stands in the abstract if it would under any of these.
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
- **If C2.1 supports `ppo`,** S13's two checks (7.5) can each add a sentence. They stand behind the
  sentence that states the lead over the heuristic, which stays as it is, and behind those that 7.1 and
  7.6 put directly after it: first the third case on the edge SKUs, then S13 (D-0538).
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
(env_spec 14.5, "The limit"). An arm may open a file for a good reason, `ppo` its checkpoint for one, and 4.1 says that each list must be empty.
So an accepted place leaves the list, and the paper counts it. The reviewers asked when a place may be accepted, by what measure and what the reason
has to say, since a way out of a list that must be empty is a way around the check; and for processes, which env_spec 14.5 already names.

Version 3 let training reach train worlds and the folder of the run only. `ppo`'s trainer also reads its config, the list of fixed inputs and the dev
worlds of its learning curve, which 4.3 orders, so the list could never have been empty (events 5285, 5286, 5288). The trainer also imports the
runner, which opens whatever world file it is given and starts processes. prof-stats' sentence takes the runner, its client and the simulator's
loader off the list (event 5312). A place in the arm's files or its training program that hands them a file, or decides what they open, stays
on it, and so does a place in these three that no review has passed as it stands (event 5329).

**What it cannot find.** The reading goes through the text of the files. A route that shows no opening there is not found (D-0552 says so itself).

**Effect.** None expected on any hypothesis; it can find an arm that cheats.

```old protocol A5.1
     keys of train and dev worlds stand in files that programs may load (env_spec 13; D-0309);
```
```new A5.1
     keys of train and dev worlds stand in files that programs may load (env_spec 13; D-0309);
   - at each arm's freeze, every place where the arm's files, code of the lab that they import included,
     open, read or list a file or a folder, or start a process, by whatever module. A place leaves this
     list only if the integrity-auditor accepts, before the arm is frozen, a written reason that names
     every file the place can reach. In the process in which the arm plays, these can only be the arm's
     own files (env_spec 14.5). In a program that fits or trains it, they can only be the files that its
     registered runs name in their command or config (code, config, the list of fixed inputs of 4.8,
     train worlds, and dev worlds for the evaluator and the learning curve) and the folder of the run;
     the auditor reads those commands and configs too. A place that reaches a test, shift or variant
     world, or a file that 4.8 keeps closed, never leaves the list. What the runner (`evaluate.py` under
     `experiments/`), its client and the loader of the simulator open or start by themselves is not on
     this list: env_spec 14.5 and 14.7 and their own reviews cover it. A place in the files of the arm
     or in its training program that hands them a file, or a name, a setting or a command that decides
     what they open or start, is on it. So is a place in these three themselves that has changed since
     the last review that passed them. Such places as leave it are recorded with the reason and counted
     apart, and the paper gives both counts and the reasons. One that is found after the freeze stays on
     the list (D-0552);
```

## A6. The calendar beside H2

**Hari: yes.** These are words beside H2, and they bear on an advantage of ours. **Decided by** the lead, that one pooled figure takes the place of
the effects (D-0582), and by me for its definition, its weights and the time of the run (D-0583). The integrity-auditor ruled on what stays
closed (event 5180) and cleared the absolute form in principle (event 5247); the record itself still goes there before its first commit.
The place is 4.10; the brief says 4.9.

**Reason.** v1.11.0 has the paper print the event and SNAP effects "as its scale". T2.4 fitted them by department, and neither these nor the
seasonal effects nor the trends are given as numbers, because the fitted parameters are not published (D-0307; event 5180). A reader still needs a
size: it bears on an advantage of ours, so leaving it out would favour us. The paper gives one, over all SKUs and all train worlds together.

**What the figure is.** The mean size of the change that event and SNAP effects make in expected demand, on the days that have one, weighted by the
demand without them. A rise and a fall both count as a change, because an arm that ignores the calendar errs on both. With the net change they
would cancel.

**What it can hide:** the direction; an event and SNAP of opposite sign on one SKU-day, which still cancel; and a few event days with a large
effect among many SNAP days with a small one, since they share one average. Slow items hardly count in it. It is made on train worlds, and H2 is
judged on test worlds, whose effects are fitted to their own stores. It is the size of the effects in the simulator and not that of the advantage
in H2, which nobody has measured. The sentence beside the figure says that it is one average, that the test worlds differ, and that it is no
measure of the advantage.

**When.** 4.8 has the paper say that the prompts are not told how large these effects usually are. A public figure would tell every author. So
the run waits until the last tuned arm of `tier1-v1` and `llm-v1` is frozen. The stretch arms are always frozen after tier-1 results exist (10.1), so
it does not wait for them, and their author does not see it before.
It comes before the first official run on a test or shift world, so that neither the figure nor
a refusal of it is decided with H2 in view. The definition is fixed now, so waiting leaves nothing to choose.

**Effect.** None on any test. The run comes too late to change an arm.

```old protocol A6.1
  calendar (4.9). The paper says this beside H2, with the event, run-up (if env_spec's E = 3) and SNAP effects T2.4
  fits as its scale. It also says that `pto` sees the dates, but at attempt 0 it starts every episode with an estimate
```
```new A6.1
  calendar (4.9). The paper says this beside H2, and that it is expected to favour `ppo` over H*, since `ppo` sees the
  calendar. It gives one figure (D-0582, D-0583; below): "On training worlds, expected demand at list price on days with
  an event, on the days of the run-up to one, or on SNAP days lies on average `<x>`% above or below what it would be
  without these effects. This is one average over all these days, those with an event and those with SNAP purchases only,
  so a single event can lie far from it and move demand by much more. It is the size of the effects and not of the
  advantage that they give. The test worlds carry effects of their own, fitted to their own stores, and we do not give
  their size." The words on the run-up are left out if env_spec's E = 0. It says that the simulated demand carries event,
  run-up (if env_spec's E = 3) and SNAP effects that T2.4 fitted by department, and that, this figure apart, neither these nor
  the seasonal effects nor the trends are given as numbers, because the fitted parameters are not published (D-0307).
  It also says that `pto` sees the dates, but at attempt 0 it starts every episode with an estimate
```

```old protocol A6.2
- **Orders plan for base-price demand** (prof-or T3.1 r1 m3).
```
```new A6.2
  - **The figure** is `<x> = 100 Σ|m - m⁰| / Σ m⁰`, rounded once, at the end, to a whole number, a half up. If that is
    0, the sentence says "less than 1%" in the place of "`<x>`%".
    - `m = (1 - π_i) λ_{i,t}` is SKU `i`'s expected demand on day `t` at its list price, from the true values of the
      world as written (env_spec 5.1). `π_i` is 0 without zero inflation.
    - `m⁰ = m exp(-c)`, with `c = Σ_e e_{g,e} event_e(t) + σ_g snap(t)`: the event, run-up and SNAP terms of the SKU's
      department `g` are set to zero, and the level, trend, season and weekday stay. The effects are those of the fit
      from which the worlds were written, and the days those of the world's own calendar.
    - Both sums run over the 36 train worlds, the 50 SKUs and those of the 180 days of the episode on which an event
      column or SNAP is 1 in that world. Each SKU-day so counts by `m⁰`, and nothing else weights a SKU or a world.
    - An analysis run works it out from the frozen worlds and parameter files (7.1), made by somebody who tunes no arm,
      once, after the last tuned arm of `tier1-v1` and `llm-v1` has been frozen, because 4.8 keeps such sizes from the
      prompts, and before the first official run on a test or shift world (10.1). If it is made later, the paper says so.
      Until every stretch arm is frozen or has been dropped, the record stays in a closed file, and no author of such an
      arm sees it. The record holds
      this one number and no other figure of the effects, and neither the net change nor any figure by event, SNAP,
      state, store, window or department stands beside it anywhere. The integrity-auditor sees the record before its
      first commit.
    - A run that ended without the number is made again once its cause is on record. Once a number exists, another run
      needs a decision that prof-stats reviews, and the paper says so.
    - If the integrity-auditor refuses the record, or the run cannot be made, a decision says which, without the number.
      A refusal may rest only on what the record would tell of single items or of the fitted parameters that stay closed,
      never on the size of the number or on how H2 came out, and the decision names that ground. The integrity-auditor
      also reads the reason as the paper prints it: it must not tell what the refusal keeps back.
      In place of the sentences above from "It gives one figure" to "(D-0307)." this then holds: "It gives no size. One
      pooled figure had been planned (D-0582) and is not given, because `<reason of the decision>`. It says that the
      simulated demand carries event, run-up (if env_spec's E = 3) and SNAP effects that T2.4 fitted by department, and
      that neither these nor the seasonal effects nor the trends are given as numbers, because the fitted parameters are
      not published (D-0307)."
- **Orders plan for base-price demand** (prof-or T3.1 r1 m3).
```

## A7. What an amendment does to the episodes of a model and of policy-as-code

**Hari: yes.** It settles which episodes of H1, H3 and H5 are drawn again. **Decided by** the lead (D-0547, D-0593), on prof-rl's question in round 2
of T3.5b and the reviewers' notes. The words are theirs, joined by me (D-0592, D-0594).

**Reason.** Lifting a freeze makes earlier runs stale in the harness, also where the change does not touch them. For an arm whose answers
repeat, a rerun gives the same episode. A model gives another one, and policy-as-code can (10.4), so a change of the text during a campaign would be
a second draw. Version 2 asked for a decision and left two things open: single episodes could be picked for it once scores were known, and a
finished episode that is left alone could back no claim, because the harness calls its run stale (checks C4 and C7). Now no change goes in while such
a campaign runs or is unread, and one that cannot wait goes in only with a harness that can tell these runs from stale ones.

**The harness.** It does not exist, and only Hari can change it. It is prepared now, and he is asked before the first official run on any test or
shift world (D-0593). That date is 4.5's: after a fault in a reference arm the runs of the models stay only if he had approved such a harness by
then. If he declines or decides later, every episode of a model is drawn a second time after such a fault. And as long as there is no such harness,
no change that cannot wait goes in, and A11 does not reach the runner and the client.

**Mine (D-0592, D-0594):** a change that comes after the arm's episodes were read follows the same rule as one that cannot wait, since the harness
calls the runs stale then too. The measure is read on the days with an answer on file: otherwise the repair of a request that the provider rejects
would have the whole episode made again whose days A11 lets stand. The arm's own files are those of A11 in stop 10 too: with env_spec 14.5's it
would refuse a repair of the wrapper that A11 allows.

**The test of stop 10** is A11's too. It is described in stop 10, and 10.4 points to it. A train world shows nothing of a longer lead time, a price
limit or another regime, so the test also plays a constructed world for each of them (event 5310). It opens no shifted train or dev world, which
8.8 keeps for other runs.

**Effect.** It closes a way to a second draw for the arms that call a model (H1, H3, H5) and for policy-as-code (H3). No sign is claimed.

**Must follow, outside this page:** the runner of T4.2e as it is plays a broken-off episode of a model from day 0 after an amendment. It has to let it
go on from its file, or refuse the run, before the first official run of a model or of policy-as-code.

```old protocol A7.1
  by the change are rerun, and claims made under the old version go stale (check C7).
```
```new A7.1
  by the change are rerun, and claims made under the old version go stale (check C7). For the episodes of
  an arm that calls a model and of policy-as-code this holds in its place (D-0547, D-0593):
  - From the first official run of such an arm until an analysis run has read its episodes after the
    closing note (10.3), no amendment goes in, and no freeze that the arm uses is lifted. An episode that
    was broken off is finished first.
  - If a change cannot wait, or comes later, Hari is asked before it goes in, with the list of every
    finished and every broken-off official run of all these arms that the change reaches, and no
    selection of them. The list says what in the change touches each, and whether any score or profit of
    theirs, or of any arm on the same worlds, had been read.
  - What such an episode played and its record stand. Its run counts as not stale, here and in 7.1, and
    one that was broken off goes on from its file (10.4). This needs a harness, approved by Hari, that
    can tell these runs from stale ones (4.5). Without one the change does not go in. The paper gives, by
    arm, the number of days that stand as a fallback in these episodes and that the change would have
    spared.
  - An episode is made again only if the change alters, on a day with an answer on file, what the arm was
    given, how its answers come about, the calls to a model included, or what its answers did in the
    store, and then every episode that it alters so is. A decision filed before the first new run names
    all runs on the list and says what the list says. prof-stats, prof-rl and the integrity-auditor
    review it and Hari approves it. It makes the earlier runs of these episodes stale, and no others;
    7.1, 10.3, 10.4 and 10.8 then hold for them as after a decision under 10.6. A score is never the reason.
    The paper prints the earlier result beside the new one, as in 4.5.
  - Until that decision neither the days nor the record of such an episode is dropped, and no result that
    reads it is computed.
  - 10.6 and 4.5 stay as they are.
```

```old protocol A7.2
        show another tree for it than the arm's other runs that count;
```
```new A7.2
        show another tree for it than the arm's other runs that count. The second is no stop for an arm
        that calls a model or for policy-as-code if a decision under 12, or under 10.4's point on a fault
        of the lab's own, that Hari has approved names both trees; if the arm's own files, as that point
        has them, are the same in both; and if the checks that that point asks for, made with both trees
        (the test on a train world, and the arm's episodes on dev worlds played from file), find nothing
        that the change altered, on a day with an answer on file, in what the arm was given, in how its
        answers come about, the calls to a model included, or in what its answers did in the store. The
        test plays a train world with both, a model's answers from file, compares the requests to a model
        too, and does the same on a constructed world for each shift family, variant or pricing regime
        that these runs have and a train world has not. The paper lists these runs by tree;
```

## A8. The shelf varies with the seed (env_spec L28)

**Hari: yes,** by the lead's ruling, because the new row of 11.2 bears on how H4 is read. A limitation in words; no rule of the simulator changes.
**Decided by** the lead on prof-or's findings 5 and 6 (`T2.6b-round1.md`; events 5117, 5118). The words of L28 are prof-or's (event 5256), and the
row was prof-stats' suggestion (event 5258).

**Reason.** L28 announces a report that now exists. On the unshifted train worlds the standard deviation of the ratio over 100 seeds is 0.20, as
the median over SKUs and worlds, and the ratio's own median, over SKUs, worlds and seeds, is 1.07. With six more days of lead time that is 1.27
(R-20261228-224022-f85174, `metrics.train`). The run does not count the items whose shelf grows, so "many items" of version 3 is gone
(event 5282). The two medians stand in the row of 11.2 and not in L28, because env_spec says of its numbers: "None is a result."

The order target of the trained arm is a share of capacity, so a larger shelf raises it without anything learned. H*'s target meets the shelf only
as a limit. That is something else than what 11.2 already names, the order targets for a lead time of one day.

**Effect.** None on a test. It is stated before data and without a sign, beside the lead-time curves of H4. Section 1 and the text of H4 stay as
they are.

```old env_spec A8.1
T2.6b reports the spread over seeds of `cap_i / (D_cap x true mean demand at list)` (D-0361) |
```
```new A8.1
Over the seeds of one world `cap_i / (D_cap x true mean demand at list)` varies; the run of T2.6b gives by how much (D-0361; R-20261228-224022-f85174). A longer lead time also brings a larger shelf, because the capacity covers the opening position, and that includes the orders under way: the median of this ratio is higher (protocol 11.2). A lead-time level therefore moves both, and with the shelf the order target of the trained arm, which is a share of it. Whether that helps or hurts the trained arm is not known |
```

```old protocol A8.2
a possible lean towards a decline is stated in S4; `ppo-ref` at +6 (8.8) |
```
```new A8.2
a possible lean towards a decline is stated in S4; `ppo-ref` at +6 (8.8) |
| a lead-time change that comes from the larger shelf: with six more days the median over SKUs, train worlds and seeds of capacity over `D_cap` days of true mean demand rises from 1.07 to 1.27 (env_spec L28; R-20261228-224022-f85174), and the trained arm's order target, a share of capacity, grows with it without anything learned, while H*'s target meets the shelf only as a limit (prof-or, prof-stats on v1.12.0) | stated before data, here and in env_spec L28, with no sign claimed; H4 stays as it is, and its summary counts are given without lead time up too (8.6, D-0161) |
```

## A11. An official run that a fault of the lab's own ended

**Hari: yes.** It is a new rule on which episodes of H1 to H5 count. **Decided by** the lead, that the item is drafted and what it has to hold, on
prof-rl's note (event 5264). The words of version 3 were mine (D-0591); those of the second looks have replaced most of them (D-0594).

**Reason.** 4.2 has a rule for such a fault in tuning and leaves official runs as they are. There 7.1 has no cause word for it, an attempt without its
note is never used, "even where no earlier attempt completed", and no resolving decision may allow what 7.1 forbids. So the episode can only be called
missing. Versions 1 and 2 of this page said that there is a way through; that was wrong. An arm would lose an episode through our bug, and for a
prompted model that means that we drop a rival's episode for a reason that lies with us.

**A choice for Hari: whose fault an error in our wrapper is.** The code around a prompted model (`experiments/arms/llm.py`, and
`src/storegym/text.py`, which writes the observation and reads the reply) is ours. No model wrote it and no attempt may change it. A11 calls an
error there the lab's, for every arm that calls a model and for policy-as-code, as 4.2 does in tuning. The stricter line of version 3 called it the
arm's own programming error: a rival would then lose an episode to our bug, and the paper would have to give beside H1 and H3 how many. For
`heuristic`, `pto` and `ppo` the code is the arm, and an error in it stays theirs.

**What it could be misused for, and what stands against it.**

| Misuse | What stands against it |
|---|---|
| nobody asks, and a rival's episode stays missing | for every official run that did not end ok it is put on record whether such a fault ended it, before any score of its block; every such run goes on |
| an episode that goes badly is stopped or called faulty, to be drawn anew | no day with an answer on file is asked again. Where the record was written before the run was lost its profit is on file, but then all its days are too. A run that ended ok is never touched |
| somebody makes the fault on purpose | the search of the session logs, before the two reviewers agree, looks for who made or changed what was at fault, and when |
| an arm's own error is called the lab's | the place of the error decides, shown by a test with the arm's own files unchanged; both reviewers have to agree |
| the repair makes the runner or a package forgive an arm's error | what is at fault did something else than the texts say; an error that is rightly reported is the arm's |
| another version of a package changes how an arm works out its answers | a package is only put back to the version of the lock file; the repair changes nothing in how answers come about |
| the decision is made with a score in view, another arm's included | it says whether one of any arm on the same worlds had been read; then Hari approves it, and a claim holds only with the episode and without it |
| the fault also touched runs that ended ok, and nobody says so | the paper names them, with what it did there |

**What it does not reach.** The runner, the client, `llm.py` and `text.py` are in the freeze of each model arm (`MODEL_CODE` in
`experiments/evaluate.py`), so a repair there needs the harness of A7. Without it A11 helps only where no frozen file changes: a wrong command, an
installed package, the lab's account.

A repair of `text.py` reaches further. The simulator's freeze is made at T2.12, and D-0265 counts `text.py` in it. Every official run rests on that
freeze, so a repair there lifts it for every arm. The arms whose answers repeat are then made again under section 12, and a model's finished runs
stand only by A7, with the harness. If the block of such an arm is closed by then, stop 11 refuses to have it made again, since it names 10.6 alone.
Whether T2.12 can leave `text.py` out, because every model arm's own freeze holds it, is noted for T2.12 and not decided here.

A run with a wrong command on a sealed world also meets stop 9, because its command does not match its line. That stop is resolved by its own
decision (7.1), so such a case needs both.

**How a repair is checked.** Nothing sealed is opened (D-0595). For a run that ended ok this shows less than playing it again would: a test on a
train world and on constructed ones, and all finished episodes on dev worlds, stand in for it. The hash of a prompt covers the messages alone, so
the request (model, provider and parameters) and what the wrapper made of the reply are held against the log too (events 5310, 5311). An arm
without a prompt stops at the first day that it answers otherwise.

If our wrapper broke while it read a reply, the log has an error in the place of the outcome, so nothing there can be compared, and the repaired
code has to make something of it (D-0602). The decision says what the reply alone shows. It cannot say more: which price counts depends on what the
arm saw on that day, and nobody plays a sealed day to find out (event 5332). The retry is held to the decision, and its own record then stands for
the outcome in every later run. The logged outcome has no price, no order and no text of the notes, and after the last reply on file no next prompt
shows a change in them. So the retry records them for that reply too, and the integrity-auditor checks the record (events 5327, 5329). The record
of a wrong repair binds no later run; otherwise the corrected one would be stopped by it (event 5335).

A retry that this check stopped is an attempt, and without a cause word no later run could cite it. It counts as ended by the same fault, and goes
on under a decision (event 5327). prof-rl and the integrity-auditor review that decision, so that nobody lets their own repair pass (event 5329).

**Days that the fault itself cost** stand as fallbacks. The paper gives their number by arm, so that nobody overlooks what a rival lost to us.

**What the search shows.** The auditor tried it on the logs of this machine, and it can be made. It says "nothing found in the session logs" and not
"nobody did it" (event 5288).

**Effect.** Fewer missing episodes for any arm that such a fault meets (H1 to H5); a finished episode no longer falls under 7.1's condition for own
errors, which can make a claim of any arm easier, `ppo` included. An unfinished one still falls under it. No sign is claimed.

**Must follow, outside this page:** the new cause word in the runner (`KINDS` in `experiments/evaluate.py`, T4.2e) and in the counting code (T3.7f),
each with tests (the whole list is at the end of
`amendment-v1.12-round3.md`): `lab-fault` without a decision is refused; an attempt that it ended counts towards the two failures only if a day is asked again;
7.1's condition for own errors holds for an episode that stays missing with this cause; the comparisons without the episodes completed in this way.
The runner plays finished dev episodes from file in a run of kind `dev`; today it does so only in official and `tune` runs (D-0560).

```old protocol A11.1
    official runs 7.1, 9.4 and 10.4 stay as they are.
```
```new A11.1
    official runs 7.1, 9.4 and 10.4 hold instead, 10.4 with a point of its own on such a fault.
```

```old protocol A11.2
    cites is an episode's second or a later one under 10.4. An episode is written
```
```new A11.2
    cites is an episode's second or a later one under 10.4, and always if the cause is `lab-fault`, a
    fault of the lab's own (10.4). An episode is written
```

```old protocol A11.3
    `served-mismatch`, `budget-stop`, `programming-error`. The first five belong to RETRY 10.4,
```
```new A11.3
    `served-mismatch`, `lab-fault`, `budget-stop`, `programming-error`. The first six belong to RETRY 10.4,
```

```old protocol A11.4
  - a served-model mismatch.
- **What does not count:**
```
```new A11.4
  - a served-model mismatch;
  - in an official run that plays an episode, a fault of the lab's own, under the conditions of the point
    on it below (D-0591).
- **What does not count:**
```

```old protocol A11.5
  - **before the retry starts,** the run-operator records a ledger note (`./h note --task <task>`)
```
```new A11.5
  - **A fault of the lab's own, in an official run that plays an episode** (D-0591, D-0594). It lies in
    the command that started the run; in code, a setting or a file that the run used and that is none of
    the arm's own, installed packages included; or in the lab's account with a provider, also where that
    showed as transport errors. The own files of an arm are those of env_spec 14.5 and the code of the lab
    that they import. For an arm that calls a model and for policy-as-code they are only what a model
    wrote and what an attempt may change (4.2, 9.5, 9.8): the prompt, the call parameters, the playbook,
    the policy file, trained weights. An error in the code of the lab around them is a fault of the lab
    here, as it is in tuning. Code, a setting or a file is at fault only if it did something else than
    this protocol, env_spec or the description of the package says. An error that the runner or a
    package rightly reports of what the arm's files gave it is the arm's. A run that such a fault ended
    is treated like one that a provider outage ended, for every arm alike, if all of this holds:
    - For every official run, of whatever arm, that did not end ok and shows no other cause of this
      section, it is put on record whether such a fault ended it, before any score of its block is
      computed. Every run that such a fault ended goes on; one is left out only as this section says of
      leaving out a retry.
    - A decision names the run, the fault and its repair (for code the commit, and a test that fails
      before it and passes after it, with the arm's own files unchanged). It names every official run, of
      whatever arm, that the fault touched, and says whether any score or profit of any arm on the same
      worlds had been read. prof-rl and the integrity-auditor review it, and both agree that the fault is
      the lab's and that it ended the run. Before the two agree, the integrity-auditor makes the search of
      the session logs that is asked above from the second failure on, and looks there too for who made or
      changed what was at fault, and when.
    - If a score or profit had been read, Hari approves the decision, and every claim that involves the
      arm has to hold with the episode and also with it left out; both results are printed. All such
      episodes of the comparison are left out together, as missing (7.1), and in that result the
      condition of 7.1 for own errors is not applied to them. For 13.4 a model counts as ahead if the
      test that favours it rejects in either of the two. Where the two differ, the paper says, in the
      abstract too where the comparison is there: "Some episodes went on after a fault of our own code,
      set-up or account had ended their run, and a score on the same worlds had been read
      (`<decision>`). With these episodes the result is `<classification>`, and without them it is
      `<other classification>`. We claim only what holds with both." After the closing note of the block
      (10.3) this point opens no run.
    - The note follows, with the cause `lab-fault` and the decision (7.1). The days that were played
      stand, and no day with an answer on file is asked again. If a file is lost or was changed, what this
      section says of that holds. If the record of the provider or `api_calls` shows a reply that is not
      on file, its day is asked again and the failure counts towards the one retry.
    - On every day with an answer on file, in every official run that the decision names, the repair
      changes nothing that the arm was given, nothing in how its answers come about, the calls to a
      model included, and nothing that its answers did in the store. No sealed world is opened to check
      this (D-0595). The retry plays its days from file. For an arm that calls a model it stops, before
      any new call, at the first day on which the prompt's hash, the request as the log has it (model,
      provider and parameters) or what the wrapper made of the reply differs from the log. For every
      other arm, policy-as-code included, it stops, before any new day, at the first day with an answer
      on file on which the arm answers otherwise, and it goes on only after a decision that shows that
      the repair is not the cause and that prof-rl and the integrity-auditor review. A retry that this
      check stopped, for any arm, counts as ended by the same fault. If the repair was the cause, a new
      decision on the repair comes first. The note for the next run cites the stopped retry, with the
      cause `lab-fault` and the decision that lets it go on. For the other runs that the decision on the
      fault names, the test of 7.1 (stop 10) shows that the repair changes nothing of this; for a run
      that ended ok this shows less than playing it again would. If the arm calls a model or is
      policy-as-code, all finished episodes of its frozen version on dev worlds whose calls or days are
      on file (for `llm-A-practice` its practice episodes, each with the playbook that it was played
      with) are also played from file under the repaired code to their last day, in a registered `dev`
      run that is no attempt (4.2), with no new call. If there are none, the decision says so, and that
      the test on a train world stands alone. Every prompt hash, every request, every outcome and every
      record comes out the same, with the request that the repaired client would send held against the
      one in the log, and the run's ID, `cost_usd` and the entries on days and calls from file apart.
      The integrity-auditor checks both tests before the retry starts and reports no score.
    - If the log has an error in the place of the outcome of a reply, because the run ended while the
      reply was read, what the repaired code makes of it follows from env_spec 6 and 14.2 as they stand;
      the prompt and the request of that reply are compared like any other. The decision gives what the
      reply alone shows: whether it can be parsed, its notes and, by SKU, the price and the order that
      it names, or the hash of a file that holds them and that both reviewers read, and the rules that
      the rest follows from. The retry stops if what it makes of the reply contradicts this, and for
      this reply alone its record takes the place of the outcome in the log for every later run of the
      episode (D-0602). For each such reply, and for the last reply on file of every episode that goes
      on, the retry records what the repaired code made of it: the outcome, the prices, the orders and
      the notes. A later retry is held against that record. The record of a retry that stopped because
      the repair was the cause, or because it contradicted the decision, binds no later run; it stays on
      file and the new decision names it. The integrity-auditor checks every such record against
      env_spec 6 and 14.2 before any score of the block is computed, and a reading that does not follow
      from them is named in the paper like a fault that touched a run that ended ok. A package is only
      put back to the version that the lock file names. If the repair changes a file of a freeze, it
      goes in only as section 12 says.

    It does not hold for a run that ended ok, for an error in the arm's own files, which stays a
    programming error (9.4), or for a fault in the simulator or a reference arm (10.6, 4.5).
    `src/storegym/text.py`, which only writes the observation and reads the reply, counts here as the
    wrapper and not as the simulator. The place of the error decides, also where 9.4 would go by the
    process in which it showed. An episode that such a fault ended and that is not completed, also because
    one of these conditions is not met, has the cause `lab-fault` with its decision in the closing note
    (10.3), and 7.1's condition for an arm's own errors holds for it as for a programming error, in
    condition 1 of H4 (section 1) and in 13.4 too. In the point of 7.6 on a rerun that fills in missing
    episodes it does not count among the own errors of an arm. The sentences of 7.1 then name a fault of
    the lab's own.

    The paper names each such fault and its runs by arm, and the runs that ended ok although it touched
    them, with what it did there. It lists the episodes completed in this way, by arm, and for these and
    for the runs that ended ok the number of days that stand as a fallback because of the fault. For each
    confirmatory comparison that has one, and where no score or profit had been read, it gives the
    difference and its 95% interval without them beside the result; this is descriptive and decides
    nothing. Of a search of the session logs, here and above, it says that nothing was found in them, and
    not that nobody did it. They do not show what was done outside the lab's sessions, on a rented machine
    or inside a script, and no hash of them is on record.
  - **before the retry starts,** the run-operator records a ledger note (`./h note --task <task>`)
```

```old protocol A11.6
which failures stops 3 and 4 count,
```
```new A11.6
which failures stops 3 and 4 count, the cause `lab-fault` with its decision, stop 10 where a decision names both trees,
```

```old protocol A11.7
a crash that comes from an error in what an attempt may change always counts (4.2) |
```
```new A11.7
a crash that comes from an error in what an attempt may change always counts (4.2) |
| whether an official episode is lost that a fault of the lab's own ended | no, for any arm, if a decision that prof-rl and the integrity-auditor review shows the fault and its repair: it goes on from its days on file, and no day with an answer is asked again; an error in the arm's own files stays a programming error, and what these are for a model is said there (10.4, 9.4) |
```

```old protocol A11.8
  a language-model arm, as distinct from the model's reply, falls under this bullet too.
```
```new A11.8
  a language-model arm, as distinct from the model's reply, falls under this bullet too, unless 10.4's
  point on a fault of the lab's own holds. In an official run that point goes before this bullet for
  every other arm as well.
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
  changelog name the decisions). It closes ways to a second draw of an episode, lets an official episode
  go on that a fault of the lab's own broke off, carries the two checks of the deviation D-0538 into
  7.5, takes back a sign that was claimed for too strong a price response (11.2; env_spec 5.2, L4), and
  corrects words. It changes no hypothesis, no metric, no world, no budget and no test. It was written
  before any official run and before any compared arm had a score on a dev, test or shift world.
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
| v1.12.0 | 7.1, 10.4 | a run whose `episodes.jsonl` is gone is an attempt if its files, the ledger or another record show that a day may have been played; for a model and for policy-as-code an earlier file that is gone needs a note before it is passed over; two files that differ on a day that stands in both stop the retry until a decision says which is wrong | aud, rl (events 4929, 4934, 5254, 5264) | D-0539, D-0542, D-0544, D-0545, D-0547, D-0590 |
| v1.12.0 | 4.2 | after a repaired fault of the lab's own, the decision that names the run stands in the place of a note, for one run of each attempt; a lost file still needs its note | T4.2e's tests; stats, rl (events 5258, 5264) | D-0560, D-0579 |
| v1.12.0 | 7.5 (S13), 7.6, 10.10 (T3.3a, T3.7f), 11.1, 13.1, 13.2 | if C2.1 supports `ppo`: a sentence from the edge SKUs, and S13's sentence in the abstract if the static gain is at least half of the lead; S13 on the dev pairs, which triggers nothing. Written after the check of env_spec 5.2 had fired and before any arm had played a world | or, stats (events 4918 to 4920); Hari (event 5098) | D-0538, D-0579 |
| v1.12.0 | 7.5 (S14) | the sentence on shorter lives where no product joins the class | stats (T3.7e r2) | D-0501 |
| v1.12.0 | 4.1 (control 3) | the reading of an arm at its freeze lists every place that opens, reads or lists a file or starts a process; what a place may reach to leave the list, by a reason accepted before the freeze | red team (event 5082); aud, rl, stats (events 5254, 5264, 5285, 5286, 5288, 5312, 5329) | D-0552, D-0592 |
| v1.12.0 | 4.10 | beside H2 the paper says that the calendar is expected to favour `ppo` over H*, and gives one figure for the event and SNAP effects together, over all SKUs and train worlds, in place of the effects; its definition, when it is made, and what stands there if it cannot be given. The fitted effects, the seasonal ones and the trends are not given, because the fitted parameters are not published (D-0307) | aud (events 5180, 5247, 5281); or, stats (events 5256, 5258, 5285, 5308) | D-0582, D-0583, D-0592 |
| v1.12.0 | 12, 7.1 (stop 10) | no amendment while a campaign of a model or of policy-as-code runs or is unread; after one, such an episode stands and is made again only if the change altered it, under a decision that Hari approves; stop 10 lets the runs that stand pass under conditions | rl (T3.5b r2); stats, rl, aud (events 5258, 5264, 5285 to 5288, 5310, 5311) | D-0547, D-0592, D-0593, D-0594 |
| v1.12.0 | 4.2, 7.1, 9.4, 10.4, 10.10 (T3.7f), 11.1 | an official run that a fault of the lab's own ended goes on from its days on file, with the cause `lab-fault` and a reviewed decision; until now the episode could only be missing. For a model and policy-as-code the lab's code around them is the lab's. An episode that stays missing in this way falls under 7.1's condition for own errors | rl (event 5264); stats, rl, aud (events 5285 to 5288, 5310 to 5312, 5327, 5329, 5331, 5332, 5335, 5338) | D-0591, D-0594, D-0595, D-0602 |
| v1.12.0 | 11.2 | a longer lead time brings a larger shelf, and with it a larger order target of the trained arm without anything learned | or, stats (events 5256, 5258, 5308) | D-0592 |
| v1.12.0 | 11.2 | elasticity exaggerated beyond the data favours price cuts and counts against price rises, with no known sign for the net. Written after the source counts and the price row of the realism report (R-20261229-143456-038866) were known, and before any compared arm had a score | or (T2.10 r1) | D-0580 |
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
- The sixth amendment (D-0579, D-0580, D-0592): **version 1.9.0**, this version. A price response that is too
  strong makes price cuts worth more and price rises worth less, so 5.2 and L4 no longer claim a sign
  for the net. For this a fixed sentence of the paper is replaced (5.2), after the source counts and the
  price row of the realism report (R-20261229-143456-038866) were known, and before any compared arm had
  a score. L28 says that the shelf varies with the seed and grows with the lead time, and with it the
  trained arm's order target. No rule of the simulator changes. The edits are in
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
| 1.9.0 | 17 (L28) | the shelf varies over the seeds of one world; a longer lead time brings a larger one, and with it a larger order target of the trained arm | or (T2.6b r1; events 5117, 5118, 5256) | D-0361, D-0579 |

## 0. How to read the labels
```

## Whose approval

**Hari's: A10, A1, A3, A6, A7, A8 and A11,** with one signature for the page. A10 replaces a sentence that he approved, and takes back a caution
against our own hypotheses. A1, A7 and A11 settle which episodes count or are drawn again. A3 limits what is said of H2; he has approved its content,
and not yet its sentences or the rule for closing notes that disagree. A6 replaces a promised size that bears on an advantage of ours by one pooled
figure. A8 names something built into H4. With A11 he should know that a repair of `text.py` during the test phase would have every arm's official runs
made again or, for a model, stand only by the harness of A7, unless T2.12 leaves that file out
of the simulator's freeze. **Not his: A2, A4, A5 and A9.** Nobody who ruled on a point reviews it in the same context.

## For the deviations table (T7.1a)

For all lines: no test or shift result was known, and no compared arm had a dev score. The page is drafted by protocol-author; the event of Hari's
approval is added for A10, A1, A3, A6, A7, A8 and A11. A9 changes no rule.

| Item | Section | Before | Now | Expected effect | Decision |
|---|---|---|---|---|---|
| A10 | env_spec 5.2, L4; 11.2 | too strong a response inflates active pricing, in the direction of H1 and H2 | cuts worth more, rises worth less, the net without a sign | none on a test; the paper states no lean towards us any more. Written after the source counts and the price row of the realism report (R-20261229-143456-038866) were known | D-0580 |
| A1 | 7.1, 10.4 | an ended run without an `episodes.jsonl` is no attempt; nothing on an earlier run whose file is gone | it is one if a day may have been played; the earlier run needs a note, and files that differ a decision | refuses second draws of a model (H1, H3, H5) and of policy-as-code (H3); no sign claimed | D-0539, D-0542, D-0544, D-0545, D-0547, D-0590 |
| A2 | 4.2 | nothing on the note after a repair | the decision takes its place, for one run | none | D-0560, D-0579 |
| A3 | 7.5, 7.6, 13 | S13 beside C2.1 only | two checks with fixed sentences, up to two of them in the abstract | none on a test; limits what is said of a lead in H2 | D-0538, D-0579 |
| A4 | 7.5 | one sentence whatever the numbers | a second one where no product joins the class | none | D-0501 |
| A5 | 4.1 | world keys and `SeedSequence` | file opens and processes too, with a measure for what may leave the list | none expected | D-0552, D-0592 |
| A6 | 4.10 | the event and SNAP effects printed as a scale | one pooled figure and the direction; the effects are not given | none on a test; the reader of H2 learns less of the size than was promised | D-0582, D-0583, D-0592 |
| A7 | 12, 7.1 | runs affected by an amendment are rerun | for a model and policy-as-code none goes in during the campaign; else the episode stands, or is made again under a decision that Hari approves | refuses second draws of a model (H1, H3, H5) and of policy-as-code (H3); no sign claimed | D-0547, D-0592, D-0593, D-0594 |
| A8 | env_spec L28; 11.2 | a report is announced | what it found, in words, and that the trained arm's order target grows with the shelf | none on a test; a caution on H4's lead-time curves, no sign claimed | D-0579, D-0592 |
| A11 | 4.2, 7.1, 9.4, 10.4, 11.1 | an official episode that a fault of the lab's own ended is missing; the code around a model counts as the arm's | it goes on from its days on file, under a reviewed decision; that code is the lab's | fewer missing episodes for any arm (H1 to H5); a finished episode no longer falls under 7.1's condition for own errors, which can make a claim of any arm easier, `ppo` included; no sign claimed | D-0591, D-0594, D-0595, D-0602 |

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

**Seen, not changed.**
- Section 1 (H4, "Two things are one-sided") calls the capacity one of 21 days' sales. At a longer lead time that is not quite true where the
  opening position is larger.
  prof-or recommended a clause there; the lead ruled that section 1 stays and that 11.2 has the row (A8.2).
- prof-stats would like the two numbers of days, with an event and with SNAP only, beside A6's figure, and makes it no condition. The
  integrity-auditor would have to clear it. It is not in the text.

## Changed since version 3

For a last look at these blocks only. All others are as in version 3 (0a72e254).

| Block | Who looks | What changed |
|---|---|---|
| A5.1 | integrity-auditor, prof-stats, prof-rl | the auditor's words: what a place may reach, for the arm that plays and for the programs that fit or train it |
| A6.2 | prof-stats, prof-or, integrity-auditor | prof-stats' time (the last tuned arm of `tier1-v1` and `llm-v1`) and closed file for a stretch arm. Mine, after event 5281: the auditor also reads the printed reason of a refusal |
| A7.1 | prof-stats, prof-rl, integrity-auditor | "or of any arm on the same worlds" and "how its answers come about, the calls to a model included" (auditor); the earlier runs become stale (prof-rl). **prof-rl:** 10.8 is added to your sentence, since a closed set is otherwise opened again only by 10.6. Mine: "on a day with an answer on file" (D-0594) |
| A7.2 | prof-stats, prof-rl, integrity-auditor | the conditions of the lead's ruling. Written as "the second is no stop", so that a run without a freeze of its arm is never covered. Mine: "as that point has them", "a model's answers from file" (D-0594) |
| A8.1, A8.2 | prof-or, prof-stats | "many items" is gone; L28 says it in words, the row of 11.2 has the two medians with their run |
| A11.4 | prof-rl, prof-stats | official runs that play an episode only |
| A11.5 | prof-stats, prof-rl, integrity-auditor | written anew from the notes and the rulings. **The check of a repair is not the one of your notes:** the seal lets no run play official days again, so nothing sealed is opened (D-0595). Mine: "What is at fault did" for "It did"; "the sentences there then name a fault of the lab's own", since 7.1's sentences say "its own errors" (D-0594); the exceptions for the run's ID and the entries on file, as 10.4 has them; "or days", for policy-as-code |
| A11.7 | prof-rl, integrity-auditor | a pointer to whose the files are |
| A11.8 | prof-stats, prof-rl, integrity-auditor | new: 9.4's sentence (prof-rl) and its pointer (auditor) |
| A9.5 | with the items | the rows of A5, A6, A7 and A11 |

## Changed in the last looks

Against bd6d3b02, with the answers to 508fda2c. The words are the reviewers' own where nothing else is said, and the lead has ruled how they are
joined. All other blocks are as they were.

| Block | Whose words | What changed |
|---|---|---|
| A5.1 | prof-stats (event 5312) | the runner, its client and the simulator's loader are not on the list |
| A5.1 | integrity-auditor (5329) | what stays on it: a place that hands them a file or decides what they open, and a place in these three that has changed since the last review that passed them |
| A6.2 | prof-or (5308) | the record stays closed until every stretch arm is frozen or has been dropped |
| A7.1 | integrity-auditor (5311) | the paper gives the days that stand as a fallback and that the change would have spared |
| A7.2 | integrity-auditor (5311), prof-rl (5310) | the checks, made with both trees, find nothing that the change altered; what the test plays, the constructed worlds included |
| A8.2 | prof-or (5308) | "over SKUs, train worlds and seeds" |
| A11.5 | prof-rl (5310) | when something is at fault; the practice episodes of `llm-A-practice`; the pointer to stop 10's test; an arm without a model goes on only after a decision |
| A11.5 | integrity-auditor (5311) | what the retry stops at; all finished episodes of the frozen version; every request and every outcome; the number of fallback days that the fault cost |
| A11.5 | prof-stats (5312) | an unfinished episode in H4's condition 1, in 13.4 and in 7.6; what is left out where a score had been read, and what the paper then says; no dev episode on file |
| A11.5 | prof-rl (5327, 5335) and integrity-auditor (5329, 5332, 5338), joined by the lead (D-0602), in the place of a half-sentence of mine (D-0599) | a reply with an error in the place of its outcome: what the decision gives, what the retry is held to and records, that its record stands for the outcome in every later run, and that the record of a wrong repair does not |
| A11.5 | the same | a retry that the check stopped counts as ended by the same fault and goes on under a decision that both review |
| A11.5 | mine | a clearer reference, no new rule: "the decision on the fault", and "shows that the repair changes nothing of this" for "shows it" |
| A9.5 | | events and decisions in five rows |

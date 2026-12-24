# G1 round 5: what changed in the protocol and spec since round 4

The lead wrote this. The G1 package is still `docs/review_packages/G1.md`; this file covers only the
change set since round 4.

## Why there is a round 5

In round 4 the board passed (or revised) protocol v1.5.4 and env_spec at commit 0aebf89. Since then,
lane A and B work began before G1, at Hari's instruction (D-0105). That work turned up design
questions that belong in the pre-registration, so they were settled before the freeze rather than by
amendment after it (D-0112). No official run exists, so nothing needs rerunning.

## The delta

- **Commits:** from 0aebf89 to 69ec3d9.
  - Protocol v1.5.4 (sha256 cec5dff0…) is now **v1.5.9** (sha256 f9691604…).
  - env_spec 1.0 (sha256 2626e621…) is now **1.3.3** (sha256 fdbbaff1…).
  - The diff: `git diff 0aebf89 69ec3d9 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. That is about
    620 lines added and 80 removed.
  - Each document has a changelog in its header, with one row per change.
- **Where each change came from**, as a response file and decisions:

| Source | Response | Decisions | Reviewed by |
|---|---|---|---|
| prof-or's T2.5 review: ranges no study varies, case packs, shelf life by sales rank, 1-day lead times, margin and spoilage checks | `T2.5-round1.md`, `T1.10-round1.md` to `T1.10-round3.md` | D-0113 to D-0118, D-0120 to D-0122, D-0125, D-0127, D-0129, D-0130 | prof-or (T1.10, passed in r3) |
| prof-or's T2.2 review and the sim-engineer's build plan: training and evaluation views, day of year, the oracle's channel, the hindsight demand map, rounding, grid, static check, final observation, event names | `T2.2-spec-round1.md` | D-0134 to D-0139, D-0141 to D-0143 | prof-or, as part of T2.2 r2 to r4 (tests written to it) |
| The practice arm's end-of-episode summary, protocol 9.7, which affects H3 | `G1-pre-r5-9.7.md` | D-0149 | nobody yet |
| Registration of DATA files | `G1-pre-r5-9.7.md`, item 2 | D-0145 | prof-or (T2.2 r3, r4) |
| T2.5's sourcing: the M5 retailer's gross profit rate, and P38 lead time CITED | `T2.5-round2.md` | D-0123, D-0124 | prof-or (T2.5, passed in r2) |

All response files are under `docs/review_responses/`.

## Known weaknesses (look here first)

1. **Only one reviewer has seen most of this.** Most of the delta was reviewed by prof-or alone, in
   task reviews. The protocol 9.7 change (D-0149) has had no review at all. prof-rl and prof-stats
   have seen none of it. These need a fresh read:
   - H3 and 9.7: the practice summary, and "episode e is played with playbook e-1";
   - protocol 8.2: the per-class, per-endpoint envelope labels and closed ranges;
   - the 24 shift worlds added by the lead-time change.
2. **Lead times now default to 1 day for every class** (D-0116). That probably narrows the gap between
   the tuned heuristic and the oracle, which makes the "little headroom" trigger more likely. The
   direction is written in env_spec L20 and L23 as an argument, not a finding.
3. **The margin and spoilage realism checks moved to the pilot,** after the simulator freeze, and
   their only consequence is a fixed sentence in the paper (D-0117, D-0118). prof-or may prefer them
   before G2.
4. **P38 lead time is CITED, from two European chains' data only.** It covers distribution-centre
   items, not US vendor-delivered goods. Its 1 to 7 range stays an assumption (D-0124, D-0130).
5. **The simulator build (T2.3) is under way and may find more spec gaps.** If it does, they come to
   the board before the freeze as a further small delta, not after it.
6. **Licence.** Hari answered Q-020 at seq 701: non-commercial use, code plus pooled ranges, a forum
   link at release. M5 is being downloaded under T2.1. No sales data has been analysed, and T2.4 may
   not start before the freeze.

## Still open for G1, and not part of this delta

These are unchanged since round 4. Each needs Hari:

- T0.7 (Q-011), T0.8 (his acceptance note, then the integrity-auditor's round 2), T0.9;
- his signed acceptance of D-0079 and D-0072;
- Q-021 to Q-026;
- the models for the prompted arms;
- the venue.

The integrity-auditor's r4 items B1 and M2 track the same things.

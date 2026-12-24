<!-- gate:G1 | reviewer: prof-or | verdict: pass | 2026-12-24T05:27:28Z | S-0001 -->
## Evidence checked
- **Read in full:**
  - docs/review_packages/G1.md, its last section. It names commit be73a69: protocol v1.6.5 and env_spec 1.3.6.
  - docs/review_responses/G1-round11-lead.md.
  - docs/review_responses/G1-round10-protocol.md.
  - My round-10 report, docs/reviews/gate-G1__prof-or__r10.md.
  - D-0174, D-0175, D-0176 and D-0178 in full.
- **The diff:** `git diff 2ba498c be73a69 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. numstat: protocol 116 added and 56 removed; env_spec 17 added and 5 removed. I read every hunk:
  - the header and changelog;
  - 4.3: the clip-field wording, the ceiling of 10, the S8 check by cause with both fixed sentences, the shares list, and the "reference, and how it is read" block (source, what dev is, descriptive reading, lean low);
  - the C2.1 clip sentence with `<clip>`;
  - T3.6's freeze clause;
  - 5.1's validity row (`order_qmax_setdowns`);
  - 5.5;
  - 8.6's curve bullet;
  - 9.4's two rows;
  - 10.10's T3.4, T3.6 and T4.5 rows;
  - the 11.2 row, the 13.1 limitation and the section-15 row;
  - env_spec 14.2's two bullets, its header, decision table and changelog.
- **Identity:**
  - `git diff --quiet be73a69 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` exits 0: the working tree equals the commit under review.
  - `git diff --name-only be73a69 HEAD` lists only the package, the round-11 cover note, the session logs, the ledger and status.html.
  - `git diff --name-only 2ba498c be73a69` lists the two documents, TASKS.md, decisions D-0173 to D-0178, review reports and responses, harness/tasks.json, the ledger, and the three T2.3b run folders (R-20261224-050418-95792a, -050448-4b6e06, -050507-7cec84). No file under src/ or tests/ appears, which matches the package's "no code changed".
- **Searches of the protocol at be73a69:**
  - "dev evaluations", "routine", "well above": no hits.
  - "in-distribution": only lines 86 and 1134, both saying dev is *not* in-distribution.
  - Every `dev share` hit after the changelog is in the new reference block or the two C2.1 sentences (1128-1167, 3201).
  - S7's seeds 1000 to 1004 agree across 870, 1129, 1701, 1705 and 2085.
- **Code, for D-0178's claim that the clip counts can be taken from the view:**
  - src/storegym/env.py:277 sets `price_clipped`/`order_clipped` from `idx != req_p` and `q != req_q`, and :292 returns them in `info`.
  - The order action space is `MultiDiscrete([q_max+1]*n)` (env.py:52), and env.py:210 rejects out-of-space actions.
  - So for every array arm, an order above Q_max cannot reach the view, and `order_clips` is the view's flag. The text wrapper (T2.7) is not built yet.
  - tests/sim/test_text_wrapper.py pins only the eight counts as given (167-171), so D-0178 leaves the T2.3b tests standing, as it says.
- **For my new minor:**
  - env_spec 6 lines 832-834 and P07 (line 1671).
  - The protocol's T2.9 row (line 3017).
  - The shift table at protocol line 2134 (s_D up to +1).
  - env_spec line 1142 (capacity is recomputed from the shifted prehistory).
  - `grep -n -i "q_max\|cap" src/storegym/world.py`: there is no load-time check of cap_i against Q_max x pack_i.
- **`./h check`:** 16 PASS, no FAIL. C1: 924 events. C2: 178 decisions. C3: 97 reviews. C4: 50 runs.
- **Not checked:**
  - The sha256 values. The guard blocks hashing, so I relied on git for content identity.
  - The other reviewers' round-11 reports, which I have not read.

## Findings
- [minor] **My round-10 major is resolved.**
  - 4.3's "The source" bullet (1128-1132) names `<dev share>` as the frozen arm on S7's dev pairs: 6 dev worlds, evaluation seeds 1000 to 1004, training seeds 100 to 109, pooled and per seed.
  - The pilot's shares "are never the reference".
  - 8.6, 11.2, 13.1 and section 15 cite the same source.
  - This is like for like: the same checkpoints, normaliser and clip run on dev and on test.
  - With no threshold and a descriptive reading, nothing is left to choose after the data. That closes the forking path.
- [minor] **My round-10 minors are taken up.**
  - S8 is now routed by cause. The observation goes to 10.6 in full, and its fixed sentence now says "every official run was redone". The feature map or the runner goes to the recorded-bug-fix rule, with its own sentence (1115-1129, D-0176).
  - 4.3's wording now matches 13.1 and the C2.1 sentence: "how often a rarely-varied input was clipped", silent inside the clip.
  - The lean of the dev reference is stated (1143-1145), with its direction: it errs towards reporting excess, and favours no arm.
- [minor] **D-0178 answers my T2.3b r3 major 1 and r4 question 2 correctly.**
  - `price_clips` and `order_clips` are env_spec 6's flags for every arm. The set-down is a separate LLM-only count.
  - T4.5 must test equality with `info` and test the set-downs against the parser log (10.10's T4.5 row).
  - This keeps the clip counts comparable across arms, which is what an operations reader needs when comparing H*'s clip rate with an LLM's.
- [minor] **The clip ceiling of 10 does not handicap PPO.**
  - It is a ceiling, not a setting: a tighter clip stays the arm's choice.
  - The value is the common library default for observation normalisers.
  - It acts only on inputs at 10 or more training spreads.
  - So it is not sandbagging, and it removes the route by which tuning could choose a clip that never binds (D-0175's Why).
- [minor] **New, and outside this round's diff: Q_max's non-binding is checked only on train and dev worlds, while the protocol relies on it for every world.**
  - env_spec 6 says "Q_max is only the size of the action space ... the binding limit is the capacity", and P07 says Q_max "must exceed what capacity allows on any day". But T2.9's check (protocol 10.10, line 3017; env_spec 833-834) is scoped to train and dev worlds.
  - Test worlds are other stores. The upward demand-level shifts go to s_D = +1 (protocol 2134), and capacity is recomputed from the shifted prehistory (env_spec 1142, section 8 step 6). So a fast mover with cap_i / pack_i between 32 and 64 at nominal can exceed 64 cases at +1.
  - There Q_max would bind for every arm. For the array arms nothing would record it: `order_clipped` flags only capacity, and H* caps at Q_max by formula. Only the LLM arms' new `order_qmax_setdowns` would show it.
  - The effect is roughly symmetric across arms, so I do not expect it to reorder them. It would, however, put an unrecorded supply cap into the outermost demand-level curve.
  - No protocol text needs to change, because P07's "must" already states the requirement. The cheap fix belongs in the simulator and world-generation briefs before G2: a load-time assertion that ceil(cap_i / pack_i) <= Q_max for every SKU in every world, sealed worlds included. Headroom never exceeds cap_i / pack_i, and cap_i and pack_i are day-0 quantities the agent already sees, so the check reads no outcome and breaks no seal. Failing that, T2.9's check should be widened to world files of every family.
  - I missed this in earlier rounds. It is raised now for the record, and I am not making it a condition.
- [minor] **The changelog's v1.6.4 entry (line 78) still says "read against the dev share".** That is historical text describing v1.6.4 and is correct as such. I note it only so that nobody "fixes" it.
- [minor] **On the brief.**
  - The round-11 cover note lists all five round-10 verdicts as revise and names its own known weaknesses, including the declined training-rollout reference.
  - It says the lead asked for "one decisive change to close the clip-count question". That states a hope for closure, not a verdict, and it does not summarise the change in place of pointing to it.
  - I judged from the diff, the four decisions, env.py and the tests.

## Questions
None is a condition of this verdict. My three round-10 questions are answered in the documents:
- Q1 by 4.3's "The source" bullet.
- Q2 by the S8 bullet's second route: if T2.3d passes, the mapping or the runner governs and its sentence is printed.
- Q3 by the narrower wording at 4.3, 8.6, 11.2, 13.1 and section 15.

For the lead to carry into the T2.9 or world-generation brief, not for G1: will a load-time check that ceil(cap_i / pack_i) <= Q_max hold for every SKU of every world family, test and shift included?

## Verdict
pass. The round-10 change does what I asked, and nothing more than it says:
- the reference share has one named, like-for-like source;
- the reading is descriptive, with no threshold, so no choice is left for analysis time;
- the S8 check routes each cause to the rule that governs it, and its fixed sentences tell the truth about what is redone;
- the clip wording claims only what the count supports.

D-0178 settles the order-clip question I raised under T2.3b in the way that keeps clip counts comparable across arms, and the code already derives them from the view's flags. Nothing in the diff touches the order of events, the costs and their ranges, H*, `pto`, the markdown rule, the oracle's information and its brute-force checks, or censoring parity, which I accepted in earlier rounds. The Q_max scoping gap is real but pre-existing. P07 already requires the property, it is symmetric across arms, and a load-time assertion before G2 closes it without reopening the pre-registration. I would put my name to protocol v1.6.5 and env_spec 1.3.6 at be73a69.

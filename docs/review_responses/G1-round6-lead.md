# G1 round 6: the answers to round 5, and the commit to sign

The lead wrote this. The package is `docs/review_packages/G1.md`; its last section names the commit.

- **Under review:** protocol v1.6.0 (sha256 3579f6de…) and env_spec 1.3.4 (sha256 e59efdb3…), at
  commit 9536045.
- **The round-5 answers:** `docs/review_responses/G1-round5-protocol.md`, finding by finding for
  every reviewer, with decisions D-0152 to D-0158.
- **What changed in the documents since round 5:** `git diff 69ec3d9 9536045 --
  docs/RESEARCH_PROTOCOL.md docs/env_spec.md`.
- **The margin estimate** prof-advisor asked for: the registered run `R-20261224-034930-1bd26a`.
  Read its values from its `result.json`. P30 stays as it is, with the consequence stated (D-0158).
- **For the integrity-auditor:**
  - M5 is answered by D-0151.
  - M6 is answered by a lead ledger note giving the written explanation.
  - B6: `./h check` shows no FAIL, and T2.1 passed your review.
  - M3: the package now names the commit to sign.
  - B1 and M2 still wait on Hari.

## Known weaknesses (look here first)

1. **The protocol-author did not take two of prof-rl's suggestions.**
   - It chose to hold inputs that were constant in training at their training value (D-0152),
     rather than a variance floor or passing them through unnormalised. Its reason: both of those
     leave PPO's response set by initialisation or an epsilon, which is the problem prof-rl raised.
   - It also declined to add "the heuristic without its pipeline term" as a diagnostic, because that
     would be a new arm. If prof-rl wants it, it must be registered before G2.
2. **The dispersion floor is a judgement.** k_min = 0.01 (D-0157) is computational, not measured,
   and it may bind on real items. T2.4 counts how many item-stores it binds, and above 5% it goes to
   Hari before G2.
3. **The margin check will probably print "above the range".** D-0158 states this in advance and
   keeps the band. Moving the band now would tune the assumption to the check meant to test it.
4. **Not settled until PPO exists.** Whether longer shelf lives and S9's case-pack variant fall
   under D-0152 depends on how PPO reads its inputs. T2.6's list and the frozen policies settle it
   before any test run.
5. **One source comparison is still being read.** The literature-scout is recording what the
   replicated paper's practising agent saw between episodes (prof-advisor m4). It is not in this
   round's documents. When it lands, it goes into the paper, not the protocol, unless it changes 9.7.

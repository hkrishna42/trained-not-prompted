<!-- gate:G1 | reviewer: prof-rl | verdict: pass | 2026-12-23T05:20:59Z | S-0001 -->
## Evidence checked
- Package docs/review_packages/G1.md at b0615fe, "Round 3" (lines 140 to 179). It names the commits under review and what changed, lists the three stale D-0096 citations itself, and does not argue for a verdict.
- The response docs/review_responses/G1-round2-protocol.md, prof-rl section (lines 56 to 69), with answers 1 to 3.
- Committed state: `git diff --stat 2d8b7f2 HEAD -- docs/RESEARCH_PROTOCOL.md` and `git diff --stat 9d48d23 HEAD -- docs/env_spec.md` are both empty, and `git status` shows nothing uncommitted under docs/. Protocol header: v1.5.1.
- Protocol at 2d8b7f2:
  - 4.2 lines 584 to 631: the σ̂²_fit fits are of the attempt-0 file "by the hash below"; the new bullet "Attempt 0 is fixed by hash" (lines 608 to 614); and lines 617 to 619 now say the T3.5 pilot scores dev checkpoints and is attempt 0's first evaluation, so the false sentence is gone.
  - 4.3 lines 655 to 667 (the pilot runs once; T3.6's attempt 0 is the same file by hash; a change is attempt 1; the freeze audit checks it) and lines 700 to 704 (a T3.4 rerun needs a prior ledger note naming the commit and the bug; no bare reseed; attempts reported).
  - 10.10 rows for T3.1, T3.5 and T3.6 (lines 2237, 2242 and 2243) carry the hash duties, with prof-rl on T3.5 and T3.6. Register rows 2566, 2567 and 2576.
- Every protocol hunk from b011d10 to 2d8b7f2 (`git diff -U0`, 31 hunks). Outside my sections they are H* (4.10), the header (D-0094), the wording items and the register. I read 4.10 lines 905 to 1012 for parity only: H* reads observation fields through the arm view, with no true parameters and the no-peek test (T3.1); per-SKU values are formulas of observed fields; at most 15 shared θ are tuned in the 30 attempts; and orders are capped at Q_max. That fits the matched budgets of 4.2 and 4.3. Whether H* is a strong enough class is prof-or's question.
- The spec diff b011d10 to 9d48d23 (6 hunks): status-line and citation text, the "Parity" bullet for H*'s static price, and the suspect-run wording. None of them touches 14.7, 16 item 16, the observation (10, 11) or the arm view (14.5), so my B1 closure from round 2 stands.
- Decisions: D-0095 to D-0097 on file, with D-0095 superseding D-0088.
- `./h check`: 15 PASS, no FAIL. `./h run list --kind official`: empty. No simulator, runner or arm code exists yet.

## Findings
- **Round-2 B3 (PPO scored on dev worlds before attempt 0): closed.** All five parts are in the committed text:
  - (i) every arm's attempt-0 file is committed and hashed in a decision before its first scored dev run, which is T3.5 for PPO and the pilot for the heuristic;
  - (ii) T3.5 runs once, with a rerun only under 10.4 and its prior note, and "a poor or puzzling curve is never a reason";
  - (iii) T3.6's attempt 0 is the same file by hash, scored by the pilot's seed-0 run, or by a fresh seed-0 run of the same file if E was doubled, and any change is attempt 1;
  - (iv) the contradicting sentence in 4.2 is replaced;
  - (v) the freeze-time audit checks the hash.

  The σ̂²_fit fits are covered too. The learner's pre-tuning dev look is now one pre-registered, counted evaluation, symmetric with the heuristic's attempt 0 in the pilot.
- **Round-2 minor (T3.4 reruns): closed.** A rerun needs a prior note naming the commit and the bug, bare reseeds are barred, and the attempt count is reported.
- [minor] One consequence of (iii) that the build tasks should know: a bug fix to `agents/ppo/train.py` found after its hash is recorded counts as a tuning attempt, unless it is a simulator bug under 10.6. That is conservative, and in the learner's disfavour, so I ask for no change. The rl-engineer should finish T3.4's cross-check and debugging before recording the hash.
- [minor] The three stale D-0096 citations (spec line 525, protocol lines 977 and 2696) carry accurate content, as the package states. I leave them as they are.
- Carried for the build tasks, not this gate: the loader refusals and guard variables (T2.2), the order-invariance test and `experiments/evaluate.py` (T2.2, T2.8), the cross-check (T3.4), the hash and run-once records (T3.5, T3.6) and the freeze-time audits (T6.0) are text until their code exists. I will hold those tasks to the protocol under D-0081. The harness still does not count `--worlds shift` (Q-023, Hari's). The protocol says so and the audit covers it.

## Questions
None that condition this verdict.

## Verdict
pass. Over three rounds every finding I raised has been closed in committed text, and I checked each against the commit, not the response: the seal keyed on the declared family (round-1 B1), no dev scoring before attempt 0 (B2), the attempt-0 hash and the run-once pilot (round-2 B3), the duty map, the pilot after the freeze and the probe, the retry key, and the cross-check rule. On seeds, tuning parity, leakage, curves, the home-advantage scope and the test seal, protocol v1.5.1 at 2d8b7f2 with the env spec at 9d48d23 is a pre-registration I would put my name to. This verdict covers the arms, budgets, seeds, leakage and learner sections, and the seal. The statistics are prof-stats's, the heuristic class and the store are prof-or's, and the signature is Hari's. The pass applies to these two commits. Any edit to either document before Hari signs voids it (D-0080).

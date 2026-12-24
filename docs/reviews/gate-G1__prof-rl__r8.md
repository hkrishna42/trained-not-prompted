<!-- gate:G1 | reviewer: prof-rl | verdict: revise | 2026-12-24T04:32:09Z | S-0001 -->
## Evidence checked
- Brief: names the package, my r7 report, the round-7 answers and the lead's round-8 cover note. The cover note lists known weaknesses and the round-7 verdicts as facts; it does not argue for a verdict. I judged from the documents.
- Commit identity: `git diff --stat b63b727 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is empty, so the working documents are those at b63b727, the commit the package names. The guard refused `shasum`, so I did not recompute c3723c2e... or 7293afbc...; I verified the commit only.
- Read in full: `git diff 7d5ac99 b63b727 -- docs/RESEARCH_PROTOCOL.md` (header and changelog, H4 lean, 4.3, 7.5 S8, 8.3, 8.6, 10.10 T2.6/T3.4/T3.6, 11.2, 13.1, 13.5). env_spec has no diff in the range.
- D-0167 and D-0168 in full, including options and wrong-ifs. docs/review_responses/G1-round7-protocol.md and G1-round8-lead.md.
- Context read around the diff: protocol 4.3 lines 866-892 (E, the flatness rule on 20 dev checkpoints, the T3.5 pilot), 1036-1046 (library cross-check metric), 7.5 S1-S13 (lines 1744-1840) to check whether any analysis other than shift levels, S8 and S9 changes an input in `C`; none does (S12 re-scores only, S3 runs on P_LLM under the free regime).
- env_spec on capacity: line 966 (cap_i from prehistory mean sales, P39), line 1037 (`capacity` is an observed per-SKU field), line 1133 (the demand-level shift changes capacity).
- `./h check`: C0 to C15 all PASS (855 events, chain intact). `./h run list --kind official`: empty, exit 0. The test seal is intact.
- `uv run pytest -q`: 217 passed, 53 failed, the same 53 as r6 and r7 (254 `ModuleNotFoundError: storegym` in subprocess tests of my un-synced invocation, 12 `No module named 'experiments'` because T2.8's runner is not on main). `ls agents experiments`: neither exists. No PPO code exists, so nothing here can be checked against an implementation yet.

## Findings
- r7 minors, all cleared in the text at b63b727:
  - 8.3, 8.6 and H4 now read T3.6's record of the frozen configuration (4.3, 10.10 T3.6).
  - The hold acts on the feature map's un-normalised outputs; a feature built from `pipeline` reads the unheld value; T3.4's row requires the ordering test.
  - `C_run` is pooled across positions; `<inputs>` beside C2.1 separates all-seed from some-seed members.
  - The normaliser's constants are recorded and printed with the share.
- D-0167 checked. The definition makes the rule and the list agree on `pricing_regime`, and scoping the C2.1 sentences to C2.1's own episodes is right. No other secondary analysis changes an input in `C`, so the three-part definition is complete for the registered design.
- D-0168's scale uses `capacity`, which is an observed field (env_spec 10, line 1037). So the substitution brings in no world parameter the policy cannot see. No leakage.
- [major] **D-0168's substitution is undefined at the dev checkpoints that drive the flatness rule.**
  - `C_run` is defined over "the run's training observations" (4.3), so it exists only at the end of training.
  - 4.3 (line 870) evaluates dev NS at 20 checkpoints. `Δ_flat` reads those checkpoints, and it decides whether `E` doubles and whether the paper says "converged".
  - The protocol does not say which `C_run` and which scale apply at checkpoints 1 to 19. If the substitution applies only at the final checkpoint with the end-of-run `C_run`, two problems follow:
    - the last point of every curve comes from a different evaluator than the 19 before it;
    - at earlier checkpoints, an input not yet moved meets `sqrt(epsilon)` and the clip, which is the artefact D-0168 removes.
  - That can move `Δ_flat` across `δ/2` in either direction, and with it E, the "converged" label and T3.6's attempt-0 dev score.
  - The same question applies to the library cross-check's final NS: T3.4's row requires the hold in both implementations, but it requires the structural scales without naming the library PPO.
  - What resolves it: one clause in 4.3, fixed before T3.5's first run, stating which evaluator applies at checkpoint k. For example, `C_run` and `x_train` taken over training observations up to k, with the normaliser as it stands at k. The clause should also say the same evaluator wraps both implementations in the cross-check.
- [major] **The fix covers inputs that took exactly one value in training, but not inputs that took two values.**
  - Take a deep age bin that held stock on a handful of the training observations. It is outside `C_run`, so it is normalised by its estimated spread. That spread is tiny, so a move at test is divided by it and goes to the clip.
  - That is the same artefact, with the same untrained first-layer weights in practice, inside H2 on deep-stock and event days. It adds nothing to `untrained_input_days`.
  - D-0168's "Why" says option (a) "takes epsilon and the clip out of the response to an untrained input", and 13.1 names only "single inputs, not combinations" as the share's blind spot. A reader would take the share to bound all such artefacts.
  - What resolves it, either of:
    - (i) a pre-registered rule in attempt 0's file that bounds every input's effective spread from below by a multiple of its structural scale, written now with its multiple;
    - (ii) a 4.3 and 13.1 statement that inputs which varied rarely in training are neither scaled nor counted, plus a per-episode count of days on which any normalised input reaches the clip, reported where the share is reported. The clip count measures the artefact directly, whatever its cause.
- [minor] D-0168 and 4.3 say the scale is fixed "never from data", but the scale for a unit count is cap_i, which env_spec 8 step 6 computes from prehistory sales and which the demand-level shift changes (env_spec line 1133). The intended meaning is "never from a spread estimated on training observations; cap_i is read from the world's observed `capacity`". As written, D-0168's own wrong-if ("a scale ... computed from data") fires on the rule it registers. One phrase fixes it.
- [minor] At demand-level shift levels, the scale of an input in `C_run` moves with the shifted capacity, while inputs outside `C_run` keep their training spread. This is acceptable and fixed before data. 8.6 should say it in one clause, so the per-level share is not read as a fixed-unit quantity.
- [minor] The substitution is part of the frozen arm's definition. The paper's method section, not only 4.3 and 13.1, should describe it as part of the policy, so that nobody reads "PPO" as the bare network.
- No finding on the brief.

## Questions
1. At checkpoint k of the flatness curve (4.3, line 870), which `C_run`, which `x_train` and which normaliser state does the evaluator use? Is it the same at the final checkpoint, in the pilot and in T3.6's dev scores?
2. Does the library PPO in the cross-check run behind the same structural-scale substitution as the single-file PPO, so that the TOST compares one evaluator?
3. For an input that took two or more values in training, but on a negligible share of observations, what bounds its effect at test? If nothing does, will a clip-hit count, or an equivalent, be reported beside the untrained-input share?

## Verdict
revise. The round-8 diff clears every one of my r7 minors, and D-0167 is correct and complete for the registered design. But D-0168 adds an evaluation-time substitution keyed to a set, `C_run`, that exists only at the end of training. The protocol's own learning-curve and flatness machinery evaluates 20 dev checkpoints before that, and those checkpoints decide E, the "converged" label and attempt 0's dev score. They need one evaluator, stated before T3.5 runs. Separately, the new rule's stated purpose, keeping epsilon and the clip out of the response to inputs training did not shape, is met only for inputs that took exactly one value. The near-constant case needs either a rule or a disclosure with a direct count. Both majors are fixable with a clause each, before any run, with no forking path. A written answer to Questions 1 to 3 that makes those changes at a named commit would move me to pass. The seal is intact, `./h check` is clean, and no official run exists.

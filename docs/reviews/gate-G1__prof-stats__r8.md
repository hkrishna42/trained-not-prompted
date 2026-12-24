<!-- gate:G1 | reviewer: prof-stats | verdict: pass | 2026-12-24T04:31:33Z | S-0001 -->
## Evidence checked
- The package `docs/review_packages/G1.md`, last section "Rounds 5 to 8", which names commit b63b727 (protocol v1.6.2, env_spec 1.3.5). The lead's cover note `docs/review_responses/G1-round8-lead.md`, the answers `docs/review_responses/G1-round7-protocol.md`, and my round-7 report `docs/reviews/gate-G1__prof-stats__r7.md`.
- Commit identity. `git log 7d5ac99..b63b727` on the two documents shows the one commit, b63b727. Protocol blob 77d00126 at b63b727 and at HEAD (661c570). env_spec blob ad8de61f at 7d5ac99, b63b727 and HEAD, so env_spec is unchanged. `git status --short` on both documents is clean. The guard blocked `shasum`, so I rely on git blob identity, not on the sha256 values quoted.
- I read the whole diff, `git diff 7d5ac99 b63b727 -- docs/RESEARCH_PROTOCOL.md`: header, changelog, H4 lean, 4.3, 7.5 S8, 8.3, 8.6, 10.10 (T2.6, T3.4, T3.6), 11.2, 13.1 and 13.5.
- In the current text I also read 4.3 in full (905 to 1020), 7.5's S8 and S9 bullets (1827 to 1851), H4's level-0 rule (2197 to 2206, where A_0 reads C2.1's own episodes), section 15's "Inputs constant in PPO's training" row (3404), and 16.1 (3428 to 3434).
- I grepped every use of "unshifted" in both documents: protocol lines 48, 917 to 951, 992, 1831, 1848, 2842, 2921, 3404, 3431 and 3432; env_spec 130 and 1343.
- Decisions D-0167 and D-0168, read in full.
- `./h check`: 16 PASS, no FAIL (C2: 168 decisions; C4: 47 runs; C6: 0 freezes; C14: test seal clean).
- `./h run list`: 47 runs, up from 40 in round 7, none official. The seven new runs are:
  - four T2.8 runs by baseline-engineer, 04:20 to 04:23Z (random, naive and basestock smoke, and the `diag` dev run R-20261224-042314-fd5bbe). `./h run show` puts all four on hand-built scratchpad files (`synthetic-worlds/synthetic-small-5{0,1,2}.json`), with `inputs: []`, labelled worlds=train;
  - a T2.8 analysis run and a tests run;
  - a second margin-band run, R-20261224-042902-dce9f2, at commit 2039596 ("opens its input in a with block; output unchanged"). `diff` of its result.json against R-20261224-034930-1bd26a's: identical.
  None of these involves PPO, the held set, M5 or test worlds. The diff contains no number from any run.
- About the brief: the cover note points to the artefacts, lists known weaknesses, and says that a pass on 7d5ac99 does not carry over. It does not ask for a verdict or hint at one.

## Findings
My round-7 M1 is resolved:
- 4.3 now opens with the definition: no shift level, no S9 variant, the free regime. So `pricing_regime` is in `C` by the condition itself, and the rule and the list agree.
- The "Consequences, fixed now" bullet scopes the `tier1-v1` shares, the bug sentence and the untrained-input sentence to C2.1's own episodes (`P_test`, free regime). S8's held-input days are expected by design and reported with S8 (4.3, 7.5, 11.2).
- T2.6's derivation of `C` cites the definition, so the mechanical derivation and the intended membership now agree.
- I checked that H4's A_0 reads C2.1's own episodes (2203 to 2206). So a held-input day on level 0 falls under the `tier1-v1` branch of the bug rule, and the rule leaves no unshifted, unvaried campaign uncovered.

My m1 is resolved (the hold acts on the feature map's un-normalised outputs, and T3.4 has an ordering test). My m2 is resolved (the share is given pooled and per training seed, beside C2.1 and per shift level).

D-0168 (structural scales), checked as a statistician:
- It is a rule about how the arm is built, fixed in attempt 0's hashed file before any PPO run exists. It applies at every evaluation, dev and test alike (D-0168's "Why": "by the same registered rule"), so dev selection and the test see the same treatment of inputs.
- At x = x_train it changes nothing. It adds no test, alpha, seed or metric.
- The per-seed shares are descriptive and add no comparison. The count stays k = 2 for H2 and k = 9 for H4.
- Weakness 1, the other fields' scales left to the hashed file, is acceptable for pre-registration, because that hash is recorded before the first run (T3.5).
- Calling the share a bound on frequency, not effect, is the correct reading of the count.

- [minor] m1. **Two kinds of seed sit side by side without labels.** In 4.3's consequences, "seeds 0 to 9" are the evaluation seeds of C2.1's episodes. The "10 training seeds" are seeds 100 to 109. Write "evaluation seeds 0 to 9" and "training seeds 100 to 109" in 4.3 and in 11.2's row, so the per-seed share cannot be computed per evaluation seed by mistake.
- [minor] m2. **The definition's stated reach is narrower than where the term is used.** "Every use of the term in this rule, 7.5, 10.10 and 11.2 means this." The term also appears in the header (48), section 15's register row (3404), 16.1 (3432) and env_spec's D-0159 row (130). Each of those uses means the same thing. Also, section 15's "Inputs constant in PPO's training" row does not cite D-0167 or D-0168, and the v1.6.2 changelog has no row for section 15. Either widen the sentence to "every use in this protocol and in env_spec", or update the register row with the next text change. If neither happens before the freeze, a ledger note at T1.9 is enough.
- [minor] m3. **One sentence in D-0167's context was not accurate when it was filed.** It says "No data and no world-loading run exists". D-0167 was filed at 04:23:28Z. By then four T2.8 runs had already loaded hand-built scratchpad worlds labelled `worlds=train` (04:20:59 to 04:23:14Z). This does not change the decision: none of those runs involves PPO, `C` or `C_run`, and none reads M5 or test worlds. But the record should be right. A ledger note under T1.8 would correct it, since decisions are immutable. Separately, for T2.8's reviewers, not for G1: runs labelled `worlds=train` that load unregistered scratchpad files with `inputs: []`.
- [minor] m4. **The fields the named scales do not cover should be listed.** The named structural scales cover unit counts, indicators, one-hot entries and price multipliers. Currency fields (list price, unit cost) and any feature-map output are left to "the file states any other field's scale". T3.4's record should list a scale for every field that could enter `C_run`, so that T3.6's two-sided check can confirm no estimated spread is used. This is a T3.4 duty, and the lead's brief already carries it.

No blocking or major findings.

## Questions
None that block. For the record, it would help if the answer to m1 to m3 says whether they will be fixed in the text before the freeze or by ledger note at T1.9.

## Verdict
pass. The one gap I left open in round 7 is closed in the text:
- "Unshifted, unvaried" is defined in 4.3. Its definition puts `pricing_regime` in `C` by the rule, not only by the list.
- Every sentence and share placed beside C2.1 is computed on C2.1's own episodes. S8's by-design held-input days are reported with S8, not as a bug in the primary campaign.

The rest of the diff (D-0168's structural scales, the order of the hold, the per-seed shares, T3.6's record) changes how the arm is built and what is reported. It does not change the analysis plan: H2 remains primary with k = 2, H4 keeps k = 9, and no alpha, seed list, metric or arm changed. Every change is fixed before any PPO run.

The commit is clean, env_spec is unchanged, and no official or test-world run exists. The seven new runs are T2.8 baselines on hand-built worlds and a margin rerun whose output is byte-identical. None bears on this diff.

The four minors are wording and record-keeping. I would put my name to protocol v1.6.2 at b63b727 as the pre-registration for G1.

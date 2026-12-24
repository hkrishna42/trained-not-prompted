<!-- gate:G1 | reviewer: prof-or | verdict: pass | 2026-12-24T04:31:06Z | S-0001 -->
## Evidence checked
- **Read:**
  - docs/review_packages/G1.md, last section (commit b63b727, protocol v1.6.2, env_spec 1.3.5 unchanged);
  - docs/review_responses/G1-round8-lead.md;
  - docs/review_responses/G1-round7-protocol.md in full;
  - my round-7 report, docs/reviews/gate-G1__prof-or__r7.md;
  - D-0167 and D-0168 in full.
- **The diff:** `git diff 7d5ac99 b63b727 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. numstat: protocol 107 added, 40 removed, which matches the package. env_spec shows no change. I read every changed line.
- **Identity:** `git diff --numstat b63b727 HEAD` on both documents is empty (HEAD 661c570), so the working copies are the commit named. The uncommitted files are the ledger, the session logs, status.html, D-0164 to D-0166 and six T2.8 run folders. None of them is a protocol or spec file.
- **`./h check`:** 16 PASS, no FAIL. C1: 855 events, chain intact. C2: 168 decisions. C3: 77 reviews. C4: 47 runs. C6: 0 freezes.
- **Protocol 4.3, read at b63b727** (lines 915 to 1029): the definition, `C`, the hold, `C_run`, the structural scale, the consequences, the share statements and the freeze check.
- **7.5's S8 and S9 bullets** (lines 1826 to 1852).
- **5.1's record:**
  - line 1416: the held-input counts compare the observations with the checkpoint's `C` and `C_run`;
  - line 1424: the outcome field `pricing_regime`;
  - line 746: inside `tier1-v1`, the free-regime runs and the S8 runs are separate runs.
- **The term's other uses:** `grep -n unvaried` finds the defined term in the header (line 48), 4.3, 7.5 (lines 1831 and 1848), 10.10, 11.2, 15 (line 3404) and 16.1 (line 3432).
- **The constrained regime:** `grep -n constrained` finds it only in S8 (and in 5.1, 5.5 and 11.2's description of S8). So no dev evaluation and no S7 run is constrained, and T3.6's "`held_input_days` is 0 on every dev evaluation" holds under the new definition.
- **C2.1's episodes:** P_test is "the 12 test worlds with seeds 0 to 9" (line 228), with training seeds 100 to 109 (line 907). C2.1 is `ppo` against `heuristic` on P_test (lines 280 and 1719). So "C2.1's own episodes" is a set the record can pick out without judgement: arm, world family test, shift and variant null, `pricing_regime` free.
- **env_spec, checked for the S8 argument and the scale argument:**
  - section 3, the order of events. Step 4 caps inventory position after the order at `cap_i`, so on-hand stock and sales never exceed capacity. A unit count divided by capacity therefore moves by at most about 1.
  - section 6, P47 (line 803): under the constrained regime the index is clipped to list, and non-perishables change price weekly.
  - section 10's field table (line 1021): `pricing_regime` is 0 free and 1 constrained, a store-level field.
- **D-0165 (T2.8, uncommitted):** the runner takes `pricing_regime` from the world for 5.1's record. So the filter D-0167 needs will exist in every episode record.
- **Not checked:**
  - The sha256 values. The guard blocks hashing for board members, so I relied on git for content identity.
  - The other reviewers' round-8 reports. I have not read them.
  - The T2.8 runs. They are outside this diff.

## Findings
- [minor] **Round-7 B1 is closed.**
  - 4.3 now defines "unshifted, unvaried" as three conditions: no shift level, no S9 variant and the free regime (line 917).
  - Under that definition the condition fixes P47 at 0, so `pricing_regime` is in `C` by the rule, and the rule and its list agree.
  - S8's held-input days are expected, and are reported with S8 (line 988 and 7.5, line 1832).
  - The `tier1-v1` shares and both fixed sentences read only C2.1's episodes (line 988).
  - D-0167 scopes D-0159's wrong-if to the definition. I checked that the scoping can be applied mechanically from 5.1's record (see Evidence). No analysis-time choice remains.
- [minor] **Round-7 M1 is answered, with registered text (D-0168; 4.3, lines 976 to 987).**
  - An input in `C_run` that moves enters as its end-of-training normalised value plus (x − x_train)/s. The scale s is structural, comes from env_spec 10's units, is never estimated from data, and is in attempt 0's hashed file.
  - Epsilon and the clip are taken out of the response. Because the order step caps stock at capacity, a stock move enters at most about one unit of scale.
  - The frequency-not-effect statement is printed wherever the share is printed (4.3, line 1004; 8.6; 13.1).
  - This is what I asked for.
- [minor] **The cover note's known weakness 1 (other fields' scales are left to attempt 0's file) is acceptable.**
  - The "never from data" clause governs the whole sentence, and the file is hashed before the first run (T3.5).
  - `C_run` needs an input that took exactly one value over training, pooled across positions. The fields left over (`day_of_year`, the season terms, list price and unit cost in currency, shelf life in days) vary in every training run, so in practice they cannot be in `C_run`.
  - A reader loses nothing that matters to the ranking.
- [minor] **Round-7 m1 is closed** (4.3, line 1007; 13.1). The example of new combinations is the one I raised. **Round-7 m2 is closed** (13.5): the text now follows env_spec 5.2's order and names the book elasticity. The unsigned conclusion is unchanged, and it agrees with my round-6 arithmetic.
- [minor] **n1. Line 943, "Only `pipeline` passed through as its own input is held", is narrower than 4.3's own feature rule** (line 928: "An input built only from such fixed fields is fixed").
  - A feature built only from `pipeline`, such as total stock on order, is in `C` and so is held by line 940. Line 943 says it is not.
  - At the G1 values there is no feature map (line 933), and T3.6's two-sided check compares the held set with the rule's `C`, so a mismatch would surface as a recorded bug fix.
  - Better wording: "Only outputs in `C` are held: `pipeline` passed through, or a feature built only from it."
- [minor] **n2. Line 1012, "with the 10 per-seed values", does not say which seeds.** Line 989 has just named evaluation seeds 0 to 9, and line 1003 means the training seeds 100 to 109. Say "the 10 training seeds'" there.
- [minor] **n3. The scope sentence (line 920) lists "this rule, 7.5, 10.10 and 11.2".** The term also appears in the header, in 15 (line 3404) and in 16.1 (line 3432). No other meaning is available, but "every use in this document" would close it.
- [minor] **n4. T2.6's row and 16.1's row derive T2.6's list from env_spec 3, 10, 12 and 12.1.** The regime rule is in env_spec 6 (P47). Section 10's field table carries enough to derive the S8 entry, so this is cosmetic.
- [minor] **No change to the store, the costs, the baselines, the bounds or censoring.**
  - The diff leaves alone the order of events, the cost parameters and their ranges, H*'s and PTO's definitions, the formulas of 4.5, 4.9 and 4.10, the oracle's information and the observation's contents.
  - The structural scale changes how one arm's network receives an input, and only when that input moves at evaluation. It adds information to no arm.
  - So the bound argument and the censoring parity I accepted in earlier rounds still hold.
- [minor] **On the brief.** The package again names b63b727 as "the commit Hari signs ... unless round 8 changes a document", which presumes the outcome before the verdicts. The cover note's "known weaknesses" list points me to places to look; it does not summarise the work in place of the evidence. I judged from the diff, the spec and the decision files.

## Questions
1. (n1) Will the line-943 wording be aligned with line 928 when the documents are next touched, or will T3.4's brief state that every feature-map output in `C`, including a feature built only from `pipeline`, is held? Either answer is enough. Neither blocks this gate, because the two-sided freeze check catches a mismatch.
2. (n2) Which seeds does "the 10 per-seed values" at line 1012 mean? I read it as the training seeds 100 to 109, as at line 1003. A one-line confirmation in the response file is enough.

## Verdict
pass. Round 8's diff closes my round-7 blocking finding. With "unshifted, unvaried" now defined as no shift, no variant and the free regime, `pricing_regime` is in `C` by the rule itself. S8's by-design held-input days stay with S8. Every count and fixed sentence beside C2.1 reads a set of episodes that 5.1's record picks out mechanically, so no reading is left to analysis time. The answer to M1 is the one I asked for. An untrained input's move bypasses epsilon and the clip at a structural, pre-registered scale, which the order step bounds at capacity, and the share is labelled as frequency, not effect. Nothing in the diff touches the store, the costs, the baselines, the oracle's bound or censoring parity. The four new items are wording minors, and the freeze check backstops the one with substance. I would put my name to protocol v1.6.2 with env_spec 1.3.5 at b63b727 on the questions I own.

<!-- task:T1.2 | reviewer: prof-advisor | verdict: revise | 2026-12-23T01:37:15Z | S-0001 -->
## Evidence checked
- `./h task show T1.2`: acceptance text and the evidence string. Ledger notes for T1.2 (the scout's count correction, the lead's ReStock note). No review package exists in docs/review_packages/ for T1.2. The dispatch named the artefacts and asked two direct questions without leaning toward a verdict, so I have no objection to the brief.
- Read in full: docs/related_work.md (528 lines), D-0027, PLAN.md sec. 2 and sec. 10.
- `./h check`: 15/15 PASS, 269 events, chain intact.
- Opened the sources the verdicts rest on (arXiv HTML, 22 Dec 2026):
  - shen2026vendingprograms, 2612.10154v1, Tables IV-V and Sec. VII. Same-model rows in Table IV:
    - gpt-6-astra: live 7,352.24 vs program 7,397.34.
    - Gemini: live 7,211.95 vs program 7,168.45.
    - DeepSeek Pro: live 3,947.65 vs C-best program 2,630.99.
    - Cold Flash rises from 2,374.25 to 4,225.29 or 5,299.75 with a playbook.
    - The Flash row at 5,299.75 includes a second attempt on seed 1.
    - Table V: the Gemini row is a single run on seed 1.
    - No RL arm, no tuned heuristic, no change of business. The authors say the results cover "a known business with day-to-day variation".
  - verma2026retailmerch, 2612.00913v1, Sec. 6.6 and 3.3-3.4:
    - Plans are re-scored "without re-optimising" in four perturbed worlds: elasticity x0.5 and x1.5, demand -20% and +20%.
    - Joint planner 0.604-0.670, engine 0.577-0.619, cadence 0.522-0.572.
    - The planner is a CVaR rollout softmax with no learned policy and no LLM. The perturbations are four points, not a graded sweep.
  - barati2026gyminvmgmt, 2605.11355v1, Sec. 4.3-4.5 and Table 4:
    - RL checkpoints are trained with demand profile randomised at reset, over the same regime types the grid evaluates.
    - DAgger-B scores 95 stationary vs 33 non-stationary. The paper calls this "sensitivity to distribution shift" but does not state DAgger's training regime.
    - Regimes are categorical, not graded. The +- figures are cross-scenario SD.
  - raghuvanshi2026storebench, 2610.10942v2, Sec. 6.3, 7 and Tables 2, 3, 8:
    - Trained model 0.373 vs base 0.136, against a checklist at 0.638. The trained model is below the checklist on all 11 tasks.
    - Six of seven models exceed the 0.764 anchor under Claude Code.
    - No shifted-parameter test. The doc reports all of this correctly.
- Ran my own read-only searches for things an OR reviewer would raise. Abstracts only:
  - DeepStock, arXiv 2603.19621 (v1 Mar 2026, v2 Oct 2026): DRL with base-stock regularisation, fully deployed on Tmall.
  - ORPR, arXiv 2512.19001 (v1 Dec 2025, v2 Jan 2026): OR-labelled pretraining then RL fine-tuning, a JD.com field deployment with a difference-in-differences analysis.
  - Structure-Informed DRL, arXiv 2507.22040: the scout's arXiv query 60 hit this line (5 results), but nothing from it is reported.
  - Besbes and Zeevi, Management Science 61(4):723-739, 2015 (bibliographic record confirmed): revenue loss from a misspecified demand model in dynamic pricing, measured against an oracle.
  - `grep -iE 'besbes|zeevi|DeepStock|ORPR|2512.19001|2603.19621|2507.22040'` over docs/related_work.md, RELATED_WORK_SEED.md and the ledger finds none of them.

## Findings
- [blocking] **RQ2's label contradicts its own text and the source.**
  - The summary table says "Partly done". The section's verdict says "the RQ2 comparison has been made".
  - Shen 2612.10154 answers RQ2 as PLAN sec. 2 words it, in a vending business with pricing:
    - it varies practice against cold agents;
    - it compares the same model live and as a program author, for three authors;
    - it shows the sign depends on the author (Table IV).
  - The residual the doc lists (grocery setting, matched budgets, an RL arm, the shift test) is mostly RQ1 and RQ3 content counted a second time.
  - Answer to the author: yes, "partly done" is too generous for RQ2 as worded.
  - To pass, do one of the following:
    - label RQ2 "done as worded (one vending business, 3 seeds, no RL or tuned-heuristic arm)" and name the narrower residual question explicitly; or
    - keep "partly done" only if the residual is stated as a question Shen does not answer and that could come out either way. Example: do practice and policy-as-code arms close the gap to a trained policy and a tuned heuristic under equal logged tuning budgets?
  - Rewording RQ2 in PLAN.md is a decision for the lead and Hari, not for the scout.
- [blocking] **RQ3's "open as far as I found / the most novel of the four" rests on a search that skipped the most likely venues.**
  - Sec. 6 "Limits" says it plainly: OR journals, SSRN and Semantic Scholar were not searched.
  - About eight arXiv queries touched misspecification or shift (queries 26-30 and 50-52), almost all with 0-1 hits.
  - The classical OR question "how wrong can the model be before it stops paying" is missing entirely. Besbes and Zeevi (MS 2015) is the obvious first citation a hostile OR reviewer would write.
  - Answer to the author: do not call RQ3 open. "Partly done" is the right label now, and Verma Sec. 6.6 is stronger precedent than the doc admits. It performs the same operation our RQ3 plans: re-score frozen arms in perturbed worlds with no re-tuning, and compare their advantage. It does so at four points.
  - To pass:
    - run a logged search of OR venues (Semantic Scholar or Crossref API, or Scholar: MS, M&SOM, OR, EJOR, IJPE, POMS) on misspecification and robustness of learned and heuristic inventory and pricing policies;
    - add a short "conceptual precedents" paragraph, which may include pre-2024 work;
    - restate the RQ3 verdict on that basis.
- [major] **The industrial DRL-for-retail-inventory line is missing from the table and the adjacent list.**
  - DeepStock (Tmall deployment), ORPR (JD.com field deployment) and the Structure-Informed DRL line all fall inside the 2024+ window.
  - They bear on RQ1. "Trained RL against tuned OR" is far more established in inventory than the single gym-invmgmt citation suggests.
  - They also bear on the paper's motivation. PLAN sec. 1 says simulator-to-reality transfer is the risk "we cannot test". Field-deployed, simulator-trained inventory policies exist, and a reviewer will ask what a sim-to-sim study adds over that.
  - These are leads I saw only as abstracts. Read them, table or list them with a "Read" column, and answer that question in writing in sec. 5.
- [major] **The consequences for the paper are not carried through to sec. 5.**
  - PLAN sec. 2 says "questions 2 and 3 are what make it worth reading". PLAN sec. 10 says to reposition around 2 and 3 if scooped.
  - With RQ2 done, the paper rests on RQ3 plus the RL arm of RQ1. Sec. 5 should state that, and should say what the paper is if the RL arm loses: gym-invmgmt puts MSSP-I at 95 against PPO 75, and StoreBench's trained model sits below the checklist.
  - Verma's planner stays ahead at all four perturbed points. Besbes and Zeevi argue misspecification can cost little. Together these are a real prior that no break-even appears inside a modest range. Sec. 5 should flag this for T1.5: the sweep range must be pre-registered wide enough, and "no break-even within range X" must be a reportable outcome.
- [minor] **The gym-invmgmt row says "DAgger 95 to 33 under shift".**
  - It should say the paper calls this distribution shift but does not state DAgger-B's training regime.
  - The RL checkpoints are trained over randomised demand regimes, so the 22-scenario grid is not a train-in-one, test-shifted protocol.
  - The row should also note that the +- figures are cross-scenario SD (your ledger record says so; the doc does not).
- [minor] **The RQ2 summary line says "against the same live model".**
  - That holds for the gpt-6-astra, Gemini and DeepSeek Pro rows.
  - The 40% gap the doc quotes is the cross-model Flash row, and that row includes a second attempt on seed 1. Say which comparison each number is.
- [minor] **No review package was written for T1.2** (lab-review step 2). The known weaknesses had to be found in sec. 6 "Limits".

## Questions
1. State, in one sentence that could come out either way, the RQ2 question that Shen 2612.10154 Tables IV-V do not already answer.
2. After the OR-venue search, list every work that evaluates a frozen learned or heuristic policy across three or more graded levels of a misspecified parameter. Give the table or figure location for each, or show the logged queries that found none.
3. What shift range would make a break-even observable, given that Verma's planner keeps its edge at elasticity x0.5 to x1.5 and demand ±20%? What does the paper say if none appears?
4. Does DeepStock or ORPR report a gap between simulated and field performance? If either does, how does RQ3 position itself against real-world transfer evidence?
5. If ReStock (tqhxBIc3hK) is still unreadable at G1, what is the route? Should it be a `./h question add` to Hari, or a recorded decision to proceed without it?
6. Who changes what they do because of the RQ3 result: a retailer deciding whether to train, or a vendor deciding how accurate a simulator must be? Sec. 5 should say so.

## Verdict
revise. The work is careful and honest. Every row says what was read; abstract-only items are kept out of the verdict evidence; the four sources I checked (Shen, Verma, gym-invmgmt, StoreBench) are reported accurately, number for number; and the warning that the title assumes a win is exactly what I want to see. Two verdicts are not yet plain. RQ2 is labelled "partly done" while the source answers the question as worded, so the label is too generous. RQ3 is described as open and the most novel, but on a search that left out the venues where its precedents would live. Do not upgrade RQ3 to open. Fix the RQ2 label or state its residual question, run and log the OR-venue search, address the industrial DRL deployments, and carry the consequences into sec. 5. Then I expect to pass this.

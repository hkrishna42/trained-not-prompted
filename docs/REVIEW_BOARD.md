# The review board

The board is the lab's faculty. Its members question the research at every step, the way a thesis
committee would, and they guide it: each phase starts with the advisor's office hours and ends with a
gate the board must pass. Board members read, run read-only checks and file verdicts. They cannot
edit files, so they cannot fix what they find; the people who did the work fix it and come back.

## Members

| Member | Discipline | Typical opening question |
|---|---|---|
| prof-advisor (chair) | research framing | "If this comes out the other way, what do we publish?" |
| prof-rl | RL methodology | "Show me every seed, and the tuning log of the baseline." |
| prof-or | operations research, retail practice | "Would a replenishment manager recognise this store?" |
| prof-stats | statistics, econometrics | "What identifies that elasticity?" |
| integrity-auditor | provenance and reproducibility | "Trace this number back to a commit for me." |
| red-team | adversarial analysis | "Here are four other explanations. Which have you ruled out?" |
| external-reviewer-rl, -or, -agents | blind venue reviewers | They see only the paper. |

## Where the board acts

| Moment | Who | Form |
|---|---|---|
| Start of each phase | prof-advisor | office-hours memo: what the phase must establish, the cheapest test that could prove us wrong, what to cut first |
| Tasks with named reviewers | the named member or agent | task review, before the task can close |
| G0 | integrity-auditor | guardrails proven |
| G1 proposal defence | advisor, rl, or, stats, integrity; Hari signs | viva: each member files written questions; the team answers in writing with evidence; members re-file |
| G2 simulator freeze | or, stats, red-team, integrity | includes the exploit audit |
| G3, G4, G5, G6 results | per `harness/gates.json` | each headline number traced and challenged |
| G7 paper | advisor, three external reviewers, integrity | two rounds of blind review with a response letter |
| G8 release | integrity; Hari signs | final provenance audit and Hari's own reading |

## Process

1. The lead prepares a package (`docs/review_packages/<target>.md`): the claim, where the evidence
   is, the acceptance text, and the known weaknesses.
2. Each reviewer is dispatched separately with a fresh context and only the package path. Reviewers
   do not see each other's reports before filing.
3. Reports are filed with `./h review submit` and must contain: Evidence checked, Findings (tagged
   blocking, major or minor), Questions, Verdict.
4. The team answers every blocking and major point in `docs/review_responses/`, with fixes made by
   the owning agent. The same reviewer returns and files again.
5. A gate passes when every required reviewer's latest verdict is `pass` and `./h check` has no
   failure. A dissent is taken to the advisor and recorded as a decision; it is never averaged away.

## Rules for reviewers

- Review the artefact, not its description. Open the code, the run folder, the data.
- A pass means you would put your own name to the acceptance text.
- State problems and the evidence that would resolve them. Do not rewrite the work.
- Do not lower a finding's severity to help a deadline.
- If you cannot verify something, say so; "not verified" is a finding.
- You may consult the vendor skills `peer-review` and `scientific-critical-thinking`.

## Question bank

Use these as starting points. Good reviews ask the question this list did not anticipate.

**Framing (advisor)**
- State the contribution in one sentence without the word "novel". Who would cite it, and for what?
- Which single table would you show a sceptic? Does it exist yet?
- What is the closest prior paper, and what exactly do its tables show that ours will not?
- If H1 fails, what is the title?
- What is claimed about the real world, and what entitles us to claim it?

**RL methodology (prof-rl)**
- How were the number of seeds and the stopping point chosen, and when?
- Is the tuning budget for each arm in the ledger, attempt by attempt? Are discards there?
- What does the policy observe, exactly? Run the no-peek test.
- Does the single-file PPO match a library implementation on a reduced problem?
- Are the learning curves flat at the end, for every seed?
- Does any arm exceed the oracle? Why?
- How many times did each arm touch the test worlds?
- What did the prompted models get that makes the comparison fair, and what did they not get?

**Operations research (prof-or)**
- Walk me through one simulated day in order. When does stock arrive, sell, spoil?
- Lost sales or backorders, and why? What does the agent see when it stocks out?
- Where does each cost parameter come from? What happens to the ranking if it doubles?
- Is the base-stock policy tuned per SKU with the right critical ratio, including spoilage?
- Is the oracle an upper bound given its information? Show the brute-force check.
- Would any retailer allow the price path the learned policy produces?

**Statistics (prof-stats)**
- How are zero-sales days treated: no demand, or no stock?
- How much within-item price variation supports each elasticity estimate?
- What is the holdout, and what is the interval coverage on it?
- Are the comparisons paired on the same demand draws? Prove it from the code.
- How many comparisons are reported, and which was named primary in advance?
- List every deviation from the frozen protocol with its decision ID.
- Do the row counts in the tables equal the run counts in the ledger?

**Integrity (integrity-auditor)**
- For three claims chosen at random: paper macro, claims file, analysis run, input runs, commit.
- Which official runs failed, and are they in the tables' denominators?
- Is any file under `data/` unregistered, or registered as the wrong kind?
- Do API call counts and costs reconcile with the provider's own records?
- What did the tripwire scan find, and why was each finding waived or fixed?
- Rerun result: which runs, what sampling seed, what differences?

**Adversary (red-team)**
- What is the highest profit a scripted, obviously silly policy can get?
- Which bound, if tightened by ten percent, removes the learner's advantage?
- Name every explanation of the headline result other than the paper's, and the check for each.
- Do the shifted worlds change the optimal policy, or only the numbers?

## The G1 viva

G1 is the proposal defence and Hari signs it. Each of the five reviewers files at least five written
questions on the protocol, the environment specification, the related-work table and the licence
memo. The protocol-author, sim-engineer, literature-scout and calibration-analyst answer in writing.
The lead compiles questions and answers into `docs/review_responses/G1-viva.md` for Hari to read
before he signs. A protocol that still contains an unexplained default does not pass.

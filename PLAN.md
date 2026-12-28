# Plan: Trained, Not Prompted

Working title: *Trained, Not Prompted: Reinforcement Learning for Long-Horizon Retail Operations*.
(Working title only. It collides with another paper, and the protocol makes no "long-horizon" claim;
Hari chooses the final title under Q-021.)
Owner and sole author: Hari. Built by a team of Claude Code agents under the harness in this repository.

This file is the plan. `docs/RESEARCH_PROTOCOL.md` is the experiment in detail, `docs/INTEGRITY.md` is
how we keep it honest, `harness/tasks.json` is the task list, and `harness/status.html` shows progress.

## 1. What we are doing and why

We are building a small open-source simulator of a grocery store, with demand levels and calendar
patterns fitted to public daily sales data and a price response that is mostly assumed (D-0469),
and using it to run one experiment that the literature has not run: train agents inside a
multi-decision store simulator and compare them, on held-out worlds, with prompted frontier language
models and with the heuristics operations teams actually use.

The paper is the first step of a larger idea: a simulator and training ground where AI agents learn
retail decisions and earn the right to act. The paper establishes the background for that idea and
tests its main risk cheaply. That risk is simulator-to-reality transfer: how wrong can the simulator
be before training in it stops paying? We cannot test real stores, so we test the next best thing,
which is transfer between simulators that differ in controlled ways.

Whatever the experiment shows gets published. If a tuned heuristic beats every learner, that is the
paper, and the title changes.

## 2. Research questions

1. How much of the gap between a naive policy and an oracle do trained policies close, compared with
   prompted frontier language models and tuned operations-research heuristics?
2. Does giving a language model practice (reflection across episodes), or having it write the policy
   as code, change the picture compared with prompting it day by day?
3. How does each arm's advantage change as the test simulator is shifted away from the one it was
   tuned in, and where is the break-even against the tuned heuristic?
4. Stretch: can a small open model, RL-fine-tuned in the simulator on one rented GPU, beat its
   untrained self and much larger prompted models?

Questions 1 and 3 are the core. A paper with only "RL beats prompting in its own simulator" would be
unsurprising. What makes it worth reading is question 1's comparison with tuned heuristics (H2, the
primary hypothesis, D-0071) and question 3. Question 2 was answered as worded by arXiv 2612.10154
before we started (T1.2), so it is reported as a replication (D-0072). Question 4 is optional and can
be dropped by a recorded decision without weakening the rest.

## 3. What gets built

| Deliverable | What it is |
|---|---|
| `storegym` | One store, about 50 SKUs, daily pricing and ordering with lead times, spoilage and lost sales, 180-day episodes. Gymnasium API for RL, text and tool wrapper for language models, same information for both. |
| Calibration code | Fits demand to the public M5 data. We ship the code and the method, not the data. |
| Arms | Naive, tuned heuristics, predict-then-optimise, PPO, prompted language models, a practice arm, a policy-as-code arm, and (stretch) a fine-tuned small model. Plus an oracle and a hindsight bound for normalising scores. |
| Evidence | Registered runs, analysis code, claims that trace to runs. |
| Paper | arXiv preprint, then the RL Journal (rolling submissions; acceptance by 1 May 2027 allows presentation at RLC 2027, as announced on 15 December 2026; to be re-verified in T1.3). |
| Repository | Public at release, with one-command reproduction of every CPU result. |

## 4. The experiment in one page

**Worlds.** A world is a store, a 180-day window and a draw of parameters. Train and dev worlds use
one set of stores and earlier years; test worlds use held-out stores and later windows; shift worlds
are test worlds with one parameter family moved (price sensitivity, demand level, lead time,
spoilage, costs). Test and shift worlds are sealed at gate G2.

**Arms and what each is allowed.**

| Arm | Learns or is tuned on | At test time |
|---|---|---|
| Naive | nothing | fixed rule (lower anchor) |
| Tuned heuristic | dev worlds, fixed tuning budget | base-stock and markdown rules |
| Predict-then-optimise | dev worlds, fixed tuning budget | forecasts online, plans ahead |
| PPO | train worlds; tuned on dev, same budget | policy network |
| Prompted model (2 or 3 models) | prompt tuned on dev, small fixed budget | one call per simulated day |
| Practice arm (1 model) | K dev episodes with reflection notes | one call per simulated day |
| Policy-as-code (1 or 2 models) | writes policy file on dev, fixed iterations | runs the file, no model calls |
| Fine-tuned small model (stretch) | RL in train worlds on a rented GPU | local model |
| Oracle, hindsight bound | knows true parameters, or the future | upper anchors |

**Score.** Normalised profit: 0 is the naive policy, 1 is the oracle, per world and seed with the same
demand draws for every arm. Reported as interquartile mean with bootstrap intervals, performance
profiles, paired differences and a per-world table, and every seed is shown. These are descriptive.
Every confirmatory claim is decided by the protocol's sign-flip test on per-pair mean differences
(protocol section 7.2).

**Fairness rules.** Equal tuning budgets, logged attempt by attempt. Tuning on dev worlds only. One
official evaluation per arm on the test worlds. Baselines tuned as hard as the learner.

Defaults for counts and budgets are in the protocol and are settled at gate G1.

## 5. The team

The **lead** is the main Claude Code session (`claude --agent lead`). It plans, dispatches, records
and unblocks. It does not write research code or review.

| Build agent | Owns |
|---|---|
| literature-scout | sources, novelty search, venue rules, every citation |
| protocol-author | the pre-registered protocol |
| calibration-analyst | real data, licences, the demand model, the parameter table |
| sim-engineer | the simulator and the text wrapper |
| test-engineer | tests written before the code; reviews by running |
| baseline-engineer | heuristics, the planner, the oracle and bounds |
| rl-engineer | PPO; the fine-tuning tier |
| llm-engineer | the logged model client and the three language-model arms |
| run-operator | official campaigns and vast.ai; never edits code |
| stats-analyst | analysis as code, figures, claims |
| paper-writer | the paper, from the claims map |

| Review board | Asks |
|---|---|
| prof-advisor (chair) | Is the question clear, new and worth answering? What is the story under each outcome? |
| prof-rl | Seeds, tuning parity, leakage, curves, home advantage, the test seal |
| prof-or | Would a practitioner believe the store, the costs, the baselines and the bounds? |
| prof-stats | Calibration, splits, the analysis plan, uncertainty, deviations |
| integrity-auditor | Can every number be traced and reproduced? Has anything been substituted, dropped or edited? |
| red-team | How could this result be an artefact? Can the simulator be exploited? |
| external-reviewer-rl, -or, -agents | Blind reviews of the paper alone, as a venue would give |

Board members cannot edit files. They read, run read-only checks, ask questions and file verdicts.
Nobody reviews their own work. Details in `docs/REVIEW_BOARD.md`.

## 6. The harness

One command, `./h`, records everything into an append-only, hash-chained ledger: tasks, decisions,
reviews, gates, registered runs, data, freezes, claims, citations and spend. From the ledger it
rebuilds, on every command:

- `harness/status.html`: the single tracker page (open it in a browser);
- `docs/sessions/S-000N.md`: a log per session with handover notes and a timeline;
- `docs/TASKS.md` and the brief printed at the start of every session.

Hooks in `.claude/settings.json` print the brief at session start, block hand-edits to results and to
the rules, check that each agent signs as itself, and ask for a handover note before a session stops
after progress. `./h check` runs fifteen integrity checks; a gate cannot pass while one fails.
Details in `docs/HARNESS.md` and `docs/INTEGRITY.md`.

## 7. Phases and gates

| Gate | Passes when | Reviewers | Signed by |
|---|---|---|---|
| G0 Harness ready | Guardrails proven on this machine, toolchain pinned, vast.ai reachable | integrity-auditor | lead |
| G1 Proposal defence | Novelty checked, protocol and environment spec complete, licences understood | advisor, rl, or, stats, integrity | **Hari** |
| G2 Simulator freeze | Invariants hold, calibration diagnosed, exploits closed, worlds split and sealed | or, stats, red-team, integrity | lead |
| G3 Classical and RL results | Strong baselines, valid bounds, official tier-1 campaign, a tenth of runs reproduced | rl, or, stats, integrity | lead |
| G4 LLM-arm results | Logged calls, frozen prompts, official campaign, logs audited | rl, advisor, integrity | lead |
| G5 Fine-tuning (optional) | Pilot justified the spend, training registered, official evaluation | rl, integrity | **Hari** |
| G6 Transfer study | Shifts bite, nothing tuned on them, robustness curves | stats, or, rl | lead |
| G7 Paper | Every number a claim, every citation verified, blind reviews passed, clean-clone reproduction | advisor, three external reviewers, integrity | lead |
| G8 Release | Hari has read the paper and the claim sheet | integrity | **Hari** |

`./h gate status` shows what each gate still needs. The 69 tasks behind them are in `harness/tasks.json`.

## 8. Critical path and how we go fast

Speed comes from running independent work in parallel, never from skipping a gate.

```
G0 -> [T1.1 T1.2 T1.3 T1.4 in parallel] -> T1.5, T1.6 -> T1.7 -> G1 (Hari) -> freeze protocol
   -> lane A: T2.2 tests -> T2.3 simulator -> T2.6 worlds -> T2.9 red team -+
   -> lane B: T2.1 data -> T2.4 calibration, T2.5 parameters ----------------+-> G2 -> freeze simulator
   -> lane C (starts when T2.3 passes): T3.1 T3.2 T3.3 T3.4 baselines, bounds, PPO
   -> lane D (starts when T2.7 passes): T4.1 T4.2 model client and prompted agent; T5.1 design memo
after G2:  T3.5 pilot -> T3.6 tuning loops -> T3.7 official campaign -> T3.8 analysis -> G3
           T4.3 cost pilot -> T4.4 to T4.6 -> T4.7 official campaign -> T4.8 -> G4      (parallel with G3)
           T6.1 T6.2 transfer runs -> T6.3 -> G6                                         (after T3.7)
           T5.2 to T5.6 on vast.ai -> G5                                                 (optional, parallel)
then:      T7.1 claims map -> T7.2 T7.3 draft -> T7.4 T7.5 -> blind reviews -> G7 -> G8 (Hari)
```

The paper skeleton, related work and the claims map start as soon as G1 passes; they do not wait for
results.

**Target, not promise.** With the lead dispatching four to six agents at a time, the plan is sized
for roughly three weeks of agent work to an arXiv-ready paper, and a few more days for the journal
submission. What actually sets the pace: how quickly Hari answers questions and signs G1; how long
PPO training takes on the available CPU; provider rate limits during the language-model campaign;
and how many review rounds the board needs. None of those is known yet. The tracker shows where we are.

## 9. Decisions only Hari can make

The lead files each as a question (task T0.5). Defaults apply only if Hari accepts them.

| # | Decision | Suggested default |
|---|---|---|
| H1 | Spend caps | API 600 USD, GPU 150 USD (set in `harness/policy.json`; these are placeholders, not estimates) |
| H2 | Which models the prompted arms use, and that their API keys are in the environment | The current flagship from two or three providers, chosen at G1, exact IDs frozen at T4.4 |
| H3 | What we publish from the M5 work | Code and aggregate figures; raw data never; fitted parameters only if the licence memo (T1.4) says the terms allow it |
| H4 | Code licence and when the repository goes public | A permissive licence; private until G7 |
| H5 | Authorship, affiliation and the AI-assistance disclosure | Hari as sole author; check any employer policy on outside publication and open source first |
| H6 | Venue | arXiv, then the RL Journal's rolling track |
| H7 | Whether the fine-tuning tier is in version 1 | Decide at G4, with the pilot's numbers |
| H8 | Names for the repository, the simulator and the paper | After the collision check in T1.3 |
| H9 | Remote protection | Turn on "no force pushes" for `main`; create the ledger signing key (see START_HERE.md) |
| H10 | Where large artefacts (checkpoints) are stored | A private model-hub repository or a bucket |

## 10. Risks

| Risk | What we do about it |
|---|---|
| Someone already ran this experiment | T1.2 searches as an opponent would, before anything is built. If so, we reposition around questions 2 and 3. |
| The data licence does not allow what we want | T1.4 reads the terms first; fallbacks are listed there; Hari decides. Never a generated stand-in. |
| Price sensitivity cannot be identified from the data | Said plainly in the calibration report; treated as an uncertain parameter and varied in the transfer study. |
| The learner exploits a simulator bug | Invariant tests before the code, red-team audits at G2 and G3, action bounds grounded in data. |
| Weak baselines make the result meaningless | Baselines tuned with the same budget; prof-or reviews them; heuristic wins are reported. |
| Home advantage for the trained policy | Held-out stores and windows; a practice arm and a policy-as-code arm for language models; the transfer study. |
| Language-model campaign costs more than the cap | Cost pilot first (T4.3); the subset is pre-registered; Hari decides before spend. |
| Fine-tuning tier burns GPU money without learning | Dry run, then a capped pilot with a go or no-go memo; the tier is optional. |
| An agent fills a gap with something made up | The whole of `docs/INTEGRITY.md`: blocked is acceptable, results only from registered runs, hooks, checks, an auditor who reruns things, and Hari's own spot checks at the gates he signs. |
| Context loss between sessions | The ledger, the session logs, handover notes forced by the stop hook, and the brief at session start. |

## 11. Budget

Caps live in `harness/policy.json` and only Hari raises them (`./h budget set ... --actor hari`).

- **Model API calls.** The prompted campaign is likely the largest cash cost. Each simulated day is
  one call carrying a table of about 50 SKUs plus recent history and notes; an episode is 180 calls;
  the campaign is models times episodes. The cost pilot (T4.3) measures real tokens per day before any
  campaign runs. If the estimate is above the cap, the options are fewer models, a mid-tier model, or
  a higher cap, decided before testing because the subset is pre-registered.
- **GPU.** Tier 1 needs none. The fine-tuning tier uses vast.ai through `tools/vast.sh`, with a price
  cap per hour, a time limit per machine and sync before destroy.
- **Claude Code usage** for the agents themselves is separate and not tracked by the harness.

## 12. Definition of done

- G0 to G4, G6, G7 and G8 passed and properly signed (G5 passed or descoped by decision).
- `./h check --strict --deep` clean on a fresh clone with the data fetched.
- Every number in the paper is a registered claim; every citation is verified.
- `make reproduce-tier1` regenerates every CPU table and figure with matching hashes.
- The limitations section says what the simulator leaves out and what the transfer study cannot show.
- Hari has read the paper, the claim sheet and the deviations list, and has submitted it himself.

## 13. Where things are

```
START_HERE.md              Hari's set-up steps and the kickoff command
CLAUDE.md                  rules every agent reads
PLAN.md                    this file
docs/RESEARCH_PROTOCOL.md  the experiment, frozen at G1
docs/INTEGRITY.md          integrity policy and controls
docs/HARNESS.md            how the harness works
docs/REVIEW_BOARD.md       the board, the gates and the question bank
docs/SKILLS.md             plugins and skills, with pinned versions
docs/RELATED_WORK_SEED.md  leads to verify (not citable yet)
harness/                   tasks.json, gates.json, policy.json, ledger/, status.html
tools/                     harness.py (./h), hguard.py, vast.sh, install_skills.sh
.claude/                   settings.json (hooks), agents/, skills/
src/ tests/ configs/ experiments/ analysis/ prompts/     built by the agents
results/                   registered runs only
paper/                     the paper; paper/generated/ is written by the harness
```

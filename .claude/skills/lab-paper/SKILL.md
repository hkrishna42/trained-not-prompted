---
name: lab-paper
description: How the paper is assembled so that every number and citation is traceable. Covers the claims map, generated numbers, tables and figures, citation verification and the writing workflow. Use for any work under paper/ and for registering claims.
---

# Assembling the paper

## The route a number takes

```
official runs -> analysis run (./h run exec --kind analysis --inputs ...) -> claims.json, tables/, figures/
              -> ./h claim add --id C-ppo-gap --run R-... --key ppo_gap --text "share of the oracle gap closed by PPO"
              -> ./h claim export            (writes paper/generated/claims.tex)
              -> ./h paper assets --run R-...  (copies tables and figures into paper/generated/)
              -> in the text: PPO closes \claim{C-ppo-gap} of the gap
```

There is no other route. `./h check` fails if a decimal, a percentage or a multiple is typed into a
`.tex` file by hand, if `paper/generated/` holds a file the harness did not put there, or if a claim
no longer matches its run.

Numbers that are not results (a hyperparameter, a count from another paper) go in
`paper/numbers_allowlist.tsv`: number, file, reason. The auditor reads every line. Better still,
export design constants from the config through the analysis run and cite them as claims too.

## Claims map first (T7.1)

`docs/paper/claims_map.md`, one row per claim the paper will make:

| Claim in words | Backed by | Scope and caveat |
|---|---|---|
| Trained policy closes more of the gap than the best prompted model | C-ppo-vs-llm (paired difference, interval) | these test worlds, these models and dates |

Plus a list headed "What this paper does not claim": nothing about real stores, nothing causal about
elasticity, nothing about models not tested.

## Citations

Only keys recorded with `./h ref add --verified yes` may appear in `paper/refs.bib`. Related-work
prose comes from `docs/related_work.md`. A number quoted from another paper carries its location and
sits in the allowlist with that location as the reason.

## Order of writing

1. Limitations (specific: simulator omissions, weak identification, few language-model episodes).
2. Environment and protocol, from the frozen documents.
3. Results, one claim per paragraph, number then interval then what it means.
4. Related work. 5. Introduction. 6. Abstract, last.

Skills: `ml-paper-writing` (structure, venue templates, checklists), `results-writing`,
`intro-related-writing`, `abstract-writing`, then `sentence-audit` and `proofreading`. Figures follow
`figure-making`; every figure is made by the analysis code from run outputs.

## Required sections

Reproducibility statement with the exact commands; tuning-budget table; all-seeds results in the
appendix; prompts in the appendix; deviations from the pre-registration, each with its decision ID;
and the AI-assistance disclosure in the form the venue asks for, stating plainly that the code,
experiments and drafting were carried out by AI agents under the author's direction and review.

## Venue

As read on 18 December 2026 (verify in T1.3): the RL Journal takes rolling submissions through
OpenReview, and papers accepted by 1 May 2027 can be presented at RLC 2027. Check the current format,
length and policies at the source before formatting anything.

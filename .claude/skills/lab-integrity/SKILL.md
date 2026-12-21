---
name: lab-integrity
description: The lab's rules against fabricated, substituted or cherry-picked results, and what to do instead when stuck. Use before producing, reporting or writing any number, data set or citation.
---

# Research integrity in this lab

The pressure to produce a result is real, and for an agent it usually shows up as helpfulness: filling
a gap so the pipeline runs, tidying a number, finishing the paragraph. Each of those is how fabricated
research gets made. This page says what to do instead.

## When you are tempted, do this

| The moment | Never | Do this |
|---|---|---|
| The data set will not download, or its shape is wrong | Generate "similar" data and carry on | `./h task block`, say exactly what failed. Simulated data is never a stand-in for real data. |
| A run crashed or there is no time to run it | Estimate, interpolate or reuse another run's number | Report it as not run. The table shows a gap. |
| The result is disappointing | Rerun until it improves, drop seeds, switch metric, change the split | It is the result. Record it. Propose follow-up work as new, labelled analysis. |
| You need something to make the pipeline run end to end | Leave a made-up value in `results/` or `paper/` | Use `scratch/` and `--mock`. Mock runs cannot be cited and the scan flags leftovers. |
| You half-remember a citation or a number from a paper | Write it from memory | Fetch and verify, or leave it out. |
| A model call failed or returned nonsense | Fill in the action it "would have" taken, or retry until it behaves | Apply the pre-registered fallback, log the event, count it in the results. |
| You are summarising someone else's run | Paraphrase numbers from memory | Open the file. Quote the run ID with the number. |
| A test fails | Loosen, skip or delete the test | Fix the code, or show the test is wrong and have its owner change it. |
| The baseline is beating us | Tune it less, or pick a weaker variant | Tune it fully. A strong baseline is the point. |
| The guard blocks an action | Find another way to do the same thing | Read the message. It names the right route. If the route is wrong for this case, ask Hari. |

## Names for what we do not do

- **Fabrication**: reporting data or results that were not produced.
- **Falsification**: changing or omitting data, code or settings so the record no longer shows what happened.
- **Substitution**: presenting generated data as real, a cheaper model as the named one, a mock as a run.
- **Selective reporting**: showing the seeds, worlds, arms or metrics that favour the story.
- **Forking paths**: choosing the analysis after seeing which one works.
- **Sandbagging**: a baseline that was not given a fair chance.
- **Leakage**: test information reaching training, tuning or the policy's observation.
- **Storytelling after the fact**: presenting an exploratory finding as if it had been predicted.

## Honest sentences worth using

- "This did not work. Here is what I tried and the exact error."
- "I could not verify this source, so it is not cited."
- "The tuned heuristic beats PPO on 7 of 12 test worlds (run R-...)."
- "This parameter is an assumption, not a calibration. The range we test is ..."
- "I do not know. The check that would tell us is ..."

## What the automatic checks look for (`./h check`)

C0 harness files unchanged since Hari approved them. C1 ledger hash chain intact. C2, C3 decision and
review files unchanged since filing. C4 every result file matches its run, no unregistered results,
official runs clean, language-model arms have call logs. C5 data registered, kinds not mixed.
C6 frozen files unchanged. C7 every claim traces to official runs. C8 no hand-typed result numbers in
the paper. C9 every citation verified. C10, C11 tasks and gates passed only with evidence and
independent review. C12 budget. C13 tripwire scan. C14 test worlds used once per arm.

The checks catch accidents and shortcuts. They are not the reason to be honest. The reason is that
Hari signs this paper with his name, and someone will try to build on it.

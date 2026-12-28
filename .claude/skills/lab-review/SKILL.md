---
name: lab-review
description: How reviews and gates work in this lab, for the side requesting a review and for the reviewer. Use when requesting a task or gate review, when writing a review report, and when responding to findings.
---

# Reviews and gates

A task or a gate passes on a reviewer's filed verdict, never on the author's word. Reviewers are other
agents with fresh contexts; board members cannot edit files.

## Requesting a review (lead)

1. `./h check` shows no FAIL.
2. Write the package: `docs/review_packages/<target>.md` with what is claimed, where every piece of
   evidence is (paths, run IDs, commits), the acceptance text, and **the known weaknesses**. Tell the
   reviewers where the problems are; do not make them hunt.
3. `./h review request --gate G2 --actor lead --scope "..."` (or `--task T2.4`).
4. Dispatch each reviewer as its own subagent, in parallel, with the package path and nothing else.
   Do not summarise the work for them, do not tell them what conclusion you hope for, and do not show
   one reviewer another's report before both have filed.
5. For each finding: fix it (the owning agent, not you) or answer it with evidence, in
   `docs/review_responses/<target>-round<N>.md`. Then send the same reviewer back with the response.
6. A gate passes when every required reviewer's latest verdict is `pass`:
   `./h gate pass G2 --actor lead`. Hari signs G1, G5 and G8 from his own terminal.

If reviewers disagree, take both positions to prof-advisor and record the outcome as a decision.
Never shop for a pass.

## Writing a review (reviewer)

1. Read the acceptance text (`./h task show`, or the gate's row in `PLAN.md`) and the package.
2. Open the evidence itself: the code, the run folders, the report. Review the thing, not the
   description of the thing.
3. Run read-only checks: `./h check`, `./h run show`, `pytest`, `git log`, `git diff`. To rerun work,
   make a copy in a scratch folder with your name, then `cd` there in a second command and run Python,
   pytest or uv: `mkdir -p <scratchpad>/<you>-<task> && git archive HEAD <paths> | tar -x -C <that folder>`.
4. Write down the questions a sceptical expert would ask. `docs/REVIEW_BOARD.md` has a question bank
   by discipline.
5. File the report (the harness rejects reports without these four sections):

```
./h review submit --gate G2 --actor <you> --verdict revise --file - <<'REPORT'
## Evidence checked
## Findings
- [blocking] ...
- [major] ...
- [minor] ...
## Questions
## Verdict
REPORT
```

**Verdicts.** `pass`: the acceptance text is met and you would put your name to it. `revise`:
fixable problems; say exactly what would change your verdict. `fail`: the approach is unsound, or
integrity is in doubt.

**Severity.** `[blocking]` must be fixed before a pass. `[major]` must be answered in writing with
evidence. `[minor]` is at the author's discretion.

## What a bad review looks like

- "Looks good." A pass with no evidence checked is rejected by the harness and by Hari.
- Reviewing the summary and not the artefact.
- Passing because the author sounds sure, or because the deadline is close.
- Rewriting the work in the findings. State the problem and what evidence would resolve it.
- Softening a blocking finding to major so the gate can pass.

# Sixth amendment, round 1: the reviewers' points and what became of them

The reviews are notes on T2.9, made on version 2 (853af168, on main at 6ce530de): integrity-auditor event 5254 (A1, A5), prof-or event 5256 (A10, A3, A6,
A8), prof-stats event 5258 (all items), prof-rl event 5264 (A1, A2, A5, A7). Version 3 is `amendment-v1.12-draft.md` beside this file. Its section
"Joined sentences" has what was made of two notes. Decisions: D-0589 (lead), D-0590 to D-0592 (protocol-author).

"Taken" means that the words given stand in the text, or joined with another reviewer's where the third column says so.

| Item | Point | Answer |
|---|---|---|
| A1 | auditor, prof-stats, prof-rl: the Reason is wrong, the runner opens `episodes.jsonl` before day 0 | Right, my mistake. Replaced by prof-rl's words; the page says that versions 1 and 2 had it wrong |
| A1.1 | auditor (1): the last sentence decides what no program can see | Taken |
| A1.2 | auditor (1), prof-rl: comparing "a day that both have" stops retries that 10.4 allows | Taken, joined: only days that stand in both, before the first day from which 10.4 has them asked or played anew |
| A1.2 | prof-rl: nothing says what follows once the cause is found | Taken: a reviewed decision says which file is wrong, and a note from which day on it counts as lost |
| A1.2 | auditor (2): when is the note on the earlier run filed | Taken: before the retry starts; the search is made for it too |
| A1.2 | auditor (3), prof-rl's question: why not policy-as-code | It joins, by the lead's ruling. D-0590 changes D-0545 (b) for `pac-A` and `pac-B`. The runner does not do it yet (below) |
| A2 | prof-stats: the decision has no limit of one run | Taken |
| A2 | prof-rl (1): `files=lost` drops out with the note | Taken |
| A2 | prof-rl (2): faults that ended no run, several attempts under one decision | Taken: "for each attempt", "if anything did" |
| A3.1 | prof-stats (a): label and interval behind a secondary result | Taken, after the three cases |
| A3.7 | prof-stats (b): "right behind" collides with 7.1 and 7.6 | Taken |
| A3.1 | prof-or, minor: closing notes that bind nothing | Taken: "that binds (10.3)", and for S13's sentence as well |
| A4 | prof-stats: agreed | No change |
| A5 | auditor (1): when a reason is accepted | Taken: before the arm is frozen; what is found later stays on the list |
| A5 | auditor (2), prof-rl: what a reason has to say, and by what measure a place may leave | Taken, joined: it names every file that the place can reach, and these can only be those that prof-rl lists |
| A5 | auditor (3), prof-rl: processes; prof-rl: imported code of the lab | Taken |
| A5 | prof-rl: the known limit belongs on the page | Taken, "What it cannot find" |
| A6.1 | prof-or (1), prof-stats (b): it is one average, and the run-up days are in the sum | Taken, joined |
| A6.1 | prof-stats (a): the test worlds have effects of their own | Taken |
| A6.2 | prof-or (2) "less than 1%", prof-stats (c) "less than 0.5%", for a figure that rounds to 0 | "less than 1%", by the lead's ruling. Both are true of such a figure |
| A6.2 | prof-or (3): the run comes before the first official run on a test or shift world | Taken |
| A6.2 | prof-or (4), prof-stats (d), auditor (event 5247): on what a refusal may rest | Taken, joined |
| A6.2 | prof-stats (d): a repeat of the run | Taken |
| A6.2 | auditor (event 5247): the net figure is never given as well | Taken; version 2 did not say it |
| A6.2 | prof-or (5): the fallback says that a figure had been planned | Taken |
| A6 | prof-stats, a wish: the two numbers of days beside the figure | Not in the text. The auditor would have to clear it; it stands under "Seen, not changed" |
| A7 | prof-stats: a kept episode is in limbo; prof-rl (2): the dead end | Taken: it stands under a harness that Hari has approved, and without one the change does not go in. D-0589 avoids the case |
| A7 | prof-stats: what had been read; prof-rl (1): single episodes could be picked | Taken, joined: every run that the change reaches is on the list, and Hari approves in every case |
| A7 | prof-rl (3): a broken-off episode | Taken: it goes on from its file. The runner does not do it yet (below) |
| A7 | prof-rl (4): policy-as-code | Taken, in the text, the Effect line, the changelog and the deviations table (H3) |
| A7 | prof-stats: the earlier result is printed; nothing is computed before the decision | Taken |
| A8 | prof-or: "So" follows the wrong sentence; the order target grows with the shelf | Taken, L28 has prof-or's words |
| A8 | prof-stats, a suggestion: a row in 11.2 | Taken (A8.2). Hari: yes, by the lead's ruling |
| A8 | prof-or, a recommendation: a clause in section 1 | Not taken. The lead ruled that section 1 and the text of H4 stay; 11.2 has the point |
| A10 | prof-or, prof-stats: the price row of the realism report was known too | Taken in A9.5, A9.7 and the deviations table |
| A10 | prof-or, prof-stats: 13.5's sentence for the abstract stays | It stays |
| end of page | prof-rl: "There is a way through" is not right | Right. The sentence is gone, and A11 is the item that prof-rl asks for |

## What has to change in code, for the lead's task list

| What | Where | Before |
|---|---|---|
| an earlier run of `pac-A` or `pac-B` whose file is gone needs its note (A1.2, D-0590) | `experiments/evaluate.py`: `Past.read()`, and where `Past.__init__` and `Past.kept()` ask for `MODEL_ARMS` | the first official run of either |
| a second run under one decision is refused after the first has ended ok (A2) | the runner of T4.2e; I have not seen a test that asks for it | the first tuning run that such a decision opens |
| a broken-off episode goes on from its file after an amendment, or the run is refused (A7) | the runner of T4.2e | the first official run of a model or of policy-as-code |
| the cause word `lab-fault`, always with a decision (A11) | `KINDS` in the runner; the counting code of T3.7f, with stop 10's exception (A7.2) | the first official run; T3.7a's freeze |

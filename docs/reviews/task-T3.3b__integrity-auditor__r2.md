<!-- task:T3.3b | reviewer: integrity-auditor | verdict: pass | 2026-12-28T07:33:41Z | S-0445 -->
## Evidence checked
Read-only in the main checkout. My own tests ran in a scratch clone at ca83039, which has the same src, experiments and tests as main (git diff --stat ca83039 main prints nothing for them).

**Read:** the package's round 2 section, docs/review_responses/T3.3b-round1.md and T3.3b-expected.md, test_by_sku_values.py, compare_t33b.py, breaks_t33b.py, scripts/ops/itemcheck.py and pushcheck.sh, docs/ops/looked_at_runs.txt, .gitignore, events 3385, 3451, 3502, 3506, 3593 and 3667.

**The merge.** b7f8f40's first parent is 540925e, the version that run 2 compares against. Between b7f8f40 and 936a3e4 nothing under experiments/ or src/ changed, so run 2 measured this change alone. The function by_sku() is the same text at b7f8f40 and on main.

**The four runs, traced one by one.** All are run-operator's, exit 0, clean tree. The hash of every file in their folders equals the ledger's. The expected page was last changed at 4d1a420 (2026-12-28 06:00 UTC), before the first of them (06:27 UTC). Event 3593, which gives the counts of tests, is of 06:40 UTC: after run 2 began, which it does not concern, and before run 1 (07:08 UTC), which it does.

| Run | At | What I found |
|---|---|---|
| R-20261228-070820-5357e3, tests | ca83039 | 367 passed, the total of event 3593; no skip in the log |
| R-20261228-062746-2658cd, comparison | 936a3e4 | 17 runs, 33 episodes, 0 differences, also when I add up the entries of each run; the 17 are those the page names; runner hashes 449b7d01 and 7526f94f are those of 540925e and b7f8f40 |
| R-20261228-065200-d81280, naive | 5cfa320 | I recomputed both commands: 50 items, both reports null, world 95b7f9de..., digest 1e7f2e4c483cdff0...; the record has neither moved field and still has hindsight_bound; the profits by SKU add up to the episode's profit |
| R-20261228-070823-e55d08, breaks | ca83039 | I read all 35 verdicts: all caught, each with a named failed test; the six file hashes it records equal main's |

**Breaks of my own**, eight that are not among the author's 35, run one at a time against test_by_sku_values.py and, if they survived it, test_evaluate.py. The unchanged copy passes both files.
- Six are caught by a failed test: world_sha256 null in the line; the first two SKUs' profits exchanged; profits rounded to whole units; the sum checked to a hundredth only; the report in official runs only; static_profit for heuristic too (this one survives test_by_sku_values.py and is caught by test_evaluate.py).
- One, only the last episode's line kept, turns the tests red through an error in the shared fixture, not through a failed test.
- One, a bound for the oracles too, made the runner itself stop. It was badly written by me and shows nothing about the tests.

**Files by SKU on disk:** two, R-20261228-065157-67f117 and R-20261228-065200-d81280. Both are naive, dev, on the test kit's simulated store. Their hashes are as filed, static_profit is null in both lines and absent from both records, and both IDs stand in looked_at_runs.txt.

**Order:** no run is filed under T3.3a, no official run exists, and the only freeze in force is the protocol's.

**Harness:** ./h check --deep earlier in this review and ./h check just now: 16 PASS, no FAIL. Of ./h scan --all I read only the end of the list; for the rest I rely on check C13, which says no tripwire is untriaged.

**What was refused or not run:** the guard refused an inline script of mine that called the item check's rule on made-up paths, because it named the results folder. I did not try another form. I read the rule and ran the script's own self-check (17 stopped, 13 let through), which includes a by_sku.jsonl of a run that is not on the list. I did not repeat the comparison from main; I ran it in my clone in round 1. The harness refused this report once: a line that recounted my resolved finding of round 1 was read as an open one. I reworded that line; the verdict and the open findings are the same.

## Findings
**My findings of round 1**
- The one that stopped round 1 (the code was not on main and had no run from main) is resolved. See the table above.
- The major (nothing keeps the file of an M5 store out of git) is answered in writing and not yet closed. It is carried on as the first finding below.
- The minors are all answered. The page names the trial merge for the 208 tests; event 3502 corrects event 3053 and lists the eight runs; the breaks are a script in the repository; the package's hint at a verdict is acknowledged and was set aside. The wrong commit in the ledger for runs made in a worktree is a harness matter (Q-025, Q-026) and does not touch these four runs, which were made from main.

**Findings of this round**
- [major] The lock is still missing. .gitignore on main has no line for by_sku.jsonl or trajectories/. What stops such a file is a script that somebody has to run, and its list excuses every file of a named run from the path rule. I found no by_sku.jsonl of a store built from M5: the only two on disk are of a simulated store. The written answer is event 3385: T2.6 writes no such store before the four lines are in .gitignore. The harness does not enforce that note. I accept it as the answer for T3.3b, and I will not accept T2.6's first store, or G2, without the lines.
- [minor] The task cannot be closed yet for a reason outside it: its dependency T3.1 is still in review, with prof-or's second report at revise. If T3.1's third round changes experiments/evaluate.py, runs 1 and 4 have to be made again.
- [minor] ppo and ppo-ref are not in the comparison, because they have no arm file. The tests play a stand-in. The clause that no other arm's record changes is therefore shown for the arms that exist.
- [minor] Runs 1, 3 and 4 used an environment in a scratch folder (UV_PROJECT_ENVIRONMENT), which the page's commands do not have. The package says so. The folder will not last, so whoever repeats the runs builds it again from uv.lock.

## Questions
None that must be answered before this verdict. For T2.6's package: please show the four lines in .gitignore on main, and git check-ignore printing a match for a by_sku.jsonl and a trajectories file of a run folder.

## Verdict
pass. The acceptance text is met: the lines of the arms it names are in a file of their own in every kind of run, by test; the profits add up, by test and in the run from main; the record has lost both moved fields and kept hindsight_bound; the comparison from main shows no difference; and it is merged before T3.3a's first run and before evaluate.py is frozen. What stopped round 1 is resolved by runs that I traced and partly recomputed. The major is answered by a condition on T2.6 that I will hold it to, and it does not make anything in this task untrue. This verdict covers the runner at dc9e15bc.

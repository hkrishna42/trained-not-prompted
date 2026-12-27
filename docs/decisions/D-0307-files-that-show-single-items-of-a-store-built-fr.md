# D-0307: Files that show single items of a store built from M5 stay out of git; hashes and pooled numbers go in

- Date: 2026-12-27T21:17:40Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

The repository is public and every commit is a publication (D-0020). Hari's answer to Q-020 (event 701) is: publish the calibration code and pooled department-level ranges, and no fitted-parameter file. T2.4 would write parameters.json and test_store_parameters.json into its run folder, and T2.6 the 474 world files with their two records. Each holds, item by item, fitted parameters and list prices taken from M5. The lead commits run folders as routine, so these files would have gone public with the next push. Files written while an arm plays such a world show the same in part: trajectories/ and llm_calls.jsonl show each item's price and sales by day, by_sku.jsonl the planners' values by item, and static_profit in naive's official episodes.jsonl the expected profit at each allowed price, from which an item's elasticity can be worked out. The licence memo (section 5) says that simulated demand drawn from fitted parameters follows the fitted-parameter answer. Nothing has been published: no M5 sales or price value has been read so far. integrity-auditor found the same independently (event 2878, N1) and asks that T2.4 waits until this is settled.

## Options considered

(a) Commit everything, as run folders are committed today. (b) Keep only the parameter and world files out of git. (c) Keep out every file that shows a single item of a store built from M5, and commit hashes, sums and pooled numbers. (d) Make the repository private again.

## Decision

(c), as the default until Hari says otherwise. OUT OF GIT, when the store is built from M5: files of fitted parameters, world files, the generator's two records, trajectories/, llm_calls.jsonl, by_sku.jsonl, and any table, log line, note or document that gives such a number for a single item, with or without its name. IN GIT: code; the SHA-256 of each of those files, which the ledger holds anyway; an index of the worlds without a fitted value; episodes.jsonl, which holds sums over items once static_profit has moved to by_sku.jsonl (V17 of docs/review_responses/T2.6c-words.md); and numbers pooled over a department or more. HOW: (1) T2.4 writes its files with item values under its run's blobs/ folder, which git ignores and the harness hashes. result.json, the log and the calibration report give pooled numbers only. (2) The folder of the worlds has a .gitignore of its own that lets only itself and the index through (sim-engineer). (3) trajectories/, llm_calls.jsonl and by_sku.jsonl need three lines in the top-level .gitignore, which is Hari's to change; they are needed before the first run on a world built from M5. (4) The lead's check before each push stops if the outgoing commits hold a file of these kinds. T2.4 does not start before (1) is tested. Runs on made-up stores are not affected.

## Why

A push cannot be taken back, while a file that was held back can be published later. (b) is not enough, because the day-by-day logs show the same list prices. (d) is Hari's, and it would not undo what is public. Readers lose little: with the data fetched under Kaggle's rules and our code they can rebuild the worlds (licence memo, section 5), and the published hashes show whether they got the same files. The cost is that these files exist on one Mac only until Hari answers Q-028, so that question becomes urgent with T2.4's first run.

## How we would know it was wrong

A file of these kinds, or a number of one item taken from one, is found in a commit. Or Hari reads the answer to Q-020 more widely or more narrowly than this. Or a claim of the paper cannot be checked by a reader because the file behind it is not public and the paper does not say so.

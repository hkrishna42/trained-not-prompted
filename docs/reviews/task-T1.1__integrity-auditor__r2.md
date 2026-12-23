<!-- task:T1.1 | reviewer: integrity-auditor | verdict: pass | 2026-12-23T01:42:20Z | S-0001 -->
## Evidence checked
- Brief: it points to the response, the package and the commit, and names D-0028 as a weak point. It does not argue for a verdict. The package (docs/review_packages/T1.1.md) lists its known weaknesses first, as asked.
- State: `git log` shows a56637b as head and no rewritten history. `git diff bf13daf a56637b -- docs/RELATED_WORK_SEED.md` shows changes only to the bundle Status cell, the counts paragraph, the two SalesBench rows, and three new subsections. The original seed notes are untouched.
- Checks: `./h check --deep` is all PASS. `./h scan --all` produces no output.
- Ledger, read in full: seq 257 (ref mos2026salesbench), 267 (D-0028), 269 (note for T1.2) and 275 (round-2 evidence with counts). docs/review_responses/T1.1-round1.md and docs/decisions/D-0028 also read in full.
- Counts: 22 + 3 + 0 + 2 = 27 entries, which resolve to 26 sources. These add up.
- The blocking item from round 1, re-fetched myself through `gh api` on Hamza-Mos/salesbench-prime at 48ca6f36a556301038b9f424c1fbe805c2d7530b:
  - Recursive tree: 68 entries, 57 blobs, truncated=false.
  - md5s: salesbench_wab.tex is 59,931 bytes, a80b53c1a2ef27b459cff1416d574e80. summary.json is 3,188 bytes, 400833ac6ca578bb32ab7b8bc56de00a. README.md is 5,274 bytes, 6c7dc5ba37a818b3f3dc3c560eca8ab2. All three match the response.
  - Commit authors: 171 by Hamza Mostafa, 3 by Dennis Lee. Matches.
  - tab:matrix: 0.013/0.268 and 0.003/0.185 conversion, -0.039/0.316 and -0.040/0.194 reward. Matches.
  - tab:apisweep: GLM-5.1 0.508, Opus 4.7 0.504. The "preliminary probe, not a controlled comparison" wording is present. Matches.
  - Limitations: "a single trained policy from one curriculum run", with error bars covering episode variance, not training-seed variance. Matches.
  - LoRA appears in tab:hparams. summary.json cells are untrained-default plus four trained cells. Matches.
- Other works named SalesBench:
  - blobfishai: the LICENSE text is Apache 2.0 and GitHub's field is NOASSERTION. model-evaluation.json is one model (gpt-5.6-sol) on one task with full_benchmark_run false. Matches.
  - The 2025 hackathon SalesBench by Jeong, Arif and Mostafa exists (personal blog, found by web search). Matches.
  - arXiv: `all:SalesBench` returns 0 entries. A web hit for arXiv 2603.21416 turned out to be SalesCopilot, which is unrelated.
- The three negative statements re-supported in round 2, re-run myself:
  - RetailBench: the recursive tree has 50,617 entries and truncated=true. Every top-level directory except paper_data (53,671 entries, truncated) lists completely. No path matches train, ppo, grpo, sft, finetun or reinforce. model/ holds five demand and review model files. requirements.txt has no training library. Holds.
  - AndonLabs: 11 public repositories, none truncated, and no path containing "vend". Holds.
  - AutoVend: `gh search repos AutoVend`, first 30 results, has nothing from these authors. Holds.

## Findings
- [minor] D-0028 is accepted. I asked in round 1 for a ref record of what was compared. Seq 257 already gives that: repo, commit, both files, the table values, anonymous status, no licence, unpublished. I re-read the same files and its text is accurate. A second key for the same work would only invite a duplicate in refs.bib. Departing from the lead's wording does not weaken the record. The acceptance clause "each kept source has ./h ref add" is met by seq 257.
- [minor] The claim that the untrained base is evaluated only against the Default buyer is true of the reported data: tab:matrix and summary.json carry only an untrained Default cell. The manuscript's Setup says otherwise: "We run the trained agent and the untrained base against all four buyer variants". Note 269 and the seed row should say "reported only for Default; the Setup text says all four were run". That way whoever cites mos2026salesbench knows the source contradicts itself. The conclusion drawn (the per-buyer lifts divide by the Default base rate) still holds.
- [minor] The T1.1 task record still carries the round-1 evidence string and commit null. The corrected counts exist only in note seq 275. When the task closes, its record should point to a56637b and seq 275, so that a G1 reader is not left with "2 dropped".
- [minor] Carried forward from round 1: whoever writes refs.bib must choose between RetailBench's arXiv listing title and its printed v3 title, and say which.

## Questions
None outstanding. All four round-1 questions have written answers with evidence (response, "Answers to the questions"). I checked answers 1 to 3 against the repository and the search results above. For answer 4, I checked the per-row table against the three re-supported rows.

## Verdict
pass. The round-1 blocking finding is fixed at its root. The response says plainly that the false sentence came from reading the README only. The README is kept, with its md5. The repository was re-read in full. Both rows are re-judged correctly, with the cautions a reader needs: inflated ratios, one training run, no raw logs, and prompted frontier models scoring higher in an uncontrolled n=1 sweep.
The search log and the basis-for-negatives table now make each "not found" checkable, and I checked them. In doing so the author found and repaired three weaker negatives of their own that I had not flagged. Every figure, hash, count and licence I re-fetched in round 2 matches the file.
The acceptance text is met: each row is fetched again and marked; each kept source has a ref recording what was compared; unverifiable sources are marked not citable. I would put my name to it. The remaining items are minor and need no further review round.

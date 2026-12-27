# D-0280: T4.2b r1: the runner writes only to a run's own folder, or as a test to a folder with no results folder anywhere above it; corrects D-0277 on folders inside a run's

- Date: 2026-12-25T05:53:19Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor T4.2b r1, blocking. D-0277 says of a folder without a ledger record that nothing in it can be cited, since no ledger run has that folder. That is wrong for a folder inside a run's own: the harness hashes subfolders into the run's record. Checked on 735eb50's runner in a throwaway lab with the real ./h (scratch): a run filed official, dev, basestock, whose command pointed HARNESS_RUN_DIR at a new subfolder x, played naive there; the run ended ok, x/episodes.jsonl was among its recorded files, and a claim on an analysis of it was accepted. In a run filed tune, the same with HARNESS_RUN_KIND=official gave a non-null static_profit (D-0103). A folder inside run A that carries run B's id was compared with B's record while its files landed in A.

## Options considered

(a) refuse every folder below the results folder that is not a run's own; (b) compare such a folder with the record of the run that holds it; (c) leave it to the reader of the ledger's cmd

## Decision

(a). A run's own folder is one directly in a results folder, with no other results folder above it, and only there is the ledger's record looked up. A test plays only where no part of the resolved path is called results, whatever its letter case. Everything else is refused before any episode. This replaces the words about the folder in D-0277's rule for runs without a record, and corrects its sentence: what cannot be cited is what lands outside the results folder and stays there. The rest of D-0277 stands.

## Why

No planned program needs a subfolder (the lead's answer): one run calls the runner once, and one call takes many worlds and seeds. (b) would let one run hold several episodes.jsonl files, one per folder, for every later reader to find. (c) finds it after the fact. Letter case is ignored because the Mac's disk ignores it, so RESULTS and results open the same folder. COST: a checkout that itself lies below a folder called results is refused, which fails on the safe side. NOT COVERED: a command that plays outside the results folder and copies the files into the run's folder afterwards, which only a reader of cmd can see.

## How we would know it was wrong

a ledger run is found with an episodes.jsonl below its own folder's top level that evaluate.py wrote after this change; or a planned program turns out to need more than one call of the runner in one run; or a correct run is refused because of where its checkout lies

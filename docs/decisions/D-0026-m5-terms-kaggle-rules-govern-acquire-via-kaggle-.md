# D-0026: M5 terms: Kaggle rules govern; acquire via Kaggle only; fitted parameters unpublished until Q-020 (reasoning corrected for rule 8.B)

- Date: 2026-12-23T01:27:15Z
- Actor: calibration-analyst
- Session: S-0001
- Task: T1.4
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0024

## Context

D-0024 rested partly on the rules being silent on derived parameters. Review r1 (docs/reviews/task-T1.4__integrity-auditor__r1.md, blocking finding) showed rule 8.B is not silent on models. Re-read 2026-12-22 20:21 EST, identical in both M5 tracks: whoever publicly shares Competition Code (8.A: code developed in connection with or based upon the Competition Data) is deemed to license it under an OSI licence that 'in no event limits commercial use of such Competition Code or model containing or depending on such Competition Code'. A.1 asks the same of winners' models and 8.C of open-source code in a submission's model. 7.A still limits the data to non-commercial use and 7.B still forbids publishing it. The organisers' paper S9 (read 2026-12-22 from their Drive copy) states no data licence and points to Kaggle for the rules.

## Options considered

(a) as D-0024: Kaggle rules govern, acquire only via Kaggle under Hari's acceptance, fitted parameters unpublished until Hari answers Q-020 as amended by the T1.4 ledger note; (b) read 8.B (reading 2 in memo section 5) as licensing M5-fitted models for commercial use and publish parameters now; (c) read 7.A (reading 1) as binding parameter files to non-commercial reuse and publish them with a non-commercial note now.

## Decision

(a), unchanged from D-0024: the Kaggle rules are the governing M5 terms; T2.1 acquires M5 only through Kaggle under Hari's own acceptance; no fitted-parameter file is published until Hari answers Q-020 as amended. Our released code carries an OSI licence with no commercial limit (Apache-2.0, D-0016), as 8.B requires if the rules bind.

## Why

The text supports both readings of how 8.B and 7.A apply to a fitted-parameter file, and an agent cannot settle a licence question. Publishing now under (b) or (c) would pick one reading for Hari and could not be undone in a public repository. Options (a) and (b) of Q-020 (publish none; pooled ranges in the paper) hold under either reading, so the research loses nothing by waiting.

## How we would know it was wrong

The sponsor (University of Nicosia) or Walmart states terms for the post-competition release, or answers how 8.B applies to fitted models; or counsel Hari consults settles the 7.A/8.B reading; or Hari's answer to Q-020 makes the work commercial, in which case M5 may be dropped for a fallback.

# D-0397: The claims of H1, H3 and H5 wait for the recount of the fallback days, and each sentence under H1 to H5 is one claim

- Date: 2026-12-28T09:13:48Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Two readings on which keys the registered run writes; neither touches a statistic, a pair or a test. (1) D43 and event 3760: until T4.9 and the recount of sft-v1 are on file, a result against a model arm stands with the words 'not yet counted again', and a key without those words is what gets cited. (2) D45, found by T3.7e's author: 13.2 fills every field of the fixed sentences from claims, and ./h check refuses a typed decimal, but confirm.py printed figures in its sentences that no claim held, so the paper could not have printed them.

## Options considered

(1) Claims at once; or none for a comparison with an arm that waits. (2) A claim for each figure in a sentence, which changes the places that fill the 47 templates with a field in confirm.py; or each sentence as one claim; or nothing.

## Decision

(1) None for a comparison of H1, H3 or H5 while one of its arms waits, and none for the family's verdict and sentences while one of its comparisons does. H2 and H4 are not touched. The tables, sentences.json and result.json show the outcome all the same, with the words beside it. (2) Each sentence whose place names one of the five families is one claim as a whole, with the key sentences.<place>.<results or abstract>.<number>.

## Why

(1) is prof-stats' ruling. (2) A whole sentence cannot have two of its figures exchanged in the paper, needs one function, and leaves the reviewed templates alone. prof-stats has D45 for a ruling; until then this stands. Tried in throwaway labs of the harness's own test kit, with tools/harness.py of main at 62738ec7 and with the patch of docs/ops/harness_patch on top: 27 constructed sentences went from claims.json to claims.tex word for word, C7 passed, and a typed 0.235 beside them still failed C8. No TeX program is on this machine, so none has been set in type.

## How we would know it was wrong

a claim of H1, H3 or H5 exists before its recount is on file, H2's or H4's claims wait, or a sentence breaks when the paper is set in type.

# D-0308: Whose words hold for the world generator's ten gaps, and seven points that the list had missed

- Date: 2026-12-27T21:23:26Z
- Actor: lead
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.6c's list (docs/review_responses/T2.6c-gaps.md, 8ae5adc) names ten points that env_spec 5.2, 10, 13, 14.7 and 17 and protocol 3.5, 5.1, 7.5, 8.6, 8.8 and 10.10 leave to the generator. prof-or (event 2873, corrected by 2881 and 2883), prof-stats (2875, corrected by 2879) and integrity-auditor (2878) ruled on them, each before reading the others. All three take the list's reading on every point. They differ in words, in who may open a file about the test stores and until when, and each adds points the list had missed. They then checked how the lead had joined their words (events 2886, 2887, 2888) and asked for repairs, which are in. D-0305 asks that the generator's gaps are settled before T2.4 first reads M5.

## Options considered

(a) One reviewer's words for each gap, as they stand. (b) The words of the reviewer whose field it is, with another's sentence where it closes a hole, joined by the lead and checked by all three. (c) Leave the points to the generator's author and disclose them later as deviations.

## Decision

(b). docs/review_responses/T2.6c-words.md is part of this decision. It gives the text of the items V1 to V17, who wrote it, what needs no text in the two documents, and who approves. V1 to V6, V11 and V12 go to Hari with the other amendments. protocol-author writes them as replacement text; prof-stats, prof-or and integrity-auditor review it in contexts that did not rule. The generator's code follows these words now. It is reviewed and frozen by path and hash together with the fitting code before T2.4 reads an M5 sales or price value. The worlds are frozen as soon as T2.6 has written them, and no longer at T2.12 (V12). The three who ruled state in their notes that they have worked out no world key, no hash of a world ID and not which worlds a format would pick; the same holds for the lead.

## Why

Gap 1 picks the six test worlds of the language-model arms, gap 3 the draws of every world, gap 4 which sealed worlds exist, and gap 6 whether anybody can lean a tuning choice on the test stores. None of them can be settled fairly once a parameter file exists. (a) would lose real repairs: integrity-auditor's folder for S8's worlds, prof-stats' rule that no draw is worked out from an open key, prof-or's rule that every world is written again when any value changes.

## How we would know it was wrong

Two base worlds share an ID or a key. Or an analysis on P_test holds more than 120 pairs for an arm. Or a number of a test store stands in an open file, a report or a brief before V6 allows it. Or somebody who proposed or ruled had worked out which worlds a format of the ID would pick. Or a gap of the generator turns up only after the first read of M5.

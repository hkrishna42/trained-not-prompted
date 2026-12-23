# D-0058: Protocol worlds v2: chain-wide quantities from train-and-dev stores apply to every world; test-store data enters only test worlds' item-store fits; six-point split test; SKU positions in hash order

- Date: 2026-12-23T03:01:37Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0040

## Context

T1.5 r1, prof-stats M9: the split test was too narrow and L2 was ambiguous about pooling test-world parameters with train stores. env_spec r1: D-0045 fits the elasticity point estimate chain-wide on train-and-dev stores and applies it to every world (spec 5.2 step 1, P10); D-0047 fixes SKU positions across worlds in protocol 3.4's hash order.

## Options considered

L2: test-world parameters only from test stores (purer, but contradicts spec 5.2's chain-wide elasticity); allow any pooling across the boundary; chain-wide quantities from train data for every world, item-store quantities of test worlds from test stores only.

## Decision

Everything in D-0040 stands except: L2 now says chain-wide quantities (elasticity point estimate, price bounds P19-P20, case-pack statistic P22) are fitted only on train-and-dev stores up to the last dev day and apply to every world; item-store quantities of test worlds may use test stores' own data up to T, pooled only within the test stores; no test-store data enters a chain-wide quantity or a train or dev parameter. The split test asserts six things (store-window and draw disjointness, window disjointness and gaps, reserve store unused, fit-data provenance, the SKU rule read no test or reserve sales, draws within the spread rule). The 50 items take positions 1 to 50 in SHA-256 order of 'prereg-v1|sku|item_id'. The elasticity draw is env_spec 5.2's ratio r. The consequence, test worlds sharing items and chain-wide elasticities with train worlds, is stated in protocol 11.2 and scopes every H1 and H2 sentence.

## Why

The spec ties margins to a chain-wide elasticity, so test worlds necessarily share it; saying so, and keeping test-store data out of everything train-side, is the honest boundary. The added assertions cover the leak most likely in practice, calibration pooling.

## How we would know it was wrong

T2.4 finds item-store parameters of the test stores cannot be fitted without pooling across the boundary; or the split test cannot see calibration inputs because the calibration run does not record them (then T2.4 must record its input rows).

# D-0040: Protocol worlds: stores by SHA-256 order within state (3 test, 1 reserve, 6 train/dev); 180-day windows placed back from the last day with 28-day gaps; 36 train, 6 dev, 12 test worlds; 50 Foods SKUs in five volume strata

- Date: 2026-12-23T02:30:44Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Draft v0 gave default counts (24 train, 6 dev, 12 test, 1 reserve) and left the store and SKU selection rule open. env_spec sec. 18 needs SKUs priced in every week of each window and the R_ref = 26 weeks before it, and windows starting at least R_ref weeks after the first data day. M5: 10 stores in 3 states, days 1 to 1,941 (Competitors' Guide, as quoted in docs/data_licence_memo.md). Q-020 leaves M5 open.

## Options considered

Stores: random draw with a library RNG, hash order, or hand-picked. SKUs: top 50 by volume; random among eligible; volume-stratified with hash picks. Train windows: v0's 24 worlds, or every complete window that meets the R_ref constraint.

## Decision

Hash order (SHA-256 of 'prereg-v1|store|id') within state: first store per state is test, second store of the largest state is reserve, the rest train/dev. Windows: test T-359..T-180 and T-179..T, dev T-567..T-388, 28-day gaps, train windows of 180 days back from T-596 while the start is after day 7*R_ref (M5: six windows, 266 to 1,345). Worlds: 36 train (6 stores x 6 windows x 1 draw), 6 dev, 12 test (3 stores x 2 windows x 2 draws). SKUs: Foods, priced every week from 7*R_ref days before the earliest train window to T in every non-reserve store, at least 10% non-zero sales days on train data, ranked by train volume into five equal strata, 10 per stratum by SHA-256 of 'prereg-v1|sku|item_id'. Leakage rules L1 to L4; reserve store unused before G7.

## Why

Hash order is reproducible with any tool and no RNG version; one test store per state keeps every state in the test set. Every window that meets the spec's history constraint is used, since dropping some would be an unexplained choice. Strata keep slow sellers, which the top 50 would drop and which make the store harder for every arm; nothing in the rule reads fit quality, price variation or test-window sales.

## How we would know it was wrong

T2.1 finds fewer than two stores in some state, or a different T; or fewer than 50 items are eligible; or Hari's Q-020 answer moves the work to a fallback whose stores or series length the rule cannot accommodate (an amendment, protocol sec. 14).

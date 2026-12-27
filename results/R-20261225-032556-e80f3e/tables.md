From the rows of R-20261225-030856-0454d8: development on assumed values. Estimate over true mean by 30-day block.

**Slow perishables at `s_b` = 1**

| | | SKU-episodes | SKUs | blocks 1 to 6 | true demand over its mean |
|---|---|---|---|---|---|
| (g), short life | dropped at least once | 78 | 8 | 1.00, 0.94, 0.91, 0.90, 0.87, 0.84 | 1.02 |
| (g), short life | never dropped | 2 | 1 | 1.12, 1.05, 1.06, 1.18, 1.07, 0.96 | 1.15 |
| (a), short life | ends at exactly 0 | 21 | 4 | 0.69, 0.40, 0.27, 0.15, 0.10, 0.02 | 1.06 |
| (a), short life | does not | 59 | 7 | 1.16, 1.22, 1.19, 1.36, 1.13, 1.20 | 1.03 |
| (g), medium life | dropped at least once | 50 | 6 | 0.91, 0.75, 0.75, 0.70, 0.67, 0.62 | 1.01 |
| (g), medium life | never dropped | 30 | 4 | 1.02, 0.96, 1.03, 1.02, 0.93, 0.93 | 0.99 |
| (a), medium life | ends at exactly 0 | 25 | 3 | 0.67, 0.52, 0.28, 0.20, 0.24, 0.11 | 0.98 |
| (a), medium life | does not | 55 | 7 | 1.03, 1.04, 1.09, 1.07, 1.01, 1.02 | 1.03 |

**Block 6 minus block 3, slow perishables**

| | 1/3 | 0.481 | 0.693 | 1 | 1.442 | 2.080 | 3 |
|---|---|---|---|---|---|---|---|
| (g), short life | -0.070 | -0.081 | -0.072 | -0.072 | -0.038 | +0.042 | +0.086 |
| (g), medium life | -0.114 | -0.106 | -0.108 | -0.124 | -0.086 | -0.036 | -0.064 |
| (a), short life | -0.107 | -0.098 | -0.053 | -0.055 | -0.124 | -0.051 | -0.018 |
| (a), medium life | -0.109 | -0.106 | -0.104 | -0.096 | -0.099 | -0.104 | -0.140 |

**(g) by SKU at `s_b` = 1**

| SKU | class | a day | `x` | pays | days dropped | episodes with a drop, of 10 | block 6 | with a drop | without | profit an episode |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | short | 0.05 | 0.09 | no | 100% | 10 | 1.10 | 1.10 |  | -2 |
| 1 | medium | 0.06 | 0.29 | no | 95% | 10 | 0.76 | 0.76 |  | -5 |
| 3 | short | 0.07 | 0.12 | no | 100% | 10 | 0.74 | 0.74 |  | -3 |
| 4 | medium | 0.08 | 0.42 | no | 98% | 10 | 0.30 | 0.30 |  | -2 |
| 6 | short | 0.10 | 0.18 | no | 100% | 10 | 0.87 | 0.87 |  | -6 |
| 7 | medium | 0.11 | 0.56 | yes | 82% | 10 | 0.64 | 0.64 |  | -7 |
| 10 | short | 0.16 | 0.24 | no | 100% | 10 | 0.90 | 0.90 |  | -14 |
| 11 | medium | 0.18 | 0.85 | yes | 31% | 10 | 0.64 | 0.64 |  | 11 |
| 13 | short | 0.23 | 0.34 | no | 99% | 10 | 0.83 | 0.83 |  | -12 |
| 14 | medium | 0.26 | 1.15 | yes | 24% | 8 | 0.73 | 0.69 | 0.88 | 29 |
| 16 | short | 0.32 | 0.48 | no | 98% | 10 | 0.72 | 0.72 |  | -13 |
| 17 | medium | 0.36 | 1.54 | yes | 4% | 2 | 0.85 | 0.87 | 0.84 | 62 |
| 20 | short | 0.51 | 0.64 | yes | 76% | 10 | 0.73 | 0.73 |  | -14 |
| 21 | medium | 0.58 | 2.30 | yes | 0% | 0 | 0.99 |  | 0.99 | 122 |
| 23 | short | 0.73 | 0.91 | yes | 18% | 8 | 0.86 | 0.84 | 0.96 | 34 |
| 24 | medium | 0.82 | 3.06 | yes | 0% | 0 | 0.95 |  | 0.95 | 181 |

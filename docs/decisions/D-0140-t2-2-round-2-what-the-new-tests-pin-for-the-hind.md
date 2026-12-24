# D-0140: T2.2 round 2: what the new tests pin for the hindsight shocks, the model channel and the parameter-file loader

- Date: 2026-12-24T02:02:03Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's T2.2 r1 review (majors 1 and 2, question 5) and the T2.3 build plan's D5 asked for tests the spec states only in outline: the map from privileged('hindsight')['shocks'] to demand, the keys and values of privileged('model'), and the loader rules of env_spec 1.3.1 section 0 and item 15 against configs/params/operating_t25.json. protocol-author is settling some of the same points in env_spec 1.3.2; where it rules otherwise, these tests follow it.

## Options considered

Pin each point now and mark it provisional, or leave the tests unwritten until 1.3.2. Waiting would leave T2.3 without tests for its loader and channels.

## Decision

(1) Shocks: row W+d of shocks is day d (-W..T-1); demand is the generalised inverse CDF, the smallest x with F(x) >= u, at the price charged after clipping; a neighbour is accepted only at a CDF step within 1e-9 of u. (2) privileged('model') holds at least simkit.MODEL_KEYS: t, T, shift, lead_time, shelf_life, unit_cost, holding_rate, elasticity, demand_scale, log_base, dispersion, zero_share, lambda_max, order_fee, disposal_rate, lost_sale_penalty, terminal_value, picking_share, at section 12's true values; no float in any value equals a shock, no array equals realised demand; 'hindsight' is the same plus shocks. (3) Loader: storegym.params.load(path) returns rows keyed by ID or raises ValueError naming the ID; a section 15 ID absent from the file or a label outside DATA/CITED/ASSUMPTION counts as unlabelled; CITED needs a non-empty cited list, and a CITED row that keeps a range needs range_basis with label ASSUMPTION and a decision (D-0130); P30's default must equal the file's classification_band unless that record carries deviation_decision; params.assign_params(rows) equals storegym.assign.DEFAULTS; params.elasticity_source(beta_tilde, s, band) applies 5.2 step 2, with wrong_sign taking precedence for beta_tilde >= 0 (the table's edge_elastic row has no sign condition). The per-SKU rules (no source, a source that disagrees with 5.2) wait for T2.4's per-SKU format; until then a file with complete rows and no SKU section loads. (4) phi in the random worlds is 0, 0.25 or 1, so floor(phi s + 0.5) is exact in binary.

## Why

Each pin is the most literal reading of the spec's words where they exist (section 0's refusal list, 5.2's table, 14.4's 'every true parameter'), and the narrowest choice where they do not. Naming the offending ID in the error makes a refusal diagnosable. The loader belongs to the simulator because section 0 says 'the simulator refuses to load a parameter file'.

## How we would know it was wrong

env_spec 1.3.2 names other keys, rows or rules, or T2.4's per-SKU format cannot carry a source per SKU; then the tests are revised to the spec with a note, and this decision is superseded.

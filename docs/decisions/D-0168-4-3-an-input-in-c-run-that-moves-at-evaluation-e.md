# D-0168: 4.3: an input in C_run that moves at evaluation enters the network as its end-of-training value plus its move divided by a structural scale fixed in attempt 0's hashed file from env_spec 10's units (a unit count by the SKU's capacity, an indicator or a multiplier by 1), never by a spread estimated from training; the untrained-input share is stated to bound frequency, not effect, and to detect new values of single inputs, not new combinations (prof-or M1, m1, G1 r7)

- Date: 2026-12-24T04:23:29Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

G1 r7, prof-or M1. 4.3 leaves the normalisation of inputs outside C, C_run included, to attempt 0. Under a running mean-and-std normaliser, an input whose training spread is zero is divided by sqrt(epsilon) when it moves, so the first unit in a never-filled deep age bin, or the first event in a calendar column no train window held (prof-rl's example), reaches the clip and meets first-layer weights that never received a gradient. untrained_input_days counts how often that happens, not how much the action changed. Such moves can occur at nominal test, so inside H2, and at the demand-level-down levels. Holding C_run is rejected (D-0159), because it would blind the policy to real stock. prof-or m1: the count is per input, so a new combination, such as perishable stock older than its book shelf life under the shared layout, can occur with a share of 0. No PPO code exists.

## Options considered

(a) a structural scale: an input in C_run, when it moves, is scaled by a scale fixed in attempt 0's hashed file from env_spec 10's units, never by a spread estimated from training; (b) a raw-unit floor of 1 on every estimated spread; (c) leave the normaliser to attempt 0, and state that the share bounds frequency, not effect

## Decision

(a), with (c)'s statements. For an input in C_run the network receives the normalised value it received at the end of training plus (x - x_train)/s. Here x_train is the input's single training value and s its structural scale. Attempt 0's file fixes s per field from env_spec 10's units, never from data: a count of units is scaled by the SKU's capacity, an indicator, a one-hot entry or a price multiplier by 1, and the file states any other field's scale. At x = x_train this is exactly what the network saw in training, so it is a no-op wherever the input sits at its training value. T3.4 records the scales with the normaliser's own constants (its epsilon and clip), and T3.6 re-records them for the frozen configuration. Where the untrained-input share is printed, the paper says it bounds how often an untrained input moved, not how much the action changed, and that it detects new values of single inputs, not new combinations. It cites T3.6's record of the scales and the normaliser.

## Why

(a) takes epsilon and the clip out of the response to an untrained input. A move then reaches the network at the size of an ordinary input (stock as a share of capacity, an event as a unit step), so its effect is bounded by the design, not by a numerical constant. The effect still passes through weights that training did not shape, so the frequency-not-effect statement stays true and is printed. (b) still lets a count of tens of units arrive at tens of spreads, so it reaches the clip. (c) alone leaves an artefact of unbounded size inside H2 on event days and deep-stock days, with only its frequency known. (a) changes nothing in training, nor on any observation where C_run sits at its training value, so tuning is unaffected except where the evaluator meets such a move, and then by the same registered rule.

## How we would know it was wrong

A frozen checkpoint's record shows an input in C_run scaled by an estimated spread; or a scale in attempt 0's file is computed from data; or the paper prints the untrained-input share without the frequency-not-effect and single-input statements.

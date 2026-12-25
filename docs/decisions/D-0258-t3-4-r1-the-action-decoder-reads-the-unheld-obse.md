# D-0258: T3.4 r1: the action decoder reads the unheld observation, so its inventory position counts the true stock on order; the network's inputs stay held. Supersedes D-0216 in what the decoder reads, and nothing else

- Date: 2026-12-25T02:04:05Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0216

## Context

prof-rl T3.4 r1 (major): train.Policy gave decode() the held observation, so its inventory position counted the pipeline as 0. The level is an order-up-to target, so at a longer true lead time the arm re-orders each day stock already on its way, until the simulator's capacity clip stops it. D-0216 stated that choice without its alternative. Protocol 4.3 writes the hold for the feature map's outputs in C ('the hold acts on the feature map's un-normalised outputs, before any normaliser') and says the feature map runs on the unheld observation; its reason is first-layer weights that training never shaped. It says nothing about the action decoder, which is a fixed formula with no weights. H4's lead-time paragraph (protocol 1, 'The lead-time direction leans towards support by design') and 8.6's sentence explain the lean by inputs the policies 'cannot have learned', and ask only whether a feature carries stock on order. ppo-ref (8.8) trains at lead time +6 with pipeline outside its C, so its decoder reads the pipeline under either reading. What has been seen: no PPO episode at a shifted lead time has been scored (the only ones are inside unit tests on small configurations, d_L = +1 over at most 10 days, whose profits no one reads); I have read no score of any arm at a shifted lead time; the four registered runs that contain lead-time-shifted episodes are T3.3's bounds checks of the reference planners (R-20261224-202152-85bc3f, -213052-936292, -224725-5e4eaf, -235407-3efd3d), whose figures I have not read and which hold no PPO episode.

## Options considered

(a) keep D-0216: the decoder reads the held observation (pipeline 0 at evaluation). At lead time +k the arm orders the same stock again each day, its inventory position runs to capacity, and the simulator's order clip, overstock and (for perishables) spoilage follow: behaviour set by the formula, not by training. It adds a lean towards H4's support in the lead-time direction beyond the one 4.3, H4 and 8.6 describe, and makes ppo's transfer gap to ppo-ref at +6 mix the decoder's blindness (ppo only) with what training learned. (b) the decoder reads the unheld observation: its inventory position is on hand plus the true pipeline, as H*'s formula uses it (4.10). The network still has no trained response to stock on order (its pipeline inputs are held), so its target, fitted at lead time 1, is too low for a longer lead time and the arm under-orders: the lean that remains is the one the protocol describes. ppo and ppo-ref then share one decoder, so 8.8's gap measures training alone.

## Decision

(b). train.Policy.act and train.SkuVec.step decode on the observation as the arm view gives it; the hold still acts on the network's inputs only. describe() reports the decoder's fields, that it reads the unheld observation and that it reads stock on order. Which option a critic could call built in our favour: (a), because it makes the trained arm fail under a lead-time shift by construction, which supports H4's confirmatory claim in that direction. A critic could call (b) generous to ppo against H*, but it gives the arm only the inventory position H* reads from the same observation field, by the same arithmetic, and nothing it could learn from. 8.6's lead-time sentence needs to name the decoder; the draft is in docs/review_responses/T3.4-round1.md for protocol-author (the protocol is not edited here). No number of the T3.4 cross-check changes: at lead time 1 the pipeline is empty in training (the held-input check enforces it) and on every evaluation observation, and the two rules give the same action there (test over all 1,200 observations of t34-reduced-1's 20 evaluation episodes, every level for every SKU; and an equivalence run of the training path).

## Why

An order-up-to level is a target for the inventory position the simulator itself measures and clips on, so the decoder should measure it the same way; reading a zero pipeline turns the action's meaning into 'order this much more every day', which no training shaped. 4.3's hold exists for network inputs whose weights were never trained; the decoder has no weights. (b) takes a formula-made artefact out of H4's lead-time result and keeps the lean the protocol already discloses, and it makes ppo-ref's comparison clean.

## How we would know it was wrong

The board or Hari reads 4.3's hold as covering the decoder (then (a) is restored by decision before T3.5's hash, and 8.6 states the larger lean); a test or audit shows the new rule's action differs from the old one on an observation with an empty pipeline; T3.9's audit finds that the decoder's use of the pipeline lets the arm exploit something H* cannot; or 8.6's lead-time sentence goes to the freeze without naming the decoder.

# D-0266: T3.4 r1: D-0214's 'the policy reads stock on order nowhere' is withdrawn: since D-0258 the network reads no stock on order and the action decoder does. Supersedes D-0214 in that sentence only; D-0216's 'meets stock on order nowhere', already superseded by D-0258, is withdrawn with it

- Date: 2026-12-25T02:26:20Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0214

## Context

D-0214's choice ends: 'No unheld input reads pipeline, and the action decoder reads the held observation, so the policy reads stock on order nowhere.' D-0216's why says the trained policy 'meets stock on order nowhere'. D-0258 (prof-rl T3.4 r1) made the decoder read the unheld observation. test-engineer T3.4 r1 (M2) asked for a test of what the policy reads, and the lead asked that every text still saying 'nowhere' be corrected. Decisions are immutable, so the correction is a new decision. 8.3, 8.6 and H4 read this record.

## Options considered

(a) a decision superseding D-0214 in that sentence, naming D-0216's; (b) a ledger note; (c) leave it to D-0258

## Decision

(a). The record now reads: under attempt 0's layout and feature map, no network input reads stock on order: every input built from pipeline is held (pipeline passes through raw and is in C), and no unheld input's declared sources include pipeline (describe()['stock_on_order_read_by_an_unheld_input'] is false). The action decoder reads the unheld observation and counts stock on order in its inventory position (describe()['action_decoder'], D-0258). Tested: with the pipeline full and emptied the network's input is identical and the order differs (test_the_network_does_not_read_stock_on_order_and_the_decoder_does), and every feature reads exactly its declared sources (test_each_features_declared_sources_are_the_fields_it_reads). The rest of D-0214 stands.

## Why

A decision that 8.6 and H4 read must not say what the code no longer does; D-0258 superseded D-0216 only in what the decoder reads, so D-0214's sentence and D-0216's claim needed their own correction.

## How we would know it was wrong

Any record, docstring or response still says the policy reads stock on order nowhere; either test above fails; or a feature reads pipeline without declaring it.

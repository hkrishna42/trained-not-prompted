# D-0178: order_clips and price_clips count only env_spec 6's clips, as the arm view flags them, the same for every arm. The text wrapper's set-down of an order above Q_max to Q_max is not a clip: it is counted as its own field, order_qmax_setdowns (language-model arms, SKU-days), written to episodes.jsonl by the language-model runner and kept out of the summary's eight counts (prof-or T2.3b r3 major 1; protocol 9.4, 5.1; env_spec 14.2)

- Date: 2026-12-24T05:21:07Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's T2.3b round-3 review, major 1, and question 2. env_spec 14.2 says an order above Q_max 'is set to Q_max and then clipped like any other' and that 'every fallback and every clip is counted'. Protocol 5.1 defines order_clips as 'SKU-days clipped, env_spec section 6', which is the view's clip, and 9.4 takes the counts 'from env_spec's counts'. So nothing decides whether the set-down counts. If it did, the view could not derive order_clips: a reply above Q_max with headroom of at least Q_max cases is set down by the parser and never flagged by the view. Prices have no set-down. A grid price outside the SKU's allowed range is passed on and clipped by the view (env_spec 6), and a price that is not a grid price makes the field unusable (fallback_sku_fields). D-0169 fixes the summary's counts as exactly protocol 9.4's eight, and T2.3b's merged tests pin them. Under D-0177, T4.5's runner produces and checks all eight, and storegym.text.Recorder prints them as given. No official run exists.

## Options considered

(a) order_clips and price_clips are env_spec 6's clips only, the same for every arm; the set-down is a separate count, order_qmax_setdowns, in episodes.jsonl for language-model arms and outside the summary's eight; (b) order_clips counts a SKU-day if the set-down or the view's clip reduced it; (c) a ninth summary count for the set-down

## Decision

(a). Protocol 9.4 and 5.1 state that price_clips and order_clips are the SKU-days that env_spec 6 clips, as the view's info flags them: the allowed price range, the constrained regime's rule and the capacity headroom. They mean the same for every arm. The wrapper's set-down of an order above Q_max is counted as order_qmax_setdowns, the SKU-days on which a reply's order exceeded Q_max. The language-model arms' runner writes it, it is null for other arms, and it is reported beside the clip counts for each language-model arm (5.5, 9.4). A set-down SKU-day whose Q_max order is then clipped by capacity counts in both. env_spec 14.2's sentence names the new count and says that the set-down is not a clip. The summary's eight counts are unchanged, so T2.3b's tests and D-0169 stand.

## Why

(a) keeps order_clips derivable from the view and comparable across arms. PPO's and pac's action spaces cannot exceed Q_max, so for them the count is the view's anyway. It also keeps the set-down visible, as 14.2's 'every ... is counted' requires, without changing the summary that T2.3b's merged tests pin. (b) would make order_clips mean one thing for language-model arms and another for the rest, and would need the runner to rewrite a field 5.1 takes from the episode record. (c) would break D-0169's exactly-eight contract and T2.3b's tests, needing a new fail-first run, for a count the reflection does not need.

## How we would know it was wrong

An order_clips or price_clips value in episodes.jsonl or in a summary differs from the view's env_spec 6 flags; or a language-model episode has a reply above Q_max that order_qmax_setdowns does not count.

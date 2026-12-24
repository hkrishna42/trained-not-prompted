# D-0244: T4.2: readings of protocol 9.3 and 9.4 on notes and counts: on a whole-day fallback the notes last written stand; fallback_sku_fields counts fields, on days whose reply parsed; notes over the cap keep their longest start that fits

- Date: 2026-12-24T23:37:25Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

9.4 defines the whole-day fallback by its actions only and does not say what happens to the notes. It counts 'some SKU fields unusable' as fallback_sku_fields, without saying whether a SKU with both fields unusable counts once or twice, or whether a whole-day fallback, on which parse_reply marks every field, counts here too. 9.3 caps the notes at 2,000 tokens, 'truncated to the cap', without saying which part is kept.

## Options considered

Notes on a fallback day: (a) kept; (b) emptied. Count: (c) unusable fields on days whose reply parsed; (d) SKU-days; (e) also every field of a whole-day fallback. Cut: (f) keep the start; (g) keep the end

## Decision

(a), (c), (f). A reply that parses always replaces the notes, with empty notes if it gives none (D-0180). A refusal is a whole-day fallback even if its text would parse. order_qmax_setdowns counts every set-down parse_reply reports, also where the same SKU's price was unusable (D-0178's wrong-if). Half of a surrogate pair in the notes, which only a JSON escape gives and UTF-8 cannot hold, becomes '?'. The prompt tells the model the rules for the notes.

## Why

(a): the model wrote no new notes, so the last ones are still 'the notes it wrote'; (b) would add a loss of memory that 9.4 does not state, and for transport errors would charge the model for the provider's fault. (c): each event is counted once under its own name, as 9.4's table has it, and the name says fields. (f) is what truncating means, and the model is told. The rules are the same for every model and were written before any model was called.

## How we would know it was wrong

protocol-author's amendment reads any of these otherwise before T4.4's freeze; or an episode's four whole-day counts plus its parsed days do not sum to 180

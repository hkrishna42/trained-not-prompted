# D-0180: T2.7, env_spec 14.2: where 14.2's reply rules are silent: the reply is one JSON object, alone or in one Markdown code fence; a price at which two grid levels meet maps to the level nearest list; yesterday's index is read from o_t's price_hist; the parser reports each field and leaves the counts' definitions to protocol 9.4

- Date: 2026-12-24T05:35:06Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 14.2 (D-0034) says what a usable price and order are and what a SKU with an unusable field gets, and protocol 9.3 says the response is one structured object with a price and an order for every SKU and the new notes. Neither gives the reply's syntax. Section 6's rounding gives two grid levels the same price at list prices of 0.09 or less (adjacent levels differ by 10 P in floor((P m + 50) / 100)), and 14.2 says only that the parser maps a price to its grid index. 14.2 does not say where yesterday's index comes from. D-0177 sends the definition of order_clips to protocol-author, and 9.4 does not say whether fallback_sku_fields counts fields or SKUs. 9.5 forbids changing the wrapper or the action schema during prompt tuning, so the form is fixed now, for every model.

## Options considered

Form: (a) JSON only; (b) JSON alone or inside one Markdown code fence; (c) the first {...} found anywhere in the reply; (d) a line-based text form. Two levels at one price: nearest list, lowest, highest, or unusable. Yesterday: state kept in the wrapper, or o_t's price_hist. Counts: the parser decides them, or it reports each field and protocol 9.4 decides.

## Decision

(b): {"skus": {"S01": {"price": p, "order": q}, ...}, "notes": "..."}, alone or inside one fence; p and q are JSON numbers or strings holding a decimal number, read exactly (Decimal); a reply that is not such an object, lacks a skus object, or repeats a key in any object is unparseable as a whole (9.4's fallback_days_parse); labels outside S01..S<N> and other keys are ignored; notes is returned as given if it is a string, else empty. Two levels at one price: the level nearest list (5). Yesterday's index: the grid index of the last column of o_t's price_hist, the charged level, which is list on day 0. The parser, storegym.text.parse_reply(reply, obs, action_space), returns the action and, per SKU, price_unusable, order_unusable, fallback and order_set_down (an order above Q_max set to Q_max), with parsed; storegym.text.fallback_action(obs) is the whole-day fallback. Which of these fallback_sku_fields and order_clips count is protocol 9.4's (D-0177).

## Why

(a) would give a whole-day fallback to a reply that is unambiguous but fenced, a presentation habit of models without a JSON mode, which weakens the prompted baseline H1 needs at full strength; (c) repairs free text, which 9.4 rules out, and is ambiguous when a reply holds two objects; (d) is not the structured object 9.3 names. A repeated key leaves the reply's intent ambiguous, and taking either value would be a repair. Nearest list is unique, because levels at one price are adjacent and the allowed range is contiguous and holds list, and it is inside the allowed range whenever any of the tied levels is, so a listed price is never clipped for the tie; the charged price is the same whichever level is taken. Reading o_t keeps the parser a function of the observation, as render is, and gives what the simulator holds under the constrained regime. Reporting every field lets protocol-author settle both counts without a change to the wrapper after the freeze.

## How we would know it was wrong

The cost pilot (T4.3) or a dev episode shows a named model's replies falling back for a reason a reader would call formatting rather than a decision (for example, prose before the fence) often enough to change its score; or a reviewer shows a reply this form reads in two ways; or protocol 9.4's settled counts need a per-SKU fact the parser does not report.

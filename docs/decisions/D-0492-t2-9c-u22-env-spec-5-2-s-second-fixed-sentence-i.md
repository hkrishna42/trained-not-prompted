# D-0492: T2.9c, U22: env_spec 5.2's second fixed sentence is replaced after the read, because it is not true of 28 of the 39 SKUs

- Date: 2026-12-28T16:42:43Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

The sentence was fixed before the recorded sales were read. It says of every SKU that is not data: 'the data did not identify the own-price elasticity to the stated precision'. The stated precision is s_i of 0.5 or less. By the count of R-20261228-160351-3886cc 28 of the 39 meet it (24 of 33 at the inelastic edge, 2 of 2 at the elastic edge, 2 of 4 with the wrong sign), and no SKU is weak. For these 28 the reason is the margin band that we assumed. prof-stats found it in T2.4's review (event 4488, second blocking finding); the lead ruled that U22 replaces the sentence (event 4494 and his message to me). Written with all these counts known, before any arm had a score.

## Options considered

(a) Keep the sentence and correct it in the texts under it, as T2.4's report does: the paper would contradict itself within a paragraph. (b) Replace it by words that are true of all SKUs that are not data and give the two reasons apart, with fields for another fit. (c) Drop the word precision and say only that the elasticity is an assumption: true, but it hides that our band overrides precise estimates.

## Decision

(b). The new sentence says that the elasticity of <n_rest> SKUs is an assumption; when an estimate is used (inside the assumed band, and at least about twice its standard error); how many fell outside the band or had the wrong sign, how many of these were precise all the same, so that our band overrides them; how many lay inside but were not precise (weak); and for how many the data did not identify the elasticity to this precision. The caveat on the stated standard error follows directly, now also with its independence of days (5.3, item 7). The sentence with <n_precise> of the draft goes, and the table gives the split by source. Corrected with it, because they lean on the same fault: 5.2's paragraph on r = 1, L4, L26, the limitations of protocol 13.1, and the draft's sentence for the abstract, where 'assumed, not estimated' becomes 'set by our assumption'. Checked and left: 5.2's first sentence, which gives the right reason for its own case; P27; 8.6's note for RQ3; D-0074, whose rule stands and now points to the new sentence.

## Why

A sentence in the paper has to be true of the numbers beside it. The old one puts on the data what our assumption did, so the change leans against us. It moves no rule, label, count, test or world.

## How we would know it was wrong

A count from the open records does not fit one of the sentences, for this fit or for a made-up one with weak SKUs or none that is precise; or a place that still blames the data for an SKU that our band overrides is found in either text.

# D-0029: T1.2 round 2: how the OR-venue, SSRN and Semantic Scholar search was run when SSRN and INFORMS pages are bot-checked and Semantic Scholar rate-limits

- Date: 2026-12-23T01:57:39Z
- Actor: literature-scout
- Session: S-0001
- Task: T1.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The prof-advisor round-1 review asked for a logged search of OR journals (MS, OR, M&SOM, EJOR, IJPE, POMS), SSRN and Semantic Scholar on misspecification and robustness of learned and heuristic pricing and inventory policies. In practice: SSRN abstract pages and INFORMS publisher pages returned a Cloudflare challenge (HTTP 403); unauthenticated Semantic Scholar keyword search returned HTTP 429 for 11 of 12 queries despite spaced retries; most OR journal full texts are paywalled.

## Options considered

(a) Block T1.2 until someone with access runs SSRN and Semantic Scholar; (b) run the journal search through Crossref filtered to the six ISSNs, cover SSRN through OpenAlex records restricted to the SSRN source, use Semantic Scholar only for the calls that succeeded (paper record, 246 citing papers of Besbes and Zeevi 2015, one keyword search), read open-access author or repository copies where they exist, and mark everything else abstract-only or unread; (c) try other routes around the bot checks.

## Decision

(b). Every query is logged with counts in docs/related_work.md sec. 6, with the refused Semantic Scholar queries listed for a rerun. Abstract-only OR items are recorded with --verified no. Brandimarte and Gioia (SSRN 2022) stays unread and is flagged as the clearest gap. Option (c) was not considered acceptable.

## Why

Crossref and OpenAlex index the same journals and SSRN, so (b) answers the review's question with a reproducible log at the cost of ranking quality and abstracts. Blocking (a) would hold up G1 for a search whose most likely result, from the venues that could be read, is already in hand. The RQ3 verdict was moved to the sceptical side ('partly done', with a strong prior against a break-even) rather than relying on the unread items.

## How we would know it was wrong

A Semantic Scholar or SSRN search with access, or a full read of Brandimarte and Gioia (SSRN 4084025) or ReStock, turns up a frozen-policy evaluation across three or more graded misspecification levels with per-level results in retail pricing or inventory that is not in docs/related_work.md sec. 1 RQ3.

# D-0030: T1.2 round 2 search route (supersedes D-0029 to correct its count of refused Semantic Scholar queries; choice unchanged)

- Date: 2026-12-23T01:59:07Z
- Actor: literature-scout
- Session: S-0001
- Task: T1.2
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0029

## Context

Same as D-0029, with one fact corrected. D-0029 said unauthenticated Semantic Scholar keyword search returned HTTP 429 for 11 of 12 queries. The accurate record: of the 12 planned round-2 keyword queries, 1 succeeded (1,157 hits), 2 were refused with HTTP 429 after six spaced retries each, and 9 were never run because the limit persisted and I stopped the batch. The Semantic Scholar paper record and the 246 citing papers of Besbes and Zeevi (2015) were retrieved. SSRN and INFORMS pages returned a Cloudflare challenge (HTTP 403); most OR journal full texts are paywalled.

## Options considered

As D-0029: (a) block T1.2 until someone with access runs SSRN and Semantic Scholar; (b) Crossref filtered to the six OR-journal ISSNs, OpenAlex including an SSRN-source filter, Semantic Scholar for the calls that succeeded, open-access copies where they exist, everything else marked abstract-only or unread; (c) try other routes around the bot checks.

## Decision

(b), unchanged. docs/related_work.md sec. 6 and 6a list the refused and the unrun Semantic Scholar queries separately for a rerun with an API key.

## Why

As D-0029. Crossref and OpenAlex index the same journals and SSRN; blocking would hold up G1 for a search whose most likely result is already in hand; (c) is not acceptable. The RQ3 verdict was moved to the sceptical side rather than relying on unread items.

## How we would know it was wrong

A Semantic Scholar or SSRN search with access, or a full read of Brandimarte and Gioia (SSRN 4084025) or ReStock, turns up a frozen-policy evaluation across three or more graded misspecification levels with per-level results in retail pricing or inventory that is not in docs/related_work.md sec. 1 RQ3.

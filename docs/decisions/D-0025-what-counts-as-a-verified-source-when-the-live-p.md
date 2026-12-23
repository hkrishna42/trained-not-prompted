# D-0025: What counts as a verified source when the live page is blocked

- Date: 2026-12-23T01:21:53Z
- Actor: literature-scout
- Session: S-0001
- Task: T1.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

In T1.1 three pages could not be read live: the M5 results paper in IJF (ScienceDirect and Elsevier API refused), the Instacart 2017 dataset post (HTTP 403), and Kaggle pages (script shell). Bibliographic metadata was available from Crossref for the IJF paper; a full Internet Archive copy (2 Dec 2026) was available for the Instacart post.

## Options considered

(a) mark verified yes whenever title/authors/year match a registry record such as Crossref; (b) mark verified yes only when the content itself was read today, from the live page or a faithful archived copy of the same URL, and record the route; (c) accept only live pages.

## Decision

(b). makridakis2022m5 is recorded verified no (metadata only); instacart2017 is verified yes with the archive URL and date in --checked; Kaggle M5 rules and Favorita are verified no. M5 facts are cited from the organisers' Competitors' Guide (m5guide2020), which was read in full.

## Why

The rule is to verify what we cite, not just that a record exists: a citation can carry claims about content, and metadata cannot confirm those. An archived copy of the same URL shows the content itself; refusing it would lose a source for no gain in accuracy, while (a) would let unread papers into refs.bib.

## How we would know it was wrong

The integrity auditor rules that archived copies do not count, or a later reading of the IJF paper shows a fact we attribute to the M5 data differs from the guide.

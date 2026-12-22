# D-0016: H4: the code licence is Apache-2.0

- Date: 2026-12-22T03:29:52Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0008

## Context

D-0008 accepted a permissive licence, repository private until G7, and left MIT versus Apache-2.0 open. In chat on 2026-12-21 Hari wrote: H4 either of them works, leaving the pick to the lead.

## Options considered

(a) Apache-2.0; (b) MIT.

## Decision

(a) Apache-2.0. The repository stays private until G7 (D-0008). The LICENSE and NOTICE files are added in the release work before G7, not now.

## Why

Both are permissive and fit the plan. Apache-2.0 adds an explicit patent grant and a patent-termination clause, so people who build on the simulator know their patent position; MIT says nothing about patents. Apache-2.0 is also common for released ML research code.

## How we would know it was wrong

Hari's startup wants to keep patent rights over ideas embodied in the simulator code (Apache-2.0 licenses contributors' patents that read on it), or a dependency or the venue requires a different licence. Either would mean switching to MIT before G7.

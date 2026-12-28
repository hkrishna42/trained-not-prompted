# D-0402: Where the one analysis run keeps captions, group definitions and what may not be public, and how the configuration tells two versions of an arm apart on development worlds

- Date: 2026-12-28T09:32:25Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Four choices of form in the run that D-0390 describes. None of them touches a statistic. They are fixed here because T3.7e, T3.7f, T3.8 and T7.2 read or write these places.

## Options considered

Captions: a column in each table, or entries in sentences.json. Groups of items: in a public table, or in files of their own. Versions of an arm (attempt 0 and the kept attempt in pilot-v1): by the order of the runs, or by the campaign's decision. Small gaps: one row for each pair with a column for each arm, or one row for each pair and arm.

## Decision

A caption is an entry in sentences.json with where = caption and the place 'table <name>'. Groups of items stand in groups.json, and what may not be public in blobs/closed.json (D-0307). The configuration's versions gives, for a campaign, the name of each version of an arm by the freeze or the configuration that the campaign's decision holds. A version without a name there, or two versions without an entry, stop the run. The list of small gaps has one row for each pair and arm.

## Why

In sentences.json a caption is held to the same rule as the sentences: each of its numbers is a claim. The order of the runs would let a rerun change which version is attempt 0. With one row for each arm only a model arm's figure waits for its recount (D32), and the other arms' do not.

## How we would know it was wrong

T7.2 cannot find a table's caption from its name, a file outside blobs/ holds what D-0307 keeps back, or an episode of one version is read as the other's.

# D-0421: The count of secondary intervals in analysis/describe.py is called intervals_of_describe and says that it is one part of 7.5's N; T7.2 adds the parts by a list of tables

- Date: 2026-12-28T12:55:59Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

7.5's N counts every printed interval outside the confirmatory list whose null value is zero, the points of the curves included. describe.py counts its own tables and called the number N of 7.5 (event 3955, major 2; the coordinator's ruling on it).

## Options considered

(a) Count all tables of the run in one place. (b) A name, a key and a note that say whose part it is, and a list by table of what T7.2 adds. Four kinds of interval are open, in N or out of it: the interval without shift, which stands in a row twice, as own and as nominal; the outermost level against pto; the second seed's; the copies of the tables under a first closing note.

## Decision

(b), with all four kinds in N. The list stands at the end of section 5 of docs/review_responses/T3.7d-expected.md, and row D49 has the four points for prof-stats.

## Why

N belongs to the paper and not to one run: pac-A's curves, the transfer gap and S15 come from other runs. A smaller N understates how many intervals were looked at, and that leans towards us, so each open kind counts.

## How we would know it was wrong

T7.2's sum leaves out a table with such an interval or counts a row twice that two runs print, or prof-stats rules otherwise on one of the four.

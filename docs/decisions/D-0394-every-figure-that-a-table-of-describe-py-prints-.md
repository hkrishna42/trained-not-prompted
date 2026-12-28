# D-0394: Every figure that a table of describe.py prints is a claim of the run, and a row that waits for the recount of the fallback days gives none

- Date: 2026-12-28T08:47:43Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

13.2 fills the paper's fields from claims, and ./h claim add takes them from a run's claims.json. The tables of 7.3 to 7.5, 5.5 and 13.5 hold several hundred figures, and nobody knows yet which of them the paper will cite.

## Options considered

(a) Claims for a list of headline numbers, chosen now. (b) A key for every figure, made from the table's name, what names the row, and the column. (c) No claims here; T7.1 takes figures out of the tables.

## Decision

(b), in one function, describe.claims_of. The value is the text that stands in the table. No key have the profile, which is a curve; a rank, which supports no claim; words; a row that says why it has no figure; and a row with a model's score before T4.9's recount of the fallback days (D43, with prof-stats). Two figures with one key are refused. Every number in a sentence of the module is such a claim or one of the sentence's fixed words, and a test holds that.

## Why

Under (a) the figures that somebody finds worth citing later would be typed by hand or need another run. Under (c) the paper's build would hold a second place where a figure is picked and formatted.

## How we would know it was wrong

the paper cites a figure of these tables that has no key, or a key changes its meaning when a row is added.

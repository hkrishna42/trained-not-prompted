# D-0385: products.py decides in one place what may stand in an open file, without a switch, and nothing is open by default

- Date: 2026-12-28T07:57:28Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Which figures of a group of items may be public follows from Hari's yes in chat (event 3506, on Q-040 and Q-042), the integrity-auditor's rules (events 3448, 3501, 3514, 3654) and D-0372, D-0379 and D-0380. S10 to S14 and 5.4's lists write about twenty tables, and a figure that slips into an open file of a public repository cannot be taken back.

## Options considered

(a) A key of the configuration for each part, set when Hari answers. (b) Each table decides for itself what it leaves out. (c) Every row goes in full to one method, Page.put, which writes it into blobs/closed.json and gives the open file what the row's stated openness allows; the rules stand beside it as three functions (shown, all_or_none, rounded) with the events named; the openness is a required argument; no key (pick).

## Decision

(c). A row is open, let out by Q-042 (rounded as the paper prints it, and closed in the copy for a first closing note), held back (its name and its number of items stay), or without a row in the open file. The code builds such files into a run's own folder. That no file with a figure of a group of fewer than ten items is committed to the public repository before Hari's signed event stays a check of the lead at the commit (event 3534).

## Why

A key can be set wrongly and says nothing about why, and the lead asked for no switch. A rule in each table can be forgotten in one of them. With (c) a reviewer reads one screen of code to see what gets out, and Python itself refuses a row that does not say how open it is.

## How we would know it was wrong

The trial on a constructed store (event 3459) finds an item's parameters from the open files; or two stores that differ in closed figures alone give different open files (test_the_open_files_do_not_tell_two_stores_apart_that_differ_in_closed_figures_only holds them equal on two such pairs of stores); or Hari's signed answer differs from his yes in chat.

# D-0585: T2.8: the ladder's groups of short covers count different items over all train worlds, and the total's rule for standing

- Date: 2026-12-29T16:48:04Z
- Actor: lead
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.8's acceptance asks how often capacity binds and what sales are lost on the short covers, over groups of five SKUs or more. Run 4 (R-20261229-154813-15cd02) gave neither for any group, because ladder.py takes the most items found in any ONE world as a group's size. Protocol 3.4 makes SKU position i the same item in every world, and cover_split.py counts over all worlds: it finds five different items in the class medium and ten in all (R-20261229-160821-9bf361). test-engineer's review of T2.8 makes this blocking. Nobody has seen a value for any group.

## Options considered

(a) leave the groups closed and change the acceptance; (b) count different items over all train worlds, as cover_split.py does

## Decision

(b). A group's size is its number of different items (SKU positions) over all train worlds. A class with five or more prints its values, a smaller one its name and its number only. The total prints if it has five or more items and what is left after taking the open classes away has five or more items or none; else the total gives its number only. By the counts that are known this opens the class medium, and the total with a remainder of five items, before any value is seen. The integrity-auditor confirms the rule beside run 4's table of clipped days by whole class before the run. Then one new registered analysis on the same three inputs; runs 1 to 3 stand, and the ladder's verdict has to come out the same. P39 (D_cap) is judged by the lead in a decision after that run, and the G2 board reads it.

## Why

The rule on small groups protects groups under five items. A group of five that the program mistakes for a smaller one is an answer withheld for no reason, and the acceptance asks for it.

## How we would know it was wrong

the auditor finds that the total together with an open class gives away a class of one to four items, or the new run's ladder differs from run 4's

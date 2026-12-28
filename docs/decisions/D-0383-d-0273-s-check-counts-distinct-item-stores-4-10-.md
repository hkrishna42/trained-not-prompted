# D-0383: D-0273's check counts distinct item-stores: 4.10's rule of 20 is read on the number behind each share and each median

- Date: 2026-12-28T07:46:27Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T3.1 r3, J1 (major, no condition of the pass, to be settled before D-0273's check is run after T2.4). Protocol 4.10: "If a class has fewer than 20 SKUs in those worlds, one or two SKUs decide its share, so the counts are reported and prof-or rules." experiments/tests/dispersion_t31.py joins the SKUs of all the worlds it is given. T2.6 writes 36 train and 6 dev worlds from 6 stores (protocol 3.5), so one item at one store is counted up to 7 times, with one fitted dispersion. Three item-stores would show as 21 SKUs and pass the limit of 20. The script also printed revisit_the_count without regard to the rule. No train or dev world exists, no fitted dispersion is known and the check has not been made, so nothing has been seen that this choice could favour.

## Options considered

(a) Report the numbers of distinct item-stores and leave revisit_the_count as it is, for the reader to apply the rule. (b) Let it follow the rule by class, read on the item-stores behind the share. (c) Let it follow the rule by figure: each share and each median is judged only if at least 20 item-stores are behind it. (d) Compute the share and the median over item-stores, not over the SKUs of every world.

## Decision

(c). "SKUs" in 4.10's rule of 20, and in D-0273 and D-0368 where they repeat it, means distinct item-stores. An item-store is one position at one store. Position i is the same item in every world (env_spec 10, D-0047), and the store is the first part of the world's ID (env_spec 13), read with the generator's own parts_of. A world built in code has no store in its ID, so it stands for a store of its own.

The report gives by class: the item-stores in the class, which are behind the share; those of them in the gap; and those that sell 1 a day or more, which are behind the median. The field skus is renamed sku_worlds, which is what it counts.

revisit_the_count is true if a limit is crossed by a figure with at least 20 item-stores behind it. Otherwise it is "prof-or rules" if any of the four figures (share and median, short and medium life) has fewer than 20. Otherwise it is false.

Not changed: D-0273's limits, its figures and their pooling over the worlds, when the check is made and by whom; and the arm, whose hashes D-0368 names.

## Why

prof-or wrote that his rule meant distinct item-stores, asked for their number behind the share and behind the median, and said that the rule of 20 is read on those. Read by figure, a class can have enough item-stores for its share and too few that sell 1 a day for its median; then the share still decides and the median goes to prof-or. A limit crossed with enough item-stores behind it stands whatever the other figures show, because either limit alone asks for a decision (D-0273). Not (a): a yes or no printed against the rule is what J1 objects to. Not (d): D-0273 pools over the worlds, each item-store is in the same number of them, and its demand level differs from window to window, which one value for each item-store would hide.

## How we would know it was wrong

prof-or reads his rule in another way, for instance by class and not by figure, or wants the share itself over item-stores. Or two worlds of one store differ in the item at a position, or a world's ID does not begin with its store. Or the numbers of item-stores in the check's report are not those of T2.6's index.

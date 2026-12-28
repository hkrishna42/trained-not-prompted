# D-0434: T3.3e: what the open files of the pilot's programs show of small groups of items and of days

- Date: 2026-12-28T13:33:32Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The open file of a pilot run goes into git. Protocol 10.1 keeps the figures by SKU and the count of plans without a markdown from the authors who tune. The brief applies D-0329 as D-0409 reads it: no figure behind which one to four items stand, nor one that gives it back by subtraction. D-0419 rules on groups of fewer than ten items. 10.1 and 13.5 ask for the clip rate, U_c, WR_c and e_c by shelf-life class always, and 8.9 for two numbers of SKU-pairs. From the records alone nobody can tell how many items the days of a class belong to.

## Options considered

Groups: (1a) open from ten items on by products.shown, and the groups of Q-042 closed until Hari's answer is on file as a signed event; (1b) open where Q-042 would let them out. Numbers and shares of days: (2a) open if no item has such a day, or if the class has ten items and at least five of them have such days, by a lower bound where only the records are read; (2b) open whenever the class has ten items; (2c) always open, since episodes.jsonl has the class sums. e_c where the other unstocked days are those of one to four items: (3a) e_c is closed; (3b) the number of unstocked days is closed.

## Decision

(1a), (2a) and (3a). What is held back stands in full in blobs/closed.json, and its row in the open file says why. The numbers of items stay open, also in 8.9's check, whose numbers of SKU-pairs follow the rule for groups. No run of these programs writes a claims file.

## Why

(1b) rests on a yes that the ledger has in a note alone (event 3506). (2b) would show days that may be one item's. (2c) may be right, because 10.1 and 13.5 want these figures always, but that is for the lead or Hari to say; until then the closed form is the one that can be opened later, and not the other way round. (3b) does not help, because versions can have the share that the unstocked days are.

## How we would know it was wrong

the authors who tune lack a figure that 10.1 gives them, because a class has fewer than ten items and they may not open the closed file; or somebody works out a closed figure from the open files of these programs

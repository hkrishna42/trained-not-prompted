# D-0586: P07 keeps Q_max = 64: the reason for the short covers corrected after the count

- Date: 2026-12-29T16:48:12Z
- Actor: lead
- Session: S-0445
- Task: T2.6b
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0537

## Context

D-0537 keeps Q_max at 64 and says that the short covers come where demand in the window is about three times as high. D-0561 withdrew that claim until a count existed. The count R-20261229-160821-9bf361 exists now: in the class medium (five different items, five cases) the median share of growth in the gap is 0.05, so by the rule fixed beforehand the text says 'mostly the chance of 28 days'. The other classes with short covers have fewer than five items and are closed. test-engineer's review of T2.8 asks for the correction before G2.

## Options considered

(a) leave D-0537 and rely on D-0561; (b) a new decision with the same value and the corrected reason

## Decision

(b). Q_max stays 64 and no world is changed for it. The board gets the count at G2 with this decision. The paper says beside the demand-up results that at the outermost level the bound touches 5.9% of the expected sales value on train worlds and 4.2% on dev worlds. The reason: a larger Q_max would change none of the short covers, because they come from the other term of the capacity rule, 21 days of the mean demand that was drawn for the 28 days before the window. No text says that demand tripled, and none says that the short covers come mostly from chance: that wording may stand for the class medium only, with its five cases named, with the closed half named, and with the remark that a selection by small capacity favours low draws by itself.

## Why

The value never rested on the wrong part of the reason. A decision that the G2 board reads has to be right in its reason too.

## How we would know it was wrong

T2.8's new analysis or the red team finds SKU-worlds in which the bound on an order, and not the shelf, decides the result; or the short covers turn out to drive the naive-to-oracle gap

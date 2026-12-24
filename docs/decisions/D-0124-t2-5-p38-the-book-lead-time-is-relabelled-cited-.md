# D-0124: T2.5: P38, the book lead time, is relabelled CITED at 1 day for every class (broekmeulen2019quantifying for the perishable classes, vandonselaar2007ordering for non-perishables); its range stays as protocol 8.2's envelope. Supersedes D-0108 for P38's label only

- Date: 2026-12-24T01:15:03Z
- Actor: calibration-analyst
- Session: S-0001
- Task: T2.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0108

## Context

env_spec 1.1 (sha256 78ca6b99...) P38: defaults short 1, medium 1, non-perishable 1 day (D-0116); ranges 1-2, 1-4, 1-7. env_spec 0 and D-0036: CITED means taken from a source; an ASSUMPTION becomes CITED only in T2.5, with a decision record and a ref verified on the day it is read; one label per parameter. D-0108 kept P38 ASSUMPTION because 1 day matched the short class only and lay outside the non-perishable G1 range (2 to 7), and its wrong-if named this case: if the spec author made 1 day the default with the widened range, a superseding decision relabels P38 CITED. D-0116 did that. Sources, both verified 23 Dec 2026 (ledger seqs 565, 566): broekmeulen2019quantifying Section 3, p. 266: the lead time and review period for the 27 stores are 1 day; three European chains, 2013-2015, DC-supplied fruit and vegetables, fresh meat and convenience items with median store shelf lives of 7 to 14 days (Table 1), i.e. the short and medium classes. vandonselaar2007ordering Section 3.1, printed p. 7: store orders placed in the morning are delivered and shelved the same evening for the following day(s), so the lead time is one sales day; one Dutch chain, five stores, DC-supplied items, more than 80 percent dry grocery, perishables and frozen excluded, i.e. the non-perishable class. The simulator (env_spec 3): an order placed on day t with L = 1 arrives in step 1 of day t + 1, before opening, so it is first sellable the next sales day, as in both sources. M5 is a US retailer, 2011-2016. No verified US source on store lead times exists in the ledger.

## Options considered

(a) keep P38 ASSUMPTION (D-0108); (b) CITED for every class, one cited entry per source and class group, value and range unchanged; (c) CITED for the perishable classes only (forbidden: one label per parameter)

## Decision

(b). P38's label in configs/params/operating_t25.json is CITED; value 1, 1, 1 days, unchanged from env_spec 1.1. cited: broekmeulen2019quantifying, Section 3 p. 266, for short and medium; vandonselaar2007ordering, Section 3.1 printed p. 7, for non-perishable. broekmeulen2010instore stays as evidence only (a statement in a simulation study). The range stays: it is the lead-time family's envelope (protocol 8.2, 13.1), not a sensitivity of an assumption. The file's notes and the T2.5 memo say what the citation does not cover: European chains, DC-supplied items only (no direct-store-delivery items), no US source. Label count in the file: 14 DATA, 1 CITED, 33 ASSUMPTION. No other parameter's label changes; every other part of D-0108 stands as answered by D-0113 to D-0118.

## Why

The value is now the sources' value for every class and lies inside every class's range, so both of D-0108's reasons against the relabel are gone. ASSUMPTION means 'chosen by us, not measured'; for a value copied from two published store data sets that label now misdescribes where the number comes from. What remains is a question of transfer, European DC-supplied chains to a US retailer, not of provenance. It is stated beside the label, and the lead-time family's up levels (protocol 8.1, 8.2) test longer lead times, which is the direction a US store with sparser deliveries or supplier-delivered items would take. (a) would hide a real source behind a weaker label; (c) is not allowed.

## How we would know it was wrong

A verified source gives store lead times above 1 day for DC-supplied grocery items in US chains, or shows that a large share of the kind of items M5 sells are delivered by suppliers direct to store on longer cycles; or prof-or rules that CITED on European sources misdescribes a US store; or env_spec 1.2 changes P38's defaults, in which case this relabel is revisited.

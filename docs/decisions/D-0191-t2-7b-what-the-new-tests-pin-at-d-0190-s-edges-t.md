# D-0191: T2.7b: what the new tests pin at D-0190's edges: the refusal of other space before the closing backticks, and a property over the exponent band near Decimal's limits

- Date: 2026-12-24T08:22:17Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.7b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.7b adds a test of D-0190's fence reading and one of EXPONENT's 18-digit boundary. D-0190's Decision says FENCE ignores any spaces and tabs before the opening and the closing backticks, and any whitespace Python's \s matches before the opening line and after the closing line. Its Context also records that only spaces and tabs are ignored before the closing backticks. It does not say whether other space there (U+00A0, a form feed, U+2028) is meant to be refused or simply left open. For the exponent, the acceptance names example cases (15e<18 nines>, a two-digit mantissa near the limit). The lab's rule prefers properties over examples.

## Options considered

Fence: (a) pin the refusal: with other space before the closing backticks the line is not a closing fence, the fence is unclosed, and D-0185 refuses it; (b) pin only the reads D-0190's Decision names, and leave that case open. Exponent: (x) the acceptance's examples only; (y) the examples, plus a Hypothesis property over every number whose exponent is within 6 of 10**17, 10**18 - 1 or 10**18, checked against an integer-only oracle

## Decision

(a) and (y). The fence test reads D-0190's widenings and refuses U+00A0, a form feed, or a space and U+2028, before the closing backticks. A break that lets any \s indent the closing line turns it red. The exponent boundary has one example test, which checks its premise on Decimal itself, and one property. The {19,} break turns both red.

## Why

(a): D-0190 chose to keep FENCE as it is, and it limits what is ignored before the closing backticks to spaces and tabs, while naming \s only for outside the fence. A closing line that is not a closing fence leaves the fence unclosed, which D-0185 refuses. So the refusal follows from two recorded decisions, and does not add a third. Leaving it open would let a later change widen the closing line without a test noticing. (y): the example cases fix the acceptance's numbers. The property covers each mix of mantissa length, fraction, sign and padding near both limits, and its oracle uses no Decimal. In scratch, both turned red under the {19,} break, and both turned red when Decimal's errors were also caught as a whole-day fallback.

## How we would know it was wrong

sim-engineer, or the protocol's author at the post-freeze amendment, says that space other than spaces and tabs before the closing backticks is meant to be read, or is left open. Then the refusal cases are removed in a test-first round with a note, and the refusal is not loosened in place. Or a JSON number whose exponent is within the band makes parse_reply's outcome differ from the oracle on a later text.py, and the property misses it: then the band or the oracle is too narrow.

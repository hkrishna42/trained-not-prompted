# D-0190: T2.7: D-0185's fence ignores blank space around its lines on purpose, which is wider than CommonMark (an opening fence indented 4 or more spaces or by a tab, a closing one indented by any spaces or tabs, other Unicode space outside the fence), so more replies parse; and D-0185's description of the long-exponent fault is corrected: Decimal's exponent limits trigger it, not a count of 19 digits

- Date: 2026-12-24T08:05:30Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer's T2.7 r3 (docs/reviews/task-T2.7__test-engineer__r3.md, a pass) asks, question 2: is it intended that FENCE reads an opening fence indented 4 or more spaces or by a tab, and a closing fence indented 8 spaces (R-20261224-075754-ffa18a)? CommonMark 0.31.2 4.5 allows at most three spaces of indent on either fence line; with four or more the lines are an indented code block, whose content would hold the backticks. D-0185's Why said blank space around the fence lines stays ignored, but D-0185 did not list this among its departures from CommonMark. A scratch probe of sim-engineer's (not citable) confirms the review and finds one more case the review does not name: FENCE's \s* before the opening line and after the closing line is Python's Unicode \s, so a form feed, a vertical tab, U+00A0 or U+2028 outside the fence is ignored as well; before the closing backticks only spaces and tabs are; a bare object, read by json.loads, admits only space, tab, LF and CR around it. r3's second minor: D-0185's Context, and sim-engineer's T2.7 evidence, say an exponent of 19 or more digits makes Decimal raise. That is wrong.

## Options considered

(a) intended: keep FENCE as it is and state the widening; (b) not intended: CommonMark's at most three spaces before either fence line, in a new round with test-engineer's failing test first, before the freeze; (c) keep indent by spaces and tabs, but admit outside the fence only JSON's four whitespace characters, as for a bare object, also in a new round

## Decision

(a). Intended, and now stated. FENCE ignores any number of spaces and tabs before the opening and the closing backticks. It also ignores any whitespace Python's \s matches, blank lines included, before the opening line and after the closing line. So more replies parse than under CommonMark: those whose fence lines are indented four or more spaces or by a tab, and those with other Unicode space outside the fence. This joins D-0185's fence rules for 14.2's first amendment after the freeze. No code changes. Correction to D-0185's Context, and to sim-engineer's T2.7 evidence ('19+ digits'): on this 64-bit build, Python's decimal module raises InvalidOperation for a numeral whose adjusted exponent is above MAX_EMAX = 999999999999999999, or whose exponent is below MIN_ETINY = -1999999999999999997. The trigger is the value, not a count of digits: 15e<18 nines> and 1e1<18 zeros> raise, while 1e<18 nines> and 1e-1<18 zeros> (19 digits) do not (scratch check of sim-engineer's; test-engineer's R-20261224-075456-ab086f). An exponent of 17 or fewer significant digits cannot reach either limit, since it would need a mantissa of about 9*10**17 digits. So EXPONENT's rule (18 or more significant digits, written as 10**17) covers every numeral that can raise, as D-0185's Decision states; test-engineer's integer oracle over 3,048 texts found no disagreement and no exception. D-0185's code and choice stand. Also withdrawn, per r3: the break anchors D-0185's Why weighed against option (b). A moving anchor is not a reason for a design. D-0185's fence-length choice rests on RULES' literal three-backtick form alone.

## Why

The same reason D-0185 gives for the info string and line ends. What is read is only the fence's content, and space before or around the fence lines changes nothing in it. Refusing that space would cause a whole-day fallback for formatting, which D-0180's wrong-if names. CommonMark's three-space limit tells a fence from an indented code block when a document is rendered. The parser renders nothing. A model whose whole reply is indented, or whose transport adds a form feed or an NBSP, has still sent one object in one fence. No reply is read in two ways: any reply FENCE accepts has one content, and the content's own indentation is JSON whitespace. Where CommonMark would not see a fence, it would read either literal text in an indented code block, or an 8-space closing line as content of an unclosed fence, which then fails as JSON; both give a whole-day fallback. So the widening only adds parses. It never changes the action for a reply that CommonMark reads as one fence. (b) and (c) each add fallbacks for whitespace. (c)'s one gain, matching the bare object's four whitespace characters, would make two forms agree on something that changes no reading. Neither (b) nor (c) is worth a test-first round before G2.

## How we would know it was wrong

A reviewer shows a reply that FENCE accepts only because of this space, and whose object a reader would not take as the reply; or the T4.3 pilot or a dev episode shows replies that reach the parser with fence lines indented by four or more spaces or a tab, and the protocol's author holds that they should fall back (then a test-first round narrows FENCE, before the freeze if possible); or a reply holds a numeral whose exponent has 17 or fewer significant digits, and _number raises on it.

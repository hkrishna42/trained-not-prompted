# D-0185: T2.7: the fix for the two faults T2.7a found in text.py: D-0180's fence is RULES' three-backtick fence with any info string and CommonMark's line ends, and a JSON number of any length is read exactly; D-0180 read as D-0184 (1) and (3) read it, and the fence cases D-0184 leaves open stay as text.py had them

- Date: 2026-12-24T06:52:39Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.7a's tests (D-0184 (1), (3)) found that FENCE read only an empty or lower-case json info string directly after the backticks with LF line ends, and that a JSON integer of more than 4,300 digits made json.loads raise (Python's int-digit limit), each giving a whole-day fallback. While fixing the second, sim-engineer found a sibling: a JSON number whose exponent has 19 or more digits makes Decimal raise InvalidOperation, which parse_reply did not catch, so parse_reply raised instead of falling back (scratch check; no test pins it yet). D-0184 leaves to D-0180's owner the fence cases no text decides (tilde fences, an unclosed fence, a fence closed on the object's last line) and does not name fence length. env_spec 1.3.6 is under G1 signature, so these rules are written in text.py's docstring until 14.2's first amendment after the freeze.

## Options considered

Fence: (a) D-0184 (1)'s three cases only: json in any case after optional spaces, CR LF; (b) CommonMark 0.31.2 4.5 in full: any info string with no backtick, a run of three or more backticks closed by one at least as long, a fence left open closed at the end of the reply, at most three spaces of indent; (c) (b)'s info string and CommonMark 2.1's line ends (LF, CR LF, CR), and for fence length and the cases D-0184 leaves open, RULES' literal three backticks on an opening line and on a closing line of its own, as text.py had it. Numbers: (a) parse_int=Decimal alone; (b) (a), and an error from Decimal is a whole-day fallback; (c) (a), and a number Decimal cannot hold is an unusable field; (d) one hook for parse_int and parse_float giving an exact Decimal, with an exponent of 18 or more digits written as 10**17 with its sign.

## Decision

Fence (c): FENCE = \s*```[^`\r\n]*(?:\r\n?|\n)(.*)(?:\r\n?|\n)[ \t]*```\s* (DOTALL, full match). Read: any info string or none, in any case, after spaces or tabs (```JSON, ``` json, ```python); CR LF and CR line ends. Not read (whole-day fallback, as before): a tilde fence, four or more backticks on either fence line, an unclosed fence, a fence closed on the object's last line, a closing line with text after the backticks. Numbers (d): _number, with EXPONENT [eE]([-+]?)0*+[0-9]{18,}.

## Why

I wrote D-0180 and do not read it more narrowly than D-0184 (1) does: 'one Markdown code fence' meant CommonMark's, and the lower-case-json, LF-only pattern was a fault in the code, not a narrower rule. An info string or a line end changes nothing about what is read, which is only the fence's content, so refusing them is a fallback for formatting, which D-0180's own wrong-if names; (a) would still refuse ```python or ```jsonc. A lone CR is a line end under the same CommonMark 2.1 rule that makes CR LF one. Where D-0184 leaves the choice to me, and for fence length, which it does not name, I keep RULES' literal form: the model is told 'inside one ``` code fence', which is three backticks that open and close; this is narrower than CommonMark in those cases, stated here rather than left implicit. (b) in full needs a backreference for the run length, which renumbers the content group and moves the json.loads line four of T2.7a's breaks anchor on, for fences a JSON object never needs. Blank space around the fence lines stays ignored, as JSON's own is; it changes no reading. Numbers: 14.2 and D-0184 (3) set no length on a number. A number whose text Decimal cannot hold is still exactly zero, or whole and above any Q_max and grid price, or nonzero, not whole and below a cent, with its sign; an exponent written as 10**17 keeps that class, since changing it would take more than 10**17 digits in the mantissa, which no reply holds, so the parser decides the field as 14.2 says (an order above Q_max set down, D-0178; such a price unusable). (a) leaves parse_reply raising on a reply; (b) contradicts D-0184 (3), under which the reply parses; (c) contradicts 14.2's set-down.

## How we would know it was wrong

The T4.3 pilot or a dev episode shows a named model's replies falling back for a tilde fence, a fence of four or more backticks or an unclosed fence often enough to change its score (then CommonMark is read in full, by a new decision, before the freeze if possible); or a reviewer shows a reply this fence reads in two ways, or a case D-0184 pins that it decides against; or a JSON number for which _number's Decimal and the exact value differ in zero, sign, wholeness, being above Q_max, or equality with a grid price.

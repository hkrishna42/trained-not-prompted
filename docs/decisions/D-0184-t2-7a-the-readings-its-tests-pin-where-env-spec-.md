# D-0184: T2.7a: the readings its tests pin where env_spec 14.2, D-0178 and D-0180 leave a reply case open; where D-0180's words decide, the test follows the words and a difference from text.py is a finding, not a reading

- Date: 2026-12-24T06:31:36Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.7a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.7a's acceptance asks for a test of every reply-format rule of env_spec 14.2 (1.3.6) and D-0180, which text.py's module docstring writes down. Some cases are open, and test-engineer's T2.7 r1 minors (C4: a JSON integer above 4,300 digits; fences; exponent strings; a set-down on a SKU that falls back) asked T2.7a to pin one behaviour. The tests were written after text.py, so a reading chosen to fit the code would test nothing.

## Options considered

(a) pin what text.py does today in every open case; (b) where D-0180's or 14.2's words decide a case, pin the words, and where nothing decides, leave the case out and list it; (c) test only the cases the code and the words agree on

## Decision

(b). Pinned: 1. Fence: D-0180's 'one Markdown code fence' and RULES' 'one ``` code fence' are a CommonMark backtick fence on its own lines, so an info string other than lower-case json (```JSON, ``` json) and CR LF line ends are one fence and parse. 2. A decimal string is the docstring's 'decimal numeral': an optional minus, digits and at most one point; a string in exponent form is unusable, while a JSON number in exponent form is a number (RFC 8259) and is read. 3. A number has no length limit (14.2 and RFC 8259 set none): a JSON integer order of 5,000 digits is set down to Q_max, a price of 5,000 digits is an unusable price, and the reply parses. 4. order_set_down is reported for a SKU that falls back on its price, since D-0178 counts the SKU-days on which a reply's order exceeded Q_max; an unusable order is never a set-down. 5. A repeated key makes the reply unparseable in any object, ignored ones included, even when the values agree. 6. department is the one-hot index + 1, as the docstring says. 7. The token oracle is tiktoken 0.14.0's cl100k_base pat_str, read (not installed or run) from this machine's uv cache, file sha256 954392738e60d0fb6dca1dad80872efc47c8e2733babecbbf0a23970ed66c2cb as the wheel's RECORD gives it, with D-0179's substitutions. Not pinned: an unclosed fence (CommonMark closes it at the end of the document), tilde fences (RULES names ```), a fence closed on the JSON's last line, a leading BOM, NaN or Infinity as bare JSON tokens (not JSON under RFC 8259; text.py makes the field unusable, a whole-reply failure is the other reading), whitespace inside a decimal string, a leading plus. Nothing is tested against cl100k_base's BPE or tiktoken's own regex engine.

## Why

The acceptance asks whether text.py does what its documented rules say. Where the words decide, a test that follows the code instead would pass whatever the code does; so the test follows the words, and today's two differences (cases 1 and 3) are reported to sim-engineer through the lead and stay red until fixed or until D-0180's owner records a narrower rule. Where no text decides, either behaviour would be a choice that belongs to D-0180's owner, so the case is listed, not pinned.

## How we would know it was wrong

sim-engineer or protocol-author records that D-0180 means only ``` or ```json fences with LF line ends, or a length limit on numbers (then the two red tests are corrected with a note citing that decision, not deleted); or a reviewer shows a case pinned here that 14.2's or D-0180's text decides the other way; or a case listed as not pinned turns out to change a named model's fallback counts in the T4.3 pilot

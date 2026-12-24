# D-0245: T4.2: attempt 0's prompt is prompts/llm.md followed by storegym.text.RULES, joined by the arm's code; the prompt gives the demand model's form in words, no elasticity formula and no digit but the notes cap, and says which labels to answer and that a price is the bare number

- Date: 2026-12-24T23:37:26Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.5 lets an attempt change the prompt file but not the rules text, 9.2 and 4.8 allow the form of env_spec 5.1 without coefficients, and env_spec 11 lists what is hidden. env_spec 5.2's rule ties book cost to elasticity, so a policy can compute an estimate from list price and unit cost; every designer may know it. T5.1's memo (10.2) reports that a 0.6B model's replies failed by inventing labels beyond S01 and by writing prices with the multiplier attached.

## Options considered

Rules text: (a) copied into the prompt file; (b) appended by code. Section 5.2's tie: (c) state the formula; (d) state only its consequence for pricing; (e) leave it out. Demand form: (f) state it; (g) leave it out

## Decision

(b), (d), (f). The prompt says that list price is a sensible everyday price for most items, and does not say that elasticity can be computed. It asks for one entry per label in the day's message and no other, and for the bare price without level, multiplier or currency sign. The text is the same for every model and for both sft arms; it is written before any model was called. SHA-256 of prompts/llm.md at f4101ec: b3942b698cec9273dd243172796c09c8c0c910794b6cbb2bfcd723a132e551ad. This is not yet protocol 4.2's record of attempt 0's hash, which T4.4 files after this review. Every run writes the file's hash as prompt_file_sha256.

## Why

(b) makes 9.5's rule hold by construction. (f): without it the prompted arms alone would lack what the other designers build in, which favours H1. (c) would hand over a per-item coefficient, and 9.2 permits the form 'without coefficients'; (e) would leave out advice that the heuristic's design has. (d) is between them, and the reviewer should look at it. The label and price lines restate the rules text's reply format; they are clarity, not strategy.

## How we would know it was wrong

prof-rl reads 9.2 as forbidding (d), or 4.8 as calling for (c); or test_the_prompt_* fails after an attempt; or T4.3's pilot shows replies failing on labels or on price format in spite of these lines

# D-0466: T2.9c: what a complete policy file is (protocol 9.8): the one closed block of a reply whatever words stand around it, or a reply without a block that is Python with a make; takes the place of D-0450's choice on R14 and of no other

- Date: 2026-12-28T15:20:15Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Protocol 9.8 makes a reply that is not a complete file a crashed attempt, and does not say what a complete file is. For the tests of T4.6a D-0450 took the strict reading, one block of Python and nothing else (R14), and asked prof-rl to judge it first, because it costs a rival of ours attempts: one of 31 iterations for each slip, and three in a row end the loop. prof-rl ruled otherwise in event 4232, B. No model has been called for this study.

## Options considered

(a) one block and nothing else, as D-0450; (b) prof-rl's rule: exactly one closed block is the file and the words around it are ignored; a reply without a block is the file if Python can parse it and it defines make at its top level; two or more blocks, an open block or a reply cut off at the token limit are no complete file; (c) the last or the longest of several blocks. For what a block is: (d) leave it to the program; (e) count the lines that begin with three backquotes, spaces and tabs before them aside: two make one closed block, none is a bare reply, any other number is no complete file.

## Decision

(b) with (e), the same for pac-A and pac-B, fixed before the first paid call. The words around the block are logged and never shown to the model in a later call. The instruction says the rule, and that no line of the file may begin with three backquotes. The choices of D-0450 on R9 to R13 stay as they are, so that decision is not superseded as a whole. The words are item U16 of docs/review_responses/T2.9c-supplement.md. They come into force only with Hari's approval.

## Why

With one closed block nothing has to be chosen, so the strictness of (a) buys no safety, and (a) refuses even bare Python (prof-rl). In (c) a rule would pick which text is the file. With (e) two programs count alike, and it is the reason why no line of the file may begin like a fence. The rule leans towards pac, in C3.2 and where we compare our own arm with it, which is the safe side for what we claim. That makes it Hari's by the measure of events 4181 and 4184.

## How we would know it was wrong

One closed block turns out to hold an example or a part of the file while the file itself stands outside; or the models put such lines into their files in spite of the instruction, so that good files are lost; or pac-A and pac-B are read by different rules.

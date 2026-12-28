# D-0404: The sentences on S8, S9 and the pilot are claims as a whole too, and no claim of the analysis run may hold a character that TeX would not print

- Date: 2026-12-28T09:43:46Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Event 3798 rules that each sentence of H1 to H5 is one claim, with the number of sentences of its place in the key, and that a character which TeX reads as a command stops it. It is silent on the sentences of this task on S8, S9 and what the pilot decides (13.5), which had claims for their figures only. T3.7e's author asked the same for that part (D-0403) and found that the words of 5.4's fallback come into a text only when the files are written, so that a refused character could get into a claim outside H1 to H5 with nothing to stop it.

## Options considered

Sentences: (a) claims for their figures only, as before; (b) each sentence as a whole as well. The stop: (a) for the sentences of H1 to H5, as the event words it; (b) for every claim of the run, whatever its place.

## Decision

(b) in both. describe.add registers the sentences on S8, S9 and the pilot with confirm.sentence_claims, and their figures keep their own claims, so nobody has to type one where it is wanted without its sentence. Captions are no claims. confirm.write holds every value in claims.json, and every sentence that waits for a recount, to NOT_AS_TYPED after the fallback's words are in, and stops before its first file. The inputs' names in 8.6's sentences lose their backticks for this.

## Why

The ruling's reasons hold here as well. 13.5's sentences stand in the abstract and limit our own result (little headroom, little pricing value), and with claims for figures only the paper could leave one out, or let two figures change places, and no check would see it. The rule about characters is about how the harness writes a value into TeX, which does not depend on the place.

## How we would know it was wrong

prof-stats rules that event 3798 is meant for H1 to H5 alone, or a sentence of the protocol that has to be a claim cannot do without such a character (S12's Greek letters are no claim).

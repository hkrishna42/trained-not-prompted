# D-0175: The clip fields bound only how often a rarely-varied input was clipped, and are silent on moves that stay inside the clip; 4.3, 8.6 and 13.1 say so in those words. Every attempt's clip, where its normaliser divides by a spread estimated from training, is at most 10 normalised units, which T3.6 checks at the freeze; the frozen clip value is printed in the C2.1 clip sentence. Supersedes D-0172 in the clip count's wording and the clip's bound only (prof-advisor B and D, prof-stats m1, prof-or minor, prof-rl major, G1 r10)

- Date: 2026-12-24T05:18:00Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0172

## Context

G1 r10. 4.3 (two places), 8.6 and D-0172's title say the clip fields give 'an upper bound on how often the artefact occurred'. The artefact is a move meeting a small estimated spread, and one landing at a large normalised value below the clip is counted nowhere. So the fields bound only how often such an input was clipped, as the C2.1 sentence, 11.2, 13.1 and section 15 already say. prof-rl major and prof-advisor D: 'must clip' sets no bound, so a kept attempt with a clip of, say, 1e6 meets the rule, makes both fields 0 by construction, and lets the artefact through uncounted. Tuning keeps attempts on dev score alone, and a looser clip can score better. The reviewers name Stable-Baselines3's VecNormalize default clip as 10. No PPO code exists.

## Options considered

Wording: 'how often a rarely-varied input was clipped', with a sentence that moves inside the clip are not counted; or keep 'how often the artefact occurred'. Clip: (a) at most a fixed value, 10 normalised units, for every attempt; (b) no higher than attempt 0's; (c) unbounded but printed

## Decision

The narrower wording everywhere, and (a). Every tuning attempt's normaliser, attempt 0's included, that divides by a spread estimated from training clips at no more than 10 normalised units. T3.4 tests it, and T3.6 checks it at the freeze; a violation is a freeze-check mismatch, with the final seeds retrained before any test run. 4.3 and 13.1 add that a move which stays inside the clip is not counted, so the fields are silent on it. The C2.1 clip sentence prints the frozen clip value.

## Why

(b) inherits whatever attempt 0 chose, which could itself be huge. (c) discloses the problem without preventing it, and a 0 would still read as 'no artefact'. A fixed ceiling keeps the count meaningful for every attempt and closes the route by which tuning could select a clip that never acts. Setting it at the common library default leaves the arm's ordinary design in place, while a tighter clip stays the arm's choice. The narrower wording says only what the record supports.

## How we would know it was wrong

A frozen configuration's clip exceeds 10 normalised units, or a normaliser that divides by an estimated spread has none; or any printed sentence calls the clip fields a bound on the artefact rather than on its clipped instances; or the C2.1 clip sentence lacks the clip value.

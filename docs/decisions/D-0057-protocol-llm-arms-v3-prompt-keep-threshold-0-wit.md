# D-0057: Protocol LLM arms v3: prompt keep threshold 0 with no noise-band episodes; timeouts are model behaviour, never infrastructure; every designer may know the demand model's form; budget asymmetry stated next to H1

- Date: 2026-12-23T03:01:21Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0044

## Context

T1.5 r1. prof-rl majors: H1's budgets are not matched (8 prompt attempts on 2 dev episodes against PPO's 30 on 30), and a large noise band could keep no prompt change, sandbagging the primary comparison; designers of heuristic and pto know env_spec 5.1's demand form while prompts were barred from it. prof-stats M5: 600-s timeouts counted as transport made retries and missing data informative.

## Options considered

Prompt keep rule: three-evaluation band; paired 2*SE from 2 episodes; any positive paired improvement. Timeouts: transport (v2) vs model behaviour. Knowledge: record the asymmetry only, or let prompts state the form of the demand model without coefficients.

## Decision

Everything in D-0044 stands except: (1) prompt attempts are kept on any positive mean paired improvement on the LLM dev evaluator's pairs (c = 0), and the three baseline noise-band evaluations are dropped, saving their cost; (2) a timeout (request accepted, no complete reply in 600 s) gives the whole-day fallback with no retry, is counted as fallback_days_timeout, and never counts towards an infrastructure failure; only HTTP errors, refused or dropped connections and rate limits are transport; (3) every arm's designer may use all of env_spec including section 5.1's form, but no true parameter values and nothing about test or shift worlds, so prompts, the reflection prompt and the policy-as-code instruction may state that form without coefficients (asks env_spec for the clarification N1); (4) protocol 4.8 tabulates what is and is not matched, printed next to H1 with attempts used and kept, n_e, the cost step and the MDE.

## Why

With 2 dev episodes no threshold separates a real prompt gain from noise; a zero threshold can only err in the prompted arm's favour, which is the safe direction for the primary comparison. A slow reply is the model's own behaviour, and rerunning exactly those episodes would select on it. Heuristic and pto code embeds the demand form; denying it only to the model-facing arms would make them the only ones without knowledge their competitors' designers have.

## How we would know it was wrong

The board or sim-engineer reads env_spec 11 item 3 as covering prompts (then the knowledge rule is reverted before the freeze and the asymmetry recorded instead); or prompt tuning with c = 0 keeps changes that lower the 6 practice episodes' or the test scores relative to attempt 0; or timeouts dominate an arm's fallbacks.

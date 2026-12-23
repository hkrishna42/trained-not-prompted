# D-0044: Protocol LLM arms (supersedes D-0042 after D-0043): validity and clipping cited from env_spec; whole-day fallback for model-written output only; other arms' crashes fail the run

- Date: 2026-12-23T02:38:55Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0042

## Context

D-0042 said one action validator would apply to every arm and that any policy exception would get the whole-day fallback. The lead's D-0043 makes docs/env_spec.md the owner of action validity and clipping (sections 6 and 14.2): an action outside the action space is a programming error and step raises.

## Options considered

(a) keep D-0042: the runner turns every arm's exceptions and out-of-space actions into the fallback; (b) cite env_spec for validity and clipping; apply the whole-day fallback only to model-written output (language-model replies and policy-as-code files); let other arms' crashes fail the run

## Decision

(b). Everything else in D-0042 stands unchanged: one call per day with the whole observation and a 2,000-token notes file; call-level rules (one retry after 30 s on transport error or 600 s timeout, no repair turn, whole-day fallback for an unparseable reply or a refusal, served-model mismatch treated as an infrastructure failure); the scripted policy-as-code loop with model A; 6 practice episodes; and the T4.3 cut order. Policy-as-code: an exception, an out-of-space action or more than 5 s on a day gives the whole-day fallback, counted. naive, heuristic, pto, ppo and the bounds: an exception or an out-of-space action fails the run, is not retried as infrastructure, and its episodes are reported as not completed. docs/RESEARCH_PROTOCOL.md 9.4.

## Why

D-0043 puts action validity in env_spec, and env_spec calls out-of-space actions a programming error. Model-written output is the one place where an unusable action is behaviour rather than a bug, so only there does the spec's per-SKU fallback stand in for it. A crash of a reviewed, frozen arm on test is a bug that should be visible as a failed run, not smoothed over.

## How we would know it was wrong

A frozen tier-1 arm crashes on test worlds, and the board judges that a missing episode distorts its comparison more than a counted fallback would; or env_spec changes step to clip out-of-space actions.

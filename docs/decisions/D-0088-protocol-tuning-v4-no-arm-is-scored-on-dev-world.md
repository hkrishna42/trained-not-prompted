# D-0088: Protocol tuning v4: no arm is scored on dev worlds before attempt 0, audited at each freeze; the cost pilot and sanity ladder on train worlds; the pilot after the simulator freeze and the T2.9 probe; T3.4's cross-check rule fixed now

- Date: 2026-12-23T04:32:59Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0066

## Context

G1 r1. prof-rl B2: development before attempt 0 was an uncapped dev-world tuning channel that undercut 'under equal, logged tuning budgets'. prof-rl M2, prof-or M2, integrity-auditor M1: the pilot could run before the simulator freeze and the T2.9 probe; D-0081 orders it after T2.12. prof-rl M4: T3.4's 'agrees within noise' had no criterion. prof-rl minor: print the sigma_train re-estimate beside the PPO kept count.

## Options considered

Pre-attempt 0: (a) no dev-world scoring; (b) an equal, logged pre-attempt budget per arm. Pilot: before or after T2.12. Cross-check: leave to T3.4 or fix now.

## Decision

Everything in D-0066 stands, plus the following. (a): before its attempt 0 no arm is scored on dev worlds; development uses train worlds and env_spec 14.6's small configurations; a dev-world run before attempt 0 is plumbing only and writes no score; the integrity-auditor lists every such run at each arm's freeze, and one that wrote a score is a deviation. The cost pilot (T4.3) runs on a train world and records cost only; T2.8's sanity ladder runs on train worlds. The pilot (T3.3a) runs only after T2.12 and after T2.9's probe passes, and before T3.5 and T3.6 (D-0081). T3.4's cross-check: SB3 PPO at the uv.lock version, a 5-SKU, 60-day small configuration on train worlds, attempt-0 hyperparameters and equal store-days, 10 seeds each, final mean episode NS over 20 episodes against naive and an exactly solved oracle, agreement if a Welch two-sided 90% interval for the difference lies inside (-delta, delta); otherwise debug and rerun with new seeds, every attempt reported. The 10-seed sigma_train re-estimate is printed beside the count of PPO attempts kept. Section 10.10 maps every protocol control to its task, owner and reviewer.

## Why

(a) needs no new budget and removes the channel outright, where (b) would have to define and police an equal budget for very different arms. Running the pilot on the frozen simulator makes attempts 1 to 5 comparable with attempts 6 to 30 and with every other arm's. A cross-check without a stated rule is a forking path on the implementation check.

## How we would know it was wrong

An arm cannot be developed without dev-world feedback (then option (b) is adopted by amendment before any attempt 0); or the 90% Welch interval with 10 seeds is too wide to ever show agreement (then T3.4 reports that, and prof-rl decides before T3.5).

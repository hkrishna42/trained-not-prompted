# D-0134: env_spec 1.3.2 (T2.2 spec round 1, item 1): the arm view returns the reward only when the runner constructs it with train=True, and only on a train or small world; otherwise step returns None in the reward's place

- Date: 2026-12-24T02:01:11Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Spec 14.5 says ArmView.step returns the reward only in train-world fitting and training, and 14.3 says no arm receives the reward at evaluation, but neither says how the view knows its phase or what an evaluation view returns (prof-or T2.2 r1, censoring-parity major and question 2; T2.3 plan D6(b)). The rule underwrites exact re-scoring at P44 and P46, the invisibility of the cost shift (the reward is at true c) and the censoring claim at pi_L > 0.

## Options considered

(a) HARNESS_RUN_KIND: rejected, because one tune run both trains PPO on train worlds (reward needed) and plays the dev evaluator (reward forbidden), so the kind cannot tell the phases apart; (b) a constructor flag set by the runner, trusted alone; (c) the world's family alone (reward on train and small worlds): rejected alone, since evaluation also runs on train worlds (T2.8's ladder, T4.3's cost pilot); (d) the flag, keyword-only and False by default, plus a guard that refuses train=True on any world whose family is not train or small. For the evaluation value: None, 0.0 or NaN.

## Decision

(d), with None. ArmView(env, *, train=False). train=True is set by the runner only for train-world fitting (heuristic, pto; protocol 4.3) and training (ppo, ppo-ref); every other view, the dev evaluator's, every official run's and every language-model arm's, uses the default. A view with train=True raises PermissionError at reset on a world of family dev, test, shift or variant. With train=True, step returns the simulator's r_t, equal to the record's reward[t]; with train=False it returns None in that slot. Observation, terminated, truncated and info are the same in both.

## Why

A default of False fails safe: a forgotten flag withholds information, and a training loop that forgot it crashes on None at once. The family guard makes the rule hold on every sealed and dev world even if the runner errs, at the cost of one check at reset. Any constant carries no information, so all three values close the censoring and shift leaks. None also fails loudly if evaluation or scoring code ever reads the view's reward in place of the episode record. 0.0 would pass silently as a real reward, and NaN would propagate silently. The view is not a gymnasium.Env, so None breaks no checker.

## How we would know it was wrong

An arm with train=False gets a reward-equivalent value through the view on any world (a test or T2.9's red team shows it). Or a protocol-registered fitting or training run needs rewards on a world other than train or small. Or a library at evaluation needs a numeric reward from the view and cannot be given the policy directly.

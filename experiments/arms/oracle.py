"""`oracle` (protocol 4.5, env_spec 14.4): the model-oracle, a reference policy, not a bound.

It knows every true parameter of the world, the day and the horizon through privileged("model"), and
not the shocks. On the morning of day 0 it plans each SKU with experiments/refdp.choose: the exact
finite-horizon DP of that SKU's MDP at the true demand distribution where it fits a work budget, else
the best, on demand drawn from the true model, of that DP restricted in the inventory position it may
order up to and simpler candidate plans (D-0231, D-0235); then it plays those plans. Prices follow the run's regime
(env_spec 6, P47): under the constrained regime it plans within the rule, never above list, and a
non-perishable's price is chosen only on a Saturday for the week. The argument for what it is and is
not: docs/T3.3_reference_bounds.md.
"""
from experiments.refdp import Oracle


def make(observation_space, action_space, seed, privileged):
    oracle = Oracle(action_space, list_only=False)

    def act(obs):
        return oracle.act(obs, privileged)

    act.report = oracle.report
    return act
